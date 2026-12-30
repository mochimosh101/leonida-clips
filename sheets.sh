#!/bin/bash
# sheets.sh <video> <folder>: contact sheets for the review
cd "$(dirname "$0")"; mkdir -p $2; $(ls venv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg*) -v error -threads 2 -i $1 -vf "fps=2.5,scale=300:-1,tile=6x4" -q:v 3 $2/sheet%02d.jpg; ls $2 | wc -l
