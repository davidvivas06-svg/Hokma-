# Vera: medios dias detectados por mi cuenta (ultima barra RTH 13:00 o 13:15 en la sesion) contra early-close-days.csv
import csv, datetime as dt, collections
B = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
last = {}; cnt = collections.Counter()
with open(B + r"\export\MNQ_12-26.csv", encoding="ascii") as f:
    next(f)
    for line in f:
        t = line[:19]
        if t > "2026-12-11 17:00:00": break
        h = int(t[11:13]); m = int(t[14:16])
        if h >= 18: d = (dt.date.fromisoformat(t[:10]) + dt.timedelta(days=1)).isoformat()
        else: d = t[:10]
        mm = h * 60 + m
        if 9 * 60 + 31 <= mm <= 16 * 60 and t[:10] == d:
            last[d] = mm; cnt[d] += 1
mine = {d: mm for d, mm in last.items() if mm in (13*60, 13*60+15) and dt.date.fromisoformat(d).weekday() < 5}
theirs = {}
with open(B + r"\early-close-days.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"): theirs[r["fecha"]] = r["cierre_ultima_barra"]
print("mios:", len(mine), "los de Joel:", len(theirs), "en mios y no en Joel:", sorted(set(mine) - set(theirs))[:10], "en Joel y no en mios:", sorted(set(theirs) - set(mine))[:10])
print("13:15 mios:", sorted(d for d, mm in mine.items() if mm == 13*60+15)[-8:])
print("2026-11-26/27:", last.get("2026-11-26"), last.get("2026-11-27"))
