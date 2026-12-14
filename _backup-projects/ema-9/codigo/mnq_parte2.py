# Parte 2: zona horaria, volumen mensual, rango utilizable, split, perfil de volumen, medios dias. Solo lectura de export\.
import sys, json; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
pd.set_option("display.width",250); pd.set_option("display.max_rows",800); pd.set_option("display.max_columns",40)
df = carga("12-26"); t = df.index
df["s"] = sesion(t); df["m"] = t.hour*60+t.minute; df["rth"] = rth_mask(t)
ULT = pd.Timestamp("2026-12-11")
S = pd.read_csv(OUT+r"\auditoria-sesiones.csv", sep=";", index_col=0, parse_dates=[0,"primera","ultima","rth_primera","rth_ultima"])
S["hueco_RTH"] = S.rth_max_minutos_sin_barra >= 5
thin = pd.read_csv(OUT+r"\roll-sesiones-solape.csv", sep=";", parse_dates=["sesion"])
thin_set = set(thin[thin.contrato_delgado].sesion)
S["roll_delgado"] = S.index.isin(thin_set)
r_all = df[df.rth & (df.s<=ULT)]

# ===== 1. ZONA HORARIA =====
fechas = pd.DatetimeIndex(S.index)
is_dst = pd.Series([bool(pd.Timestamp(d + pd.Timedelta(hours=12)).tz_localize("America/New_York").dst()) for d in fechas], index=fechas)
S["dst"] = is_dst
tz_rows = []
for yr in range(2019, 2027):
    for dst in (False, True):
        ses = S[(S.index.year==yr)&(S.dst==dst)&(S.tipo=="normal")&(~S.hueco_RTH)].index
        x = df[df.s.isin(ses)]
        if len(ses)==0: continue
        v = x.groupby("m")["volume"].mean()
        win = v[(v.index>=9*60)&(v.index<=10*60)]
        pico = win.idxmax()
        tz_rows.append(dict(ano=yr, regimen="EDT (verano)" if dst else "EST (invierno)", sesiones=len(ses), minuto_pico_9a10=f"{pico//60:02d}:{pico%60:02d}",
            vol_0930=round(v.get(9*60+30,np.nan)), vol_0931=round(v.get(9*60+31,np.nan)), vol_0932=round(v.get(9*60+32,np.nan)),
            vol_1600=round(v.get(16*60,np.nan)), vol_1601=round(df[(df.s.isin(ses))&(df.m==16*60+1)]["volume"].mean())))
TZ = pd.DataFrame(tz_rows); print(TZ.to_string()); TZ.to_csv(OUT+r"\prueba-zona-horaria.csv", sep=";", index=False)
# cambios de hora: casos concretos
casos = []
for yr in range(2019, 2027):
    d = pd.date_range(f"{yr}-03-08", f"{yr}-03-14")
    sp = d[d.day_of_week==6][0]
    d2 = pd.date_range(f"{yr}-11-01", f"{yr}-11-07"); fb = d2[d2.day_of_week==6][0]
    for nombre, dom in (("primavera (adelanto)", sp), ("otono (atraso)", fb)):
        lun = dom + pd.Timedelta(days=1); vie = dom - pd.Timedelta(days=2)
        if lun > ULT or not (df.s==lun).any(): continue
        b = df[df.s==lun]
        casos.append(dict(cambio=nombre, domingo=dom.date(), ult_barra_viernes=str(df[df.s==vie].index[-1]) if (df.s==vie).any() else "sin datos",
            primera_barra_domingo=str(b.index[0]), vol_lun_0930=int(b[b.m==9*60+30].volume.sum()), vol_lun_0931=int(b[b.m==9*60+31].volume.sum()), vol_lun_0932=int(b[b.m==9*60+32].volume.sum()),
            barras_en_pausa_17a18=int(((b.m>17*60)&(b.m<18*60)).sum())))
