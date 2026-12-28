#!/usr/bin/env bash
# Rebuild the reel: sound effects, frames, then mux into rok-3h07.mp4
set -euo pipefail
cd "$(dirname "$0")"
python3 sfx.py
node render.js
ffmpeg -y -loglevel error -i video.mp4 -i sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart rok-3h07.mp4
echo "done: $(pwd)/rok-3h07.mp4"
