import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
SYMS = {"NQ":"NQ=F","QQQ":"QQQ","VIX":"^VIX","DXY":"DX-Y.NYB","TNX":"^TNX","XLY":"XLY","XLP":"XLP","DAX":"^GDAXI","RUT":"^RUT","GOLD":"GC=F","SPX":"^GSPC"}
def get(sym):
    d = yf.download(sym, start="2010-01-01", interval="1d", auto_adjust=True, progress=False)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    return d
raw = {k:get(v) for k,v in SYMS.items()}
for k,d in raw.items(): print(k, len(d), d.index.min().date() if len(d) else None, d.index.max().date() if len(d) else None)
close = pd.DataFrame({k:d["Close"] for k,d in raw.items() if len(d)})
close = close.dropna(subset=["NQ"])
wk = close.resample("W-FRI").last().dropna(subset=["NQ"])
wk = wk[wk.index>="2012-01-01"]
ret = wk.pct_change()
tnxchg = wk["TNX"].diff()   # puntos de rendimiento
out=[]
def P(s=""): print(s); out.append(s)
def stat(x):
    x=x.dropna(); n=len(x)
    return n, x.mean()*100, (x>0).mean()*100, (x.mean()/x.std()*np.sqrt(n) if n>2 and x.std()>0 else np.nan)
nq_next = ret["NQ"].shift(-1)
base = stat(nq_next)
P(f"# Pruebas macro sobre NQ (semanal, {wk.index.min().date()} a {wk.index.max().date()}, {len(wk)} semanas)")
P(f"Base: semana siguiente de NQ sube {base[2]:.1f}% de las veces, media {base[1]:.2f}% (n={base[0]}).\n")
P("## 1. Correlacion de retornos semanales con NQ (misma semana y semana anterior de X contra NQ)")
for k in ["QQQ","SPX","RUT","DAX","VIX","DXY","GOLD","XLY","XLP"]:
    c0 = ret["NQ"].corr(ret[k]); c1 = nq_next.corr(ret[k])
    P(f"- {k}: misma semana {c0:+.2f} | X esta semana -> NQ la siguiente {c1:+.2f}")
c0 = ret["NQ"].corr(tnxchg); c1 = nq_next.corr(tnxchg)
P(f"- TNX (cambio de rendimiento 10 anos): misma semana {c0:+.2f} | -> NQ siguiente {c1:+.2f}")
P("\n## 2. XLY/XLP (ratio) como senal para la semana siguiente de NQ")
ratio = wk["XLY"]/wk["XLP"]
rchg = ratio.pct_change()
for name,cond in [("ratio sube esta semana",rchg>0),("ratio baja esta semana",rchg<0),
                  ("ratio sobre su media de 10 semanas",ratio>ratio.rolling(10).mean()),
                  ("ratio bajo su media de 10 semanas",ratio<ratio.rolling(10).mean()),
                  ("ratio sobre su media de 26 semanas",ratio>ratio.rolling(26).mean()),
                  ("ratio bajo su media de 26 semanas",ratio<ratio.rolling(26).mean())]:
    n,m,h,t = stat(nq_next[cond])
    P(f"- {name}: n={n}, NQ siguiente sube {h:.1f}%, media {m:+.2f}%, t={t:.1f}")
P("\n## 3. VIX: nivel y cambio contra NQ la semana siguiente")
for lo,hi in [(0,13),(13,16),(16,20),(20,25),(25,30),(30,100)]:
    c=(wk["VIX"]>=lo)&(wk["VIX"]<hi); n,m,h,t=stat(nq_next[c]); P(f"- VIX {lo}-{hi}: n={n}, NQ siguiente sube {h:.1f}%, media {m:+.2f}%")
for name,cond in [("VIX sube >10% en la semana",wk["VIX"].pct_change()>0.10),("VIX baja >10% en la semana",wk["VIX"].pct_change()<-0.10)]:
    n,m,h,t=stat(nq_next[cond]); P(f"- {name}: n={n}, NQ siguiente sube {h:.1f}%, media {m:+.2f}%")
