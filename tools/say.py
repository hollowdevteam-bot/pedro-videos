import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
lines = json.load(open(sys.argv[1]))
voice = sys.argv[3] if len(sys.argv) > 3 else "af_heart"
out = {}
for key, text in lines.items():
    s, sr = k.create(text, voice=voice, speed=1.08, lang="en-us")
    sf.write(f"{sys.argv[2]}/{key}.wav", s, sr)
    out[key] = round(len(s) / sr, 2)
print(json.dumps(out))
