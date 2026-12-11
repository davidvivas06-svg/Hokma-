"""Estadistica semanal NQ=F (Yahoo, contrato continuo). Solo libreria estandar."""
import csv
import datetime as dt
import math

BASE = r"C:\Users\DAVID VIVAS\Hokma\data\nq-semanal"
WEEK = 604800
TOL = 0.005   # banda de 0.5% alrededor de un nivel
K = 2         # fractal de swing: 2 barras a cada lado
REF = 26937.75  # cierre de la semana cerrada el 4-dic


def read(path):
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = {"t": int(r["t"]), "o": float(r["o"]), "h": float(r["h"]),
                 "l": float(r["l"]), "c": float(r["c"])}
            if r.get("v"):
                d["v"] = float(r["v"])
            out.append(d)
    return out


def day(t):
    return dt.datetime.fromtimestamp(t + 3600, dt.timezone.utc)


def lab(t):
    return day(t).strftime("%Y-%m-%d")


def pct(vals, p):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return float("nan")
    k = (n - 1) * p / 100.0
    f = math.floor(k)
    c = math.ceil(k)
    return s[f] + (s[c] - s[f]) * (k - f)


def mean(v):
    return sum(v) / len(v) if v else float("nan")


def sgn(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)


def dist(name, vals, d=2):
    print(f"  {name}: N={len(vals)} mediana={pct(vals,50):.{d}f} "
          f"p25={pct(vals,25):.{d}f} p75={pct(vals,75):.{d}f} p90={pct(vals,90):.{d}f}")


W = read(BASE + r"\weekly_1W.csv")
D = read(BASE + r"\daily_1D.csv")
n = len(W)


def week_index(t):
    for i, w in enumerate(W):
        if w["t"] <= t < w["t"] + WEEK:
            return i
    return None


print("== DATOS ==")
print(f"semanal N={n}: {lab(W[0]['t'])} a {lab(W[-1]['t'])}")
print(f"diario N={len(D)}: {lab(D[0]['t'])} a {lab(D[-1]['t'])}")
print("VIX quote time UTC:", dt.datetime.fromtimestamp(1796418901, dt.timezone.utc))

# ---------- integridad ----------
print("\n== INTEGRIDAD ==")
print("duplicados semanal:", n - len({w["t"] for w in W}),
      "diario:", len(D) - len({d["t"] for d in D}))
bad = [lab(x["t"]) for x in W + D
       if not (x["h"] >= max(x["o"], x["c"]) and x["l"] <= min(x["o"], x["c"]) and x["h"] >= x["l"])]
print("OHLC inconsistentes:", bad)
gw = [(lab(W[i - 1]["t"]), lab(W[i]["t"]))
      for i in range(1, n) if abs(W[i]["t"] - W[i - 1]["t"] - WEEK) > 7200]
print("huecos semanales (>2h de desfase):", gw)
gd = []
for i in range(1, len(D)):
    a = day(D[i - 1]["t"]).date()
    b = day(D[i]["t"]).date()
    delta = (b - a).days
    if delta > 1:
        wd = sum(1 for k in range(1, delta) if (a + dt.timedelta(k)).weekday() < 5)
        if wd > 0:
            gd.append((a.isoformat(), b.isoformat(), wd))
print("dias laborables sin barra diaria:", gd)
groups = {}
for d in D:
    i = week_index(d["t"])
    if i is not None:
        groups.setdefault(i, []).append(d)
mism = []
cmp_n = 0
for i, g in sorted(groups.items()):
    if len(g) >= 4:
        cmp_n += 1
        w = W[i]
        o = g[0]["o"]
        c = g[-1]["c"]
        h = max(x["h"] for x in g)
        l = min(x["l"] for x in g)
        diffs = [abs(o - w["o"]), abs(c - w["c"]), abs(h - w["h"]), abs(l - w["l"])]
        if max(diffs) > 0.01:
            mism.append((lab(w["t"]), [round(x, 2) for x in diffs]))
print(f"semanas con >=4 dias comparadas con agregado diario: {cmp_n}; discrepancias: {len(mism)} {mism[:8]}")
gaps = sorted(((abs((D[i]["o"] - D[i - 1]["c"]) / D[i - 1]["c"] * 100), lab(D[i]["t"]),
                round((D[i]["o"] - D[i - 1]["c"]) / D[i - 1]["c"] * 100, 2))
               for i in range(1, len(D))), reverse=True)
