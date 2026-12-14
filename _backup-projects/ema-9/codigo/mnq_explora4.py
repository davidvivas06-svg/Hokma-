import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
df = carga("12-26")
df["s"] = sesion(df.index)
df["rth"] = rth_mask(df.index)
r = df[df.rth]
g = r.groupby("s").agg(n=("volume","size"), vol=("volume","sum"), medv=("volume","median"))
g["mes"] = g.index.to_period("M")
m = g.groupby("mes").agg(dias=("n","size"), n_med=("n","median"), n_min=("n","min"), vol_med_dia=("vol","median"), vol_min=("vol","min"), medv=("medv","median"))
print(m.to_string())
