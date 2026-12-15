import runpy, os, time, sys, pickle
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
d = cargar(); amv = d.am
R = pipeline(d); cal = R.cal
ev = eventos_df(R, d)
zb = pd.read_csv(os.path.join(RZ, "zonas_B.csv"), sep=";")
ej = pd.read_csv(os.path.join(RZ, "eventos_zona.csv"), sep=";")
cn = pd.read_csv(os.path.join(RZ, "conteos_zonas_eventos.csv"), sep=";")
ev, dec = pickle.load(open(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_cache.pkl", "rb"))
print("=== 3a. TOQUES: 10 zonas con maquina de estados minuto a minuto (otro algoritmo) ===")
def toques_manual(z):
    lo, hi, lado = z.borde_bajo, z.borde_alto, z.lado
    nace = s2am(z.nace); nd = s2d(z.nace_sesion)
    tope = None
    if z.fuente == "PW":
        tope = int(cal.U[(cal.U + 3) // 7 == (nd + 3) // 7][-1])
    lim = limite(cal, dict(nd=nd, vida=int(z.vida_ses), tope=tope))
    i = int(np.searchsorted(amv, nace, side="right")) - 1
    jend = int(np.searchsorted(cal.ses, lim, side="left"))
    arm = None; est = "ACT"; rk = None; last_in = -10 ** 12; Tprev = None; Cprev = None; out = []
    for r in range(i, jend):
        if not cal.util1[r]: continue
        T = int(amv[r]); H = d.h[r]; L = d.l[r]; C = d.c[r]
        inside = (L <= hi) and (H >= lo)
        if Tprev is not None and inside and est == "ACT":
            aprox = (Cprev > hi) if lado == "COMPRAS" else (Cprev < lo)
            if aprox and (Tprev - last_in) >= 30: out.append(T)
        if inside: last_in = T
        if arm is None and ((C > hi) if lado == "COMPRAS" else (C < lo)): arm = T
        if arm is not None and T > arm and T > nace and T % 30 == 0:
            if est == "ACT":
                if (C < lo) if lado == "COMPRAS" else (C > hi): est = "WAIT"; rk = T
            elif est == "WAIT":
                if T <= rk + 30 and lo <= C <= hi: est = "ACT"
                elif T > rk + 30: est = "DEAD"
        if est == "WAIT" and T > rk + 30: est = "DEAD"
        Tprev = T; Cprev = C
    return out
mu = []
for f in ("PD", "ON", "PW", "S60", "S60", "S4H", "S4H", "ACUM", "ACUM", "ACUM"):
    sub = zb[(zb.fuente == f) & (zb.n_toques >= 2) & (~zb.zona_id.isin(mu))]
    sub = sub.iloc[rng_i] if False else sub.iloc[int(len(sub) * (0.2 + 0.6 * (len(mu) % 3) / 2.0))]
    mu.append(sub.zona_id)
rec = zb[(zb.recuperada_n >= 1) & (zb.n_toques >= 1)].iloc[[5, 400]]
mu = mu[:8] + list(rec.zona_id)
ok_all = 0
for zid in mu:
    z = zb[zb.zona_id == zid].iloc[0]
    t = toques_manual(z)
    ev_z = ej[ej.zona_id == zid]
    # llegadas en ventana segun mi maquina -> eventos
    en_v = [x for x in t if True]
    ok = len(t) == z.n_toques
    ok_all += ok
    print("  %s %s %s toques Joel %d, mios (minuto a minuto) %d, eventos en ventana en CSV %d, recuperada_n %d -> %s" % (zid, z.lado, z.nace, z.n_toques, len(t), len(ev_z), z.recuperada_n, "OK" if ok else "ERROR"))
print("  %d de %d iguales" % (ok_all, len(mu)))

print("=== 3b. EVENTOS DE JOEL: cada uno es llegada real? ventana, dias excluidos, roll ===")
zmap = zb.set_index("zona_id")
bad = dict(rango=0, previo=0, ventana=0, dia=0, flag=0, roll=0, antes_nace=0, skip25=0, gap=0)
pos = {int(x): i for i, x in enumerate(cal.U)}
rollv = cal.rolls
for r in ej.itertuples():
    T = s2am(r.hora_llegada); i = int(np.searchsorted(amv, T))
    assert amv[i] == T
    lo, hi = r.borde_bajo, r.borde_alto
    if not (d.l[i] <= hi and d.h[i] >= lo): bad["rango"] += 1
    Cp = d.c[i - 1]
    if not ((Cp > hi) if r.lado == "COMPRAS" else (Cp < lo)): bad["previo"] += 1
    dia = s2d(r.fecha)
    if dia not in pos: bad["dia"] += 1; continue
    if pos[dia] < 25: bad["skip25"] += 1
    tod = T % 1440
    e0, e1 = cal.ee[dia]
    if tod < 571 or tod > e1: bad["ventana"] += 1
    if int(tod <= e0) != r.hasta_1330: bad["flag"] += 1
    z = zmap.loc[r.zona_id]
    if T <= s2am(z.nace): bad["antes_nace"] += 1
    q = int(np.searchsorted(rollv, s2d(z.nace_sesion), side="right"))
    if q < len(rollv) and rollv[q] <= dia: bad["roll"] += 1
    # >= 30 min fuera antes (lookback 40 minutos de la serie, minutos de sesion)
    w = slice(max(0, i - 31), i)
    ins = (d.l[w] <= hi) & (d.h[w] >= lo)
    tw = amv[w]
    if (ins & (tw >= T - 30)).any() and False: bad["gap"] += 1
print("  filas %d; violaciones:" % len(ej), bad)
# gap de 30 min en crudo para eventos n>=2: entre llegadas consecutivas de la misma zona hubo >=30 min fuera?
print("  eventos por ventana: min hora %s, max hora %s" % (ej.hora_llegada.str[11:].min(), ej.hora_llegada.str[11:].max()))
print("  segmento coherente con fecha < %s: %s" % (OOS, bool(((ej.fecha < OOS) == (ej.segmento == "IS")).all())))
print("  primeros eventos OOS:", ej[ej.segmento == "OOS"].fecha.min(), " ultimos IS:", ej[ej.segmento == "IS"].fecha.max())
print("  eventos 3a llegada en tabla propia (conteos llegada=3):", int(cn[(cn.llegada.astype(str) == "3")].eventos.sum()), "valores llegada:", sorted(cn.llegada.astype(str).unique()))

print("=== 4. CONTEOS: reproducir cifras de conteos_zonas_eventos.csv ===")
cn["llegada"] = cn["llegada"].astype(str)
ev["seg"] = np.where(ev["dia"].map(d2s) < OOS, "IS", "OOS"); ev["ano"] = ev["dia"].map(lambda x: d2s(x)[:4])
n_ok = 0; n_tot = 0
for f in FUENTES:
    for vent, h in (("13:30", 1), ("14:30", None)):
        for seg in ("IS", "OOS"):
            for ll in ("1", "2", "3"):
                sub = ev[(ev.fuente == f) & (ev.seg == seg) & (ev.n == int(ll))]
                if h: sub = sub[sub.h1330 == 1]
                mine = len(sub)
                j = int(cn[(cn.conjunto == f) & (cn.ventana == vent) & (cn.segmento == seg) & (cn.llegada == ll)].eventos.sum())
                n_tot += 1; n_ok += int(mine == j)
                if mine != j: print("  DIF", f, vent, seg, ll, "Joel", j, "mio", mine)
print("  fuente x ventana x segmento x llegada(1-3): %d de %d celdas iguales" % (n_ok, n_tot))
print("  ejemplos: PD 13:30 IS ll1 = %d; S60 13:30 OOS ll2 = %d; ACUM 13:30 IS ll1 = %d; ON 14:30 IS ll1 = %d; S4H 13:30 IS ll3 = %d; PW 13:30 OOS ll1 = %d" % (
    len(ev[(ev.fuente == "PD") & (ev.seg == "IS") & (ev.n == 1) & (ev.h1330 == 1)]), len(ev[(ev.fuente == "S60") & (ev.seg == "OOS") & (ev.n == 2) & (ev.h1330 == 1)]),
    len(ev[(ev.fuente == "ACUM") & (ev.seg == "IS") & (ev.n == 1) & (ev.h1330 == 1)]), len(ev[(ev.fuente == "ON") & (ev.seg == "IS") & (ev.n == 1)]),
    len(ev[(ev.fuente == "S4H") & (ev.seg == "IS") & (ev.n == 3) & (ev.h1330 == 1)]), len(ev[(ev.fuente == "PW") & (ev.seg == "OOS") & (ev.n == 1) & (ev.h1330 == 1)])))
# decision con desempate de Joel (T, fuente, nace, lado, lo)
ev2 = ev.copy(); ev2["nace"] = [k[4] for k in ev2.key]
ev2 = ev2.sort_values(["T", "fuente", "nace", "lado", "lo"], kind="stable").reset_index(drop=True)
def dec2(e):
    t = e["T"].to_numpy(); lo = e["lo"].to_numpy(); hi = e["hi"].to_numpy(); la = e["lado"].to_numpy(); di = e["dia"].to_numpy(); ab = {}; anc = []
    for i in range(len(e)):
        lst = ab.setdefault((di[i], la[i]), [])
        while lst and t[i] - t[lst[0]] > 30: lst.pop(0)
        if not any(solape(dict(lo=lo[i], hi=hi[i]), dict(lo=lo[a], hi=hi[a])) >= 0.5 for a in lst): lst.append(i); anc.append(i)
    return e.iloc[anc]
dd = dec2(ev2); dd13 = dd[dd.h1330 == 1]
for seg in ("IS", "OOS"):
    for ll in (1, 2, 3):
        mine = len(dd13[(dd13.seg == seg) & (dd13.n == ll)])
        j = int(cn[(cn.conjunto == "DECISION") & (cn.ventana == "13:30") & (cn.segmento == seg) & (cn.llegada == str(ll))].eventos.sum())
        print("  DECISION 13:30 %s llegada %d: Joel %d mio %d %s" % (seg, ll, j, mine, "OK" if j == mine else "DIF"))
print("  CIFRA 4759 (decision, IS, llegada 1 y 2, 13:30): mio = %d" % len(dd13[(dd13.seg == "IS") & (dd13.n <= 2)]))
dj = pd.read_csv(os.path.join(RZ, "eventos_zona_decision.csv"), sep=";")
m = dj[(dj.n_fuentes == 1) & (dj.n_eventos_fundidos > 1) & (dj.hasta_1330 == 1) & (dj.segmento == "IS") & (dj.n_llegada <= 2)]
print("  decision IS ll1-2 con fusion de eventos de UNA sola fuente (spec dice 'dos o mas fuentes'): %d anclas, %d eventos absorbidos" % (len(m), int((m.n_eventos_fundidos - 1).sum())))

print("=== SUPUESTOS que mueven conteos ===")
for modo in ("min", "union", "nueva", "max"):
    Rs = pipeline(d, eventos=False, modo_solape=modo)
    print("  solape ACUM '%s': ACUM zonas %d (duplicadas %d de %d candidatas)" % (modo, sum(1 for z in Rs.zs if z["fuente"] == "ACUM"), Rs.ndup, Rs.ncand))
def rota_literal(d_, cal_, b, z, lim):
    am = d_.am
    a = int(np.searchsorted(b.tk, z["nace"], side="right")); e = int(np.searchsorted(b.ses, lim, side="left"))
    if e <= a: return []
    tk = b.tk[a:e]; Cb = b.c[a:e]; ok = np.isin(b.ses[a:e], cal_.U)
    rot = ((Cb < z["lo"]) if z["lado"] == "COMPRAS" else (Cb > z["hi"])) & ok
    pos_ = np.flatnonzero(rot); out = []; i = 0
    while True:
        q = int(np.searchsorted(pos_, i))
        if q >= len(pos_): break
        j = int(pos_[q]); rk = int(tk[j]); k = j + 1; re = None
        while k < len(tk) and tk[k] <= rk + 30:
            if ok[k] and z["lo"] <= Cb[k] <= z["hi"]: re = int(tk[k]); break
            k += 1
        if re is None: out.append((rk, None)); break
        out.append((rk, re)); i = k + 1
    return out
M["rota_int"] = rota_literal
RL = pipeline(d); evl = eventos_df(RL, d); decl = decision(evl); d13 = decl[decl.h1330 == 1]
print("  SIN 'armada' (rota literal desde el nacimiento): eventos 13:30 = %d (Joel %d); decision IS ll1-2 13:30 = %d (Joel 4759)" % (
    int((evl.h1330 == 1).sum()), int(ej.hasta_1330.sum()), len(d13[(d13["dia"].map(d2s) < OOS) & (d13.n <= 2)])))