P("\n## 4. Dolar (DXY) y rendimiento 10 anos (TNX)")
for name,cond in [("DXY sube esta semana",ret["DXY"]>0),("DXY baja esta semana",ret["DXY"]<0),
                  ("TNX sube >0.15 pts en la semana",tnxchg>0.15),("TNX baja >0.15 pts en la semana",tnxchg<-0.15)]:
    n,m,h,t=stat(nq_next[cond]); n0,m0,h0,t0=stat(ret["NQ"][cond]); P(f"- {name}: misma semana NQ sube {h0:.1f}% (media {m0:+.2f}%) | semana siguiente sube {h:.1f}% (media {m:+.2f}%), n={n}")
P("\n## 5. Lider-rezago: DAX y Russell contra NQ (retorno semanal de X, NQ la semana siguiente)")
for k in ["DAX","RUT"]:
    for name,cond in [(f"{k} sube",ret[k]>0),(f"{k} baja",ret[k]<0)]:
        n,m,h,t=stat(nq_next[cond]); P(f"- {name}: n={n}, NQ siguiente sube {h:.1f}%, media {m:+.2f}%")
P("\n## 6. Color de la semana (filtro de Yose y Fabricio)")
for name,cond in [("semana de NQ roja",ret["NQ"]<0),("semana de NQ verde",ret["NQ"]>0),
                  ("2 semanas rojas seguidas",(ret["NQ"]<0)&(ret["NQ"].shift(1)<0)),
                  ("3 semanas verdes seguidas",(ret["NQ"]>0)&(ret["NQ"].shift(1)>0)&(ret["NQ"].shift(2)>0)),
                  ("5 o mas semanas verdes seguidas",(ret["NQ"]>0).rolling(5).sum()==5)]:
    n,m,h,t=stat(nq_next[cond]); P(f"- {name}: n={n}, NQ siguiente sube {h:.1f}%, media {m:+.2f}%")
P("\n## 7. Estacionalidad mensual de NQ (retorno medio mensual, 2012+)")
mo = close["NQ"].resample("ME").last().pct_change().dropna(); mo = mo[mo.index>="2012-01-01"]
g = mo.groupby(mo.index.month)
for m_,s in g: P(f"- mes {m_:02d}: n={len(s)}, media {s.mean()*100:+.2f}%, sube {(s>0).mean()*100:.0f}%")
a = mo[mo.index.month.isin([11,12,1,2,3,4])]; b = mo[mo.index.month.isin([5,6,7,8,9,10])]
P(f"- Nov-Abr: media {a.mean()*100:+.2f}% (n={len(a)}) | May-Oct: media {b.mean()*100:+.2f}% (n={len(b)})")
P("\n## 8. Dia de la semana (NQ diario, 2012+)")
dly = close["NQ"].pct_change().dropna(); dly = dly[dly.index>="2012-01-01"]
for d,s in dly.groupby(dly.index.dayofweek): P(f"- {['lun','mar','mie','jue','vie'][d]}: media {s.mean()*100:+.3f}%, sube {(s>0).mean()*100:.1f}% (n={len(s)})")
nqd = raw["NQ"][raw["NQ"].index>="2012-01-01"]
wkgrp = nqd.groupby(pd.Grouper(freq="W-FRI"))
hi = wkgrp["High"].apply(lambda s: s.idxmax().dayofweek if len(s)>=4 else np.nan).dropna()
lo = wkgrp["Low"].apply(lambda s: s.idxmin().dayofweek if len(s)>=4 else np.nan).dropna()
P("- Dia del maximo de la semana: " + ", ".join(f"{['lun','mar','mie','jue','vie'][int(d)]} {c/len(hi)*100:.0f}%" for d,c in hi.value_counts().sort_index().items()))
P("- Dia del minimo de la semana: " + ", ".join(f"{['lun','mar','mie','jue','vie'][int(d)]} {c/len(lo)*100:.0f}%" for d,c in lo.value_counts().sort_index().items()))
P("\n## Estado actual (ultimo dato)")
last = wk.iloc[-1]; P(f"- semana al {wk.index[-1].date()}: NQ {last['NQ']:.0f}, VIX {last['VIX']:.1f}, DXY {last['DXY']:.1f}, TNX {last['TNX']:.2f}, XLY/XLP {ratio.iloc[-1]:.3f} (media 10s {ratio.rolling(10).mean().iloc[-1]:.3f}, media 26s {ratio.rolling(26).mean().iloc[-1]:.3f})")
open("resultados-pruebas-macro.md","w",encoding="utf-8").write("\n".join(out))
