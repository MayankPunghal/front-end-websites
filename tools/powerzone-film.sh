#!/bin/sh
# Encodes the rendered gym fly-through (artifacts/powerzone/3d/frames/####.png) into the hero film:
# slightly blurred so it reads as the gym, not as a 3D render; forward then reversed so it loops without a jump.
set -e
cd "$(dirname "$0")/.."
F=artifacts/powerzone/3d/frames; O=public/powerzone/film; mkdir -p "$O"
ffmpeg -y -loglevel error -framerate 24 -i "$F/%04d.png" -filter_complex "[0]gblur=sigma=4,format=yuv420p,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[v]" -map "[v]" -an -c:v libx264 -preset slow -crf 27 -movflags +faststart "$O/gym.mp4"
ffmpeg -y -loglevel error -i "$F/0001.png" -vf gblur=sigma=4 -quality 70 "$O/gym-poster.webp"
ls -la "$O"
