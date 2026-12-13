import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
d = yf.download("NQ=F", start="2010-01-01", interval="1d", auto_adjust=True, progress=False)
if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
d = d[["Open","High","Low","Close"]].dropna(); d = d[d.index>="2011-01-01"]
out=[]
def P(s=""): print(s); out.append(s)
def run(df, left, right, reclaim_bars, label, pierce=0.001, horizon=(5,10), trendma=200):
    O,H,L,C = (df[c].values for c in ["Open","High","Low","Close"]); n=len(df); idx=df.index
    ma = pd.Series(C,idx).rolling(trendma).mean().values
    fw = {k:(pd.Series(C,idx).shift(-k)/pd.Series(C,idx)-1).values for k in horizon}
    res = {"reclaim":[], "noreclaim":[]}
    for side in ("long","short"):
        for i in range(left, n-right-1):
            if side=="long":
                if L[i]!=L[i-left:i+right+1].min(): continue
                level=L[i]
            else:
                if H[i]!=H[i-left:i+right+1].max(): continue
                level=H[i]
            start=i+right+1  # confirmado
            for j in range(start, min(n-reclaim_bars-1, start+60)):
                broke = (L[j] < level*(1-pierce)) if side=="long" else (H[j] > level*(1+pierce))
                # si ya cerro fuera antes, la zona murio
                if broke:
                    ok = False
                    for k in range(j, j+reclaim_bars):
                        if (side=="long" and C[k]>level) or (side=="short" and C[k]<level): ok=True; sig=k; break
                    if not ok: sig=j+reclaim_bars-1
                    if np.isnan(ma[sig]): break
                    trend_ok = (C[sig]>ma[sig]) if side=="long" else (C[sig]<ma[sig])
                    key = "reclaim" if ok else "noreclaim"
                    sgn = 1 if side=="long" else -1
                    res[key].append((side, trend_ok, sig, {k: fw[k][sig]*sgn for k in horizon}))
                    break
                # si cierra por debajo/encima sin pinchar mas del umbral, sigue vigente
    P(f"\n### {label}")
    allret = {k:(pd.Series(C,idx).shift(-k)/pd.Series(C,idx)-1).dropna().values for k in horizon}
    for k in horizon: P(f"- Base long a {k}: sube {np.mean(allret[k]>0)*100:.1f}%, media {np.mean(allret[k])*100:+.2f}%")
    for key in ("reclaim","noreclaim"):
        for side in ("long","short"):
            for tr in (True, False):
                rows=[r for r in res[key] if r[0]==side and r[1]==tr]
                for k in horizon:
                    x=np.array([r[3][k] for r in rows if not np.isnan(r[3][k])])
                    if len(x)<8: continue
                    P(f"- {'RECUPERA' if key=='reclaim' else 'NO recupera'} | {'compra (rompe un minimo)' if side=='long' else 'venta (rompe un maximo)'} | {'a favor de la tendencia' if tr else 'contra la tendencia'} | a {k} barras: n={len(x)}, gana {np.mean(x>0)*100:.1f}%, media {x.mean()*100:+.2f}%")
P("# Prueba: barrido de zona y recuperacion en NQ (la observacion de DAVID)")
P("Zona = minimo (o maximo) de pivote confirmado. Barrido = el precio la pincha mas de 0,1 %. Recupera = cierra de vuelta dentro de la zona en los siguientes dias. Retorno medido desde ese cierre, a favor de la direccion de la zona. Sin costos.")
run(d, 5,5, 3, "Diario: pivote de 5 dias, recuperacion en 3 dias")
w = d.resample("W-FRI").agg({"Open":"first","High":"max","Low":"min","Close":"last"}).dropna()
run(w, 3,3, 2, "Semanal: pivote de 3 semanas, recuperacion en 2 semanas", horizon=(2,4), trendma=40)
open("resultados-barrido-de-zonas.md","w",encoding="utf-8").write("\n".join(out))
