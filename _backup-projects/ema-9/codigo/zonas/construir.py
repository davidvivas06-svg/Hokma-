"""Arma zonas y eventos de las seis fuentes (tarea 225). Sin patron, sin operaciones, sin rendimiento.

    from zonas.construir import construir
    R = construir(base)            # R.zonas, R.eventos (una fila por evento y fuente), R.decision (conjunto de decision R9b), R.cont

Todo sale de `base` (zonas.base.Base) y de parametros_zonas_patron.json. Para la prueba de truncado: `recortar(base, t_corte)`."""
import copy

import numpy as np
import pandas as pd

from . import cargador as cg
from . import fuentes as fu
from . import indicadores as ind
from . import parametros as par
from . import toques as tq
from .calendario import Calendario

FUENTES = ["PD", "PW", "ON", "S60", "S4H", "ACUM"]


class Resultado:
    pass


def recortar(base, t_corte):
    """Copia de `base` con solo las velas de 1 min con cierre <= t_corte (am). Las barras de 30/60/240 min se rearman
    del recorte; se exige que el corte caiga en el borde de todas (si no, la ultima barra seria incompleta)."""
    b2 = object.__new__(type(base))
    b2.P = base.P
    df = base.df1[base.df1["cierre"] <= t_corte].reset_index(drop=True)
    b2.df1 = df
    b2.cal = Calendario(df, base.P)
    b2._cache = {1: df}
    for tf in (30, 60, 240):
        bb = b2.barras(tf)
        if int(bb["cierre_nominal"].iloc[-1]) != int(df["cierre"].iloc[-1]) or bool(bb["parcial_fin"].iloc[-1]) or int(bb["n1"].iloc[-1]) == 0:
            raise ValueError("el corte %s no cae en el borde de la barra de %d min" % (cg.am_str(t_corte), tf))
    return b2


# ------------------------------------------------------------------ contexto por sesion (precio 9:30, sesgo diario)
def contexto_sesion(base, ctx):
    """Por sesion utilizable: precio a las 9:30 (cierre del minuto de las 9:30), cierre de la sesion regular y la EMA 20 diaria.
    Devuelve DataFrame indexado por dia con p930, cierre_rth, ema_d, sesgo (de la sesion ANTERIOR: ARRIBA/ABAJO)."""
    P, cal = base.P, base.cal
    U = cal.dias_utilizables
    t930 = U * 1440 + par.hhmm(P["SESSION_OPEN_NY"])
    i = np.searchsorted(ctx.cierre, t930, side="right") - 1
    ok = (i >= 0) & (ctx.cierre[np.maximum(i, 0)] == t930)
    p930 = np.where(ok, ctx.c[np.maximum(i, 0)], np.nan)
    t16 = U * 1440 + par.hhmm(P["RTH_END_NY"])
    k = np.searchsorted(ctx.cierre, t16, side="right") - 1
    okc = (k >= 0) & (ctx.ses[np.maximum(k, 0)] == U) & (ctx.tod[np.maximum(k, 0)] >= par.hhmm(P["SESSION_OPEN_NY"]) + 1)
    cl = np.where(okc, ctx.c[np.maximum(k, 0)], np.nan)
    cl_f = pd.Series(cl).ffill().to_numpy()
    ema_d = ind.ema(cl_f, int(P["SESGO_EMA_N"])) if len(cl_f) and not np.isnan(cl_f[0]) else np.full(len(U), np.nan)
    prev_c = np.r_[np.nan, cl_f[:-1]]; prev_e = np.r_[np.nan, ema_d[:-1]]
    sesgo = np.where(np.isnan(prev_c), "", np.where(prev_c > prev_e, "ARRIBA", "ABAJO"))
    return pd.DataFrame({"dia": U, "p930": p930, "cierre_rth": cl, "ema_d": ema_d, "sesgo": sesgo}).set_index("dia", drop=False)


# ------------------------------------------------------------------ construccion
def _preparar(ctx, z, tf_rota):
    z["lim_dia"], z["motivo_lim"] = tq.limite_dia(ctx, z)
    z["rota"] = tq.rota_intervalos(ctx, z, tf_rota, z["lim_dia"])


