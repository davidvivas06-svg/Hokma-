import os, sys, subprocess, time
site = os.path.join(os.path.dirname(sys.executable), "..", "Lib", "site-packages", "nvidia")
for sub in ("cublas", "cudnn"):
    p = os.path.abspath(os.path.join(site, sub, "bin"))
    if os.path.isdir(p):
        os.add_dll_directory(p); os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
import numpy as np
from faster_whisper import WhisperModel
SRC = r"E:\COPIA ALIENWARE\CURSO Erixon"
OUT = r"C:\Users\DAVID VIVAS\Hokma\Estrategia Polanco\Curso Erixon"
JOBS = {"dia-1": "Mentoria Leader 2.0 - Primer dia.mp4",
        "dia-2": "Mentoria Leader 2.0 - Segundo Dia.mp4",
        "dia-3": "Mentoria Leader 2.0 - Tercer Dia (1).mp4",
        "opciones-acciones": "Clases Opciones y Acciones 1.mp4"}
ts = lambda s: f"{int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
m = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")
for key, name in JOBS.items():
    out = os.path.join(OUT, f"{key}.txt")
    if os.path.exists(out) and "[FIN]" in open(out, encoding="utf-8").read()[-20:]:
        continue
    t0 = time.time()
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SRC, name), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True)
    audio = np.frombuffer(r.stdout, dtype=np.float32)
    segs, info = m.transcribe(audio, language="es", vad_filter=True, beam_size=5, condition_on_previous_text=False)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"# ERIXON {key}\n# archivo: {name}\n# duracion: {ts(info.duration)}\n\n")
        for s in segs:
            fh.write(f"[{ts(s.start)}] {s.text.strip()}\n"); fh.flush()
        fh.write("\n[FIN]\n")
    print(f"{key} listo en {time.time()-t0:.0f}s", flush=True)
print("TODOS LISTOS", flush=True)
