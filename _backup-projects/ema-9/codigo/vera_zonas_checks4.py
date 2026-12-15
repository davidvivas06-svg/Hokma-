import runpy, os, sys
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
d = cargar(); amv = d.am
R = pipeline(d); cal = R.cal
print("=== 6. CUADRO 2026-12-11 recalculado ===")
D = s2d("2026-12-11"); tref = D * 1440 + 570
i = int(np.searchsorted(amv, tref)); assert amv[i] == tref
p = float(d.c[i]); print("precio 9:30 (cierre del minuto 9:30) =", p)
filas = []
for z in R.zs:
    if z["nd"] > D or z["lim"] <= D or z["nace"] > tref: continue
    perm = [rk for rk, rs in z["rota"] if rs is None]
    if perm and perm[0] < tref: continue
    esp = [1 for rk, rs in z["rota"] if rk < tref and (rs is None or tref <= rs)]
    lo, hi = z["lo"], z["hi"]
    if z["fuente"] != "ACUM":
        if z["lado"] == "COMPRAS" and not hi < p: continue
        if z["lado"] == "VENTAS" and not lo > p: continue
    nt = int((amv[z["g"]] <= tref).sum()) if len(z["g"]) else 0
    dist = (p - hi) if z["lado"] == "COMPRAS" else (lo - p)
    filas.append((z["fuente"], z["lado"], round(lo, 2), round(hi, 2), nt, round(dist, 2), bool(esp), z["desc"]))
mine = pd.DataFrame(filas, columns=["fuente", "lado", "lo", "hi", "toques", "dist", "espera", "desc"]).sort_values("hi", ascending=False)
cj = pd.read_csv(os.path.join(RZ, "cuadro_zonas_2026-12-11.csv"), sep=";")
vivas = cj[cj.momento == "vivas_a_las_0930"]
print("filas mias %d; filas CSV Joel (vivas 9:30) %d" % (len(mine), len(vivas)))
kj = {(r.fuente, r.operacion, round(r.borde_bajo, 2), round(r.borde_alto, 2), int(r.toques), round(r.distancia_930_pts, 2)) for r in vivas.itertuples()}
km = {(r.fuente, r.lado, r.lo, r.hi, r.toques, r.dist) for r in mine.itertuples()}
print("iguales (fuente, lado, franja, toques, distancia):", len(kj & km), " solo Joel", len(kj - km), " solo mias", len(km - kj))
print("  solo mias:", sorted(km - kj)[:6]); print("  solo Joel:", sorted(kj - km)[:6])
md = open(os.path.join(RZ, "cuadro_zonas_2026-12-11.md"), encoding="utf-8").read()
n_md = sum(1 for l in md.splitlines() if l.startswith("| ") and ("COMPRAS" in l or "VENTAS" in l) and "PRECIO" not in l)
print("filas COMPRAS/VENTAS en el .md (ambas tablas): %d ; zonas vivas en CSV: %d ; lejos (>300 pts) no mostradas en el .md: %d" % (n_md, len(vivas), int((vivas.distancia_930_pts.abs() > 300).sum())))
print("  .md avisa de las omitidas?", ("300" in md) or ("omit" in md.lower()) or ("CSV" in md))
print("  columnas md: Zona, Operacion, Fuente, Donde se acumulo, Salida con volumen, Toques, Distancia: nota Nasdaq:", "Nasdaq suele manipular" in md, "| linea pesa mas:", "pesa mas" in md)
# PD max 12-10: por que no aparece
for z in R.zs:
    if z["fuente"] == "PD" and z["nd"] == D:
        print("  PD", z["lado"], z["desc"], "lo/hi", z["lo"], z["hi"], "rota", [(am2s(a), am2s(b) if b else None) for a, b in z["rota"]])
# 3 filas a mano contra los datos crudos
def hl(t0, t1):
    a = int(np.searchsorted(amv, t0, side="right")); b = int(np.searchsorted(amv, t1, side="right")); return d.h[a:b].max(), d.l[a:b].min(), b - a
h, l, n = hl(s2am("2026-12-10 18:00"), tref); print("  fila ON: crudo max noche %.2f (franja %.2f-%.2f), min %.2f" % (h, h - 5, h + 5, l))
h, l, n = hl(s2am("2026-12-10 09:30"), s2am("2026-12-10 16:00")); print("  fila PD: crudo min RTH 12-10 %.2f (franja %.2f-%.2f) max %.2f" % (l, l - 5, l + 5, h))
a, b = int(np.searchsorted(amv, s2am("2026-12-09 18:00"), side="right")), int(np.searchsorted(amv, s2am("2026-12-09 22:00"), side="right"))
print("  fila S4H: barra 4h 2026-12-09 18:01-22:00 min crudo %.2f (franja %.2f-%.2f)" % (d.l[a:b].min(), d.l[a:b].min() - 5, d.l[a:b].min() + 5))
a, b = int(np.searchsorted(amv, s2am("2026-12-09 21:00"), side="right")), int(np.searchsorted(amv, s2am("2026-12-09 22:00"), side="right"))
print("  fila S60 barra 2026-12-09 21:00 (20:01-21:00)? min crudo %.2f" % d.l[int(np.searchsorted(amv, s2am("2026-12-09 20:00"), side="right")):int(np.searchsorted(amv, s2am("2026-12-09 21:00"), side="right"))].min())
print("  fila ACUM crudo:")
