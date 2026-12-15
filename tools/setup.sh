#!/usr/bin/env bash
# One-time setup for a fresh workspace: Python libs + Kokoro voice model.
set -e
pip install --break-system-packages -q kokoro-onnx soundfile cairocffi numpy pillow 2>&1 | grep -v -i warning || true
mkdir -p /tmp/kokoro
cd /tmp/kokoro
[ -s kokoro-v1.0.onnx ] || curl -sL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s voices-v1.0.bin ] || curl -sL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
ls -la /tmp/kokoro
which ffmpeg
