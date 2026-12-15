import runpy, os, sys
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from zonas.base import Base
from zonas import indicadores as ind
d = cargar(); amv = d.am
B = Base()
print("=== CA14: barras 2 y 5 min, 10 de cada una a mano (agregando 1 min crudos) vs codigo de Joel ===")
rng = np.random.default_rng(14)
for tf in (2, 5):
    b = B.barras(tf)
    nom = b["cierre_nominal"].to_numpy()
    idx = np.r_[rng.integers(100, len(b) - 100, 8), np.flatnonzero(nom % 1440 == 1020)[500], np.flatnonzero(nom % 1440 == 1080 + tf)[500]]  # + ultima barra de sesion (17:00) y primera (18:0x)
    ok = 0
    for k in idx:
        t = int(nom[k]); a = int(np.searchsorted(amv, t - tf, side="right")); e = int(np.searchsorted(amv, t, side="right"))
        o, h, l, c, v = d.o[a], d.h[a:e].max(), d.l[a:e].min(), d.c[e - 1], d.v[a:e].sum()
        r = b.iloc[k]
        same = (o == r["o"] and h == r["h"] and l == r["l"] and c == r["c"] and v == r["v"])
        ok += same
        print("  %dm cierre %s: crudo O%.2f H%.2f L%.2f C%.2f V%d (%d velas) | Joel O%.2f H%.2f L%.2f C%.2f V%d -> %s" % (tf, am2s(t), o, h, l, c, v, e - a, r["o"], r["h"], r["l"], r["c"], r["v"], "OK" if same else "ERROR"))
    print("  %dm: %d de %d iguales; alineado al reloj NY: %s" % (tf, ok, len(idx), bool((nom % tf == 0).all())))
print("=== CA10: volumen normal sin dato futuro (funcion de Joel) ===")
b30 = B.barras(30)
normal0, _ = ind.volumen_normal(b30, B.cal, B.P, slot_min=30)
X = s2d("2024-03-15")
b2 = b30.copy(); fut = b2["sesion"] > X
b2.loc[fut, "v"] = b2.loc[fut, "v"] * 1000
n2, _ = ind.volumen_normal(b2, B.cal, B.P, slot_min=30)
pas = (b30["sesion"] <= X).to_numpy()
print("  v de sesiones > 2024-03-15 x1000: barras con sesion <= 2024-03-15 cuya razon cambia: %d de %d (NaN iguales)" % (int((~np.isclose(normal0[pas], n2[pas], equal_nan=True)).sum()), int(pas.sum())))
n3, _ = ind.volumen_normal(b30, B.cal, B.P, slot_min=30, _desfase=21)
print("  control negativo (ventana corrida al futuro): barras que cambian %d" % int((~np.isclose(normal0[pas], n3[pas], equal_nan=True)).sum()))
# 5 normales a mano
U = B.cal.dias_utilizables; k_ = 0
for dia in ("2020-05-12", "2022-04-20", "2023-10-03", "2025-08-14", "2026-12-10"):
    S = s2d(dia); prev = U[U < S][-20:]
    nominal = S * 1440 + 11 * 60 + 30   # barra de 30 min con cierre 11:30
    vals = []
    for s in prev:
        t1 = s * 1440 + 11 * 60 + 30; a = int(np.searchsorted(amv, t1 - 30, side="right")); e = int(np.searchsorted(amv, t1, side="right")); vals.append(d.v[a:e].sum())
    mano = float(np.median(vals))
    r = b30[(b30["cierre_nominal"] == nominal)].index
    jn = float(normal0[r[0]]) if len(r) else float("nan")
    print("  %s 11:30: mediana a mano de %d sesiones previas %.1f | Joel %.1f -> %s" % (dia, len(vals), mano, jn, "OK" if abs(mano - jn) < 1e-6 else "ERROR"))
