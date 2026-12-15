import runpy, os, time, sys
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
d = cargar()
t0 = time.time()
full = pipeline(d)
evf = eventos_df(full, d)
decf = decision(evf)
print("full %.0fs" % (time.time() - t0)); sys.stdout.flush()
rolls = [d2s(r) for r in full.cal.rolls]
early = [r["fecha"] for r in rd("early-close-days.csv")]
print("rolls ej:", rolls[8:14]); 
# cortes elegidos por mi (distintos de los de Joel: 2023-03-13, 2023-06-19, 2023-05-17, 2025-02-11)
cortes = [("roll", "2021-06-10", 10 * 60), ("roll", "2024-09-16", 14 * 60), ("medio dia 13:00", "2022-11-25", 10 * 60),
          ("medio dia 13:15", "2025-07-03", 10 * 60), ("normal", "2021-08-18", 14 * 60), ("normal", "2026-03-10", 10 * 60)]
# comprobar que son roll / medio dia
print("2021-06-14 en rolls?", "2021-06-14" in rolls, [r for r in rolls if r.startswith("2021-06") or r.startswith("2024-09")])
print("2022-11-25 early?", "2022-11-25" in early, "2025-07-03 early?", "2025-07-03" in early)
sys.stdout.flush()
zk_full = {key(z): z for z in full.zs}

def comparar(Rc, dc, cut, etiqueta):
    zk_c = {key(z): z for z in Rc.zs}
    zf = {k for k in zk_full if s2am(k[4]) <= cut}
    zc = set(zk_c)
    dz = len(zf ^ zc)
    # rotas conocidas
    dr = 0
    for k in zf & zc:
        a = [(rk, rs if (rs is not None and rs <= cut) else None) for rk, rs in zk_full[k]["rota"] if rk <= cut]
        b = [(rk, rs) for rk, rs in zk_c[k]["rota"] if rk <= cut]
        if a != b: dr += 1
    # acum ratio
    dacum = sum(1 for k in zf & zc if k[0] == "ACUM" and (abs(zk_full[k]["ratio"] - zk_c[k]["ratio"]) > 1e-9 or zk_full[k]["nb"] != zk_c[k]["nb"]))
    evc = eventos_df(Rc, dc)
    ef = set(zip(evf["key"], evf["T"], evf["n"])); ef = {x for x in ef if x[1] <= cut}
    ec = set(zip(evc["key"], evc["T"], evc["n"]))
    de = len(ef ^ ec)
    dd = decision(evc); df_ = decf[decf["T"] <= cut]
    a1 = set(zip(df_["key"], df_["T"], df_["n"])); a2 = set(zip(dd["key"], dd["T"], dd["n"]))
    return dict(corte=etiqueta, zonas_dif=dz, rotas_dif=dr, acum_dif=dacum, eventos_dif=de, decision_dif=len(a1 ^ a2),
                zonas_cmp=len(zf), eventos_cmp=len(ef))

filas = []
for et, f, hm in cortes:
    cut = s2d(f) * 1440 + hm
    dc = recorte(d, cut)
    Rc = pipeline(dc)
    r = comparar(Rc, dc, cut, "%s %s %02d:00" % (et, f, hm // 60)); filas.append(r); print(r); sys.stdout.flush()

# ---- controles negativos (solo zonas)
def solo_zonas(dd, ctl):
    return pipeline(dd, ctl, eventos=False)
print("CONTROLES NEGATIVOS (diferencias esperadas > 0)")
for nombre, ctl in (("mirar_3_barras_S60_S4H", {"peek": True}), ("ON_hasta_13:30", {"on_extra": 240}), ("vol_normal_futuro", {"vol_future": True})):
    Rf = solo_zonas(d, ctl); zkf = {key(z) for z in Rf.zs}
    for et, f, hm in cortes:
        cut = s2d(f) * 1440 + hm
        dc = recorte(d, cut); Rc = solo_zonas(dc, ctl); zkc = {key(z) for z in Rc.zs}
        zf = {k for k in zkf if s2am(k[4]) <= cut}
        print("  %-24s corte %s %02d:00 -> zonas distintas %d" % (nombre, f, hm // 60, len(zf ^ zkc))); sys.stdout.flush()
