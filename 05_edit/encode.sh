#!/bin/sh
set -eu
# Work in a clean project copy. No overwrites.
seqdir=$(mktemp -d)
trap 'find "$seqdir" -type l -delete; rmdir "$seqdir"' EXIT
for f in 04_render/S0?/F_????.png; do ln -s "$PWD/$f" "$seqdir/$(basename "$f")"; done
[ "$(find "$seqdir" -type l | wc -l)" -eq 336 ]
ffmpeg -nostdin -hide_banner -v error -xerror -n -filter_threads 2 -threads 2 -framerate 24 -start_number 1 -i "$seqdir/F_%04d.png" -frames:v 336 -map_metadata -1 -an -c:v libx264 -threads 3 -preset fast -crf 14 -pix_fmt yuv420p -movflags +faststart 07_output/Silent.mp4
ffmpeg -nostdin -hide_banner -v error -xerror -n -threads 1 -i 07_output/Silent.mp4 -i 06_audio/Sound.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart 07_output/Sound.mp4
ffmpeg -nostdin -hide_banner -v error -xerror -n -filter_threads 1 -threads 2 -i 07_output/Silent.mp4 -vf scale=640:360:flags=lanczos -an -c:v libx264 -threads 2 -preset veryfast -b:v 480k -maxrate 700k -bufsize 1400k -pix_fmt yuv420p -movflags +faststart 08_preview/Preview.mp4
