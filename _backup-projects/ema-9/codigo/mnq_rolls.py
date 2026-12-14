# Infiere rolls y comprueba redundancia entre archivos consecutivos (solo lectura de export\).
import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\roll-fechas.csv"
rows = []
sesrows = []
prev = carga(CONTRATOS[0])
cols = ["open","high","low","close"]
for k in range(len(CONTRATOS)-1):
    a, b = prev, carga(CONTRATOS[k+1])
    com = a.index.intersection(b.index)
    A = a.loc[com]; B = b.loc[com]
    d = (B["close"] - A["close"]).round(4)
    G = d.mode().iloc[0]
    ok = (A["volume"].values == B["volume"].values)
    for c in cols:
        ok &= np.isclose((B[c]-A[c]).values, G, atol=1e-6)
    ok = pd.Series(ok, index=com)
    # primer instante a partir del cual el desajuste es persistente: primer mismatch cuyo dia siguiente tiene <90% de coincidencia
    mm = ok[~ok].index
    R = None
    for t in mm:
        w = ok[t: t + pd.Timedelta(hours=24)]
        if (~w).mean() > 0.10:
            R = t; break
    S0 = sesion(pd.DatetimeIndex([R]))[0]; start = S0 - pd.Timedelta(hours=6)   # 18:00 de la tarde que abre la sesion del roll
    cut = start + pd.Timedelta(minutes=1)
    pre_mm = int((~ok[:start]).sum()); pre_n = int(len(ok[:start]))
    # volumen RTH por sesion del contrato viejo vs nuevo durante el solape (inicio de la sesion del roll hasta vencimiento viejo)
    def rthvol(df):
        x = df[rth_mask(df.index)]
        return x["volume"].groupby(sesion(x.index)).sum()
    va, vb = rthvol(a), rthvol(b)
    ov = va.index[(va.index >= S0)]
    vold = va.reindex(ov); vnew = vb.reindex(ov)
    ant = vb.index[vb.index < S0][-5:]
    # barras presentes en un solo archivo antes de R
    only_a = a.index.difference(b.index); only_b = b.index.difference(a.index)
    oa = int((only_a < start).sum()); ob = int((only_b < start).sum())
    for ss in ov:
        sesrows.append(dict(contrato_viejo=CONTRATOS[k], contrato_nuevo=CONTRATOS[k+1], sesion=ss, vol_rth_viejo=va.get(ss), vol_rth_nuevo=vb.get(ss)))
    rows.append(dict(contrato_viejo=CONTRATOS[k], contrato_nuevo=CONTRATOS[k+1],
        ultima_barra_viejo=a.index[-1], n_barras_viejo=len(a), n_barras_nuevo_hasta_vencimiento_viejo=int((b.index<=a.index[-1]).sum()),
        gap_roll_pts=G, primer_desajuste=R, inicio_sesion_roll=start, sesion_roll=S0, dias_calendario_roll_a_vencimiento=int((a.index[-1].normalize()-S0).days),
        vol_rth_viejo_1a_sesion_roll=float(vold.iloc[0]) if len(vold) else None, vol_rth_nuevo_1a_sesion_roll=float(vnew.iloc[0]) if len(vnew) else None,
        vol_rth_viejo_mediana_solape=float(vold.median()), vol_rth_nuevo_mediana_solape=float(vnew.median()), n_sesiones_solape=len(ov),
        vol_rth_continuo_mediana_5_sesiones_previas=float(vb.reindex(ant).median()),
        barras_comunes_antes_roll=pre_n, desajustes_antes_roll=pre_mm, barras_solo_viejo_antes_roll=oa, barras_solo_nuevo_antes_roll=ob,
        n_valores_distintos_diff_cierre=int(d.nunique()), diff_cierre_min=float(d.min()), diff_cierre_max=float(d.max())))
    print(rows[-1], flush=True)
    prev = b
pd.DataFrame(rows).to_csv(OUT, sep=";", index=False)
ses = pd.DataFrame(sesrows)
ses["ratio_nuevo_sobre_viejo"] = (ses.vol_rth_nuevo / ses.vol_rth_viejo).round(4)
ses["contrato_delgado"] = ses.ratio_nuevo_sobre_viejo < 0.5
ses.to_csv(OUT.replace("roll-fechas.csv","roll-sesiones-solape.csv"), sep=";", index=False)
