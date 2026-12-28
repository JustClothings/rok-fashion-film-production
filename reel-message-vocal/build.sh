#!/usr/bin/env bash
# Builds reel-message-vocal.mp4 (9:16, 24 fps, 30 s).
# Voice: drop the ElevenLabs file as voix.mp3 (or voix.wav) in this folder. It is placed so that it
# starts at VOICE_START seconds (default 9.7: the breath, the first word "Hey" lands at ~10.0).
set -euo pipefail
cd "$(dirname "$0")"
VOICE_START=${VOICE_START:-9.7}
[ -f sfx.wav ] || python3 sfx.py
[ -f video.mp4 ] || node render.js
V=""; for f in voix.wav voix.mp3 voix.m4a; do [ -f "$f" ] && V=$f && break; done
if [ -n "$V" ]; then
  D=$(python3 -c "print(int(float('$VOICE_START')*1000))")
  # phone-like voicemail colour: 70% band-limited 300-3400 Hz + 30% full voice, light compression, then mixed over the sound bed
  ffmpeg -y -loglevel error -i video.mp4 -i sfx.wav -i "$V" -filter_complex \
   "[2:a]aresample=48000,asplit[v1][v2];[v1]highpass=f=300,lowpass=f=3400[vf];[vf][v2]amix=inputs=2:weights='0.7 0.3':normalize=0,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,adelay=${D}|${D},volume=1.6[voice];[1:a]volume=0.8[bed];[bed][voice]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]" \
   -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart reel-message-vocal.mp4
  echo "with voice ($V): $(pwd)/reel-message-vocal.mp4"
else
  ffmpeg -y -loglevel error -i video.mp4 -i sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart reel-message-vocal.mp4
  echo "no voice file yet (voix.mp3): $(pwd)/reel-message-vocal.mp4"
fi
