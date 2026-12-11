import os, sys, subprocess
site = os.path.join(os.path.dirname(sys.executable), "..", "Lib", "site-packages", "nvidia")
for sub in ("cublas", "cudnn"):
    p = os.path.abspath(os.path.join(site, sub, "bin"))
    if os.path.isdir(p):
        os.add_dll_directory(p); os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
import numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
r = subprocess.run(["ffmpeg","-v","error","-i",src,"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True)
audio = np.frombuffer(r.stdout,dtype=np.float32)
m = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")
segs, info = m.transcribe(audio, language="es", vad_filter=True, beam_size=5, condition_on_previous_text=False)
ts = lambda s: f"{int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
with open(out,"w",encoding="utf-8") as fh:
    fh.write("# Erixon (Leader Trading) - Mas alla del Trading - live 1:18:13\n# https://www.youtube.com/live/L61cJvLR-_o\n\n")
    for s in segs: fh.write(f"[{ts(s.start)}] {s.text.strip()}\n")
    fh.write("\n[FIN]\n")
print("LISTO", flush=True)
