import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
pd.set_option("display.width",250); pd.set_option("display.max_rows",600)
df = carga("12-26")
t = df.index
s = sesion(t)
same = (s[1:]==s[:-1])
gap = pd.Series((t[1:]-t[:-1]).total_seconds()/60, index=t[1:])[same]
# RTH gaps: ambos extremos dentro de la ventana 9:30..16:00
m = pd.Series(t.hour*60+t.minute, index=t)
prev_m = m.shift(1)
rth_gap = gap[(prev_m.reindex(gap.index)>=9*60+30)&(m.reindex(gap.index)<=16*60)]
print("RTH gap dist por ano (cuenta de gaps>=k min)")
yr = rth_gap.index.year
for k in [2,3,5,10,30]:
    print(k, (rth_gap>=k).groupby(yr).sum().to_dict())
print("gaps ETH>=30 por ano", (gap>=30).groupby(gap.index.year).sum().to_dict())
big = gap[gap>=10]
big_rth = rth_gap[rth_gap>=5]
print(pd.DataFrame({"fin_gap":big_rth.index, "min":big_rth.values}).assign(inicio=lambda d:d.fin_gap-pd.to_timedelta(d["min"],unit="m")).to_string())
