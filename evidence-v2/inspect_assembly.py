import bpy, json, pathlib
root = pathlib.Path(bpy.data.filepath).parent.parent
index = {r[66:]:r[:64] for r in (root / 'SHA256SUMS').read_text().splitlines()}
scene = bpy.context.scene
assert scene.frame_start == 1 and scene.frame_end == 336
assert scene.render.fps == 24 and scene.render.fps_base == 1
strips = sorted(scene.sequence_editor.sequences, key=lambda x: x.frame_final_start)
found = []
total = []
for strip in strips:
    if strip.type == 'SOUND':
        assert strip.sound.filepath.startswith('//')
        wav = pathlib.Path(bpy.path.abspath(strip.sound.filepath)).resolve().relative_to(root.resolve())
        assert wav.as_posix() in index and (root / wav).is_file()
        assert strip.frame_final_start == 1 and strip.frame_final_end == 337
        found.append(dict(start=1, end_exclusive=337, audio=str(wav), names_checked=0))
        continue
    if strip.type != 'IMAGE':
        raise ValueError(strip.type)
    assert strip.directory.startswith('//')
    section = pathlib.Path(bpy.path.abspath(strip.directory)).resolve().relative_to(root.resolve())
    offset = strip.frame_final_start
    count = strip.frame_final_end - offset
    assert len(strip.elements) == count
    for frame, element in enumerate(strip.elements, offset):
        assert element.filename == 'F_%04d.png' % frame
        assert (section / element.filename).as_posix() in index
        total.append(frame)
    found.append(dict(start=offset, end_exclusive=offset+count, directory=str(section), names_checked=count))
assert total == list(range(1,337))
print('ASSEMBLY_JSON '+json.dumps(found))
