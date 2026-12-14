import pandas as pd, numpy as np, sys
base = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\export\\"
df = pd.read_csv(base+"MNQ_12-26.csv", sep=";", dtype={"open":"float64","high":"float64","low":"float64","close":"float64","volume":"int64"})
df["t"] = pd.to_datetime(df["ny_time_close"])
print(len(df), df.t.is_monotonic_increasing, df.t.duplicated().sum())
print("dups", df.t.duplicated().sum())
print(df.isna().sum().to_dict())
# fuera de orden / duplicados
d = df.t.diff()
print("retrocesos", (d<=pd.Timedelta(0)).sum())
# hora del dia: distribucion de minutos de cierre por hora
h = df.t.dt.hour
print(h.value_counts().sort_index().to_dict())
# barras en 17:01-18:00 (pausa)
m = df.t.dt.hour*60+df.t.dt.minute
print("barras con cierre en 17:01..18:00:", ((m>17*60)&(m<=18*60)).sum())
print("barras con cierre 17:00:", (m==17*60).sum(), " 18:00:", (m==18*60).sum(), " 18:01:", (m==18*60+1).sum())
# OHLC invalido
bad = (df.high<df[["open","close","low"]].max(axis=1))|(df.low>df[["open","close","high"]].min(axis=1))
print("ohlc inconsistente", bad.sum())
print("vol0", (df.volume==0).sum(), "nonpos price", (df[["open","high","low","close"]]<=0).any(axis=1).sum())
