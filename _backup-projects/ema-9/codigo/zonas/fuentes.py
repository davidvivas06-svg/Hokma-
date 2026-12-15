"""Las seis fuentes de zona (tarea 225, spec R8, R9, R9a, seccion 6): PD, PW, ON, S60, S4H y ACUM.

Aqui solo se DETECTAN las zonas (lo que existe, su franja y cuando nacio). Toques, llegadas, rota y vida estan en toques.py.
Regla de oro: una zona solo existe desde su hora de nacimiento (`nace`, minutos NY como en cargador.am) y se calcula con
barras ya cerradas. Todo valor numerico sale de parametros_zonas_patron.json (dict P); nada fijo aqui.

Cada zona es un dict con: fuente, lo, hi (franja), nace (am), nace_dia (sesion), vida (sesiones), tope_dia (opcional),
desc, y para ACUM: lado, base_ini, base_fin, n_base, vol_ratio, atr. Los niveles no traen `lado` (lo da la llegada)."""
import math

import numpy as np

from . import cargador as cg
from . import indicadores as ind
from . import parametros as par


def roll_entre(cal, a_dia, b_dia):
    """True si hay una fecha de roll r con a_dia < r <= b_dia (R5: el roll ocurre en la apertura de la sesion r)."""
    pos = int(np.searchsorted(cal.rolls, a_dia, side="right"))
    return pos < len(cal.rolls) and int(cal.rolls[pos]) <= b_dia


def _pos_util(cal, dia):
    """posicion (idx_util) de una sesion utilizable, -1 si no lo es."""
    u = cal.dias_utilizables
    p = int(np.searchsorted(u, dia))
    return p if p < len(u) and int(u[p]) == int(dia) else -1


def _fundir(items, merge_pts):
    """R9: niveles de la misma fuente y mismo nacimiento a <= merge_pts uno de otro se funden en uno (promedio)."""
    items = sorted(items, key=lambda x: x[0])
    grupos = []
    for px, d in items:
        if grupos and px - grupos[-1][-1][0] <= merge_pts:
            grupos[-1].append((px, d))
        else:
            grupos.append([(px, d)])
    return [(sum(p for p, _ in g) / len(g), " + ".join(d for _, d in g), len(g)) for g in grupos]


# ------------------------------------------------------------------ PD, PW, ON
def niveles_dia(base, cont):
    """PD, PW y ON. Nacen a las 9:30 NY del dia D (R9). `cont` = contadores de descartes."""
    P, cal, df = base.P, base.cal, base.df1
    ses = df["sesion"].to_numpy()
    tod = cg.tod(df["cierre"].to_numpy())
    h = df["h"].to_numpy(); l = df["l"].to_numpy()
    open_min = par.hhmm(P["SESSION_OPEN_NY"])
    rth = (tod >= open_min + 1) & (tod <= par.hhmm(P["RTH_END_NY"]))
    on = (tod >= par.hhmm(P["ON_START_NY"])) | (tod <= open_min)
    dias, ini = np.unique(ses, return_index=True)
    rth_h = np.maximum.reduceat(np.where(rth, h, -np.inf), ini)
    rth_l = np.minimum.reduceat(np.where(rth, l, np.inf), ini)
    on_h = np.maximum.reduceat(np.where(on, h, -np.inf), ini)
    on_l = np.minimum.reduceat(np.where(on, l, np.inf), ini)
    pos = {int(d): i for i, d in enumerate(dias)}
    band = float(P["ZN_BAND_PTS"]); merge = float(P["ZN_MERGE_PTS"]); vida = P["ZN_LIFE_SES"]
    U = cal.dias_utilizables
    out = []

    def nueva(fuente, items, nace_dia, vida_f, tope=None):
        for px, d, n in _fundir(items, merge):
            if n > 1:
                cont[fuente + "_fundidos"] = cont.get(fuente + "_fundidos", 0) + 1
            out.append({"fuente": fuente, "lo": px - band, "hi": px + band, "nivel": px,
                        "nace": int(nace_dia) * 1440 + open_min, "nace_dia": int(nace_dia),
                        "vida": int(vida_f[fuente] if isinstance(vida_f, dict) else vida_f), "tope_dia": tope, "desc": d})

    # PD y ON: una vez por sesion utilizable
    for k, D in enumerate(U):
        D = int(D)
        i = pos[D]
        if on_h[i] > -np.inf:
            nueva("ON", [(float(on_h[i]), "max noche"), (float(on_l[i]), "min noche")], D, vida)
        if k == 0:
            continue
        Pv = int(U[k - 1])
        j = pos[Pv]
        if rth_h[j] == -np.inf:
            cont["PD_sin_datos"] = cont.get("PD_sin_datos", 0) + 1
            continue
        if roll_entre(cal, Pv, D):
            cont["PD_descartado_roll"] = cont.get("PD_descartado_roll", 0) + 1
            continue
        nueva("PD", [(float(rth_h[j]), "max RTH " + cg.dia_str(Pv)), (float(rth_l[j]), "min RTH " + cg.dia_str(Pv))], D, vida)

    # PW: una vez por semana (primer dia utilizable de la semana en curso, vigente toda la semana)
    sem = (U + 3) // 7                      # 1970-01-01 fue jueves: lunes = 0 en (dia+3)%7
    for w in np.unique(sem):
        en_w = U[sem == w]
        prev = U[sem == w - 1]
        if len(prev) == 0:
            cont["PW_sin_semana_previa"] = cont.get("PW_sin_semana_previa", 0) + 1
            continue
        ii = [pos[int(d)] for d in prev]
        hi_ = max(rth_h[i] for i in ii); lo_ = min(rth_l[i] for i in ii)
        if hi_ == -np.inf:
            continue
        D = int(en_w[0])
        if roll_entre(cal, int(prev[0]), D):
            cont["PW_descartado_roll"] = cont.get("PW_descartado_roll", 0) + 1
            continue
        d0, d1 = cg.dia_str(prev[0]), cg.dia_str(prev[-1])
        nueva("PW", [(float(hi_), "max RTH sem %s a %s" % (d0, d1)), (float(lo_), "min RTH sem %s a %s" % (d0, d1))],
              D, vida, tope=int(en_w[-1]))
    return out


