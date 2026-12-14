# Parte 4: sensibilidad del split, medios dias, perfil de volumen. Solo lectura de export\.
import sys, json; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
pd.set_option("display.width",250); pd.set_option("display.max_rows",800); pd.set_option("display.max_columns",40)
df = carga("12-26"); t = df.index
df["s"] = sesion(t); df["m"] = t.hour*60+t.minute; df["rth"] = rth_mask(t)
ULT = pd.Timestamp("2026-12-11")
S = pd.read_pickle(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_S3.pkl")
dfc = df[df.s<=ULT]

# ===== sensibilidad del split =====
def split_para(inicio, excl_huecos=True, excl_delgado=False, N=1):
    si = S.index[S.index>=pd.Timestamp(inicio)][0]
    t0 = S.loc[si,"primera"]
    rng = dfc.index[(dfc.index>=t0)]
    keys = pd.DatetimeIndex(rng if N==1 else rng.ceil(f"{N}min")).unique()
    we = keys[199]
    U = S[(S.index>=si)&(S.index<=ULT)]
    ok = (U.tipo!="sin_RTH")&(U.tipo!="truncada_RTH")
    if excl_huecos: ok &= ~U.hueco_RTH
    if excl_delgado: ok &= ~U.roll_delgado
    el = U[ok]; el = el[[(d+pd.Timedelta(hours=9,minutes=30))>=we for d in el.index]]
    n = len(el); k = int(np.floor(0.7*n+0.5))
    return n, k, str(el.index[k].date()), str(el.index[0].date())
sens = []
for etiqueta, kw in [("PRINCIPAL: inicio 2020-03-02", dict(inicio="2020-03-02")),
                     ("sin excluir dias con hueco RTH", dict(inicio="2020-03-02", excl_huecos=False)),
                     ("excluyendo tambien sesiones de roll con contrato delgado", dict(inicio="2020-03-02", excl_delgado=True)),
                     ("inicio 2019-05-06 (toda la serie)", dict(inicio="2019-05-06")),
                     ("inicio 2020-01-02 (umbral 200-300)", dict(inicio="2020-01-02")),
                     ("inicio 2020-07-01 (umbral 700-800)", dict(inicio="2020-07-01")),
                     ("inicio 2021-07-01 (umbral 1000)", dict(inicio="2021-07-01"))]:
    row = dict(escenario=etiqueta)
    for N in (1,2,5):
        n,k,oos,pri = split_para(**kw, N=N)
        row[f"tf{N}_n_sesiones"] = n; row[f"tf{N}_n_IS"] = k; row[f"tf{N}_oos_start"] = oos
    row["primera_sesion_tf1"] = pri
    sens.append(row)
SENS = pd.DataFrame(sens); print(SENS.to_string()); SENS.to_csv(OUT+r"\split-sensibilidad.csv", sep=";", index=False)

# ===== medios dias =====
ca = S[S.tipo=="cierre_anticipado"].copy()
def nombre_fecha(d):
    wd = d.weekday()
    if d.month==1 and wd==0 and 15<=d.day<=21: return "tercer lunes de enero (MLK)"
    if d.month==2 and wd==0 and 15<=d.day<=21: return "tercer lunes de febrero (Presidents)"
    if d.month==5 and wd==0 and d.day>=25: return "ultimo lunes de mayo (Memorial)"
    if d.month==6 and d.day==19: return "19-jun (Juneteenth)"
    if d.month==7 and d.day==4: return "4-jul"
    if d.month==7 and d.day==3: return "3-jul"
    if d.month==9 and wd==0 and d.day<=7: return "primer lunes de septiembre (Labor)"
    if d.month==11 and wd==3 and 22<=d.day<=28: return "Thanksgiving (4to jueves de nov)"
    if d.month==11 and wd==4 and 23<=d.day<=29: return "dia despues de Thanksgiving"
    if d.month==12 and d.day==24: return "24-dic"
    if d.month==7 and d.day==5 and wd==0: return "4-jul cae en domingo (observado)"
    if d.month==6 and d.day==20 and wd==0: return "Juneteenth cae en domingo (observado)"
    return "SIN REGLA"
ca["regla_calendario"] = [nombre_fecha(d) for d in ca.index]
ca["cierre_ultima_barra"] = ca.ult_hm
ca["en_rango_prueba"] = ca.index>=pd.Timestamp("2020-03-02")
ca["rth_completa"] = ca.rth_completas
out = ca.reset_index().rename(columns={"s":"fecha"})[["fecha","cierre_ultima_barra","regla_calendario","rth_n","rth_esperadas","rth_completa","en_rango_prueba"]]
out["fecha"] = out.fecha.dt.strftime("%Y-%m-%d"); out["dia_semana"] = pd.to_datetime(out.fecha).dt.day_name()
out.to_csv(OUT+r"\early-close-days.csv", sep=";", index=False)
print(out.regla_calendario.value_counts().to_dict()); print(out[out.regla_calendario=="SIN REGLA"])
print(out[~out.rth_completa])
print("por ano:", pd.to_datetime(out.fecha).dt.year.value_counts().sort_index().to_dict(), "cierre:", out.cierre_ultima_barra.value_counts().to_dict())
cs = "private static readonly HashSet<DateTime> EarlyCloseDays = new HashSet<DateTime> {\n" + ",\n".join(
    "    new DateTime(%d, %d, %d)" % (d.year,d.month,d.day) for d in pd.to_datetime(out.fecha)) + "\n};\n"
open(OUT+r"\early-close-days-lista.cs.txt","w").write("// Medios dias detectados en MNQ 12-26 (ultima barra a las 13:00 o 13:15 NY), 2019-05-06 a 2026-12-11. Fuente: early-close-days.csv\n"+cs)

# ===== perfil de volumen =====
dias_ok = S[(S.tipo=="normal")&(~S.hueco_RTH)&(~S.roll_delgado)&(S.index<=ULT)]
print("dias del perfil:", len(dias_ok))
motiv = pd.DataFrame({"normal_total":S[(S.tipo=="normal")].groupby(S[(S.tipo=="normal")].index.year).size(),
    "cierre_anticipado":S[S.tipo=="cierre_anticipado"].groupby(S[S.tipo=="cierre_anticipado"].index.year).size(),
    "sin_RTH_o_truncada":S[S.tipo.isin(["sin_RTH","truncada_RTH"])].groupby(S[S.tipo.isin(["sin_RTH","truncada_RTH"])].index.year).size(),
    "hueco_RTH_5min_(tipo normal)":S[(S.tipo=="normal")&S.hueco_RTH].groupby(S[(S.tipo=="normal")&S.hueco_RTH].index.year).size(),
    "roll_delgado_(normal, sin hueco)":S[(S.tipo=="normal")&(~S.hueco_RTH)&S.roll_delgado].groupby(S[(S.tipo=="normal")&(~S.hueco_RTH)&S.roll_delgado].index.year).size(),
    "dias_perfil":dias_ok.groupby(dias_ok.index.year).size()}).fillna(0).astype(int)
print(motiv)
motiv.to_csv(OUT+r"\volumen-por-hora-dias.csv", sep=";")
r = dfc[dfc.rth & dfc.s.isin(dias_ok.index)].copy()
# matriz dia x minuto (indice 0 = barra con cierre 09:31)
A = r.groupby(["s","m"])["volume"].sum().unstack(fill_value=0).reindex(columns=range(571,961), fill_value=0)
print("matriz", A.shape)
def etiqueta(m0, m1): return f"{m0//60:02d}:{m0%60:02d}-{m1//60:02d}:{m1%60:02d}"
slots30 = [(a, a+30) for a in range(9*60+30, 16*60, 30)]
hours = [(9*60+30, 10*60)] + [(h*60, h*60+60) for h in range(10,16)]
def suma(Asub, a, b):   # barras con cierre en (a, b] -> columnas m = a+1..b
    return Asub.loc[:, a+1:b].sum(axis=1)
def perfil(Asub, tramos):
    tot = Asub.sum(axis=1)
    rows = []; cum = 0.0
    sumall = tot.sum()
    for a,b in tramos:
        v = suma(Asub, a, b)
        pct = v.sum()/sumall*100; cum += pct
        rows.append(dict(tramo=etiqueta(a,b), n_dias=len(Asub), vol_medio_dia=round(v.mean(),1), vol_mediana_dia=round(v.median(),1), pct_sesion=round(pct,2), pct_acum=round(cum,2),
                         vol_medio_por_minuto=round(v.mean()/(b-a),1)))
    return pd.DataFrame(rows)
periodos = {}
for y in range(2019, 2027): periodos[str(y)] = A[A.index.year==y]
periodos["util_2020-03-02_a_2026-12-11"] = A[A.index>=pd.Timestamp("2020-03-02")]
periodos["todo_2019-05-06_a_2026-12-11"] = A
filas = []; resum = []
for nom, Asub in periodos.items():
    if len(Asub)==0: continue
    for gran, tr in (("30min", slots30), ("hora", hours)):
        P = perfil(Asub, tr); P.insert(0,"granularidad",gran); P.insert(0,"periodo",nom); filas.append(P)
    tot = Asub.sum(axis=1)
    agg_cum = Asub.sum(axis=0).cumsum()/Asub.values.sum()
    m80 = int(agg_cum[agg_cum>=0.8].index[0])
    daily_cum = Asub.cumsum(axis=1).div(tot, axis=0)
    m80d = daily_cum.apply(lambda row: int(row.index[(row.values>=0.8).argmax()]), axis=1)
    f = lambda m: f"{int(m)//60:02d}:{int(m)%60:02d}"
    def pct_hasta(m): return round(Asub.loc[:, 571:m].sum().sum()/Asub.values.sum()*100,2)
    def pct_ent(a,b): return round(suma(Asub,a,b).sum()/Asub.values.sum()*100,2)
    resum.append(dict(periodo=nom, n_dias=len(Asub), vol_medio_sesion=round(tot.mean()), vol_mediana_sesion=round(tot.median()),
        hora_80pct_perfil_agregado=f(m80), hora_80pct_mediana_diaria=f(m80d.median()), hora_80pct_p25_diaria=f(m80d.quantile(.25)), hora_80pct_p75_diaria=f(m80d.quantile(.75)),
        pct_hasta_1130=pct_hasta(11*60+30), pct_hasta_1330=pct_hasta(13*60+30), pct_hasta_1430=pct_hasta(14*60+30), pct_hasta_1500=pct_hasta(15*60),
        pct_1330_a_1500=pct_ent(13*60+30,15*60), pct_1430_a_1500=pct_ent(14*60+30,15*60), pct_1500_a_1600=pct_ent(15*60,16*60),
        pct_1300_a_1330=pct_ent(13*60,13*60+30), pct_1400_a_1430=pct_ent(14*60,14*60+30),
        pct_9h30_a_10h30=pct_ent(9*60+30,10*60+30), pct_primera_media_hora=pct_ent(9*60+30,10*60)))
VP = pd.concat(filas, ignore_index=True); VP.to_csv(OUT+r"\volumen-por-hora.csv", sep=";", index=False)
RS = pd.DataFrame(resum); RS.to_csv(OUT+r"\volumen-por-hora-resumen.csv", sep=";", index=False)
print(RS.T.to_string())
u = VP[(VP.periodo=="util_2020-03-02_a_2026-12-11")]
print(u.to_string())
# por ano, 30 min, pct_sesion
piv = VP[VP.granularidad=="30min"].pivot(index="tramo", columns="periodo", values="pct_sesion"); print(piv.to_string())
