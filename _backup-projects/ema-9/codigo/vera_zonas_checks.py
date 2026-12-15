import runpy, os, time, sys, pickle
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
d = cargar()
cal = calendario(d)
df = pd.read_csv(SERIE, sep=";"); df["am"] = d.am
zb = pd.read_csv(os.path.join(RZ, "zonas_B.csv"), sep=";")
ej = pd.read_csv(os.path.join(RZ, "eventos_zona.csv"), sep=";")
rng = np.random.default_rng(228)
amv = d.am
def raw(t0, t1):
    a = int(np.searchsorted(amv, t0, side="right")); b = int(np.searchsorted(amv, t1, side="right"))
    return a, b
def hl(t0, t1):
    a, b = raw(t0, t1)
    if b == a: return -np.inf, np.inf, 0
    return d.h[a:b].max(), d.l[a:b].min(), b - a
def pick(sub, n=5):
    # reparte por ano
    sub = sub.sort_values("nace"); idx = np.linspace(0, len(sub) - 1, n).astype(int)
    return sub.iloc[idx]
print("=== 2. NIVELES A MANO (datos crudos, ventana por cadena de texto) ===")
nz = zb[zb.lado == "VENTAS"]
for f in ("PD", "PW", "ON"):
    sub = pick(nz[nz.fuente == f], 5)
    for r in sub.itertuples():
        D = s2d(r.nace_sesion)
        if f == "PD":
            Pv = r.origen.split()[-1]
            ph, pl, n = hl(s2am(Pv + " 09:30"), s2am(Pv + " 16:00"))
            es_prev = int(cal.U[np.searchsorted(cal.U, D) - 1]) == s2d(Pv)
            lvl = ph if "max" in r.origen else pl
            ok = abs(lvl - r.nivel) < 1e-6 and r.nace.endswith("09:30") and es_prev
            print("PD %s nace %s nivel Joel %.2f crudo %.2f (%d velas) Pv=%s es_sesion_utilizable_previa=%s -> %s" % (r.zona_id, r.nace, r.nivel, lvl, n, Pv, es_prev, "OK" if ok else "ERROR"))
        elif f == "ON":
            start = D - (3 if (D + 3) % 7 == 0 else 1)
            ph, pl, n = hl(s2am(d2s(start) + " 18:00"), s2am(d2s(D) + " 09:30"))
            # la fila puede ser fusion; comparar max/min
            lvl = ph if "max" in r.origen else pl
            ok = abs(lvl - r.nivel) < 1e-6 and r.nace.endswith("09:30")
            print("ON %s nace %s nivel Joel %.2f crudo %.2f (%d velas, de %s 18:01) -> %s" % (r.zona_id, r.nace, r.nivel, lvl, n, d2s(start), "OK" if ok else "ERROR(%s)" % r.origen))
        else:
            parts = r.origen.split(); d0, d1 = parts[-3], parts[-1]
            hs, ls = [], []
            for dd in range(s2d(d0), s2d(d1) + 1):
                if (dd + 3) % 7 >= 5: continue
                a, b = hl(s2am(d2s(dd) + " 09:30"), s2am(d2s(dd) + " 16:00"))[:2]
                if hl(s2am(d2s(dd) + " 09:30"), s2am(d2s(dd) + " 16:00"))[2] > 0: hs.append(a); ls.append(b)
            lvl = max(hs) if "max" in r.origen else min(ls)
            primer = d2s(cal.U[(cal.U + 3) // 7 == (D + 3) // 7][0])
            ok = abs(lvl - r.nivel) < 1e-6 and r.nace_sesion == primer
            print("PW %s nace %s semana %s..%s nivel Joel %.2f crudo %.2f primer dia semana=%s -> %s" % (r.zona_id, r.nace, d0, d1, r.nivel, lvl, primer, "OK" if ok else "ERROR"))
# PW: semana previa completa vs usable-only
dif = 0; tot = 0
pw = zb[(zb.fuente == "PW") & (zb.lado == "VENTAS")]
for r in pw.itertuples():
    parts = r.origen.split(); d0, d1 = s2d(parts[-3]), s2d(parts[-1])
    mon = d0 - ((d0 + 3) % 7)
    hs, ls = [], []
    for dd in range(mon, mon + 5):
        a, b, n = hl(s2am(d2s(dd) + " 09:30"), s2am(d2s(dd) + " 16:00"))
        if n > 0: hs.append(a); ls.append(b)
    lv = max(hs) if "max" in r.origen else min(ls)
    tot += 1; dif += int(abs(lv - r.nivel) > 1e-6)
print("PW: niveles que cambian si la semana previa incluye las sesiones no utilizables: %d de %d" % (dif, tot))
for f, tf, off in (("S60", 60, 0), ("S4H", 240, 120)):
    sub = pick(nz[nz.fuente == f], 5)
    for r in sub.itertuples():
        nom = s2am(r.origen.split("barra ")[1])
        a, b = raw(nom - tf, nom)
        lvl_h, lvl_l = d.h[a:b].max(), d.l[a:b].min()
        # barras vecinas reales (con datos) del crudo
        cl = -(-(amv - off) // tf) * tf + off
        noms = np.unique(cl)
        k = int(np.searchsorted(noms, nom))
        def bh(n): a, b = raw(n - tf, n); return d.h[a:b].max(), d.l[a:b].min()
        es_h = "high" in r.origen
        v = bh(noms[k])[0 if es_h else 1]
        cond = all((v > bh(noms[k + j])[0] and v > bh(noms[k - j])[0]) if es_h else (v < bh(noms[k + j])[1] and v < bh(noms[k - j])[1]) for j in (1, 2, 3))
        # nace = cierre de la ultima vela de la barra k+3
        n3 = noms[k + 3]; a, b = raw(n3 - tf, n3); nace = int(amv[b - 1])
        ok = abs(v - r.nivel) < 1e-6 and cond and am2s(nace) == r.nace
        print("%s %s %s nivel Joel %.2f crudo %.2f swing_estricto_fuerza3=%s nace Joel %s crudo(k+3) %s -> %s" % (f, r.zona_id, r.origen, r.nivel, v, cond, r.nace, am2s(nace), "OK" if ok else "ERROR"))
# ACUM a mano: barras de 30 con groupby de pandas
print("=== ACUM 5 zonas a mano ===")
df["nom"] = -(-df["am"] // 30) * 30
g = df.groupby("nom", sort=True).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), tk=("am", "last"))
g["ses"] = (g["tk"] + 360) // 1440
nomv = g.index.to_numpy(); Hh = g.h.to_numpy(); Ll = g.l.to_numpy(); Cc = g.c.to_numpy(); Vv = g.v.to_numpy(); Ses = g.ses.to_numpy()
atr_all = atr_nt8(Hh.copy(), Ll.copy(), Cc.copy(), 14)
ac = zb[zb.fuente == "ACUM"].sort_values("nace"); sel = ac.iloc[np.linspace(0, len(ac) - 1, 5).astype(int)]
Uv = cal.U
def normal_a_mano(nominal, sesion):
    prev = Uv[Uv < sesion][-20:]
    vals = []
    for S in prev:
        # misma franja: cierre nominal con misma hora del dia; fecha de pared = S o S-1
        tod = nominal % 1440
        wall = S - 1 if tod > 1020 else S
        t1 = wall * 1440 + tod
        a, b = raw(t1 - 30, t1)
        if b > a: vals.append(d.v[a:b].sum())
    return (np.median(vals) if len(vals) >= 10 else np.nan), len(vals)
for r in sel.itertuples():
    nace = s2am(r.nace)
    j = int(np.searchsorted(Cc * 0 + g.tk.to_numpy(), nace))
    assert g.tk.to_numpy()[j] == nace
    bini = s2am(r.base_ini) + 30; bfin = s2am(r.base_fin)
    s = int(np.searchsorted(nomv, bini)); e1 = int(np.searchsorted(nomv, bfin))  # indices primera y ultima barra de la base
    nb = e1 - s + 1
    lo, hi = Ll[s:e1 + 1].min(), Hh[s:e1 + 1].max()
    a0 = atr_all[s - 1]
    # salida: 1 o 2 barras
    e = e1 + 1
    out = {}
    for m in (1, 2):
        jj = e + m - 1
        if g.tk.to_numpy()[jj] == nace:
            nv = 0; ok_n = True
            for x in range(e, jj + 1):
                nn, cnt = normal_a_mano(int(nomv[x]), int(Ses[x])); nv += nn
            ratio = Vv[e:jj + 1].sum() / nv
            lado = "COMPRAS" if (Cc[e:jj + 1] > hi).all() else "VENTAS" if (Cc[e:jj + 1] < lo).all() else "?"
            disp = (Cc[jj] - hi) / a0 if lado == "COMPRAS" else (lo - Cc[jj]) / a0
            out = dict(m=m, ratio=ratio, lado=lado, disp=disp)
    okc = abs(lo - r.borde_bajo) < 1e-6 and abs(hi - r.borde_alto) < 1e-6 and nb == r.n_barras_base and abs(a0 - r.atr_base) < 0.001 and abs(out["ratio"] - r.vol_salida_ratio) < 0.001 and out["lado"] == r.lado and out["disp"] >= 1.0 and (hi - lo) <= 2.0 * a0
    print("ACUM %s %s %s: franja Joel [%.2f,%.2f] crudo [%.2f,%.2f]; n_base %d/%d; ATR %.3f/%.3f; ratio %.3f/%.3f (%d barras salida); lado %s/%s; desplaz %.2f ATR; rango/ATR %.2f -> %s" % (
        r.zona_id, r.nace, r.base_ini[5:] + " a " + r.base_fin[11:], r.borde_bajo, r.borde_alto, lo, hi, r.n_barras_base, nb, r.atr_base, a0, r.vol_salida_ratio, out["ratio"], out["m"], r.lado, out["lado"], out["disp"], (hi - lo) / a0, "OK" if okc else "ERROR"))
