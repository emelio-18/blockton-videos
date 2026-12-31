#!/bin/bash
# One-time setup on a fresh machine: python packages, voice + speech-check models, and a clean work folder.
set -e
pip install --break-system-packages -q bpy==5.3.0 kokoro-onnx==0.6.1 sherpa-onnx soundfile scipy numpy pillow fonttools opencv-python-headless 2>&1 | tail -2 || true
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
command -v montage >/dev/null || (apt-get update -qq && apt-get install -y -qq imagemagick)
M=/home/claude/models; mkdir -p $M/tts $M/asr
[ -s $M/tts/kokoro-v1.0.onnx ] || curl -sSL -o $M/tts/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s $M/tts/voices-v1.0.bin ] || curl -sSL -o $M/tts/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
[ -d $M/asr/sherpa-onnx-whisper-base.en ] || (curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 | tar xj -C $M/asr)
md5sum $M/tts/*   # expect 9579b435abd94a5af3d00d3cd39df548 kokoro, 29895103243c07818862043c051e1db0 voices
W=/home/claude/work; rm -rf $W; mkdir -p $W; cp -r "$(dirname "$0")"/template/. $W/
cd $W && python3 -c "import bpy,kokoro_onnx,sherpa_onnx; print('bpy',bpy.app.version_string,'OK')"
python3 -c "import sys;sys.path.insert(0,'.');import asrlib;print('speech check OK')"
echo SETUP-DONE
