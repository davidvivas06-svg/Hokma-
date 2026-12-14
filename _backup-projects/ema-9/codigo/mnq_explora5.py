import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
df = carga("12-26")
df["s"] = sesion(df.index); df["rth"] = rth_mask(df.index)
df["flat"] = (df.high==df.low)
df["mes"] = df.index.to_period("M")
# ventana de roll 8 dias previa a dic-2022: excluir de estadistica? no, solo ver
r = df[df.rth]
# minutos RTH esperados por mes: sesiones completas con 390
sess_ok = r.groupby("s").size()
x = r.groupby("mes").agg(barras=("volume","size"), flat=("flat","mean"), v_p10=("volume",lambda v: v.quantile(.1)), v_med=("volume","median"), v_le5=("volume",lambda v:(v<=5).mean()))
dias = r.groupby("mes")["s"].nunique()
x["cobertura_vs_390xdias"] = x.barras/(dias*390)
x["flat"]=x.flat.round(4); x["v_le5"]=x.v_le5.round(4); x["cobertura_vs_390xdias"]=x["cobertura_vs_390xdias"].round(4)
print(x.head(40).to_string())
print(x.tail(3).to_string())
# primeras sesiones
print(r.groupby("s").agg(n=("volume","size"),vol=("volume","sum")).head(12))
# ETH: primeras barras por mes: minutos con barra / minutos posibles en ETH fuera RTH
e = df[~df.rth]
print(e.groupby("mes").size().head(14).to_string())