print("mayores saltos apertura vs cierre previo (fecha, %):", [(g[1], g[2]) for g in gaps[:8]])
rets = sorted(((abs(D[i]["c"] / D[i - 1]["c"] - 1) * 100, lab(D[i]["t"]),
                round((D[i]["c"] / D[i - 1]["c"] - 1) * 100, 2))
               for i in range(1, len(D))), reverse=True)
print("mayores movimientos diarios cierre a cierre (fecha, %):", [(r[1], r[2]) for r in rets[:6]])

# ---------- A1 rango ----------
rng = [x["h"] - x["l"] for x in W]
rngp = [(x["h"] - x["l"]) / x["o"] * 100 for x in W]
rng26 = rng[-26:]
rngp26 = rngp[-26:]
print("\n== A1 RANGO SEMANAL (% sobre apertura) ==")
dist("pts todas", rng, 1)
dist("pts ultimas 26", rng26, 1)
dist("% todas", rngp, 3)
dist("% ultimas 26", rngp26, 3)
print(f"  ultima semana ({lab(W[-1]['t'])}): rango={rng[-1]:.2f} pts, {rngp[-1]:.3f}%, "
      f"percentil historico={sum(1 for x in rngp if x <= rngp[-1]) / n * 100:.1f}")

# ---------- A2 direccion ----------
print("\n== A2 DIRECCION SEMANAL (cierre vs apertura) ==")
for name, idx in [("todas", range(n)), ("ultimas 26", range(n - 26, n))]:
    idx = list(idx)
    bull = [i for i in idx if W[i]["c"] > W[i]["o"]]
    bear = [i for i in idx if W[i]["c"] < W[i]["o"]]
    N = len(idx)
    print(f"  {name}: N={N} alcistas={len(bull)} ({len(bull)/N*100:.1f}%) "
          f"bajistas={len(bear)} ({len(bear)/N*100:.1f}%) planas={N-len(bull)-len(bear)}")
    print(f"    media alcista: {mean([(W[i]['c']-W[i]['o'])/W[i]['o']*100 for i in bull]):.3f}% "
          f"({mean([W[i]['c']-W[i]['o'] for i in bull]):.1f} pts); "
          f"media bajista: {mean([(W[i]['c']-W[i]['o'])/W[i]['o']*100 for i in bear]):.3f}% "
          f"({mean([W[i]['c']-W[i]['o'] for i in bear]):.1f} pts)")

# ---------- A3 condicional ----------
p75 = pct(rngp, 75)
print(f"\n== A3 CONDICIONAL (p75 rango historico = {p75:.3f}%) ==")
E = [i for i in range(n - 1) if W[i]["c"] < W[i]["o"] and rngp[i] > p75]
nb = [i + 1 for i in E]
print(f"  A) semana bajista (C<O) y rango>p75: N={len(E)} eventos")
print(f"     semana siguiente alcista: {sum(1 for j in nb if W[j]['c']>W[j]['o'])}/{len(nb)} = "
      f"{sum(1 for j in nb if W[j]['c']>W[j]['o'])/len(nb)*100:.1f}%")
print(f"     rango medio siguiente: {mean([rngp[j] for j in nb]):.3f}% (mediana {pct([rngp[j] for j in nb],50):.3f}%)")
print("     fechas eventos:", [lab(W[i]['t']) for i in E])
EB = [i for i in range(1, n - 1) if W[i]["c"] < W[i - 1]["c"] and rngp[i] > p75]
nbb = [i + 1 for i in EB]
print(f"  B) cierre menor que el cierre previo y rango>p75: N={len(EB)}")
print(f"     semana siguiente alcista: {sum(1 for j in nbb if W[j]['c']>W[j]['o'])}/{len(nbb)} = "
      f"{(sum(1 for j in nbb if W[j]['c']>W[j]['o'])/len(nbb)*100) if nbb else float('nan'):.1f}%")
print(f"     rango medio siguiente: {mean([rngp[j] for j in nbb]):.3f}%")
print(f"  Ultima semana vs definicion: C={W[-1]['c']} O={W[-1]['o']} "
      f"-> {'alcista' if W[-1]['c']>W[-1]['o'] else 'bajista'} (C-O={W[-1]['c']-W[-1]['o']:+.2f}); "
      f"cierre previo={W[-2]['c']} -> C-Cprev={W[-1]['c']-W[-2]['c']:+.2f}")

