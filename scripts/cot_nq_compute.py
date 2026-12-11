import sys, zipfile, csv, io, datetime, json, statistics
zips = ["C:/Users/DAVID VIVAS/Hokma/data/cot-nq/raw/fut_fin_txt_2025.zip",
        "C:/Users/DAVID VIVAS/Hokma/data/cot-nq/raw/fut_fin_txt_2026.zip"]
out_dir = sys.argv[1]
GROUPS = {"Dealer": "Dealer_Positions", "AssetMgr": "Asset_Mgr_Positions",
          "LevMoney": "Lev_Money_Positions", "Other": "Other_Rept_Positions",
          "NonRept": "NonRept_Positions"}
recs = {}
dups = 0
for p in zips:
    with zipfile.ZipFile(p) as z:
        raw = z.read('FinFutYY.txt').decode('latin-1')
    rows = list(csv.reader(io.StringIO(raw)))
    idx = {h.strip(): i for i, h in enumerate(rows[0])}
    for r in rows[1:]:
        if r[idx['CFTC_Contract_Market_Code']].strip() != '209742':
            continue
        d = r[idx['Report_Date_as_YYYY-MM-DD']].strip()
        rec = {'date': d, 'oi': int(float(r[idx['Open_Interest_All']]))}
        for g, pre in GROUPS.items():
            rec[g+'_L'] = int(float(r[idx[pre+'_Long_All']]))
            rec[g+'_S'] = int(float(r[idx[pre+'_Short_All']]))
        if d in recs:
            dups += 1
            if recs[d] != rec:
                print("CONFLICTO en duplicado", d)
        recs[d] = rec
series = [recs[d] for d in sorted(recs)]
print("reportes unicos:", len(series), "duplicados exactos descartados:", dups)
# gaps
gaps = []
for a, b in zip(series, series[1:]):
    da = datetime.date.fromisoformat(a['date']); db = datetime.date.fromisoformat(b['date'])
    if (db - da).days != 7:
        gaps.append((a['date'], b['date'], (db-da).days))
print("huecos != 7 dias:", gaps if gaps else "ninguno")
print("primero:", series[0]['date'], "ultimo:", series[-1]['date'])
# net and weekly change
for s in series:
    for g in GROUPS:
        s[g+'_N'] = s[g+'_L'] - s[g+'_S']
for i, s in enumerate(series):
    for g in GROUPS:
        s[g+'_dN'] = (s[g+'_N'] - series[i-1][g+'_N']) if i > 0 else None
# CSV full (52+ weeks) for derived data
fields = ['date','oi'] + [f"{g}_{k}" for g in GROUPS for k in ['L','S','N','dN']]
with open(out_dir + "/nq_tff_weekly.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    w.writeheader()
    for s in series:
        w.writerow({k: ('' if s.get(k) is None else s.get(k)) for k in fields})
print("CSV escrito:", out_dir + "/nq_tff_weekly.csv")
last13 = series[-13:]
print("\nULTIMOS 13 REPORTES")
print("fecha | oi | " + " | ".join(f"{g} L/S/N/dN" for g in GROUPS))
for s in last13:
    print(s['date'], s['oi'], " | ".join(f"{s[g+'_L']}/{s[g+'_S']}/{s[g+'_N']}/{s[g+'_dN']}" for g in GROUPS), sep=" | ")
# 3-month change: compare last vs 13 weeks earlier
a = series[-14]; b = series[-1]
print("\nBASE 13 semanas atras:", a['date'], "ULTIMO:", b['date'])
for g in GROUPS:
    print(g, "neto", a[g+'_N'], "->", b[g+'_N'], "cambio", b[g+'_N']-a[g+'_N'],
          "| long", a[g+'_L'], "->", b[g+'_L'], "| short", a[g+'_S'], "->", b[g+'_S'])
print("OI", a['oi'], "->", b['oi'], "cambio", b['oi']-a['oi'])
# percentile vs last 52 weeks
last52 = series[-52:]
print("\nPERCENTIL 52 semanas, N =", len(last52), "(incluye el actual)")
for g in GROUPS:
    vals = [s[g+'_N'] for s in last52]
    cur = b[g+'_N']
    pct = sum(1 for v in vals if v <= cur) / len(vals) * 100
    print(g, "actual", cur, "min", min(vals), "max", max(vals), "mediana", statistics.median(vals), "percentil", round(pct,1))
# Iris comparison
print("\nCOMPARACION con Iris (1-dic-2026)")
iris = {"AssetMgr": (119316, 36902), "LevMoney": (52709, 70770), "Dealer": (51950, 134581), "Other": (11621, 17823)}
for g,(il,ish) in iris.items():
    print(g, "Iris L/S", il, ish, "| archivo L/S", b[g+'_L'], b[g+'_S'], "| coincide:", (il==b[g+'_L'], ish==b[g+'_S']))
json.dump({"last": b, "base13": a, "series_len": len(series)}, open(out_dir + "/nq_tff_summary.json","w"), default=str)