C = pd.DataFrame(casos); print(C.to_string()); C.to_csv(OUT+r"\prueba-cambio-de-hora.csv", sep=";", index=False)
print("Barras con cierre en 17:01..17:59 o 18:00 (pausa) en toda la serie:", int(((df.m>17*60)&(df.m<=18*60)).sum()))
dom = S[(S.index.day_of_week==0)]
print("lunes: primera barra desde 18:01..18:59 del domingo:", int((dom.prim_hm.str.startswith("18:")).sum()), "de", len(dom), "; resto:", dom[~dom.prim_hm.str.startswith("18:")][["prim_hm"]].T.to_dict())

# ===== 2. VOLUMEN MENSUAL y rango utilizable =====
rt = r_all.copy(); rt["mes"] = rt.index.to_period("M")
rt["plana"] = rt.high==rt.low
M = rt.groupby("mes").agg(barras_RTH=("volume","size"), vol_mediana_barra=("volume","median"), vol_p10_barra=("volume",lambda v:v.quantile(.1)),
                          pct_barras_planas=("plana","mean"), pct_barras_vol_le5=("volume",lambda v:(v<=5).mean()))
dia = rt.groupby(["mes","s"])["volume"].sum()
M["sesiones_RTH"] = dia.groupby("mes").size(); M["vol_mediana_dia_RTH"] = dia.groupby("mes").median(); M["vol_total_RTH"] = dia.groupby("mes").sum()
ses_mes = S.copy(); ses_mes["mes"] = ses_mes.index.to_period("M")
exp = ses_mes.groupby("mes").apply(lambda x: int(x.rth_esperadas.where(x.tipo!="sin_RTH",0).sum()))
M["cobertura_RTH_pct"] = (M.barras_RTH/exp.reindex(M.index)*100).round(2)
M["pct_barras_planas"] = (M.pct_barras_planas*100).round(3); M["pct_barras_vol_le5"] = (M.pct_barras_vol_le5*100).round(3)
M = M[["sesiones_RTH","barras_RTH","cobertura_RTH_pct","vol_mediana_barra","vol_p10_barra","pct_barras_planas","pct_barras_vol_le5","vol_mediana_dia_RTH","vol_total_RTH"]]
M.to_csv(OUT+r"\volumen-mensual.csv", sep=";", date_format="%Y-%m")
print(M.head(14).to_string())
sens = []
for thr in (100,200,300,400,500,600,700,800,1000):
    ok = (M.vol_mediana_barra >= thr)
    # primer mes tal que todos los meses siguientes cumplen (excluyendo diciembre-2026 parcial: tambien cumple)
    first = None
    for i in range(len(M)):
        if ok.iloc[i:].all(): first = str(M.index[i]); break
    sens.append((thr, first))
print("umbral de mediana de volumen por barra de 1 min en RTH -> primer mes desde el que todos los meses cumplen:", sens)
okp = (M.vol_p10_barra >= 150)
print("p10>=150 desde:", [str(M.index[i]) for i in range(len(M)) if okp.iloc[i:].all()][:1])
print("Meses 2020-03 en adelante: min mediana barra", M.loc["2020-03":].vol_mediana_barra.min(), "min p10", M.loc["2020-03":].vol_p10_barra.min(), "max %planas", M.loc["2020-03":].pct_barras_planas.max(), "max %vol<=5", M.loc["2020-03":].pct_barras_vol_le5.max(), "min cobertura", M.loc["2020-03":].cobertura_RTH_pct.min())
print("Meses 2019-05..2020-02: mediana barra", M.loc[:"2020-02"].vol_mediana_barra.min(), "-", M.loc[:"2020-02"].vol_mediana_barra.max(), "p10", M.loc[:"2020-02"].vol_p10_barra.min(), "-", M.loc[:"2020-02"].vol_p10_barra.max(), "%planas max", M.loc[:"2020-02"].pct_barras_planas.max())
S.to_pickle(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_S2.pkl")
