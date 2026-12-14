# Vera: comprobacion independiente de cifras de data-range.csv / split.json (solo lectura). Ejecutar con python -I.
import csv, datetime as dt, sys
B = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
SRC = B + r"\export\MNQ_12-26.csv"
rows = []  # (fecha_cierre 'YYYY-MM-DD', minuto_del_dia_cierre, hhmmss str, vol, tstr)
nxt = {}
def sesion(d, h):
    if h < 18: return d
    if d not in nxt: nxt[d] = (dt.date.fromisoformat(d) + dt.timedelta(days=1)).isoformat()
    return nxt[d]
n_total = 0; last = None; first = None
tot_ok = 0
ses_all = set(); ses_rng = {}
END = "2026-12-11 17:00:00"; START = "2020-03-01 18:01:00"
rows_rng = 0
rth = {}      # sesion -> {minuto_etiqueta: vol}
peak = {}     # (anio, 'EST'/'EDT') -> {min: vol} 9:00-10:00
lastbar_day = {}
with open(SRC, encoding="ascii") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split(";")
        t = p[0]; n_total += 1
        if first is None: first = t
        last = t
        if t > END: continue
        tot_ok += 1
        d = t[:10]; h = int(t[11:13]); m = int(t[14:16])
        s = sesion(d, h)
        ses_all.add(s)
        lastbar_day[s] = t
        if t >= START: rows_rng += 1
        mm = h * 60 + m
        if 9*60+31 <= mm <= 16*60:
            rth.setdefault(s, {})[mm] = rth.get(s, {}).get(mm, 0) + int(p[5])
        if 9*60 <= mm <= 10*60:
            mo = int(t[5:7]); y = t[:4]
            k = (y, "EDT" if 4 <= mo <= 10 else ("EST" if mo in (12, 1, 2) else "otro"))
            peak.setdefault(k, {})
            peak[k][mm] = peak[k].get(mm, 0) + int(p[5])
print("filas en el archivo:", n_total, "primera:", first, "ultima:", last)
print("filas hasta", END, ":", tot_ok, "(data-range dice 2670682)")
print("sesiones con alguna barra hasta esa fecha:", len(ses_all), "(data-range dice 1964)")
print("filas desde", START, ":", rows_rng, "(data-range dice 2388527)")
for d in ("2025-12-24", "2025-12-26", "2025-12-29", "2025-12-30", "2025-12-31", "2026-01-01"):
    print("sesion", d, "barras RTH:", len(rth.get(d, {})), "ultima barra:", lastbar_day.get(d))
# sesiones del test
excl = set(); 
with open(B + r"\sesiones-excluidas.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"): excl.add(r["fecha"])
ses_rth = sorted(s for s in rth if s >= "2020-03-02" and s <= "2026-12-11")
print("sesiones con RTH en 2020-03-02..2026-12-11 (sin excluir):", len(ses_rth))
keep = [s for s in ses_rth if s not in excl]
print("tras quitar sesiones-excluidas.csv:", len(keep), "(split dice 1731 TF1)")
for n_, lab in ((len(keep), "TF1"), (len(keep) - 1, "TF5 (si la primera sesion se pierde)")):
    isn = round(0.7 * n_)
    print(lab, "n", n_, "IS", isn, "OOS", n_ - isn)
# oos_start para TF1 con la lista completa y para TF5 sin la primera
for lab, lst in (("TF1", keep), ("TF5", keep[1:])):
    k = round(0.7 * len(lst))
    print(lab, "primera sesion", lst[0], "oos_start calculado", lst[k], "(split.json 2024-11-25)")
print("porcentaje IS real TF1:", round(100 * round(0.7 * len(keep)) / len(keep), 2))
# volumen acumulado
early = set()
with open(B + r"\early-close-days.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"): early.add(r["fecha"])
thin = set()
with open(B + r"\roll-sesiones-solape.csv", encoding="utf-8") as f:
    rd = csv.DictReader(f, delimiter=";"); cols = rd.fieldnames
    for r in rd:
        if str(r.get("contrato_delgado", "")).strip().lower() in ("true", "1", "si"): thin.add(str(r[cols[0]])[:10])
print("cols roll-solape:", cols, "delgados:", len(thin))
def pct(days, hasta):
    tot = 0; acc = 0
    for s in days:
        v = rth[s]
        tot += sum(v.values()); acc += sum(x for mm, x in v.items() if mm <= hasta)
    return round(100 * acc / tot, 2), len(days)
A = [s for s in ses_rth if s not in early and s not in excl and s not in thin]
print("perfil (excluye medios dias, excluidas, roll delgado):", len(A), "dias")
print("  hasta 13:30:", pct(A, 13*60+30), " hasta 14:30:", pct(A, 14*60+30), " hasta 15:00:", pct(A, 15*60), "(dice 72.4 / 82.62 / 87.81, 1662 dias)")
A2 = [s for s in ses_rth if s not in early]
print("sin quitar excluidas ni roll (solo medios dias fuera):", pct(A2, 13*60+30), pct(A2, 14*60+30))
for k in sorted(peak):
    v = peak[k]; mx = max(v, key=v.get)
    print("pico 9:00-10:00", k, "minuto etiqueta", "%02d:%02d" % divmod(mx, 60))
