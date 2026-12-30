#!/bin/bash
# build.sh <ep> <out.mp4>: draws every frame, then joins them with the sound
set -e; cd "$(dirname "$0")"; ep=$1; F=$ep/frames; rm -rf $F; mkdir -p $F
PY=/root/homelab/.pwvenv/bin/python; FF=$(ls venv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg*)
nice $PY render.py $ep frames 0 2 $F & a=$!; nice $PY render.py $ep frames 1 2 $F & b=$!; wait $a; wait $b
nice $FF -v error -y -framerate 30 -i $F/%05d.jpg -i $ep/mix.wav -vf format=yuv420p -c:v libx264 -preset fast -threads 2 -rc-lookahead 15 -crf 20 -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 48000 -shortest -movflags +faststart $2
ls $F | wc -l; rm -rf $F; ls -la $2
