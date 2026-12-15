# Vera: reconstruccion independiente de zonas y eventos (tarea 228). No importa nada de codigo/zonas salvo en cmd 'ca14'.
import sys, os, csv, json, math, time
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

ROOT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9"
R1 = ROOT + r"\resultados\backtest-ema"
RZ = ROOT + r"\resultados\backtest-ema-zonas"
SERIE = R1 + r"\export\MNQ_12-26_hasta-2026-12-11.csv"
OOS = "2024-11-25"
BAND = 5.0
VIDA = {"PD": 1, "PW": 5, "ON": 1, "S60": 10, "S4H": 20}
ACUM_AGE = 10
FUENTES = ["PD", "PW", "ON", "S60", "S4H", "ACUM"]


def rd(name):
    with open(os.path.join(R1, name), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def d2s(d):
    return str(np.datetime64(int(d), "D"))


def s2d(s):
    return int(np.datetime64(s, "D").astype("int64"))


def am2s(a):
    return str(np.datetime64(int(a), "m")).replace("T", " ")


def s2am(s):
    return int(np.datetime64(s[:16], "m").astype("int64"))


class Dat:
    pass


def cargar():
    df = pd.read_csv(SERIE, sep=";")
    t = pd.to_datetime(df["ny_time_close"], format="%Y-%m-%d %H:%M:%S")
    d = Dat()
    d.am = t.values.astype("datetime64[m]").astype("int64")
    d.o = df["open"].to_numpy(); d.h = df["high"].to_numpy(); d.l = df["low"].to_numpy(); d.c = df["close"].to_numpy()
    d.v = df["volume"].to_numpy().astype("int64")
    return d


def recorte(d, cut):
    k = int(np.searchsorted(d.am, cut, side="right"))
    e = Dat()
    for n in ("am", "o", "h", "l", "c", "v"):
        setattr(e, n, getattr(d, n)[:k].copy())
    return e


# ---------------------------------------------------------------- calendario (mio)
def calendario(d):
    cal = Dat()
    ses = (d.am + 360) // 1440
    tod = d.am % 1440
    days, ini = np.unique(ses, return_index=True)
    rth = ((tod >= 571) & (tod <= 960)).astype("int64")
    nrth = np.add.reduceat(rth, ini)
    fechas = np.array([d2s(x) for x in days])
    excl = {r["fecha"] for r in rd("sesiones-excluidas.csv")}
    thin = {r["sesion"] for r in rd("roll-sesiones-solape.csv") if r["contrato_delgado"] == "True"}
    ok = (fechas >= "2020-03-02") & (nrth > 0) & ~np.isin(fechas, list(excl)) & ~np.isin(fechas, list(thin))
    cal.U = days[ok]
    cal.rolls = np.array(sorted(s2d(r["sesion_roll"]) for r in rd("roll-fechas.csv")))
    early = {r["fecha"]: r["cierre_ultima_barra"] for r in rd("early-close-days.csv")}
    ee = {}
    for dd in cal.U:
        f = d2s(dd)
        if f in early:
            h, m = early[f].split(":"); plano = int(h) * 60 + int(m) - 60
        else:
            plano = 900
        ee[int(dd)] = (min(810, plano), min(870, plano))
    cal.ee = ee
    cal.ses = ses; cal.tod = tod
    cal.util1 = np.isin(ses, cal.U)
    return cal


def roll_entre(cal, a, b):
    p = int(np.searchsorted(cal.rolls, a, side="right"))
    return p < len(cal.rolls) and int(cal.rolls[p]) <= b


# ---------------------------------------------------------------- barras (mias)
def barras(d, tf, off=0):
    am = d.am
    cl = -(-(am - off) // tf) * tf + off
    ini = np.flatnonzero(np.r_[True, cl[1:] != cl[:-1]])
    fin = np.r_[ini[1:], len(am)] - 1
    b = Dat()
    b.nom = cl[ini]; b.tk = am[fin]; b.o = d.o[ini]
    b.h = np.maximum.reduceat(d.h, ini); b.l = np.minimum.reduceat(d.l, ini)
    b.c = d.c[fin]; b.v = np.add.reduceat(d.v, ini)
    b.ses = (b.tk + 360) // 1440
    b.n = len(ini)
    return b


def swing_marks(h, l, S=3):
    n = len(h)
    sh = np.zeros(n, bool); sl = np.zeros(n, bool)
    for k in range(S, n - S):
        w = h[k - S:k + S + 1]
        if h[k] > np.max(np.r_[w[:S], w[S + 1:]]):
            sh[k] = True
        w = l[k - S:k + S + 1]
        if l[k] < np.min(np.r_[w[:S], w[S + 1:]]):
            sl[k] = True
    return sh, sl


def atr_nt8(h, l, c, n=14):
    tr = h - l
    tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    out = np.empty(len(tr)); a = tr[0]; out[0] = a
    for i in range(1, len(tr)):
        a = (a * i + tr[i]) / (i + 1) if i < n else (a * (n - 1) + tr[i]) / n
        out[i] = a
    return out


def vol_normal(b, U, tf, shift_future=False):
    slot = ((b.nom % 1440) // tf).astype(int)
    row = np.searchsorted(U, b.ses, side="left")
    inU = (row < len(U)) & (U[np.minimum(row, len(U) - 1)] == b.ses)
    M = np.full((len(U), 1440 // tf), np.nan)
    M[row[inU], slot[inU]] = b.v[inU]
    out = np.full(b.n, np.nan)
    for i in range(b.n):
        r = row[i]
        w = M[r + 1:r + 21, slot[i]] if shift_future else M[max(0, r - 20):r, slot[i]]
        w = w[~np.isnan(w)]
        if len(w) >= 10:
            out[i] = np.median(w)
    return out


# ---------------------------------------------------------------- zonas de nivel
def mk(f, px, nd, nace, vida, tope=None, desc=""):
    return dict(fuente=f, nivel=px, lo=px - BAND, hi=px + BAND, nace=int(nace), nd=int(nd), vida=vida, tope=tope, desc=desc)


def fundir(items):
    items = sorted(items)
    g = []
    for px, dsc in items:
        if g and px - g[-1][-1][0] <= 5:
            g[-1].append((px, dsc))
        else:
            g.append([(px, dsc)])
    return [(sum(p for p, _ in x) / len(x), "+".join(s for _, s in x)) for x in g]


def niveles(d, cal, ctl):
    ses, tod = cal.ses, cal.tod
    days, ini = np.unique(ses, return_index=True)
    pos = {int(x): i for i, x in enumerate(days)}
    rth = (tod >= 571) & (tod <= 960)
    on_end = 570 + (ctl.get("on_extra", 0))
    on = (tod >= 1081) | (tod <= on_end)
    rh = np.maximum.reduceat(np.where(rth, d.h, -np.inf), ini); rl = np.minimum.reduceat(np.where(rth, d.l, np.inf), ini)
    oh = np.maximum.reduceat(np.where(on, d.h, -np.inf), ini); ol = np.minimum.reduceat(np.where(on, d.l, np.inf), ini)
    U = cal.U
    out = []
    for k, D in enumerate(U):
        D = int(D); i = pos[D]
        for px, dsc in fundir([(float(oh[i]), "ON max"), (float(ol[i]), "ON min")]):
            out.append(mk("ON", px, D, D * 1440 + 570, 1, None, dsc))
        if k == 0:
            continue
        Pv = int(U[k - 1]); j = pos[Pv]
        if roll_entre(cal, Pv, D) or rh[j] == -np.inf:
            continue
        for px, dsc in fundir([(float(rh[j]), "PD max " + d2s(Pv)), (float(rl[j]), "PD min " + d2s(Pv))]):
            out.append(mk("PD", px, D, D * 1440 + 570, 1, None, dsc))
    wk = (U + 3) // 7
    for w in np.unique(wk):
        en = U[wk == w]; prev = U[wk == w - 1]
        if len(prev) == 0:
            continue
        ii = [pos[int(x)] for x in prev]
        hh = max(rh[i] for i in ii); ll = min(rl[i] for i in ii)
        D = int(en[0])
        if roll_entre(cal, int(prev[0]), D):
            continue
        for px, dsc in fundir([(float(hh), "PW max"), (float(ll), "PW min")]):
            out.append(mk("PW", px, D, D * 1440 + 570, 5, int(en[-1]), dsc))
    return out


def swings(d, cal, tf, fuente, ctl):
    off = 120 if tf == 240 else 0
    b = barras(d, tf, off)
    sh, sl = swing_marks(b.h, b.l, 3)
    out = []
    peek = ctl.get("peek", False)
    for marca, px, nom in ((sh, b.h, "SH"), (sl, b.l, "SL")):
        for k in np.flatnonzero(marca):
            k = int(k)
            nace = int(b.tk[k] if peek else b.tk[k + 3])
            nd = int((nace + 360) // 1440)
            if nd not in cal.ee:
                continue
            if roll_entre(cal, int(b.ses[k - 3]), int(b.ses[k + 3])):
                continue
            out.append(mk(fuente, float(px[k]), nd, nace, VIDA[fuente], None, "%s %dm k=%s" % (nom, tf, am2s(b.nom[k]))))
    return out


# ---------------------------------------------------------------- vida, rota, llegadas
def limite(cal, z):
    U = cal.U
    p = int(np.searchsorted(U, z["nd"]))
    fin = int(U[min(p + z["vida"] - 1, len(U) - 1)])
    if z.get("tope") is not None and z["tope"] < fin:
        fin = z["tope"]
    lim = fin + 1
    q = int(np.searchsorted(cal.rolls, z["nd"], side="right"))
    if q < len(cal.rolls) and int(cal.rolls[q]) < lim:
        lim = int(cal.rolls[q])
    return lim


def rota_int(d, cal, b, z, lim):
    am = d.am
    i0 = max(int(np.searchsorted(am, z["nace"], side="right")) - 1, 0)
    i1 = int(np.searchsorted(cal.ses, lim, side="left"))
    if i1 <= i0:
        return []
    C = d.c[i0:i1]
    m = ((C > z["hi"]) if z["lado"] == "COMPRAS" else (C < z["lo"])) & cal.util1[i0:i1]
    if not m.any():
        return []
    arm = int(am[i0 + int(np.argmax(m))])
    a = int(np.searchsorted(b.tk, max(z["nace"], arm), side="right"))
    e = int(np.searchsorted(b.ses, lim, side="left"))
    if e <= a:
        return []
    tk = b.tk[a:e]; Cb = b.c[a:e]; ok = np.isin(b.ses[a:e], cal.U)
    rot = ((Cb < z["lo"]) if z["lado"] == "COMPRAS" else (Cb > z["hi"])) & ok
    pos = np.flatnonzero(rot)
    out = []; i = 0
    while True:
        q = int(np.searchsorted(pos, i))
        if q >= len(pos):
            break
        j = int(pos[q]); rk = int(tk[j]); k = j + 1; re = None
        while k < len(tk) and tk[k] <= rk + 30:
            if ok[k] and z["lo"] <= Cb[k] <= z["hi"]:
                re = int(tk[k]); break
            k += 1
        if re is None:
            out.append((rk, None)); break
        out.append((rk, re)); i = k + 1
    return out


def llegadas(d, cal, z, lim, rota):
    am = d.am
    i0 = int(np.searchsorted(am, z["nace"], side="right")) - 1
    i1 = int(np.searchsorted(cal.ses, lim, side="left"))
    if i0 < 0 or i1 <= i0 + 1:
        return np.empty(0, int)
    g = np.flatnonzero(cal.util1[i0:i1]) + i0
    if len(g) < 2:
        return np.empty(0, int)
    T = am[g]; H = d.h[g]; L = d.l[g]; C = d.c[g]
    dentro = (L <= z["hi"]) & (H >= z["lo"])
    ult = np.maximum.accumulate(np.where(dentro, T, -10 ** 12))
    afuera = (T[:-1] - ult[:-1]) >= 30
    aprox = (C[:-1] > z["hi"]) if z["lado"] == "COMPRAS" else (C[:-1] < z["lo"])
    j = np.flatnonzero(dentro[1:] & aprox & afuera) + 1
    if len(j) and rota:
        Tj = T[j]; bl = np.zeros(len(j), bool)
        for rk, rs in rota:
            bl |= (Tj > rk) if rs is None else ((Tj > rk) & (Tj <= rs))
        j = j[~bl]
    return g[j]


# ---------------------------------------------------------------- ACUM
def acum(d, cal, ctl):
    b = barras(d, 30)
    atr = atr_nt8(b.h.copy(), b.l.copy(), b.c, 14)
    nr = vol_normal(b, cal.U, 30, ctl.get("vol_future", False))
    cons = np.r_[False, np.diff(b.nom) <= 90]
    out = []
    n = b.n
    for e in range(16, n):
        if not cons[e]:
            continue
        best = None
        for L in range(1, 9):
            s = e - L
            if s - 1 < 14:
                break
            if L > 1 and not cons[s + 1]:
                break
            lo = b.l[s:e].min(); hi = b.h[s:e].max()
            if L >= 3 and hi - lo <= 2.0 * atr[s - 1]:
                best = (L, lo, hi, atr[s - 1])
        if best is None:
            continue
        L, lo, hi, a0 = best; s = e - L
        sal = None
        for m in (1, 2):
            j = e + m - 1
            if j >= n or (m == 2 and not cons[j]):
                break
            cs = b.c[e:j + 1]
            if (cs > hi).all() and b.c[j] >= hi + a0:
                lado = "COMPRAS"
            elif (cs < lo).all() and b.c[j] <= lo - a0:
                lado = "VENTAS"
            else:
                continue
            nv = nr[e:j + 1].sum()
            if not (nv > 0):
                continue
            r = b.v[e:j + 1].sum() / nv
            if r >= 1.5:
                sal = (j, lado, r); break
        if sal is None:
            continue
        j, lado, r = sal
        nace = int(b.tk[j]); nd = int((nace + 360) // 1440)
        if nd not in cal.ee or roll_entre(cal, int(b.ses[s]), int(b.ses[j])):
            continue
        out.append(dict(fuente="ACUM", lado=lado, lo=float(lo), hi=float(hi), nivel=(lo + hi) / 2, nace=nace, nd=nd, vida=ACUM_AGE,
                        tope=None, ratio=float(r), nb=L, atr=float(a0), bini=int(b.nom[s] - 30), bfin=int(b.nom[e - 1]), desc="ACUM"))
    return out, b


def solape(a, b, modo="min"):
    inter = min(a["hi"], b["hi"]) - max(a["lo"], b["lo"])
    wa = a["hi"] - a["lo"]; wb = b["hi"] - b["lo"]
    den = {"min": min(wa, wb), "max": max(wa, wb), "union": wa + wb - max(inter, 0), "nueva": wa}[modo]
    if den <= 0:
        return 1.0 if inter >= 0 else 0.0
    return max(0.0, inter) / den


def viva(z, t):
    if t < z["nace"] or (t + 360) // 1440 >= z["lim"]:
        return False
    for rk, rs in z["rota"]:
        if rk < t and (rs is None or t <= rs):
            return False
    return True


# ---------------------------------------------------------------- pipeline
def pipeline(d, ctl=None, eventos=True, modo_solape="min"):
    ctl = ctl or {}
    cal = calendario(d)
    b30 = barras(d, 30)
    zs = []
    for nv in niveles(d, cal, ctl) + swings(d, cal, 60, "S60", ctl) + swings(d, cal, 240, "S4H", ctl):
        for lado in ("COMPRAS", "VENTAS"):
            z = dict(nv); z["lado"] = lado
            zs.append(z)
    for z in zs:
        z["lim"] = limite(cal, z)
        z["rota"] = rota_int(d, cal, b30, z, z["lim"])
    cands, _ = acum(d, cal, ctl)
    cands.sort(key=lambda x: x["nace"])
    kept = {"COMPRAS": [], "VENTAS": []}
    ndup = 0
    for z in cands:
        z["lim"] = limite(cal, z); z["rota"] = rota_int(d, cal, b30, z, z["lim"])
        dup = False
        for k in reversed(kept[z["lado"]]):
            if z["nace"] - k["nace"] > (2 * 10 + 5) * 1440:
                break
            if viva(k, z["nace"]) and solape(z, k, modo_solape) >= 0.5:
                dup = True; break
        if dup:
            ndup += 1; continue
        kept[z["lado"]].append(z); zs.append(z)
    R = Dat(); R.zs = zs; R.cal = cal; R.ncand = len(cands); R.ndup = ndup; R.b30 = b30
    if eventos:
        ev = []
        for zi, z in enumerate(zs):
            g = llegadas(d, cal, z, z["lim"], z["rota"])
            z["g"] = g
            for n, gi in enumerate(g, 1):
                dia = int(cal.ses[gi]); tod = int(cal.tod[gi])
                ev.append((zi, int(d.am[gi]), dia, tod, n))
        R.ev = ev
    return R


def key(z):
    return (z["fuente"], z["lado"], round(z["lo"], 4), round(z["hi"], 4), am2s(z["nace"]))


def eventos_df(R, d):
    cal = R.cal
    pos = {int(x): i for i, x in enumerate(cal.U)}
    rows = []
    for zi, T, dia, tod, n in R.ev:
        if dia not in pos or pos[dia] < 25:
            continue
        ee = cal.ee[dia][1]
        if tod < 571 or tod > ee:
            continue
        z = R.zs[zi]
        rows.append((z["fuente"], z["lado"], z["lo"], z["hi"], T, dia, n, int(tod <= cal.ee[dia][0]), key(z)))
    return pd.DataFrame(rows, columns=["fuente", "lado", "lo", "hi", "T", "dia", "n", "h1330", "key"])


def decision(ev):
    ev = ev.sort_values(["T", "fuente"], kind="stable").reset_index(drop=True)
    t = ev["T"].to_numpy(); lo = ev["lo"].to_numpy(); hi = ev["hi"].to_numpy(); lado = ev["lado"].to_numpy(); dia = ev["dia"].to_numpy()
    ab = {}; anc = []
    for i in range(len(ev)):
        lst = ab.setdefault((dia[i], lado[i]), [])
        while lst and t[i] - t[lst[0]] > 30:
            lst.pop(0)
        hit = False
        for a in lst:
            if solape(dict(lo=lo[i], hi=hi[i]), dict(lo=lo[a], hi=hi[a])) >= 0.5:
                hit = True; break
        if not hit:
            lst.append(i); anc.append(i)
    return ev.iloc[anc]


# ================================================================ comandos
def cmd_full():
    t0 = time.time()
    d = cargar()
    R = pipeline(d)
    print("pipeline completo %.0fs; zonas=%d usables=%d" % (time.time() - t0, len(R.zs), len(R.cal.U)))
    import pickle
    return d, R


def comparar_zonas(R):
    zb = pd.read_csv(os.path.join(RZ, "zonas_B.csv"), sep=";")
    zb["key"] = [(f, l, round(a, 4), round(b, 4), n) for f, l, a, b, n in zip(zb.fuente, zb.lado, zb.borde_bajo, zb.borde_alto, zb.nace)]
    mine = {}
    for z in R.zs:
        mine[key(z)] = z
    kj = set(zb["key"]); km = set(mine)
    print("ZONAS: Joel %d, mias %d, comunes %d" % (len(kj), len(km), len(kj & km)))
    for f in FUENTES:
        a = {k for k in kj if k[0] == f}; b = {k for k in km if k[0] == f}
        print("  %-5s Joel %6d mias %6d solo_Joel %4d solo_mias %4d" % (f, len(a), len(b), len(a - b), len(b - a)))
        sj = sorted(a - b)[:3]; sm = sorted(b - a)[:3]
        if sj: print("     solo Joel ej:", sj)
        if sm: print("     solo mias ej:", sm)
    return zb, mine


def comparar_eventos(R, d, zb):
    ev = eventos_df(R, d)
    ej = pd.read_csv(os.path.join(RZ, "eventos_zona.csv"), sep=";")
    zmap = {r.zona_id: (r.fuente, r.lado, round(r.borde_bajo, 4), round(r.borde_alto, 4), r.nace) for r in zb.itertuples()}
    ej["key"] = ej["zona_id"].map(zmap)
    ej["T"] = [s2am(x) for x in ej["hora_llegada"]]
    sj = set(zip(ej["key"], ej["T"], ej["n_llegada"]))
    sm = set(zip(ev["key"], ev["T"], ev["n"]))
    print("EVENTOS (hasta 14:30): Joel %d, mios %d, comunes %d, solo_Joel %d, solo_mios %d" % (len(sj), len(sm), len(sj & sm), len(sj - sm), len(sm - sj)))
    print("  ej solo Joel:", sorted(sj - sm, key=lambda x: x[1])[:3]); print("  ej solo mios:", sorted(sm - sj, key=lambda x: x[1])[:3])
    return ev, ej


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "full"
    if cmd == "full":
        d, R = cmd_full()
        zb, mine = comparar_zonas(R)
        ev, ej = comparar_eventos(R, d, zb)
        ev13 = ev[ev["h1330"] == 1]
        print("eventos 13:30 mios:", len(ev13), " Joel:", int(ej["hasta_1330"].sum()))
        dec = decision(ev)
        dec13 = dec[dec["h1330"] == 1]
        is_ = dec13[(dec13["dia"].map(lambda x: d2s(x)) < OOS) & (dec13["n"] <= 2)]
        print("DECISION anclas total %d; en 13:30 %d; IS llegada 1-2 en 13:30: %d (Joel dice 4759)" % (len(dec), len(dec13), len(is_)))
        import pickle
        pickle.dump((ev, dec), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vera_zonas_cache.pkl"), "wb"))
