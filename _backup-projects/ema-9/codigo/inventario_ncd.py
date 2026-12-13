"""Inventario SOLO LECTURA de db/minute/MNQ *: archivos por contrato y dia (por nombre y tamano).
No decodifica el contenido. Uso: python -I inventario_ncd.py"""
import os, re, csv, datetime as dt
ROOT = r"C:\Users\DAVID VIVAS\Documents\NinjaTrader 8\db\minute"
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\inventario-archivos-mnq.csv"
rows = []
for c in sorted(os.listdir(ROOT)):
    if not re.fullmatch(r"MNQ \d\d-\d\d", c):
        continue
    for f in sorted(os.listdir(os.path.join(ROOT, c))):
        m = re.fullmatch(r"(\d{8})\.Last\.ncd", f)
        if m:
            rows.append((c, m.group(1), os.path.getsize(os.path.join(ROOT, c, f))))
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["contrato", "fecha", "bytes"]); w.writerows(rows)
print(len(rows), "archivos")
by = {}
for c, d, s in rows:
    by.setdefault(c, []).append(d)
for c in sorted(by, key=lambda x: (x[-2:], x[:2])):
    ds = by[c]
    print(c, len(ds), ds[0], ds[-1])
# huecos entre dias consecutivos del conjunto unido (dias laborables sin archivo en ningun contrato)
alld = sorted({d for _, d, _ in rows})
a = dt.datetime.strptime(alld[0], "%Y%m%d").date(); z = dt.datetime.strptime(alld[-1], "%Y%m%d").date()
have = set(alld); miss = []
x = a
while x <= z:
    if x.weekday() < 5 and x.strftime("%Y%m%d") not in have:
        miss.append(x.isoformat())
    x += dt.timedelta(days=1)
print("dias union:", len(alld), a, z, "laborables sin archivo:", len(miss))
print(miss)
small = sorted(rows, key=lambda r: r[2])[:10]
print("mas pequenos:", small)