print("  Caidas diarias > 2% (cierre a cierre):")
drops = []
for i in range(1, len(D)):
    r = D[i]["c"] / D[i - 1]["c"] - 1
    if r < -0.02:
        nxt = D[i + 1]["c"] / D[i]["c"] - 1 if i + 1 < len(D) else None
        w = week_index(D[i]["t"])
        has_nw = w is not None and w + 1 < n
        nw = W[w + 1]["c"] / W[w]["c"] - 1 if has_nw else None
        nwb = (W[w + 1]["c"] > W[w + 1]["o"]) if has_nw else None
        drops.append((lab(D[i]["t"]), r * 100, nxt, nw, nwb))
for x in drops:
    print("    ", x[0], f"caida {x[1]:.2f}%", "| sig dia:", None if x[2] is None else f"{x[2]*100:+.2f}%",
          "| sig semana:", None if x[3] is None else f"{x[3]*100:+.2f}% ({'alc' if x[4] else 'baj'})")
nd = [x[2] for x in drops if x[2] is not None]
print(f"  siguiente dia: N={len(nd)} subio={sum(1 for v in nd if v>0)} ({sum(1 for v in nd if v>0)/len(nd)*100:.1f}%) "
      f"media={mean(nd)*100:+.3f}% mediana={pct(nd,50)*100:+.3f}%")
nw_ = [x[3] for x in drops if x[3] is not None]
nwb_ = [x[4] for x in drops if x[4] is not None]
print(f"  siguiente semana: N={len(nw_)} alcista={sum(nwb_)} ({sum(nwb_)/len(nwb_)*100:.1f}%) "
      f"media cierre-cierre={mean(nw_)*100:+.3f}% mediana={pct(nw_,50)*100:+.3f}%")

# ---------- A4 lunes ----------
mon_share, rest_share, mon_move = [], [], []
for i, g in sorted(groups.items()):
    if len(g) < 4 or day(g[0]["t"]).weekday() != 0:
        continue
    wk = W[i]
    wr = wk["h"] - wk["l"]
    m = g[0]
    mon_share.append((m["h"] - m["l"]) / wr * 100)
    rest = g[1:]
    rest_share.append((max(x["h"] for x in rest) - min(x["l"] for x in rest)) / wr * 100)
    wm = abs(wk["c"] - wk["o"])
    if wm > 0:
        mon_move.append(abs(m["c"] - m["o"]) / wm * 100)
print("\n== A4 LUNES VS RESTO (semanas con datos diarios completos) ==")
dist("rango del lunes / rango semanal (%)", mon_share, 1)
dist("rango martes-viernes / rango semanal (%)", rest_share, 1)
dist("|cierre-apertura lunes| / |cierre-apertura semana| (%)", mon_move, 1)

# ---------- B niveles ----------
print("\n== B NIVELES ==")
hi_i = max(range(n), key=lambda i: W[i]["h"])
lo_i = min(range(hi_i, n), key=lambda i: W[i]["l"])
HI, LO = W[hi_i]["h"], W[lo_i]["l"]
print(f"  maximo historico del dataset: {W[hi_i]['h']} semana {lab(W[hi_i]['t'])}")
print(f"  minimo posterior: {W[lo_i]['l']} semana {lab(W[lo_i]['t'])} (vol {W[lo_i]['v']:.0f})")
print(f"  tramo: {HI} -> {LO} = {HI-LO:.2f} pts")
fib = {}
for r in (0.382, 0.5, 0.618):
    fib[r] = HI - r * (HI - LO)
    print(f"  retroceso {r}: {fib[r]:.2f}")

piv_h, piv_l = [], []
for i in range(K, n - K):
    win = W[i - K:i + K + 1]
    if W[i]["h"] == max(x["h"] for x in win):
        piv_h.append(i)
    if W[i]["l"] == min(x["l"] for x in win):
        piv_l.append(i)
print("  pivotes semanales (fractal 2) ultimos 60 semanas:")
for i in piv_h:
    if i >= n - 60:
        print(f"    max {W[i]['h']:.2f} {lab(W[i]['t'])}")
for i in piv_l:
    if i >= n - 60:
        print(f"    min {W[i]['l']:.2f} {lab(W[i]['t'])}")