def construir(base, variante=None, control_futuro=False, tf_acum=None, log=None):
    """control_futuro=True es el CONTROL NEGATIVO de la prueba de truncado (S60 y S4H nacen en k, no en k+3)."""
    log = log or (lambda *a: None)
    P, cal = base.P, base.cal
    variante = variante or P["TOQUE_VARIANTE"]
    tf_acum = int(tf_acum or P["ZB_TF_MIN"])
    cont = {}
    ctx = tq.Ctx(base)
    tf_niv = int(P["ZN_BROKEN_TF_MIN"])

    niveles = fu.niveles_dia(base, cont)
    niveles += fu.swings_zonas(base, 60, "S60", cont, control_futuro)
    niveles += fu.swings_zonas(base, 240, "S4H", cont, control_futuro)
    log("niveles candidatos", len(niveles))
    zonas = []
    for nid, nv in enumerate(sorted(niveles, key=lambda x: (x["nace"], x["fuente"], x["nivel"]))):
        for lado in ("COMPRAS", "VENTAS"):
            z = dict(nv); z["lado"] = lado; z["nivel_id"] = "N%06d" % nid
            _preparar(ctx, z, tf_niv)
            zonas.append(z)
    log("zonas de nivel (por lado)", len(zonas))

    # ACUM: candidatas -> vida/rota -> deduplicacion dentro de la fuente (ZB_DEDUP_OVERLAP)
    cands = sorted(fu.acum_candidatas(base, cont, tf_acum), key=lambda x: x["nace"])
    cont["ACUM_candidatas"] = len(cands)
    kept = {"COMPRAS": [], "VENTAS": []}
    ov = float(P["ZB_DEDUP_OVERLAP"])
    ventana = (2 * int(P["ZB_MAX_AGE_SES"]) + 5) * 1440      # dias de calendario que cubren la vida de una zona ACUM
    for z in cands:
        z["nivel_id"] = ""
        _preparar(ctx, z, tf_acum)
        dup = False
        for k in reversed(kept[z["lado"]]):
            if z["nace"] - k["nace"] > ventana:
                break
            if tq.viva_en(k, z["nace"]) and tq.solape(z["lo"], z["hi"], k["lo"], k["hi"]) >= ov:
                dup = True; break
        if dup:
            cont["ACUM_duplicadas"] = cont.get("ACUM_duplicadas", 0) + 1
            continue
        kept[z["lado"]].append(z)
        zonas.append(z)
    log("ACUM", len(cands), "candidatas", len(kept["COMPRAS"]) + len(kept["VENTAS"]), "tras dedup")

    zonas.sort(key=lambda x: (x["nace"], FUENTES.index(x["fuente"]), x["lado"], x["lo"]))
    contador = {}
    for z in zonas:
        contador[z["fuente"]] = contador.get(z["fuente"], 0) + 1
        z["zona_id"] = "%s-%06d" % (z["fuente"], contador[z["fuente"]])
        z["gi"], z["prev_c"] = tq.llegadas(ctx, z, variante)
    log("llegadas calculadas", sum(len(z["gi"]) for z in zonas))

    R = Resultado()
    R.ctx, R.base, R.cont, R.variante = ctx, base, cont, variante
    R.sesion = contexto_sesion(base, ctx)
    R.zonas_l = zonas
    R.zonas = tabla_zonas(R)
    R.eventos = tabla_eventos(R)
    R.decision, R.eventos = conjunto_decision(R)
    return R


# ------------------------------------------------------------------ tablas
def _s(am):
    return cg.am_str(am)


def tabla_zonas(R):
    ctx = R.ctx
    P = R.base.P
    filas = []
    for z in R.zonas_l:
        perm = bool(z["rota"]) and z["rota"][-1][1] is None
        rec_n = sum(1 for _, rs in z["rota"] if rs is not None)
        if perm:
            fin_motivo, fin = "rota", _s(z["rota"][-1][0])
        else:
            fin_motivo = z["motivo_lim"]
            fin = cg.dia_str(z["lim_dia"] - 1) + (" (roll el " + cg.dia_str(z["lim_dia"]) + ")" if z["motivo_lim"] == "roll" else "")
        filas.append({
            "zona_id": z["zona_id"], "nivel_id": z["nivel_id"], "fuente": z["fuente"], "lado": z["lado"],
            "borde_bajo": round(z["lo"], 4), "borde_alto": round(z["hi"], 4), "nivel": round(z["nivel"], 4),
            "nace": _s(z["nace"]), "nace_sesion": cg.dia_str(z["nace_dia"]), "ano": cg.dia_str(z["nace_dia"])[:4],
            "segmento": R.base.cal.segmento(z["nace_dia"]), "vida_ses": z["vida"],
            "base_ini": _s(z["base_ini"]) if "base_ini" in z else "", "base_fin": _s(z["base_fin"]) if "base_fin" in z else "",
            "n_barras_base": z.get("n_base", ""), "tf_base_min": z.get("tf", ""),
            "vol_salida_ratio": round(z["vol_ratio"], 3) if "vol_ratio" in z else "",
            "atr_base": round(z["atr"], 3) if "atr" in z else "",
            "origen": z["desc"],
            "n_toques": len(z["gi"]), "recuperada_n": rec_n,
            "estado_final": "rota" if perm else ("vigente_fin_datos" if z["motivo_lim"] == "datos" else "vencida"),
            "fin_motivo": fin_motivo, "fin": fin,
            "descartada_roll": int(z["motivo_lim"] == "roll" and not perm),
        })
    return pd.DataFrame(filas)


