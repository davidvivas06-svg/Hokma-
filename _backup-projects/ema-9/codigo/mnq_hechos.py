import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
pd.set_option("display.width",250)
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
df = carga("12-26"); t=df.index
i = t.get_indexer([pd.Timestamp("2025-12-24 09:16")])[0]; print("tras 2025-12-24 09:16:", t[i], t[i+1], t[i+2])
i = t.get_indexer([pd.Timestamp("2025-10-31 09:08")])[0]; print("tras 2025-10-31 09:08:", t[i+1])
i = t.get_indexer([pd.Timestamp("2020-10-23 05:49")])[0]; print("tras 2020-10-23 05:49:", t[i+1])
i = t.get_indexer([pd.Timestamp("2023-04-05 14:03")])[0]; print("tras 2023-04-05 14:03:", t[i+1])
i = t.get_indexer([pd.Timestamp("2022-11-06 19:00")])[0]; print("tras 2022-11-06 19:00:", t[i+1])
S = pd.read_pickle(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_S3.pkl")
print("sesiones total", len(S), "con RTH", (S.tipo!="sin_RTH").sum(), "hueco_RTH>=5 total", int(S.hueco_RTH.sum()), "en rango", int(S[S.index>="2020-03-02"].hueco_RTH.sum()))
print("hueco por ano", S[S.hueco_RTH].groupby(S[S.hueco_RTH].index.year).size().to_dict())
# cobertura ETH por ano
df["s"]=sesion(t); df["m"]=t.hour*60+t.minute; df=df[df.s<="2026-12-11"]
eth = df[~((df.m>=9*60+31)&(df.m<=16*60))]
ses_full = S[(S.tipo=="normal")]
n_eth = eth[eth.s.isin(ses_full.index)].groupby(eth[eth.s.isin(ses_full.index)].index.year if False else eth[eth.s.isin(ses_full.index)].s.dt.year).size()
n_ses = ses_full.groupby(ses_full.index.year).size()
print("barras ETH por sesion normal (max 990):", (n_eth/n_ses).round(0).to_dict())
big = pd.read_csv(OUT+r"\huecos-intradia.csv", sep=";", parse_dates=["fin","inicio","sesion"])
b30 = big[(big.min_entre_barras>=30)]
print("gaps>=30min:", len(b30), "desde 2020-03-02:", int((b30.sesion>='2020-03-02').sum()), "desde 2021:", b30[b30.sesion>='2021-01-01'][["inicio","fin","min_entre_barras"]].to_string())
