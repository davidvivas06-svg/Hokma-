import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
d = yf.download("NQ=F", start="2010-01-01", interval="1d", auto_adjust=True, progress=False)
if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
d = d[["Open","High","Low","Close"]].dropna(); d = d[d.index>="2011-01-01"]
O,H,L,C = (d[c].values for c in ["Open","High","Low","Close"]); n=len(d); idx=d.index
sma200 = pd.Series(C,idx).rolling(200).mean().values
sma50 = pd.Series(C,idx).rolling(50).mean().values
up = C>sma200
out=[]
def P(s=""): print(s); out.append(s)
fwd = {k:(pd.Series(C,idx).shift(-k)/pd.Series(C,idx)-1).values for k in (5,10)}
def fstat(mask,k):
    x=fwd[k][mask & ~np.isnan(fwd[k])]; return len(x), x.mean()*100, (x>0).mean()*100
valid = ~np.isnan(sma200)
P(f"# Pruebas de swing sobre NQ diario ({idx[valid][0].date()} a {idx[-1].date()}, {valid.sum()} dias)")
P("Retornos hacia adelante en dias CALENDARIO BURSATIL (5 y 10 dias). Las senales seguidas se solapan: el n real de episodios independientes es menor. Sin comisiones ni deslizamiento.\n")
for k in (5,10):
    nn,m,h = fstat(valid,k); P(f"Base {k} dias (todos los dias): n={nn}, sube {h:.1f}%, media {m:+.2f}%")
    nn,m,h = fstat(valid&up,k); P(f"Base {k} dias con precio sobre SMA200: n={nn}, sube {h:.1f}%, media {m:+.2f}%")
    nn,m,h = fstat(valid&~up,k); P(f"Base {k} dias con precio bajo SMA200: n={nn}, sube {h:.1f}%, media {m:+.2f}%")
P("\n## A. Regla de dias de Yose: N cierres seguidos a la baja (con y sin tendencia alcista)")
dn = np.r_[False, C[1:]<C[:-1]]
run = np.zeros(n,int)
for i in range(1,n): run[i]= run[i-1]+1 if dn[i] else 0
for N in (2,3,4,5):
    for lab,mask in (("sobre SMA200",valid&up&(run>=N)),("bajo SMA200",valid&~up&(run>=N))):
        for k in (5,10):
            nn,m,h = fstat(mask,k); P(f"- {N}+ dias bajistas, {lab}, a {k} dias: n={nn}, sube {h:.1f}%, media {m:+.2f}%")
upr = np.zeros(n,int)
for i in range(1,n): upr[i]= upr[i-1]+1 if C[i]>C[i-1] else 0
P("\nDias seguidos al alza (Yose: no comprar fuerte tras 3 a 5):")
for N in (3,5,7):
    for k in (5,):
        nn,m,h = fstat(valid&(upr>=N),k); P(f"- {N}+ dias alcistas, a {k} dias: n={nn}, sube {h:.1f}%, media {m:+.2f}%")
P("\n## B. Descuento de Fabricio: retroceso del ultimo impulso (0 = en el maximo, 1 = en el minimo del impulso)")
ret_arr = np.full(n,np.nan)
for t in range(60,n):
    w = slice(t-19,t+1); iH = t-19+int(np.argmax(H[w])); Hh = H[iH]
    lo0 = max(0,iH-40); iL = lo0+int(np.argmin(L[lo0:iH+1])); Ll = L[iL]
    if iH<=iL or iH==t or (Hh-Ll)/Hh<0.03: continue
    ret_arr[t] = (Hh-C[t])/(Hh-Ll)
b=[(0,0.25),(0.25,0.5),(0.5,0.7),(0.7,1.0)]
for lab,upmask in (("sobre SMA200",up),("bajo SMA200",~up)):
    for lo_,hi_ in b:
        m_ = valid&upmask&(ret_arr>=lo_)&(ret_arr<hi_)
        for k in (5,10):
            nn,m,h = fstat(m_,k); P(f"- retroceso {lo_:.2f}-{hi_:.2f}, {lab}, a {k} dias: n={nn}, sube {h:.1f}%, media {m:+.2f}%")
