# Auditoria de la serie MNQ 12-26 (solo lectura de export\). Genera tablas intermedias en resultados\backtest-ema\.
import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
from dateutil.easter import easter
import datetime as dt
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
pd.set_option("display.width",250); pd.set_option("display.max_rows",800)

df = carga("12-26")
t = df.index
df["s"] = sesion(t)
df["m"] = t.hour*60 + t.minute
df["rth"] = rth_mask(t)
ULT_COMPLETA = pd.Timestamp("2026-12-11")      # ultima sesion completa (la 2026-12-14 solo tiene 44 barras de la tarde del domingo)
assert df[df.s==pd.Timestamp("2026-12-14")].shape[0] == 44

# ---------- tabla por sesion ----------
g = df.groupby("s")
S = pd.DataFrame({"n_barras": g.size(), "primera": g.apply(lambda x: x.index[0]), "ultima": g.apply(lambda x: x.index[-1]),
                  "vol_total": g["volume"].sum()})
r = df[df.rth]
gr = r.groupby("s")
S["rth_n"] = gr.size().reindex(S.index).fillna(0).astype(int)
S["rth_vol"] = gr["volume"].sum().reindex(S.index).fillna(0).astype(int)
S["rth_primera"] = gr.apply(lambda x: x.index[0]).reindex(S.index)
S["rth_ultima"] = gr.apply(lambda x: x.index[-1]).reindex(S.index)
def max_run(x):
    mm = x["m"].values
    if len(mm) == 0: return 0
    runs = np.diff(mm) - 1
    ini = mm[0] - (9*60+31)
    return int(max(runs.max() if len(runs) else 0, ini))
S["rth_max_minutos_sin_barra"] = gr.apply(max_run).reindex(S.index).fillna(-1).astype(int)
# huecos ETH dentro de la sesion
tt = pd.Series(t, index=t)
dd = (tt.diff().dt.total_seconds()/60)
same = (df.s.values[1:] == df.s.values[:-1])
dd = dd.iloc[1:][same]
S["eth_max_gap_min"] = dd.groupby(df.s.iloc[1:][same]).max().reindex(S.index).fillna(0)
S["ult_hm"] = S["ultima"].dt.strftime("%H:%M"); S["prim_hm"] = S["primera"].dt.strftime("%H:%M")
S = S[S.index <= ULT_COMPLETA].copy()

# ---------- clasificacion ----------
def clasif(row):
    if row.rth_n == 0: return "sin_RTH"
    if row.ult_hm in ("13:00","13:15"): return "cierre_anticipado"
    if row.rth_ultima.hour*60+row.rth_ultima.minute < 15*60+59: return "truncada_RTH"
    return "normal"
S["tipo"] = S.apply(clasif, axis=1)
S["hueco_RTH"] = S.rth_max_minutos_sin_barra >= 10
# esperado de barras RTH en cierre anticipado
S["rth_esperadas"] = np.where(S.tipo=="cierre_anticipado", S.ult_hm.map(lambda h: int(h[:2])*60+int(h[3:])-(9*60+30)), 390)
S["rth_completas"] = (S.rth_n == S.rth_esperadas)
S.to_csv(OUT+r"\auditoria-sesiones.csv", sep=";", date_format="%Y-%m-%d %H:%M:%S")

print("sesiones con barras:", len(S), "primera", S.index[0].date(), "ultima", S.index[-1].date())
print(S.tipo.value_counts().to_dict())
print("hueco_RTH>=10min:"); print(S[S.hueco_RTH][["rth_n","rth_max_minutos_sin_barra","ult_hm","tipo"]])
print("RTH incompletas (rth_n != esperadas) no hueco, por ano:")
inc = S[(~S.rth_completas)&(S.tipo!="sin_RTH")]
print(inc.groupby(inc.index.year).size().to_dict())
print(inc[inc.index>="2020-03-01"][["rth_n","rth_esperadas","rth_max_minutos_sin_barra","tipo"]])
print("sin_RTH:"); print(S[S.tipo=="sin_RTH"][["n_barras","ult_hm"]])
print("truncadas:"); print(S[S.tipo=="truncada_RTH"][["n_barras","rth_n","ult_hm"]])
print("cierre anticipado: incompletos:"); ca = S[S.tipo=="cierre_anticipado"]; print(ca[~ca.rth_completas][["rth_n","rth_esperadas","ult_hm"]]); print(len(ca), ca.ult_hm.value_counts().to_dict())

# ---------- calendario: dias laborables sin barras ----------
idx = pd.bdate_range(S.index[0], ULT_COMPLETA)
falt = idx.difference(S.index)
def nombre(d):
    pasc = pd.Timestamp(easter(d.year)) - pd.Timedelta(days=2)
    if d.month==1 and d.day==1: return "1-ene"
    if d.month==12 and d.day==25: return "25-dic"
    if d == pasc: return "Viernes Santo"
    if d.month==12 and d.day==24 and d.weekday()==4: return "25-dic cae en sabado (observado)"
    if d.month==12 and d.day==26 and d.weekday()==0: return "25-dic cae en domingo (observado)"
    if d.month==1 and d.day==2 and d.weekday()==0: return "1-ene cae en domingo (observado)"
    if d.month==12 and d.day==26 and d.weekday()==1: return "?"
    return "sin regla de feriado: HUECO"
F = pd.DataFrame({"fecha":falt, "regla_feriado":[nombre(d) for d in falt]})
print("laborables sin ninguna barra:"); print(F.to_string())
F.to_csv(OUT+r"\sesiones-sin-barras.csv", sep=";", index=False, date_format="%Y-%m-%d")

# ---------- huecos intradia ----------
gp = pd.DataFrame({"fin": t[1:][same], "min_entre_barras": (dd.values)}, )
gp["inicio"] = gp.fin - pd.to_timedelta(gp.min_entre_barras, unit="m")
gp["sesion"] = sesion(pd.DatetimeIndex(gp.fin))
gp["en_RTH"] = (gp.inicio.dt.hour*60+gp.inicio.dt.minute >= 9*60+30) & (gp.fin.dt.hour*60+gp.fin.dt.minute <= 16*60) & (gp.inicio.dt.normalize()==gp.fin.dt.normalize())
big = gp[(gp.min_entre_barras>=30)|((gp.en_RTH)&(gp.min_entre_barras>=5))]
big = big[big.sesion<=ULT_COMPLETA]
big.to_csv(OUT+r"\huecos-intradia.csv", sep=";", index=False, date_format="%Y-%m-%d %H:%M:%S")
print("huecos >=30 min (ETH) o >=5 min en RTH desde 2020-03:"); print(big[big.sesion>="2020-03-01"].to_string())
print("gaps ETH>=30 por ano:", big[big.min_entre_barras>=30].groupby(big[big.min_entre_barras>=30].sesion.dt.year).size().to_dict())
S.to_pickle(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_S.pkl")