def tabla_eventos(R):
    ctx, base = R.ctx, R.base
    P, cal = base.P, base.cal
    zl = R.zonas_l
    Zi, G, N, PC, REC = [], [], [], [], []
    for zi, z in enumerate(zl):
        g = z["gi"]
        if len(g) == 0:
            continue
        Zi.append(np.full(len(g), zi)); G.append(g); N.append(np.arange(1, len(g) + 1)); PC.append(z["prev_c"])
        T = ctx.cierre[g]
        rec = np.zeros(len(g), dtype="int64")
        for rk, rs in z["rota"]:
            if rs is not None:
                rec += (rs <= T)
        REC.append(rec)
    cols = ["event_id", "zona_id", "nivel_id", "fuente", "lado", "fecha", "hora_llegada", "cierre_am", "ano", "segmento",
            "n_llegada", "borde_bajo", "borde_alto", "dist_previo_pts", "precio_930", "dist_930_pts", "vol_llegada",
            "vol30_ratio_prev", "nace", "nace_antes_0930", "edad_zona_ses", "sesgo_diario", "a_favor",
            "recuperada_antes", "hasta_1330"]
    if not Zi:
        return pd.DataFrame(columns=cols)
    Zi = np.concatenate(Zi); G = np.concatenate(G); N = np.concatenate(N); PC = np.concatenate(PC); REC = np.concatenate(REC)
    S = cal.sesiones
    dia = ctx.ses[G]; tod = ctx.tod[G]; T = ctx.cierre[G]
    ee0 = S["entry_end_min"].reindex(dia).to_numpy(); ee1 = S["entry_end_v1_min"].reindex(dia).to_numpy()
    apta = S["apta_eventos"].reindex(dia).to_numpy(dtype=bool)
    open_min = par.hhmm(P["SESSION_OPEN_NY"])
    keep = (tod >= open_min + 1) & (tod <= ee1) & apta
    Zi, G, N, PC, REC, dia, tod, T, ee0, ee1 = (a[keep] for a in (Zi, G, N, PC, REC, dia, tod, T, ee0, ee1))
    lo = np.array([z["lo"] for z in zl])[Zi]; hi = np.array([z["hi"] for z in zl])[Zi]
    lado = np.array([z["lado"] for z in zl])[Zi]
    fuente = np.array([z["fuente"] for z in zl])[Zi]
    zid = np.array([z["zona_id"] for z in zl])[Zi]; nid = np.array([z["nivel_id"] for z in zl])[Zi]
    nace = np.array([z["nace"] for z in zl])[Zi]; nace_dia = np.array([z["nace_dia"] for z in zl])[Zi]
    comp = lado == "COMPRAS"
    dprev = np.where(comp, PC - hi, lo - PC)
    sx = R.sesion
    p930 = sx["p930"].reindex(dia).to_numpy()
    d930 = np.where(comp, p930 - hi, lo - p930)
    U = cal.dias_utilizables
    edad = np.searchsorted(U, dia) - np.searchsorted(U, nace_dia)
    sg = sx["sesgo"].reindex(dia).fillna("").to_numpy()
    a_fav = np.where(sg == "", "", np.where(((sg == "ARRIBA") & comp) | ((sg == "ABAJO") & ~comp), "SI", "NO"))
    b30 = base.barras(int(P["VOLNORM_SLOT_MIN"]))
    _, r30 = ind.volumen_normal(b30, cal, P)
    kb = np.searchsorted(b30["t_known"].to_numpy(), T, side="right") - 1
    v30 = np.where(kb >= 0, r30[np.maximum(kb, 0)], np.nan)
    df = pd.DataFrame({
        "zona_id": zid, "nivel_id": nid, "fuente": fuente, "lado": lado,
        "fecha": [cg.dia_str(d) for d in dia], "hora_llegada": cg.am_str(T), "cierre_am": T,
        "n_llegada": N, "borde_bajo": np.round(lo, 4), "borde_alto": np.round(hi, 4),
        "dist_previo_pts": np.round(dprev, 4), "precio_930": p930, "dist_930_pts": np.round(d930, 4),
        "vol_llegada": ctx.v[G], "vol30_ratio_prev": np.round(v30, 3), "nace": cg.am_str(nace),
        "nace_nm": nace, "nace_antes_0930": (nace <= dia * 1440 + open_min).astype(int),
        "edad_zona_ses": edad, "sesgo_diario": sg, "a_favor": a_fav, "recuperada_antes": (REC > 0).astype(int),
        "hasta_1330": (tod <= ee0).astype(int),
    })
    df["ano"] = df["fecha"].str[:4]
    df["segmento"] = np.where(df["fecha"] < cal.oos_start, "IS", "OOS")
    df = df.sort_values(["cierre_am", "fuente", "zona_id"], kind="stable").reset_index(drop=True)
    df.insert(0, "event_id", ["E%07d" % (i + 1) for i in range(len(df))])
    df = df.drop(columns=["nace_nm"])
    return df[cols]


