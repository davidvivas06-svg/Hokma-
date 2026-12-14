import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
for x,y in [("06-19","09-19"),("09-19","12-19"),("03-20","06-20")]:
    a=carga(x); b=carga(y)
    com=a.index.intersection(b.index)
    A=a.loc[com];B=b.loc[com]
    G=(B.close-A.close).round(4).mode().iloc[0]
    bad=(A.volume.values!=B.volume.values)|(~np.isclose((B.close-A.close).values,G))
    print(x,y,"mismatch pre-roll:",list(com[bad][:3]))
    print(pd.concat([A.loc[com[bad][:1]],B.loc[com[bad][:1]]]))
    so=a.index.difference(b.index)
    print("solo viejo:",list(so[:12]))
    if len(so): print(a.loc[so[:3]])
