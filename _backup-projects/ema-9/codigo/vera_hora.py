# Vera: la hora de la columna es de CIERRE y en NY? Por dia, minuto con mas volumen entre 9:00 y 10:00 (etiqueta), por ano y estacion.
import collections, datetime as dt
SRC = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\export\MNQ_12-26.csv"
day = collections.defaultdict(dict)
with open(SRC, encoding="ascii") as f:
    next(f)
    for line in f:
        t = line[:19]; h = int(t[11:13]); m = int(t[14:16]); mm = h*60+m
        if 9*60 <= mm <= 10*60 and t < "2026-12-12":
            day[t[:10]][mm] = int(line.rsplit(";", 1)[1])
cnt = collections.defaultdict(lambda: [0, 0])
bad = []
for d, v in sorted(day.items()):
    if d < "2020-03-02": continue
    wd = dt.date.fromisoformat(d).weekday()
    if wd >= 5: continue
    mx = max(v, key=v.get)
    mo = int(d[5:7]); est = mo in (12, 1, 2); edt = 4 <= mo <= 10
    key = (d[:4], "EST" if est else ("EDT" if edt else "transicion"))
    cnt[key][1] += 1
    if mx == 9*60+31: cnt[key][0] += 1
    else: bad.append((d, "%02d:%02d" % divmod(mx, 60)))
for k in sorted(cnt): print(k, "dias con pico en 09:31:", cnt[k][0], "de", cnt[k][1])
print("dias con pico en otra etiqueta (primeros 12):", bad[:12], "total", len(bad))
# lunes tras cambio de hora: etiquetas 9:29-9:33
def nth_sunday(y, mo, n):
    d = dt.date(y, mo, 1); k = (6 - d.weekday()) % 7
    return d + dt.timedelta(days=k + 7*(n-1))
for y in range(2020, 2027):
    for lab, s in (("marzo", nth_sunday(y, 3, 2)), ("nov", nth_sunday(y, 11, 1))):
        if s > dt.date(2026, 12, 1): continue
        mon = (s + dt.timedelta(days=1)).isoformat(); v = day.get(mon, {})
        print(lab, mon, {"%02d:%02d" % divmod(k, 60): v.get(k, 0) for k in range(9*60+29, 9*60+34)})
