"""Original nonmusical picture effects. Python 3 + NumPy, no input media.

Run python3 sonic.py ORDER from any directory. The output overwrites only the
neighbouring Sound.wav. Profiles contain synthesis parameters, not recordings.
The accents are editorial cues. They do not document sounds made by a device.
"""
from pathlib import Path
import argparse
import wave
import numpy as np

SR = 48000
FRAMES = 336
N = SR * FRAMES // 24
# Low, middle, glint noise centres (Hz), sweep direction, glow, profile.
SCENES = {
    '5472': (243, 1420, 6370, -1, .22, 'bristles'),
}

def tc(f):
    return (f - 1) / 24

def design(order):
    bass, mid, glint, sign, shine, name = SCENES[order]
    rng = np.random.Generator(np.random.PCG64(int(order)))
    out = np.zeros((N, 2), dtype=float)

    def noise(n, centre, octaves):
        # Aperiodic, broad spectral bands. No oscillators or sampled sources.
        m = 1 << max(9, (n-1).bit_length())
        f = np.fft.rfftfreq(m, 1/SR)
        band = np.exp(-.5*(np.log2(np.maximum(f,1)/centre)/octaves)**2)
        band *= np.clip((f-33)/25, 0, 1)*np.clip((16200-f)/3500, 0, 1)
        spec = (rng.normal(size=len(f)) + 1j*rng.normal(size=len(f)))*band
        v = np.fft.irfft(spec, m)[:n]
        return v / max(1e-10, np.sqrt(np.mean(v*v)))

    def place(start, data, pan):
        i = round(start*SR)
        phase = (1+pan)*np.pi/4
        assert i >= 0 and i + len(data) <= N
        out[i:i+len(data),0] += data*np.cos(phase)
        out[i:i+len(data),1] += data*np.sin(phase)

    def wash(a, b, amp, tone, wid, x, y, gamma=1.0, power=1.45):
        n = round((b-a)*SR)
        t = np.linspace(0,1,n)
        env = np.sin(np.pi*t**gamma)**power
        place(a,amp*env*noise(n,tone,wid), x+(y-x)*t*t*(3-2*t))

    def tap(t, volume, freq, decay, pan=0, octaves=.43):
        count = round(decay*6*SR)
        u = np.arange(count)/SR
        attack = max(.0007, decay*.066)
        env = -np.expm1(-u/attack)*np.exp(-u/decay)
        env *= np.minimum(1,(u[-1]-u)/.002)
        place(t,volume*noise(count,freq,octaves)*env,pan)

    def passby(a,b,direction,gain,width):
        # Three offset broad layers follow the light from edge to edge.
        s = width*direction
        l = b-a
        wash(a,b,gain,bass,.63,-s*.30,s*.30,.91,1.85)
        wash(a+.09*l,b-.017*l,gain*.56,mid,.86,-s,s,1.14,2.8)
        wash(a+.285*l,b-.13*l,gain*shine,glint,.62,-s*.88,s*.88,1.03,3.4)
        wash(a+.36*l,b-.08*l,gain*.16,mid*2.5,.66,s*.62,-s*.21,.89,2.9)

    hero, detail, settle = map(tc,(135,246,306))
    passby(.12,2.98,sign,.54,.52)
    passby(5.3,9.8,-sign,.43,.62)
    passby(11.25,13.7,sign,.56,.42)
    # Fine movement between the broad sweeps. Short transients land on exact frames.
    wash(2.6,hero+.28,.104,bass*1.35,.77,sign*.27,0,.82)
    wash(detail-.65,detail+.64,.13,mid,.61,-sign*.35,sign*.25,.89)
    tap(hero,.66,bass, .107)
    tap(hero,.25,mid*1.8,.026)
    tap(settle,.94,bass*.82,.123)
    tap(settle,.30,mid*.89,.046)
    tap(settle+.009,.18,glint,.032,.09)
    if order=='5472':
        # Air through staggered fibres, then a quiet tactile control.
        for t in sorted(rng.uniform(.48,1.95,30)):
            tap(t,.104,rng.uniform(2750,8920),rng.uniform(.008,.032),.5-t*.53,.66)
        wash(3.77,5.68,.12,1680,.86,-.34,.23,1.54)
        tap(detail,.98,634,.042,-.08,.6)
        tap(detail+.027,.47,3950,.023)
    assert np.isfinite(out).all()
    # Preserve dynamics, allow 5.5 dB peak headroom for AAC encoding.
    out *= min(.053/np.sqrt(np.mean(out*out)),10**(-5.5/20)/np.max(np.abs(out)))
    return name, out

def write(order):
    name, out = design(order)
    audio = np.rint(out * (2**23-1)).astype('<i4')
    assert np.max(np.abs(audio)) < 2**23
    pcm = audio.reshape(-1).view(np.uint8).reshape(-1,4)[:,:3].tobytes()
    path = Path(__file__).resolve().with_name('Sound.wav')
    with wave.open(str(path),'wb') as w:
        w.setparams((2,3,SR,N,'NONE','not compressed'))
        w.writeframes(pcm)
    print(f'{order} {name} | stereo PCM24 {SR} Hz {N} samples/channel | peak {20*np.log10(abs(out).max()):.2f} dBFS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('order',choices=sorted(SCENES))
    write(p.parse_args().order)