# ------------------------------------------------------------------ S60 y S4H
def swings_zonas(base, tf, fuente, cont, control_futuro=False):
    """Niveles de swing high/low fuerza S estricto sobre barras de `tf` min. Nace al cierre de la barra k+S (cierre
    conocido: t_known). `control_futuro` = CONTROL NEGATIVO: nace en k (mira S barras al futuro). Solo para pruebas."""
    P, cal = base.P, base.cal
    b = base.barras(tf)
    S = int(P["SWING_STRENGTH"])
    h = b["h"].to_numpy(); l = b["l"].to_numpy()
    tk = b["t_known"].to_numpy(); sbar = b["sesion"].to_numpy()
    sh, sl = ind._marcas_swing(h, l, S)
    band = float(P["ZN_BAND_PTS"]); vida = int(P["ZN_LIFE_SES"][fuente])
    out = []
    for marca, px, nom in ((sh, h, "swing high"), (sl, l, "swing low")):
        for k in np.flatnonzero(marca):
            k = int(k)
            nace = int(tk[k] if control_futuro else tk[k + S])
            nd = int(cg.sesion_de(nace))
            if _pos_util(cal, nd) < 0:
                cont[fuente + "_nace_sesion_no_utilizable"] = cont.get(fuente + "_nace_sesion_no_utilizable", 0) + 1
                continue
            if roll_entre(cal, int(sbar[k - S]), int(sbar[k + S])):
                cont[fuente + "_descartado_roll"] = cont.get(fuente + "_descartado_roll", 0) + 1
                continue
            p = float(px[k])
            out.append({"fuente": fuente, "lo": p - band, "hi": p + band, "nivel": p, "nace": nace, "nace_dia": nd,
                        "vida": vida, "tope_dia": None,
                        "desc": "%s %dm barra %s" % (nom, tf, cg.am_str(int(b["cierre"].iloc[k])))})
    return out