# simulacion
def sim(signal, stopfn, rmult=2.0, hold=10, label=""):
    tr=[]; i=0
    while i<n-1:
        if signal[i] and not np.isnan(sma200[i]):
            ent=O[i+1]; stop=stopfn(i,ent)
            if stop is None or stop>=ent: i+=1; continue
            R=ent-stop; tgt=ent+rmult*R; res=None; j=i+1; 
            while j<min(n,i+1+hold):
                if L[j]<=stop: res=-1.0; break
                if H[j]>=tgt: res=rmult; break
                j+=1
            if res is None:
                jj=min(n-1,i+hold); res=(C[jj]-ent)/R; j=jj
            tr.append((idx[i+1],res,R/ent)); i=j+1
        else: i+=1
    return tr
def rep(tr,label):
    if not tr: P(f"- {label}: sin operaciones"); return
    r=np.array([t[1] for t in tr]); w=r[r>0].sum(); l=-r[r<0].sum()
    eq=np.cumsum(r); dd=(np.maximum.accumulate(eq)-eq).max()
    yrs=(tr[-1][0]-tr[0][0]).days/365.25
    first=[t[1] for t in tr if t[0].year<=2018]; second=[t[1] for t in tr if t[0].year>2018]
    P(f"- {label}: n={len(r)}, acierto {np.mean(r>0)*100:.0f}%, R medio {r.mean():+.2f}, factor de beneficio {w/l if l>0 else float('inf'):.2f}, caida maxima {dd:.1f}R, ~{len(r)/yrs:.0f} op/ano | 2011-2018 R medio {np.mean(first):+.2f} (n={len(first)}), 2019+ R medio {np.mean(second):+.2f} (n={len(second)})")
P("\n## C. Simulacion simple (entrada al open siguiente, stop bajo el minimo de 5 dias, objetivo 2R, salida por tiempo a 10 dias, una operacion a la vez)")
low5 = lambda i,ent: float(np.min(L[max(0,i-4):i+1]))
base_sig = valid&up
rep(sim(base_sig,low5),"CONTROL: comprar cualquier dia sobre SMA200")
rep(sim(valid&up&(run>=3),low5),"Yose: 3+ dias bajistas, sobre SMA200")
rep(sim(valid&up&(run>=4),low5),"Yose: 4+ dias bajistas, sobre SMA200")
rep(sim(valid&up&(run>=5),low5),"Yose: 5+ dias bajistas, sobre SMA200")
rep(sim(valid&~up&(run>=3),low5),"3+ dias bajistas, BAJO SMA200 (control contra tendencia)")
first70 = valid&up&(ret_arr>=0.7)&(ret_arr<1.0)&~np.r_[False,((ret_arr>=0.7)&(ret_arr<1.0))[:-1]]
Hlow = lambda i,ent: None
def stop_imp(i,ent):
    w=slice(i-19,i+1); iH=i-19+int(np.argmax(H[w])); lo0=max(0,iH-40); iL=lo0+int(np.argmin(L[lo0:iH+1])); return float(L[iL])
rep(sim(first70,stop_imp,rmult=1.5,hold=15),"Fabricio: entrar al llegar al 70% de retroceso, stop en el minimo del impulso, objetivo 1.5R, 15 dias")
rep(sim(valid&up&(ret_arr>=0.5)&(ret_arr<0.7),low5),"Retroceso 50-70%, sobre SMA200, stop 5 dias, 2R")
P("\n## D. Filtro semanal de tendencia (semana cierra sobre su media de 10 y de 40 semanas)")
w = pd.Series(C,idx).resample("W-FRI").last().dropna(); wr=w.pct_change().shift(-1)
for N in (10,40):
    ma=w.rolling(N).mean(); 
    for lab,c in ((f"sobre media {N}s",w>ma),(f"bajo media {N}s",w<ma)):
        x=wr[c].dropna(); P(f"- {lab}: n={len(x)}, NQ siguiente semana sube {(x>0).mean()*100:.1f}%, media {x.mean()*100:+.2f}%")
open("resultados-pruebas-swing.md","w",encoding="utf-8").write("\n".join(out))
