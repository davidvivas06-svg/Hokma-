# Joel, ronda 2 de la tarea 218. Solo biblioteca estandar. No borra nada; escribe archivos nuevos en resultados\backtest-ema.
#  1) copia congelada de export\MNQ_12-26.csv hasta 2026-12-11 inclusive + SHA-256
#  2) cadena EarlyCloseDays desde early-close-days.csv (hora REAL de cierre) + prueba de parseo (port literal de ParseEarlyClose/FlatTimeFor)
#  3) distribucion de huecos de 1 min dentro de 9:30-15:00 NY en el rango de prueba, para fijar MaxGapMinutes
import csv, hashlib, os, sys, collections, re, datetime as dt

BASE = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
SRC = os.path.join(BASE, "export", "MNQ_12-26.csv")
FROZEN = os.path.join(BASE, "export", "MNQ_12-26_hasta-2026-12-11.csv")
CUT = "2026-12-11"

def freeze():
    if os.path.exists(FROZEN):
        print("la copia congelada ya existe, no se sobrescribe:", FROZEN)
    else:
        n = 0; last = None
        with open(SRC, "rb") as f, open(FROZEN, "xb") as g:   # "x": falla si existe, no pisa
            g.write(f.readline())
            for line in f:
                if line[:10].decode("ascii") > CUT: break
                g.write(line); n += 1; last = line[:19].decode("ascii")
        print("congelada: filas de datos", n, "ultima barra", last)
    h = hashlib.sha256(open(FROZEN, "rb").read()).hexdigest()
    with open(FROZEN, "rb") as g:
        rows = sum(1 for _ in g) - 1
    print("filas de datos en la copia:", rows, "sha256:", h)
    return h, rows

def early_close():
    rows = list(csv.DictReader(open(os.path.join(BASE, "early-close-days.csv"), encoding="ascii"), delimiter=";"))
    s = ";".join("%s=%s" % (r["fecha"], r["cierre_ultima_barra"]) for r in rows)
    return rows, s

def parse_like_cs(s, flat_minutes=60, sess_start=dt.timedelta(hours=9, minutes=30)):
    d = {}
    for part in [p for p in s.split(";") if p != ""]:
        kv = part.strip().split("=")
        assert len(kv) == 2, part
        day = dt.datetime.strptime(kv[0].strip(), "%Y-%m-%d").date()
        hh, mm = kv[1].strip().split(":")
        t = dt.timedelta(hours=int(hh), minutes=int(mm))
        assert t - dt.timedelta(minutes=flat_minutes) > sess_start
        d[day] = t
    return d

def gaps():
    ev = collections.Counter(); days = collections.defaultdict(set); prev = None; tot = 0
    with open(FROZEN, encoding="ascii") as f:
        next(f)
        for line in f:
            t = line[:19]
            if t < "2020-03-01 18:01:00": continue
            mm = int(t[11:13]) * 60 + int(t[14:16])
            if 9 * 60 + 31 <= mm <= 15 * 60:
                tot += 1
                if prev is not None and prev[0][:10] == t[:10] and prev[1] >= 9 * 60 + 31 and mm - 1 > prev[1]:
                    ev[mm - 1 - prev[1]] += 1; days[mm - 1 - prev[1]].add(t[:10])
            prev = (t, mm)
    return ev, days, tot

if __name__ == "__main__":
    h, rows = freeze()
    open(os.path.join(BASE, "export", "MNQ_12-26_hasta-2026-12-11.sha256"), "x", encoding="ascii", newline="\n").write(
        "%s  MNQ_12-26_hasta-2026-12-11.csv\n# filas de datos (sin encabezado): %d; ultima barra 2026-12-11 17:00:00; copia de MNQ_12-26.csv cortada por fecha de barra <= 2026-12-11\n" % (h, rows)
    ) if not os.path.exists(os.path.join(BASE, "export", "MNQ_12-26_hasta-2026-12-11.sha256")) else print("sha256 ya existe")

    rows_ec, s = early_close()
    print("EarlyCloseDays: caracteres", len(s), "entradas", len(rows_ec))
    print(collections.Counter(r["cierre_ultima_barra"] for r in rows_ec))
    d = parse_like_cs(s)
    print("parseo: entradas", len(d), collections.Counter(str(v) for v in d.values()))
    flats = collections.Counter(str(v - dt.timedelta(minutes=60)) for v in d.values())
    print("plano resultante:", flats)
    print("en rango de prueba (>= 2020-03-02):", sum(1 for k in d if k >= dt.date(2020, 3, 2)))
    open(os.path.join(BASE, "joel_EarlyCloseDays_param.txt"), "w", encoding="ascii", newline="\n").write(s + "\n") if not os.path.exists(os.path.join(BASE, "joel_EarlyCloseDays_param.txt")) else None
    print(s)

    ev, days, tot = gaps()
    print("barras 1 min en 9:31-15:00 del rango:", tot)
    for k in sorted(ev): print("faltan", k, "min:", ev[k], "casos,", len(days[k]), "dias")
    print("total", sum(ev.values()))
