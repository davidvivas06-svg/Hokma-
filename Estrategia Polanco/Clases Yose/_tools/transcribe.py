import os, sys, glob, re, time
site = os.path.join(os.path.dirname(sys.executable), "..", "Lib", "site-packages", "nvidia")
for sub in ("cublas", "cudnn"):
    p = os.path.abspath(os.path.join(site, sub, "bin"))
    if os.path.isdir(p):
        os.add_dll_directory(p)
        os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
import subprocess
import numpy as np
from faster_whisper import WhisperModel
def load(f):
    r = subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout,dtype=np.float32)

SRC = r"E:\TRADING DAVID VIVAS\CLASES YOSE"
OUT = r"C:\Users\DAVID VIVAS\Hokma\Estrategia Polanco\Clases Yose"
SKIP = {5, 33}  # mismo tamano exacto que 4 y 32 (copias)

def num(f):
    return int(re.search(r"CLASE (\d+)", os.path.basename(f)).group(1))

def done(p):
    return os.path.exists(p) and "[FIN]" in open(p, encoding="utf-8").read()[-20:]

files = sorted(glob.glob(os.path.join(SRC, "*.mp4")), key=num)
model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")

def ts(s):
    s = int(s); return f"{s//3600:02d}:{s%3600//60:02d}:{s%60:02d}"

for f in files:
    n = num(f)
    out = os.path.join(OUT, f"clase-{n:02d}.txt")
    if n in SKIP or done(out):
        continue
    t0 = time.time()
    segs, info = model.transcribe(load(f), language="es", vad_filter=True, beam_size=5,
                                  condition_on_previous_text=False)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"# CLASE {n} YOSE\n# archivo: {os.path.basename(f)}\n# duracion: {ts(info.duration)}\n\n")
        for s in segs:
            fh.write(f"[{ts(s.start)}] {s.text.strip()}\n")
        fh.write("\n[FIN]\n")
    print(f"clase {n} lista en {time.time()-t0:.0f}s", flush=True)
print("TODAS LISTAS", flush=True)
