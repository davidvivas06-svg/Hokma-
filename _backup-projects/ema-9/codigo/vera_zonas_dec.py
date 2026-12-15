import runpy, pickle, os
M = runpy.run_path(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_main.py", run_name="lib")
globals().update(M)
ev, dec = pickle.load(open(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\vera_zonas_cache.pkl", "rb"))
zb = pd.read_csv(os.path.join(RZ, "zonas_B.csv"), sep=";")
zmap = {r.zona_id: (r.fuente, r.lado, round(r.borde_bajo, 4), round(r.borde_alto, 4), r.nace) for r in zb.itertuples()}
ej = pd.read_csv(os.path.join(RZ, "eventos_zona.csv"), sep=";")
ej["key"] = ej["zona_id"].map(zmap); ej["T"] = [s2am(x) for x in ej["hora_llegada"]]
aj = ej[ej.es_ancla == 1]
sj = set(zip(aj.key, aj["T"], aj.n_llegada)); sm = set(zip(dec.key, dec["T"], dec.n))
print("anclas Joel", len(sj), "mias", len(sm), "comunes", len(sj & sm))
print("solo Joel", sorted(sj - sm, key=lambda x: x[1])[:8])
print("solo mias", sorted(sm - sj, key=lambda x: x[1])[:8])
dj = pd.read_csv(os.path.join(RZ, "eventos_zona_decision.csv"), sep=";")
print(len(dj), dj.columns.tolist())
x = dj[(dj.hasta_1330 == 1) & (dj.segmento == "IS") & (dj.n_llegada <= 2)]
print("Joel decision IS 1-2 13:30 (archivo decision):", len(x))
x2 = aj[(aj.hasta_1330 == 1) & (aj.segmento == "IS") & (aj.n_llegada <= 2)]
print("Joel anclas IS 1-2 13:30:", len(x2))
# tie-break de Joel: T, fuente, zona_id (zona_id = orden por nace, fuente, lado, lo)
ev2 = ev.copy(); ev2["nace"] = [k[4] for k in ev2.key]
ev2 = ev2.sort_values(["T", "fuente", "nace", "lado", "lo"], kind="stable")
def decision2(ev):
    t = ev["T"].to_numpy(); lo = ev["lo"].to_numpy(); hi = ev["hi"].to_numpy(); lado = ev["lado"].to_numpy(); dia = ev["dia"].to_numpy()
    ab = {}; anc = []
    for i in range(len(ev)):
        lst = ab.setdefault((dia[i], lado[i]), [])
        while lst and t[i] - t[lst[0]] > 30: lst.pop(0)
        if not any(solape(dict(lo=lo[i], hi=hi[i]), dict(lo=lo[a], hi=hi[a])) >= 0.5 for a in lst):
            lst.append(i); anc.append(i)
    return ev.iloc[anc]
d2 = decision2(ev2.reset_index(drop=True))
x = d2[(d2.h1330 == 1) & (d2["dia"].map(d2s) < OOS) & (d2.n <= 2)]
print("mia con desempate de Joel:", len(x))
# fuente unica fundida
print("decision con n_fuentes==1 y n_fundidos>1:", int(((dj.n_fuentes == 1) & (dj.n_eventos_fundidos > 1)).sum()), "de", len(dj))
print("fundidos entre fuentes distintas (n_fuentes>=2):", int((dj.n_fuentes >= 2).sum()))