def conjunto_decision(R):
    """R9b: eventos del mismo lado y la misma sesion, con llegadas a <= R9B_ARRIVAL_WINDOW_MIN de la primera del grupo y franja
    solapada >= R9B_OVERLAP con la de la primera, se funden en UN evento. Se conserva el de la primera llegada (hora, n_llegada);
    la franja es la de la fuente de mayor prioridad R9B_PRIORIDAD_FRANJA. [SUPUESTO] se funde aunque las dos zonas sean de la
    misma fuente (dos swings a < 5 puntos son la misma zona fisica). Devuelve (decision, eventos con dec_id y es_ancla)."""
    ev = R.eventos
    P = R.base.P
    win = int(P["R9B_ARRIVAL_WINDOW_MIN"]); ov = float(P["R9B_OVERLAP"]); prio = P["R9B_PRIORIDAD_FRANJA"]
    if ev.empty:
        return ev.copy(), ev
    t = ev["cierre_am"].to_numpy(); lo = ev["borde_bajo"].to_numpy(); hi = ev["borde_alto"].to_numpy()
    lado = ev["lado"].to_numpy(); dia = ev["fecha"].to_numpy(); fu = ev["fuente"].to_numpy(); nl = ev["n_llegada"].to_numpy()
    cl = np.full(len(ev), -1, dtype="int64")
    abiertos = {}       # (fecha, lado) -> lista de (indice ancla, id cluster)
    ancla = []
    for i in range(len(ev)):
        key = (dia[i], lado[i])
        lst = abiertos.setdefault(key, [])
        while lst and t[i] - t[lst[0][0]] > win:
            lst.pop(0)
        hallado = -1
        for a, c in lst:
            if tq.solape(lo[i], hi[i], lo[a], hi[a]) >= ov:
                hallado = c; break
        if hallado < 0:
            hallado = len(ancla); ancla.append(i); lst.append((i, hallado))
        cl[i] = hallado
    ev = ev.copy()
    ev["dec_id"] = ["D%07d" % (c + 1) for c in cl]
    es_ancla = np.zeros(len(ev), dtype=int); es_ancla[ancla] = 1
    ev["es_ancla"] = es_ancla
    g = ev.groupby("dec_id", sort=False)
    filas = []
    rank = {f: i for i, f in enumerate(prio)}
    for d, sub in g:
        a = sub[sub["es_ancla"] == 1].iloc[0]
        mejor = sub.iloc[int(np.argmin([rank[f] for f in sub["fuente"]]))]
        r = a.to_dict()
        r["fuentes"] = "+".join(sorted(set(sub["fuente"]), key=lambda f: rank[f]))
        r["n_fuentes"] = len(set(sub["fuente"]))
        r["n_eventos_fundidos"] = len(sub)
        r["fuente_franja"] = mejor["fuente"]
        r["borde_bajo"] = mejor["borde_bajo"]; r["borde_alto"] = mejor["borde_alto"]
        r["n_llegada_min"] = int(sub["n_llegada"].min()); r["n_llegada_max"] = int(sub["n_llegada"].max())
        r["hasta_1330"] = int(a["hasta_1330"])
        filas.append(r)
    dec = pd.DataFrame(filas)
    dec = dec.drop(columns=["es_ancla"])
    return dec, ev
