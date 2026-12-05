#!/usr/bin/env bash
# Voice: echo removal -> polish chain -> fumble cuts. Run from the project folder.
set -euo pipefail
PY=../../.venv-video/bin/python
$PY tools/dereverb.py raw/voice_orig.mp3 raw/voice_dry.wav 0.5 1.5 -16
ffmpeg -v error -y -i raw/voice_dry.wav -af "$(cat tools/voice_chain.txt)" -ar 48000 -ac 2 -c:a pcm_f32le raw/voice_polished.wav
ffmpeg -v error -y -i raw/voice_polished.wav -filter_complex "
[0]atrim=0.30:34.45,asetpts=PTS-STARTPTS[a];
[0]atrim=34.82:76.75,asetpts=PTS-STARTPTS[b];
[0]atrim=90.35:100.86,asetpts=PTS-STARTPTS,afade=t=out:st=10.31:d=0.2[c];
[a][b]acrossfade=d=0.02:c1=tri:c2=tri[ab];[ab][c]acrossfade=d=0.02:c1=tri:c2=tri[out]" \
  -map "[out]" -ar 48000 -ac 2 -c:a pcm_f32le raw/voice_edit.wav
