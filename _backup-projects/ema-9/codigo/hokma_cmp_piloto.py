# Hokma: compara los trades de NinjaTrader (trades_EmaCross_9_5.csv, piloto del 2026-09-14 a 2026-09-17)
# contra la simulacion independiente de Vera (vera_sim.py) sobre los datos exportados de MNQ_09-26.csv.
# Solo lectura. Uso: python -I hokma_cmp_piloto.py
import sys, csv
sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
import vera_sim as V
B = V.B
V.SRC = B + r"\export\MNQ_09-26.csv"      # precios del contrato 09-26 tal como los vio NinjaTrader
TF = int(sys.argv[1]) if len(sys.argv) > 1 else 5
EMA = int(sys.argv[2]) if len(sys.argv) > 2 else 9
START = sys.argv[3] if len(sys.argv) > 3 else "2026-09-13 18:01:00"
NTF = sys.argv[4] if len(sys.argv) > 4 else "trades_EmaCross_9_5.csv"
bars = V.load(TF, START, "2026-09-17 17:00:00")
print("barras sim:", len(bars), V.fmt(bars[0][0]), "->", V.fmt(bars[-1][1]))
SW = V.swings_spec(bars)
tr, sk, ebs, op = V.run(bars, EMA, 13 * 60 + 30, 15 * 60, SW, "spec")
sim = V.finish(tr)
# Solo operaciones con entrada hasta el fin del dia 17 (el tramo que comparte con NT)
with open(B + "\\" + NTF, encoding="utf-8") as f:
    nt = list(csv.DictReader(f))
print("NT filas:", len(nt), "| sim filas:", len(sim), "| omitidas sim:", len(sk), "| stop en barra de entrada (sim):", ebs)
# normalizar
S = [(r[1], r[2], float(r[3]), float(r[4]), r[5], float(r[6]), r[7]) for r in sim]   # entrada, dir, precio, stop, salida, px salida, motivo
N = [(r["entry_time_ny"], r["direction"], float(r["entry_price"]), float(r["stop_price"]), r["exit_time_ny"], float(r["exit_price"]), r["exit_reason"]) for r in nt]
setS = {(a, b, c, d) for a, b, c, d, *_ in S}
setN = {(a, b, c, d) for a, b, c, d, *_ in N}
print("misma entrada (hora, direccion, precio, stop):", len(setS & setN))
print("solo NT:", sorted(setN - setS)[:10])
print("solo sim:", sorted(setS - setN)[:10])
byS = {(a, b): rest for a, b, *rest in S}
bad = 0
for a, b, c, d, e, f, g in N:
    s = byS.get((a, b))
    if s and (s[0] == c and s[1] == d) and (s[2] != e or abs(s[3] - f) > 1e-9 or s[4] != g):
        bad += 1
        if bad <= 6: print("difiere salida:", (a, b), "NT:", (e, f, g), "sim:", tuple(s[2:]))
print("operaciones con misma entrada pero distinta salida:", bad)
gN = round(sum(float(r["gross_pts"]) for r in nt), 2)
gS = round(sum(r[8] for r in sim), 2)
print("bruto total pts NT:", gN, "| sim:", gS)
print("motivos NT:", {k: sum(1 for r in nt if r["exit_reason"] == k) for k in {r["exit_reason"] for r in nt}})
print("flags NT no vacios:", sum(1 for r in nt if r["flags"]))