# ------------------------------------------------------------------ ACUM
def acum_candidatas(base, cont, tf=None):
    """Zonas de acumulacion con salida de volumen fuerte (R9a), con barras de `tf` min (ZB_TF_MIN; V3: 60).
    Interpretacion (SUPUESTO, ver LEEME): por cada barra e candidata a primera barra de salida se toma la base MAS
    LARGA (3 a 8 barras, terminando en e-1) con rango <= ZB_BASE_RANGE_ATR x ATR(barra anterior a la base) y SOLO
    ESA se mide contra la salida (no se prueban bases mas cortas). Salida de 1 barra (e) o de 2 (e, e+1): todas las
    barras de salida cierran fuera de la base en el mismo sentido, la ULTIMA a >= ZB_EXIT_DISP_ATR x ATR del borde y
    volumen total de salida / volumen normal total de esas franjas >= ZB_EXIT_VOL_RATIO. Franja = [min, max] de la base."""
    P, cal = base.P, base.cal
    tf = int(tf or P["ZB_TF_MIN"])
    b = base.barras(tf)
    atr = ind.atr(b["h"], b["l"], b["c"], int(P["ZB_ATR_N"]), P["ATR_METODO"])
    normal, _ = ind.volumen_normal(b, cal, P, slot_min=tf)
    H = b["h"].tolist(); Lw = b["l"].tolist(); C = b["c"].tolist(); V = b["v"].tolist()
    NR = normal.tolist(); AT = atr.tolist()
    cierre = b["cierre"].to_numpy(); tk = b["t_known"].to_numpy(); apert = b["apertura"].to_numpy(); sbar = b["sesion"].to_numpy()
    n = len(b)
    brk = (par.hhmm(P["SESSION_START_NY"]) - 1) - par.hhmm(P["SESSION_END_NY"])
    cons = np.r_[False, (np.diff(cierre) <= tf + brk)].tolist()      # cons[i]: la barra i sigue a la i-1 sin hueco (salvo el corte diario)
    bmin, bmax = int(P["ZB_BASE_MIN"]), int(P["ZB_BASE_MAX"])
    R, D, VR = float(P["ZB_BASE_RANGE_ATR"]), float(P["ZB_EXIT_DISP_ATR"]), float(P["ZB_EXIT_VOL_RATIO"])
    nex = int(P["ZB_EXIT_BARS_MAX"])
    natr = int(P["ZB_ATR_N"])
    util = cal.utilizable(sbar).tolist()
    out = []
    for e in range(natr + bmin + 1, n):
        if not cons[e]:
            continue
        # base mas larga que cumple el rango
        lo = math.inf; hi = -math.inf; mejor = None
        for L in range(1, bmax + 1):
            s = e - L
            if s - 1 < natr:
                break
            if L > 1 and not cons[s + 1]:
                break
            lo = min(lo, Lw[s]); hi = max(hi, H[s])
            if L >= bmin and AT[s - 1] > 0 and hi - lo <= R * AT[s - 1]:
                mejor = (L, lo, hi, AT[s - 1])
        if mejor is None:
            continue
        L, lo, hi, a0 = mejor
        s = e - L
        # salida de 1 barra o de 2
        salida = None
        for m in range(1, nex + 1):
            j = e + m - 1
            if j >= n or (m > 1 and not cons[j]):
                break
            cj = C[j]
            ok_dir = None
            if all(C[x] > hi for x in range(e, j + 1)) and cj >= hi + D * a0:
                ok_dir = "COMPRAS"
            elif all(C[x] < lo for x in range(e, j + 1)) and cj <= lo - D * a0:
                ok_dir = "VENTAS"
            if ok_dir is None:
                continue
            nv = sum(NR[x] for x in range(e, j + 1))
            if not (nv > 0) or math.isnan(nv):
                continue
            ratio = sum(V[x] for x in range(e, j + 1)) / nv
            if ratio >= VR:
                salida = (j, ok_dir, ratio)
                break
        if salida is None:
            continue
        j, lado, ratio = salida
        nace = int(tk[j]); nd = int(cg.sesion_de(nace))
        if _pos_util(cal, nd) < 0:
            cont["ACUM_nace_sesion_no_utilizable"] = cont.get("ACUM_nace_sesion_no_utilizable", 0) + 1
            continue
        if roll_entre(cal, int(sbar[s]), int(sbar[j])):
            cont["ACUM_descartado_roll"] = cont.get("ACUM_descartado_roll", 0) + 1
            continue
        out.append({"fuente": "ACUM", "lado": lado, "lo": lo, "hi": hi, "nivel": (lo + hi) / 2, "nace": nace, "nace_dia": nd,
                    "vida": int(P["ZB_MAX_AGE_SES"]), "tope_dia": None,
                    "base_ini": int(apert[s]), "base_fin": int(cierre[e - 1]), "n_base": L,
                    "vol_ratio": ratio, "atr": a0, "n_salida": j - e + 1, "tf": tf,
                    "desc": "base %dx%dm %s a %s" % (L, tf, cg.am_str(int(apert[s])), cg.am_str(int(cierre[e - 1])))})
    return out
