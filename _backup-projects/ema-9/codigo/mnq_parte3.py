# Parte 3: rango utilizable, split 70/30, medios dias, perfil de volumen, data-range.csv. Solo lectura de export\.
import sys, json; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
from mnq_carga import *
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
pd.set_option("display.width",250); pd.set_option("display.max_rows",800); pd.set_option("display.max_columns",40)
df = carga("12-26"); t = df.index
df["s"] = sesion(t); df["m"] = t.hour*60+t.minute; df["rth"] = rth_mask(t)
ULT = pd.Timestamp("2026-12-11")
INICIO_UTIL = pd.Timestamp("2020-03-02")     # primera sesion del primer mes que cumple el criterio de volumen (ver volumen-mensual.csv)
S = pd.read_csv(OUT+r"\auditoria-sesiones.csv", sep=";", index_col=0, parse_dates=[0,"primera","ultima","rth_primera","rth_ultima"])
S["hueco_RTH"] = S.rth_max_minutos_sin_barra >= 5
thin = pd.read_csv(OUT+r"\roll-sesiones-solape.csv", sep=";", parse_dates=["sesion"])
S["roll_delgado"] = S.index.isin(set(thin[thin.contrato_delgado].sesion))
dfc = df[df.s<=ULT]                                   # solo sesiones completas
sess_ini = S.index[S.index>=INICIO_UTIL][0]
t0 = S.loc[sess_ini,"primera"]; t1 = S.loc[ULT,"ultima"]
print("rango utilizable:", t0, "->", t1, "sesion inicial", sess_ini.date())

# ===== motivos de exclusion en el rango utilizable =====
def motivo(row):
    m = []
    if row.tipo=="sin_RTH": m.append("sin_RTH")
    if row.tipo=="truncada_RTH": m.append("truncada_RTH")
    if row.hueco_RTH: m.append(f"hueco_RTH_{int(row.rth_max_minutos_sin_barra)}min")
    return "+".join(m)
S["motivo_exclusion"] = S.apply(motivo, axis=1)
U = S[(S.index>=sess_ini)&(S.index<=ULT)]
excl = U[U.motivo_exclusion!=""]
cal = pd.read_csv(OUT+r"\sesiones-sin-barras.csv", sep=";", parse_dates=["fecha"])
cal_u = cal[cal.fecha>=sess_ini]
ex_rows = [dict(fecha=d.date(), motivo=r.motivo_exclusion, ultima_barra=str(r.ultima), barras_RTH=int(r.rth_n), max_min_sin_barra_RTH=int(r.rth_max_minutos_sin_barra)) for d,r in excl.iterrows()]
for _,r in cal_u.iterrows():
    ex_rows.append(dict(fecha=r.fecha.date(), motivo=("sin_barras_dia_laborable_HUECO" if "HUECO" in r.regla_feriado else "sin_barras_feriado:"+r.regla_feriado), ultima_barra="", barras_RTH=0, max_min_sin_barra_RTH=""))
EX = pd.DataFrame(ex_rows).sort_values("fecha"); EX.to_csv(OUT+r"\sesiones-excluidas.csv", sep=";", index=False)
print(EX.to_string())
print("roll delgado en rango:", S[(S.index>=sess_ini)&S.roll_delgado].index.strftime("%Y-%m-%d").tolist())

# ===== TF y split =====
res = {}; splitjson = {}; filas = []
elig_base = U[U.motivo_exclusion==""]
rng = dfc[(dfc.index>=t0)&(dfc.index<=t1)]
print("barras 1min rango:", len(rng))
for N in (1,2,5):
    keys = pd.DatetimeIndex(rng.index if N==1 else rng.index.ceil(f"{N}min")).unique()
    n_bars = len(keys); warm_end = keys[199]       # cierre de la barra numero 200: la senal puede salir desde la 201
    el = elig_base[[ (d + pd.Timedelta(hours=9, minutes=30)) >= warm_end for d in elig_base.index ]]
    n = len(el); n_is = int(np.floor(0.7*n + 0.5)); oos = el.index[n_is]
    el_alt = el[~el.roll_delgado]; n2 = len(el_alt); n_is2 = int(np.floor(0.7*n2+0.5)); oos2 = el_alt.index[n2 and n_is2]
    # sin calentamiento (referencia)
    n0 = len(elig_base); oos0 = elig_base.index[int(np.floor(0.7*n0+0.5))]
    res[N] = dict(n_barras_rango=n_bars, warm_end=warm_end, n_ses=n, n_is=n_is, n_oos=n-n_is, oos_start=oos, primera_ses=el.index[0], ultima_ses=el.index[-1], oos_alt=oos2, n_alt=n2, oos_sin_calentar=oos0, n0=n0)
    splitjson[str(N)] = {"oos_start": oos.strftime("%Y-%m-%d")}
    print(N, {k:(str(v.date()) if isinstance(v,pd.Timestamp) and k not in ("warm_end",) else v) for k,v in res[N].items()})
json.dump(splitjson, open(OUT+r"\split.json","w"), indent=2)
print(open(OUT+r"\split.json").read())
# IS/OOS: sesiones por segmento por ano (referencia)
el1 = elig_base
# ===== TF para todo el archivo (n_barras) =====
full = dfc
full_tf = {}
for N in (1,2,5):
    k = full.index if N==1 else full.index.ceil(f"{N}min")
    full_tf[N] = (k[0], k[-1], len(pd.DatetimeIndex(k).unique()))
print(full_tf)
pd.to_pickle(dict(res=res, full_tf=full_tf, sess_ini=sess_ini, t0=t0, t1=t1), r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_res3.pkl")
S.to_pickle(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_S3.pkl")
