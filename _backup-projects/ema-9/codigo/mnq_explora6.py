import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
df = carga("12-26")
t = df.index
df["s"] = sesion(t)
g = df.groupby("s")
S = pd.DataFrame({"n":g.size(),"first":g.apply(lambda x:x.index[0]),"last":g.apply(lambda x:x.index[-1])})
S["last_hm"] = S["last"].dt.strftime("%H:%M")
S["first_hm"] = S["first"].dt.strftime("%H:%M")
S["dow"] = S.index.dayofweek
print(S.last_hm.value_counts().head(15))
print(S[S.last_hm!="17:00"][["n","first_hm","last","dow"]].to_string())
print(S.dow.value_counts())
print("first_hm no 18:0x:", S[~S.first_hm.str.startswith("18:0")][["n","first","last"]].to_string())
