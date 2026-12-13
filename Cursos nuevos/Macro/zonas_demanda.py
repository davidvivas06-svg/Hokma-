import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
d = yf.download("NQ=F", start="2010-01-01", interval="1d", auto_adjust=True, progress=False)
if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
d = d[["Open","High","Low","Close"]].dropna(); d = d[d.index>="2011-01-01"]
out=[]
def P(s=""): print(s); out.append(s)
def zonas(df, label, kmin=3, kmax=6, base_atr=1.5, imp_atr=1.5, maN=200, hold=10, rm=2.0):
    O,H,L,C = (df[c].values for c in ["Open","High","Low","Close"]); n=len(df); idx=df.index
    tr = np.maximum(H-L, np.maximum(abs(H-np.r_[C[0],C[:-1]]), abs(L-np.r_[C[0],C[:-1]])))
    atr = pd.Series(tr,idx).rolling(14).mean().values
    ma = pd.Series(C,idx).rolling(maN).mean().values
    zones=[]; last_end=-1
    for t in range(20,n-1):
        if np.isnan(atr[t-1]) or np.isnan(ma[t]): continue
        body = C[t]-O[t]
        if body < imp_atr*atr[t-1]: continue
        for k in range(kmax,kmin-1,-1):
            s=t-k
            if s<0: continue
            hb=H[s:t].max(); lb=L[s:t].min()
            if (hb-lb)<=base_atr*atr[t-1] and C[t]>hb and s>last_end:
                zones.append((t,lb,hb,atr[t-1])); last_end=t; break
    P(f"\n### {label}: {len(zones)} zonas de demanda (base de {kmin}-{kmax} barras con rango <= {base_atr} ATR y vela de impulso >= {imp_atr} ATR que cierra sobre la base)")
    def sim(entry_i, entry, stop):
        R=entry-stop
        if R<=0: return None
        tgt=entry+rm*R
        for j in range(entry_i, min(n,entry_i+hold)):
            if L[j]<=stop: return -1.0
            if H[j]>=tgt: return rm
        jj=min(n-1,entry_i+hold-1); return (C[jj]-entry)/R
    res={"toque1":[], "toque2":[], "barrido":[]}
    for (t,lb,hb,a) in zones:
        up = C[t]>ma[t]
        # primer retorno
        touches=[]; state="out"; j=t+1
        while j<min(n-hold-2,t+120):
            if state=="out" and L[j]<=hb:
                touches.append(j); state="in"
            elif state=="in" and C[j]>hb+1.0*a:
                state="out"
            if C[j]<lb*(1-0.002) and len(touches)>0 and state=="in" and False: pass
            j+=1
            if len(touches)>=2: break
        # toque 1: orden limite en hb, stop bajo lb
        for ti,tag in zip(touches[:2],("toque1","toque2")):
            ent = min(hb,O[ti]) if O[ti]<hb else hb
            r=sim(ti, ent, lb*(1-0.001))
            if r is not None: res[tag].append((up,r,idx[ti]))
        # barrido y recuperacion: primer pinchazo bajo lb y cierre de vuelta sobre lb en 2 barras
        for j in range(t+1,min(n-hold-3,t+120)):
            if L[j]<lb*(1-0.001):
                for k in range(j,j+2):
                    if C[k]>lb:
                        r=sim(k+1 if k+1<n else k, O[k+1] if k+1<n else C[k], min(L[j:k+1].min(),lb)*(1-0.0005))
                        if r is not None: res["barrido"].append((up,r,idx[k]))
                        break
                break
            if C[j]>hb+3*a and False: break
    for tag,lab in (("toque1","1.er toque, limite al borde alto de la zona"),("toque2","2.o toque (tras alejarse 1 ATR)"),("barrido","barrido bajo la zona y recuperacion en 2 barras (entrada al open siguiente)")):
        for upf,ul in ((True,"sobre la media de tendencia"),(False,"bajo la media de tendencia")):
            r=np.array([x[1] for x in res[tag] if x[0]==upf])
            if len(r)<8: P(f"- {lab} | {ul}: n={len(r)} (muy poco)"); continue
            w=r[r>0].sum(); l=-r[r<0].sum()
            P(f"- {lab} | {ul}: n={len(r)}, acierto {np.mean(r>0)*100:.0f}%, R medio {r.mean():+.2f}, factor de beneficio {w/l if l>0 else float('inf'):.2f}")
P("# Prueba de zonas de demanda tipo Yose y Erixon sobre NQ (swing)")
P("Entrada: orden limite en el borde alto de la zona (o al open siguiente en el barrido); stop bajo la zona; objetivo 2R; salida por tiempo a 10 barras; una zona = una prueba. Sin costos. Definicion de zona escrita por Hokma a partir de lo que ensenan (rango de acumulacion con salida fuerte), sin ver graficos.")
for b_,i_ in ((2.5,1.2),(3.0,1.5),(3.5,1.5)):
    zonas(d,f"Diario (base<={b_} ATR, impulso>={i_} ATR)", kmin=3,kmax=8, base_atr=b_, imp_atr=i_)
w = d.resample("W-FRI").agg({"Open":"first","High":"max","Low":"min","Close":"last"}).dropna()
zonas(w,"Semanal (base<=3 ATR, impulso>=1.2 ATR)", kmin=2, kmax=6, base_atr=3.0, imp_atr=1.2, maN=40, hold=8)
open("resultados-zonas-demanda.md","w",encoding="utf-8").write("\n".join(out))
