#!/usr/bin/env bash
# Builds reel-message-vocal.mp4 (16:9 1920x1080, 24 fps, 36 s).
# Voice: drop the ElevenLabs file as voix.mp3 (or voix.wav) in this folder. It is placed so that it
# starts at VOICE_START seconds (default 4.1: the first words land at ~4.3).
set -euo pipefail
cd "$(dirname "$0")"
VOICE_START=${VOICE_START:-4.1}
[ -f sfx.wav ] || python3 sfx.py
[ -f video.mp4 ] || node render.js
# voix-placee.wav (from voix.py) is already on the timeline; another voice file is delayed by VOICE_START
V=""; DELAY=0
if [ -f voix-placee.wav ]; then V=voix-placee.wav
else for f in voix.wav voix.mp3 voix.m4a; do [ -f "$f" ] && V=$f && DELAY=$(python3 -c "print(int(float('$VOICE_START')*1000))") && break; done; fi
if [ -n "$V" ]; then
  # soft, close phone voice: gentle band (90 Hz-9 kHz), warmer lows, softer harsh highs, light compression, a little room;
  # the sound bed ducks under the voice
  ffmpeg -y -loglevel error -i sfx.wav -i "$V" -filter_complex \
   "[1:a]aresample=48000,adelay=${DELAY}|${DELAY},highpass=f=90,lowpass=f=9000,equalizer=f=220:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=-2.5,equalizer=f=7000:t=q:w=1:g=-2,acompressor=threshold=-22dB:ratio=2.5:attack=15:release=200:makeup=8,aecho=0.85:0.5:28:0.08,asplit[voice][key];[0:a]volume=0.85[bed0];[bed0][key]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=400[bed];[bed][voice]amix=inputs=2:normalize=0:duration=first[a]" \
   -map "[a]" -c:a pcm_f32le _mix.wav
  # one fixed gain to -14 LUFS (keeps the quiet parts quiet), then a peak limiter
  I=$(ffmpeg -i _mix.wav -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
  G=$(python3 -c "print(round(-14-float('$I'),2))")
  ffmpeg -y -loglevel error -i video.mp4 -i _mix.wav -af "volume=${G}dB,alimiter=limit=0.84:level=false" \
   -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart reel-message-vocal.mp4
  rm -f _mix.wav
  echo "with voice ($V): $(pwd)/reel-message-vocal.mp4"
else
  ffmpeg -y -loglevel error -i video.mp4 -i sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart reel-message-vocal.mp4
  echo "no voice file yet (voix.mp3): $(pwd)/reel-message-vocal.mp4"
fi
