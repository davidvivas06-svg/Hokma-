"""Transcribe en local (GPU, faster-whisper large-v3) las masterclasses de Gregory.
Fuente: C:\\Users\\DAVID VIVAS\\Documents\\MASTER CLASSES GREGORY
Salida: esta carpeta, un .txt por video con hora [hh:mm:ss] y marca [FIN]; manifest.csv con lo que se hizo.
Se puede reanudar: salta los que ya tienen [FIN]. Omite el duplicado exacto 'Que_paso_con_la_Pamm (1).mp4'
y 'video1486004431.mp4' (ya transcrito como clase-7-discord.txt)."""
import os, sys, re, subprocess, time, csv, unicodedata
site = os.path.join(os.path.dirname(sys.executable), "..", "Lib", "site-packages", "nvidia")
for sub in ("cublas", "cudnn"):
    p = os.path.abspath(os.path.join(site, sub, "bin"))
    if os.path.isdir(p):
        os.add_dll_directory(p); os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
import numpy as np
from faster_whisper import WhisperModel

SRC = r"C:\Users\DAVID VIVAS\Documents\MASTER CLASES GREGORY"
OUT = r"C:\Users\DAVID VIVAS\Hokma\Cursos nuevos\Gregory\masterclasses"
SKIP = {"Que_paso_con_la_Pamm (1).mp4": "duplicado exacto (cmp) de Que_paso_con_la_Pamm.mp4",
        "video1486004431.mp4": "ya transcrito como clase-7-discord.txt"}
ts = lambda s: f"{int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"

def slug(name):
    n = unicodedata.normalize("NFKD", os.path.splitext(name)[0]).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")[:60]

def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

files = sorted(f for f in os.listdir(SRC) if f.lower().endswith((".mp4", ".mov", ".mkv", ".m4a", ".webm")))
jobs = [(i, f) for i, f in enumerate([f for f in files if f not in SKIP], 1)]
man = os.path.join(OUT, "manifest.csv")
with open(man, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(["id", "archivo_fuente", "salida", "duracion_s", "MB", "estado"])
    for i, f in jobs:
        p = os.path.join(SRC, f)
        w.writerow([f"m{i:02d}", f, f"m{i:02d}-{slug(f)}.txt", round(dur(p)), round(os.path.getsize(p) / 1048576), "pendiente"])
    for f, why in SKIP.items():
        w.writerow(["-", f, "", "", "", "omitido: " + why])

m = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")
for i, f in jobs:
    key = f"m{i:02d}-{slug(f)}"
    out = os.path.join(OUT, key + ".txt")
    if os.path.exists(out) and "[FIN]" in open(out, encoding="utf-8").read()[-20:]:
        continue
    t0 = time.time()
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SRC, f), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True)
        audio = np.frombuffer(r.stdout, dtype=np.float32)
        segs, info = m.transcribe(audio, vad_filter=True, beam_size=5, condition_on_previous_text=False)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(f"# GREGORY masterclass {key}\n# archivo: {f}\n# idioma detectado: {info.language}\n# duracion: {ts(info.duration)}\n\n")
            for s in segs:
                fh.write(f"[{ts(s.start)}] {s.text.strip()}\n"); fh.flush()
            fh.write("\n[FIN]\n")
        print(f"{key} listo en {time.time()-t0:.0f}s", flush=True)
    except Exception as e:
        print(f"{key} ERROR: {e}", flush=True)
print("TODOS LISTOS", flush=True)
