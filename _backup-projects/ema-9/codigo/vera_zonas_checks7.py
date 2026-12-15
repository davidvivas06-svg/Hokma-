import runpy, os, sys, pickle
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
d = cargar(); amv = d.am
def rota_literal(d_, cal_, b, z, lim):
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
base_n = None
R0 = pipeline(d); ev0 = eventos_df(R0, d)
pipeline.__globals__["rota_int"] = rota_literal
RL = pipeline(d); evl = eventos_df(RL, d)
def dec_is(ev):
    ev2 = ev.copy(); ev2["nace"] = [k[4] for k in ev2.key]
    ev2 = ev2.sort_values(["T", "fuente", "nace", "lado", "lo"], kind="stable").reset_index(drop=True)
    t = ev2["T"].to_numpy(); lo = ev2["lo"].to_numpy(); hi = ev2["hi"].to_numpy(); la = ev2["lado"].to_numpy(); di = ev2["dia"].to_numpy(); ab = {}; anc = []
    for i in range(len(ev2)):
        lst = ab.setdefault((di[i], la[i]), [])
        while lst and t[i] - t[lst[0]] > 30: lst.pop(0)
        if not any(solape(dict(lo=lo[i], hi=hi[i]), dict(lo=lo[a], hi=hi[a])) >= 0.5 for a in lst): lst.append(i); anc.append(i)
    x = ev2.iloc[anc]; x = x[(x.h1330 == 1) & (x["dia"].map(d2s) < OOS) & (x.n <= 2)]
    return len(x)
print("CON armada (Joel): eventos 13:30 = %d, zonas = %d, decision IS ll1-2 = %d" % ((ev0.h1330 == 1).sum(), len(R0.zs), dec_is(ev0)))
print("SIN armada (rota literal de la spec desde el nacimiento): eventos 13:30 = %d, decision IS ll1-2 = %d" % ((evl.h1330 == 1).sum(), dec_is(evl)))
for f in FUENTES:
    print("  %-5s eventos 13:30 con armada %5d, sin armada %5d" % (f, ((ev0.fuente == f) & (ev0.h1330 == 1)).sum(), ((evl.fuente == f) & (evl.h1330 == 1)).sum()))
