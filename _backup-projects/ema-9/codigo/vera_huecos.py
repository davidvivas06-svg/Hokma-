# Vera: cuantas veces habria saltado la regla "gapped" de EmaCrossBacktest.cs (barra que abre despues del cierre de la anterior) dentro de 9:30-15:00 NY.
import datetime as dt, collections
SRC = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\export\MNQ_12-26.csv"
prev = None; ev = collections.Counter(); ev_days = collections.defaultdict(set); worst = []
tot_rth = 0
with open(SRC, encoding="ascii") as f:
    next(f)
    for line in f:
        t = line[:19]
        if t < "2020-03-01 18:01:00": continue
        if t > "2026-12-11 17:00:00": break
        h = int(t[11:13]); m = int(t[14:16]); mm = h*60+m
        if prev is not None and prev[0][:10] == t[:10]:
            pm = prev[1]
            # barra de 1 min de etiqueta mm abre en mm-1; la anterior cerro en pm; hueco si mm-1 > pm
            if 9*60+31 <= mm <= 15*60 and mm - 1 > pm:
                ev[t[:4]] += 1; ev_days[t[:4]].add(t[:10]); worst.append((mm-1-pm, t))
        if 9*60+31 <= mm <= 15*60: tot_rth += 1
        prev = (t, mm)
print("barras de 1 min en RTH 9:30-15:00 del rango:", tot_rth)
print("saltos (barra que abre despues del cierre de la anterior) por ano:", dict(ev), "total", sum(ev.values()))
print("dias distintos con algun salto:", sum(len(v) for v in ev_days.values()))
print("saltos de 1 minuto exacto (un minuto sin vela):", sum(1 for w in worst if w[0] == 1))
