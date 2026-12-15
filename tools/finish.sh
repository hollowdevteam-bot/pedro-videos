#!/usr/bin/env bash
# Usage: tools/finish.sh video_only.mp4 mix.wav out.mp4
# Muxes picture + sound and normalises loudness to YouTube's usual -14 LUFS.
set -e
tmp="${3%.mp4}.tmp.mp4"
ffmpeg -y -loglevel error -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -shortest "$tmp"
mv "$tmp" "$3"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$3"