print("  semanas de mayor volumen (top 8):")
top = sorted(range(n), key=lambda i: W[i]["v"], reverse=True)[:8]
for i in top:
    w = W[i]
    r = w["h"] - w["l"]
    print(f"    {lab(w['t'])} O={w['o']} H={w['h']} L={w['l']} C={w['c']} V={w['v']:.0f} "
          f"pos_cierre={(w['c']-w['l'])/r*100:.0f}% mecha_sup={(w['h']-max(w['o'],w['c']))/r*100:.0f}% "
          f"mecha_inf={(min(w['o'],w['c'])-w['l'])/r*100:.0f}%")

rolling = {}
for k in (4, 13, 26):
    idx = list(range(n - k, n))
    hi_k = max(idx, key=lambda i: W[i]["h"])
    lo_k = min(idx, key=lambda i: W[i]["l"])
    rolling[k] = (hi_k, lo_k)
    print(f"  ultimas {k} semanas: max {W[hi_k]['h']} ({lab(W[hi_k]['t'])}) | min {W[lo_k]['l']} ({lab(W[lo_k]['t'])})")


def reactions(L, origin):
    band = L * TOL
    touches = rebotes = roturas = indec = 0
    for j in range(origin + 1, n):
        prev_side = 1 if W[j - 1]["c"] > L else -1
        b = W[j]
        if b["l"] <= L + band and b["h"] >= L - band:
            touches += 1
            dc = b["c"] - L
            if abs(dc) <= band:
                indec += 1
            elif sgn(dc) == prev_side:
                rebotes += 1
            else:
                roturas += 1
    return touches, rebotes, roturas, indec


levels = []  # (precio, descripcion, indice origen)
for k in (4, 13, 26):
    hi_k, lo_k = rolling[k]
    levels.append((W[hi_k]["h"], f"max {k}s ({lab(W[hi_k]['t'])})", hi_k))
    levels.append((W[lo_k]["l"], f"min {k}s ({lab(W[lo_k]['t'])})", lo_k))
for r in (0.382, 0.5, 0.618):
    levels.append((fib[r], f"fib {r} del tramo {lab(W[hi_i]['t'])}->{lab(W[lo_i]['t'])}", lo_i))
for i in piv_h:
    if i >= n - 60:
        levels.append((W[i]["h"], f"pivote max {lab(W[i]['t'])}", i))
for i in piv_l:
    if i >= n - 60:
        levels.append((W[i]["l"], f"pivote min {lab(W[i]['t'])}", i))
for i in top[:5]:
    levels.append((W[i]["c"], f"cierre semana vol alto {lab(W[i]['t'])}", i))

print(f"\n  reacciones por nivel (banda +-{TOL*100:.1f}%, desde el origen; ref. cierre {REF}):")
rows = []
for price, desc, origin in levels:
    tch, reb, rot, ind = reactions(price, origin)
    tipo = "oferta" if price > REF else "demanda"
    rows.append((price, tipo, desc, tch, reb, rot, ind))
for r in sorted(rows, key=lambda x: -x[0]):
    print(f"    {r[0]:>10.2f} | {r[1]:<7} | {r[2]:<40} | toques={r[3]} rebotes={r[4]} roturas={r[5]} indecisas={r[6]}")

# ---------- C rango esperado ----------
print("\n== C RANGO ESPERADO SEMANA 7-11 DIC (referencia cierre 26937.75) ==")
up26 = [x["h"] - x["o"] for x in W[-26:]]
dn26 = [x["o"] - x["l"] for x in W[-26:]]
upA = [x["h"] - x["o"] for x in W]
dnA = [x["o"] - x["l"] for x in W]
for name, rr, up, dn in [("ultimas 26 semanas", rng26, up26, dn26), ("historico 300 semanas", rng, upA, dnA)]:
    print(f"  {name}:")
    print(f"    rango H-L: p25={pct(rr,25):.1f} p75={pct(rr,75):.1f} pts (mediana {pct(rr,50):.1f})")
    print(f"    techo: REF+{pct(up,25):.1f} a REF+{pct(up,75):.1f} = "
          f"{REF+pct(up,25):.1f} a {REF+pct(up,75):.1f}")
    print(f"    piso: REF-{pct(dn,25):.1f} a REF-{pct(dn,75):.1f} = "
          f"{REF-pct(dn,25):.1f} a {REF-pct(dn,75):.1f}")
