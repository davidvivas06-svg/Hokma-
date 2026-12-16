"""Pruebas del motor (tarea 226). Sin pytest: python -I pruebas_motor.py [palabras]  (PASS/FAIL, salida 1 si algo falla).

SEPARACION ENTRADA 13:30 / 13:00: la regresion CA4 usa REG_ENTRY_END = '13:30' porque asi se generaron las 8.182 operaciones y las
referencias de 5 min de la etapa 1. Todo lo demas (corridas nuevas, baseline, CA6, CA8, CA16) usa la clave 'ENTRY_END' del JSON
(hoy 13:00 NY), sin ninguna hora escrita aqui."""
import ast
import csv
import importlib.util
import os
import sys
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import numpy as np                       # noqa: E402
import pandas as pd                      # noqa: E402

from zonas import cargador as cg         # noqa: E402
from zonas import motor as mo            # noqa: E402
from zonas import parametros as par      # noqa: E402
from zonas.base import Base              # noqa: E402

REG_ENTRY_END = "13:30"                  # solo regresion CA4 (etapa 1)
SALIDA_TMP = os.path.join(par.RES_ZONAS, "_pruebas_motor")
_C = {}


def base():
    if "b" not in _C:
        _C["b"] = Base()
    return _C["b"]


def merc():
    if "m" not in _C:
        _C["m"] = mo.Mercado.desde_base(base())
    return _C["m"]


def vera():
    if "v" not in _C:
        sp = importlib.util.spec_from_file_location("vera_sim", os.path.join(par.PROYECTO, "codigo", "vera_sim.py"))
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        _C["v"] = m
    return _C["v"]


def tramo(df1, ini, fin):
    a, b = cg.str_am(ini), cg.str_am(fin)
    return df1[(df1["cierre"] >= a) & (df1["cierre"] <= b)].reset_index(drop=True)


def df1_csv(ruta):
    """misma construccion que cargador.cargar_1min, sin comprobar hash (para MNQ_09-26.csv de la etapa 1)."""
    df = pd.read_csv(ruta, sep=";")
    am = pd.to_datetime(df["ny_time_close"]).values.astype("datetime64[m]").astype("int64")
    return pd.DataFrame({"apertura": am - 1, "cierre": am, "cierre_nominal": am, "t_known": am, "o": df["open"].to_numpy(),
                         "h": df["high"].to_numpy(), "l": df["low"].to_numpy(), "c": df["close"].to_numpy(),
                         "v": df["volume"].to_numpy(), "n1": np.ones(len(df), dtype="int64"), "sesion": cg.sesion_de(am),
                         "parcial_fin": np.zeros(len(df), dtype=bool)})


def merc_de(df1):
    B = base()
    return mo.Mercado(df1, B.P, B.cal.early)


def filas_motor(tr):
    """mismas 12 columnas que vera_sim.finish"""
    out = []
    for r in tr.itertuples():
        out.append((r.signal_time_ny, r.entry_time_ny, r.direction, r.entry_price, r.stop_price, r.exit_time_ny,
                    r.exit_price, r.exit_reason, round(r.gross_pts, 2), round(r.stop_distance_pts, 2),
                    round(r.net_usd, 2), r.swing_age_bars))
    return out


def vera_filas(ini, fin, tf, ema, src, entry_end_min):
    V = vera()
    V.SRC = src
    bars = V.load(tf, ini, fin)
    tr, sk, _, _ = V.run(bars, ema, entry_end_min, 15 * 60, V.swings_spec(bars), "spec")
    return V.finish(tr), sk


SRC_FROZEN = os.path.join(par.RES_ETAPA1, "export", "MNQ_12-26_hasta-2026-12-11.csv")
SRC_0926 = os.path.join(par.RES_ETAPA1, "export", "MNQ_09-26.csv")


def _comparar(mine, ref):
    """devuelve (n_mine, n_ref, solo_mine, solo_ref, distintas_en_comun)"""
    sm, sr = set(mine), set(ref)
    return len(mine), len(ref), sorted(sm - sr), sorted(sr - sm)


# ====================================================================== sinteticos
def sintetico(dia, knots, tf=1, desde_min=480, hasta_min=960):
    """Serie de 1 min de un dia (calendario `dia` 'YYYY-MM-DD'): precio lineal por tramos entre `knots` [(minuto desde las
    08:00, precio)], o = cierre anterior, h/l = +-0.25. Devuelve df1 con el formato del cargador."""
    d0 = cg.str_dia(dia) * 1440
    n = hasta_min - desde_min
    t = np.arange(n + 1)
    px = np.round(np.interp(t, [k[0] for k in knots], [k[1] for k in knots]), 4)    # sin redondeo a tick: evita empates de minimos
    o = px[:-1]; c = px[1:]
    h = np.maximum(o, c) + 0.25
    l = np.minimum(o, c) - np.where(c < o, 0.25, 0.1)      # mecha distinta segun el sentido: el fondo del V no empata
    ap = d0 + desde_min + np.arange(n)
    return pd.DataFrame({"apertura": ap, "cierre": ap + 1, "cierre_nominal": ap + 1, "t_known": ap + 1, "o": o, "h": h,
                         "l": l, "c": c, "v": np.full(n, 100, dtype="int64"), "n1": np.ones(n, dtype="int64"),
                         "sesion": cg.sesion_de(ap + 1), "parcial_fin": np.zeros(n, dtype=bool)})


V_KNOTS = [(0, 120), (90, 100), (210, 130), (330, 130), (360, 90), (480, 90)]


def merc_sint(dia, early=None, knots=V_KNOTS, tweak=None):
    df = sintetico(dia, knots)
    if tweak:
        tweak(df)
    return mo.Mercado(df, base().P, early or {})


def senal(tf, ema, d, ap, eid="S1", seg="IS"):
    return pd.DataFrame([{"event_id": eid, "tf": tf, "ema": ema, "direction": d, "source": "SINT", "segment": seg,
                          "confirm_bar_time": cg.am_str(ap)}])


def primera_senal_larga(M, tf, ema, minimo=0):
    S = M.serie(tf, ema)
    # primera barra de confirmacion tras el primer cruce alcista con swing ya confirmado (stop valido)
    k = int(np.flatnonzero(S.cruce == 1)[0])
    i = np.flatnonzero((np.arange(S.T.n) >= max(k, minimo)) & (S.T.lk >= 0))
    return int(i[0]), S


# ====================================================================== costos (R22, CA9)
def test_costos_un_solo_punto_sin_cifras_fijas():
    src = open(os.path.join(AQUI, "motor.py"), encoding="utf-8").read()
    arbol = ast.parse(src)
    # 1) ninguna constante numerica de tick/valor del punto/slippage
    for n in ast.walk(arbol):
        if isinstance(n, ast.Constant) and isinstance(n.value, float):
            assert n.value not in (0.25, 1.5, 12.5, 5.0),"cifra de costo fija en motor.py: %r" % n.value
    # 2) los atributos de costo solo se leen dentro de aplicar_costos o Costos
    permitidos = {"aplicar_costos", "Costos", "__init__", "desde_parametros"}
    prohibidos = {"valor_punto", "slippage_ticks", "comision_por_lado_usd", "tick"}

    def visita(nodo, dentro):
        for h in ast.iter_child_nodes(nodo):
            d2 = dentro
            if isinstance(h, (ast.FunctionDef, ast.ClassDef)):
                d2 = dentro | {h.name}
            if isinstance(h, ast.Attribute) and h.attr in prohibidos and isinstance(h.value, ast.Name) \
                    and h.value.id in ("costos", "cs", "self"):
                if h.attr == "tick" and h.value.id == "self":
                    pass
                assert dentro & permitidos, "costo '%s' usado fuera del aplicador (linea %d)" % (h.attr, h.lineno)
            visita(h, d2)
    visita(arbol, set())
    for n in ("SLIPPAGE_TICKS", "COMMISSION_PER_SIDE_USD", "POINT_VALUE_USD"):
        assert src.count('"%s"' % n) == 1, n


def test_costos_parametrizables_y_comision_vacia():
    M = merc_sint("2026-01-14")
    i, S = primera_senal_larga(M, 5, 9)
    sen = senal(5, 9, "long", S.T.ap[i])
    r0 = mo.run(sen, "patron", "P", mo.Costos.desde_parametros(M.P), mercado=M).trades
    assert len(r0) == 1
    t = r0.iloc[0]
    assert t["commission_usd"] is None or pd.isna(t["commission_usd"]) and t["commission_included"] == "NO"
    assert t["net_usd"] == t["gross_pts"] * M.P["POINT_VALUE_USD"] - 2 * M.P["SLIPPAGE_TICKS"] * M.P["TICK_SIZE"] * M.P["POINT_VALUE_USD"]
    r1 = mo.run(sen, "patron", "P", mo.Costos(2, 1.5, 0.25, 2.0), mercado=M).trades.iloc[0]
    assert r1["commission_usd"] == 3.0 and r1["commission_included"] == "SI"
    assert abs(r1["net_usd"] - (r1["gross_pts"] * 2.0 - 2 * 2 * 0.25 * 2.0 - 3.0)) < 1e-9
    assert abs(r1["R_resultado"] - (r1["gross_pts"] - 1.0) / r1["stop_distance_pts"]) < 1e-9
    r2 = mo.run(sen, "patron", "P", mo.Costos(0, None, 0.25, 2.0), mercado=M).trades.iloc[0]
    assert r2["net_usd"] == r2["gross_pts"] * 2.0
    # CSV con comision vacia: la celda queda vacia
    rt, _ = mo.escribir_csv(mo.run(sen, "patron", "P", None, mercado=M), SALIDA_TMP, "TEST", 9, 5)
    fila = list(csv.DictReader(open(rt, encoding="utf-8"), delimiter=";"))[0]
    assert fila["commission_usd"] == "" and fila["commission_included"] == "NO"


# ====================================================================== CA6: hora, medio dia, hueco
def test_ca6_hora_930_invierno_verano_y_cambio_de_hora():
    ee = par.hhmm(base().P["ENTRY_END"])
    for dia in ("2026-01-14", "2026-07-15", "2026-03-08", "2026-11-01", "2025-03-09", "2025-11-02"):
        M = merc_sint(dia, knots=[(0, 120), (30, 100), (150, 130), (480, 140)])   # fondo a las 08:30: swing ya confirmado a las 9:30
        d0 = cg.str_dia(dia) * 1440
        pasos = [(9 * 60 + 29, "FUERA_DE_VENTANA"), (9 * 60 + 30, "OK"), (ee - 1, "OK"), (ee, "FUERA_DE_VENTANA")]
        for tod_ent, esp in pasos:
            ap_c = d0 + tod_ent - 1                                # barra de confirmacion = una antes de la de entrada
            r = mo.run(senal(1, 9, "long", ap_c), "patron", "P", None, mercado=M)
            if esp == "OK":
                assert len(r.trades) == 1 and r.trades.iloc[0]["entry_time_ny"].endswith("%02d:%02d" % divmod(tod_ent, 60)), (dia, tod_ent)
            else:
                assert len(r.trades) == 0 and r.skipped.iloc[0]["reason"] == "FUERA_DE_VENTANA", (dia, tod_ent)


def test_ca6_medio_dia_plano_cierre_real_menos_60():
    early = base().cal.early
    c13 = [f for f, m in early.items() if m == 13 * 60 and f >= "2025-01-01"][0]
    c1315 = [f for f, m in early.items() if m == 13 * 60 + 15][0]
    for f, plano in ((c13, 12 * 60), (c1315, 12 * 60 + 15)):
        M = merc_sint(f, early=early, knots=[(0, 120), (90, 100), (210, 130), (480, 130)])   # sin caida: sale por plano
        i, S = primera_senal_larga(M, 1, 9)
        r = mo.run(senal(1, 9, "long", S.T.ap[i]), "patron", "P", None, mercado=M).trades
        assert len(r) == 1, f
        t = r.iloc[0]
        assert t["exit_reason"] == "EARLY_CLOSE" and t["exit_time_ny"] == "%s %02d:%02d" % (f, *divmod(plano, 60)), (f, t["exit_time_ny"])
        assert plano == M.plano_min(cg.str_dia(f))
    # dia normal: SESSION_END a las 15:00
    M = merc_sint("2026-01-14", knots=[(0, 120), (90, 100), (210, 130), (480, 130)])
    i, S = primera_senal_larga(M, 1, 9)
    t = mo.run(senal(1, 9, "long", S.T.ap[i]), "patron", "P", None, mercado=M).trades.iloc[0]
    assert t["exit_reason"] == "SESSION_END" and t["exit_time_ny"].endswith("15:00")


def test_ca6_medio_dia_real_toda_la_historia():
    """regresion EMA sola 5 min sobre la serie completa: ninguna operacion en medio dia sale despues del plano."""
    M = merc()
    early = base().cal.early
    for ema in (9, 20):
        tr = mo.run(None, "EMA_sola", "P", None, mercado=M, tf=5, ema=ema, entry_end="ENTRY_END").trades
        ed = tr[tr["trading_date"].isin(early.keys())]
        assert len(ed) > 20
        for r in ed.itertuples():
            plano = early[r.trading_date] - 60
            h, m = r.exit_time_ny[11:].split(":")
            assert int(h) * 60 + int(m) <= plano, (r.trading_date, r.exit_time_ny)
        assert (ed["exit_reason"] == "EARLY_CLOSE").sum() > 0


def test_ca6_hueco_abre_mas_alla_del_stop_relleno_en_la_apertura():
    M0 = merc_sint("2026-01-14")
    i, S = primera_senal_larga(M0, 1, 9)
    sen = senal(1, 9, "long", S.T.ap[i])
    t0 = mo.run(sen, "patron", "P", None, mercado=M0).trades.iloc[0]
    stop = t0["stop_price"]
    m_gap = cg.str_am(t0["entry_time_ny"]) + 30                      # 30 min despues de la entrada

    def hueco(df):
        j = int(np.flatnonzero(df["apertura"].to_numpy() == m_gap)[0])
        df.loc[j, "o"] = stop - 7.0; df.loc[j, "l"] = stop - 7.5; df.loc[j, "c"] = stop - 7.0
        df.loc[j, "h"] = stop - 6.75
        df.loc[j - 1, "c"] = df.loc[j - 1, "c"]
    M = merc_sint("2026-01-14", tweak=hueco)
    t = mo.run(sen, "patron", "P", None, mercado=M).trades.iloc[0]
    assert t["exit_reason"] == "STOP" and t["exit_price"] == stop - 7.0 and "GAP_BEYOND_STOP" in t["flags"], dict(t)
    assert t["exit_time_ny"] == cg.am_str(m_gap)
    # el hueco esta en la barra de entrada: relleno en la apertura, marcado
    ap_e = cg.str_am(t0["entry_time_ny"])

    def hueco_entrada(df):
        j = int(np.flatnonzero(df["apertura"].to_numpy() == ap_e)[0])
        df.loc[j, "o"] = stop - 3.0; df.loc[j, "l"] = stop - 3.25; df.loc[j, "h"] = stop - 2.75; df.loc[j, "c"] = stop - 3.0
    M2 = merc_sint("2026-01-14", tweak=hueco_entrada)
    t2 = mo.run(sen, "patron", "P", None, mercado=M2).trades.iloc[0]
    assert t2["exit_price"] == stop - 3.0 and t2["entry_price"] == stop - 3.0 and "ENTRY_GAP_BEYOND_STOP" in t2["flags"]
    assert t2["gross_pts"] == 0.0 and t2["exit_time_ny"] == t2["entry_time_ny"]


# ====================================================================== CA16: gestion en 1 min
def _caso_ca16():
    M0 = merc_sint("2026-01-14")
    i, S = primera_senal_larga(M0, 5, 9)
    sen = senal(5, 9, "long", S.T.ap[i])
    t0 = mo.run(sen, "patron", "P", None, mercado=M0).trades.iloc[0]
    assert t0["exit_reason"] == "OPPOSITE_CROSS", dict(t0)
    return sen, t0


def test_ca16_minuto_toca_stop_antes_de_la_senal_5min():
    sen, t0 = _caso_ca16()
    stop = t0["stop_price"]
    ap_x = cg.str_am(t0["exit_time_ny"]) - 5                          # barra TF de la que sale la senal de cruce
    # en el minuto 2 de esa barra de 5 min el minuto toca el stop; la barra cierra igual por debajo de la EMA
    def toca(df):
        j = int(np.flatnonzero(df["apertura"].to_numpy() == ap_x + 2)[0])
        df.loc[j, "l"] = stop - 0.25
    M = merc_sint("2026-01-14", tweak=toca)
    t1 = mo.run(sen, "patron", "P", None, mercado=M).trades.iloc[0]
    assert t1["exit_reason"] == "STOP" and t1["exit_price"] == stop
    assert t1["exit_time_ny"] == cg.am_str(ap_x + 2)                  # minuto exacto, no la apertura de la barra siguiente
    # sin tocar el stop, la senal manda y sale en la apertura de la barra TF siguiente
    assert t0["exit_time_ny"] == cg.am_str(ap_x + 5) and t0["exit_reason"] == "OPPOSITE_CROSS"
    # gestion en TF (solo regresion): el stop sale en la apertura de la barra TF que lo toca
    t2 = mo.run(sen, "patron", "P", None, mercado=M, gestion="TF").trades.iloc[0]
    assert t2["exit_reason"] == "STOP" and t2["exit_time_ny"] == cg.am_str(ap_x)
    # el mismo hueco a mitad de una barra de 5 min: 1 min rellena en la apertura del minuto, TF en el stop
    ap_g = ap_x - 10

    def hueco(df):
        j = int(np.flatnonzero(df["apertura"].to_numpy() == ap_g + 2)[0])
        df.loc[j, "o"] = stop - 4.0; df.loc[j, "l"] = stop - 4.25; df.loc[j, "c"] = stop - 4.0; df.loc[j, "h"] = stop - 3.75
    Mg = merc_sint("2026-01-14", tweak=hueco)
    tg = mo.run(sen, "patron", "P", None, mercado=Mg).trades.iloc[0]
    assert tg["exit_price"] == stop - 4.0 and tg["exit_time_ny"] == cg.am_str(ap_g + 2)
    tg2 = mo.run(sen, "patron", "P", None, mercado=Mg, gestion="TF").trades.iloc[0]
    assert tg2["exit_price"] == stop       # la barra de 5 min abrio por encima del stop: la convencion de la etapa 1 rellena en el stop
    # la gestion por defecto de las corridas nuevas es 1 min, en P y en V2
    assert mo.run(sen, "patron", "P", None, mercado=M).trades.iloc[0]["gestion"] == "1min"
    assert mo.run(sen, "patron", "V2", None, mercado=M).trades.iloc[0]["gestion"] == "1min"


# ====================================================================== referencia minuto a minuto independiente
def ref_salida(M, S, e, d, stop, salida):
    """Segunda implementacion: bucle minuto a minuto. Devuelve (precio, motivo, tiempo)."""
    T = S.T
    ap1, o1, h1, l1 = M.ap1, M.o1, M.h1, M.l1
    dia = int(T.ap[e]) // 1440
    flat_abs = dia * 1440 + M.plano_min(dia)
    m = int(np.searchsorted(ap1, T.ap[e]))
    entry = o1[m]
    R = abs(entry - stop)
    cur = stop
    ext = -np.inf if d > 0 else np.inf
    pend = None
    n1 = len(ap1)
    while m < n1:
        if pend and ap1[m] >= pend[0]:
            return o1[m], pend[1], pend[0]
        if (d > 0 and l1[m] <= cur) or (d < 0 and h1[m] >= cur):
            return (min(o1[m], cur) if d > 0 else max(o1[m], cur)), "STOP", ap1[m]
        if salida == "V2" and R > 0 and entry != stop:
            ext = max(ext, h1[m]) if d > 0 else min(ext, l1[m])
            k = np.floor((ext - entry) / R) if d > 0 else np.floor((entry - ext) / R)
            if k >= 1:
                cur = max(cur, entry + (k - 1) * R) if d > 0 else min(cur, entry - (k - 1) * R)
        jb = int(np.searchsorted(T.ap, ap1[m], "right")) - 1
        cierra = m + 1 >= n1 or int(np.searchsorted(T.ap, ap1[m + 1], "right")) - 1 != jb
        if cierra and pend is None and jb + 1 < T.n:
            if T.ap[jb + 1] >= flat_abs:
                pend = (int(T.ap[jb + 1]), "FLAT")
            elif salida == "P" and S.cruce[jb] == -d:
                pend = (int(T.ap[jb + 1]), "OPPOSITE_CROSS")
        m += 1
    return None, "ABIERTA", None


def test_motor_contra_referencia_minuto_a_minuto_P_y_V2():
    M = merc()
    n_cmp = 0
    for salida in ("P", "V2"):
        for ema in (9, 20):
            sen = mo.senales_ema_sola(M, 5, ema)
            sen = sen[sen["confirm_bar_time"] >= "2026-06-01"]
            sen = sen[(pd.to_datetime(sen["confirm_bar_time"]).dt.hour.between(9, 12))].head(150)
            r = mo.run(sen, "patron", salida, None, mercado=M, gestion="1min")
            S = M.serie(5, ema)
            for t in r.trades.itertuples():
                e = int(np.searchsorted(S.T.ap, cg.str_am(t.entry_time_ny)))
                d = 1 if t.direction == "LONG" else -1
                px, why, xt = ref_salida(M, S, e, d, t.stop_price, salida)
                esp = "FLAT" if t.exit_reason in ("SESSION_END", "EARLY_CLOSE") else t.exit_reason
                assert px == t.exit_price and why == esp, (salida, ema, t.entry_time_ny, px, why, t.exit_price, t.exit_reason)
                n_cmp += 1
    assert n_cmp > 400, n_cmp


def test_v2_escalones_BE_y_k_menos_1_R():
    """V2 a mano sobre el caso sintetico: stop inicial 100-ish, sube; verifica que el stop llega a entrada y a entrada+(k-1)R."""
    M = merc_sint("2026-01-14", knots=[(0, 120), (90, 100), (210, 130), (330, 130), (360, 90), (480, 90)])
    i, S = primera_senal_larga(M, 1, 9)
    sen = senal(1, 9, "long", S.T.ap[i])
    t = mo.run(sen, "patron", "V2", None, mercado=M).trades.iloc[0]
    R = t["stop_distance_pts"]
    k = np.floor((130.25 - t["entry_price"]) / R)       # maximo del tramo alto (precio 130 + 0.25 de mecha)
    esperado = t["entry_price"] + (k - 1) * R
    assert t["exit_reason"] == "STOP" and "STOP_MOVIDO" in t["flags"]
    assert abs(t["exit_price"] - esperado) < 1e-9, (t["exit_price"], esperado, k, R)
    # P sobre lo mismo sale por cruce contrario antes de la caida
    tp = mo.run(sen, "patron", "P", None, mercado=M).trades.iloc[0]
    assert tp["exit_reason"] == "OPPOSITE_CROSS"


# ====================================================================== regresion CA4 (13:30 explicito)
def _regresion(src, ini, fin, tf, ema, df1=None):
    ref, sk_ref = vera_filas(ini, fin, tf, ema, src, 13 * 60 + 30)
    M = merc_de(tramo(base().df1, ini, fin)) if df1 is None else merc_de(tramo(df1, ini, fin))
    r = mo.run(None, "EMA_sola", "P", None, mercado=M, tf=tf, ema=ema, entry_end=REG_ENTRY_END)
    mine = filas_motor(r.trades)
    nv = r.skipped[r.skipped["reason"] == "NO_VALID_STOP"]
    return ref, mine, sk_ref, nv


def test_ca4_regresion_1min_serie_congelada_vs_vera_sim():
    ref, mine, sk_ref, nv = _regresion(SRC_FROZEN, "2026-01-01 18:01:00", "2026-09-17 17:00:00", 1, 9)
    print("   [CA4 1 min, serie congelada, EMA 9, 13:30] vera_sim=%d motor=%d | omitidas vera=%d motor NO_VALID_STOP=%d" %
          (len(ref), len(mine), len(sk_ref), len(nv)))
    assert mine == ref, _comparar(mine, ref)
    assert len(nv) == len(sk_ref)


def test_ca4_regresion_1min_contrato_09_26_vs_vera_sim():
    df1 = df1_csv(SRC_0926)
    ref, mine, sk_ref, nv = _regresion(SRC_0926, "2026-01-01 18:01:00", "2026-09-17 17:00:00", 1, 9, df1=df1)
    print("   [CA4 1 min, MNQ_09-26.csv, EMA 9, 13:30] vera_sim=%d motor=%d | omitidas vera=%d motor=%d" %
          (len(ref), len(mine), len(sk_ref), len(nv)))
    assert mine == ref, _comparar(mine, ref)
    assert len(nv) == len(sk_ref)
    _C["mine_0926"] = mine


def test_ca4_contra_los_8182_de_NinjaTrader_diferencia_documentada():
    """Las 8.182 operaciones de trades_EmaCross_9_1.csv son de NinjaTrader (con su regla DATA_GAP), no de vera_sim, que da
    8.183 sobre los mismos datos. Se afirma la diferencia EXACTA: 8.182 entradas iguales, 1 operacion de mas en el motor y 2
    salidas distintas por DATA_GAP. No se maquilla."""
    if "mine_0926" not in _C:
        test_ca4_regresion_1min_contrato_09_26_vs_vera_sim()
    mine = _C["mine_0926"]
    nt = list(csv.DictReader(open(os.path.join(par.RES_ETAPA1, "trades_EmaCross_9_1.csv"), encoding="utf-8")))
    assert len(nt) == 8182
    ent = {(r[1], r[2], r[3], r[4]): r for r in mine}
    comunes = [r for r in nt if (r["entry_time_ny"], r["direction"], float(r["entry_price"]), float(r["stop_price"])) in ent]
    assert len(comunes) == 8182
    solo_motor = [k for k in ent if k not in {(r["entry_time_ny"], r["direction"], float(r["entry_price"]), float(r["stop_price"])) for r in nt}]
    assert solo_motor == [("2026-06-25 10:20", "LONG", 29611.5, 29335.5)], solo_motor
    dif = []
    for r in nt:
        m = ent[(r["entry_time_ny"], r["direction"], float(r["entry_price"]), float(r["stop_price"]))]
        if (m[5], m[6], m[7]) != (r["exit_time_ny"], float(r["exit_price"]), r["exit_reason"]):
            dif.append((r["entry_time_ny"], r["exit_reason"], m[7]))
    print("   [CA4 vs NT] comunes=%d, de mas en el motor=%s, salidas distintas=%s" % (len(comunes), solo_motor, dif))
    assert [x[0] for x in dif] == ["2026-06-11 10:31", "2026-06-25 09:30"]
    assert all(x[1] == "DATA_GAP" and x[2] == "OPPOSITE_CROSS" for x in dif)


def test_ca4_regresion_5min_referencias_de_vera():
    for ema in (9, 20):
        ini, fin = "2026-09-14 18:01:00", "2026-12-11 17:00:00"
        ref, mine, _, _ = _regresion(SRC_FROZEN, ini, fin, 5, ema)
        ref_nov = [r for r in ref if r[1].startswith("2026-11")]
        mine_nov = [r for r in mine if r[1].startswith("2026-11")]
        assert mine == ref, (ema, _comparar(mine, ref))
        csvr = list(csv.reader(open(os.path.join(par.RES_ETAPA1, "vera_referencia_5min_EMA%d_entrada1330.csv" % ema, ), encoding="utf-8"), delimiter=";"))[1:]
        ref_csv = [(a, b, c, float(d), float(e), f, float(g), h, float(i), float(j), float(k), int(l)) for a, b, c, d, e, f, g, h, i, j, k, l in csvr]
        print("   [CA4 5 min EMA %d, 13:30] vera_sim=%d motor=%d | noviembre: motor=%d, CSV de referencia=%d" %
              (ema, len(ref), len(mine), len(mine_nov), len(ref_csv)))
        assert mine_nov == ref_csv, (ema, _comparar(mine_nov, ref_csv))
        assert len(ref_csv) == {9: 189, 20: 106}[ema]


def test_ca4_control_negativo_la_regresion_distingue():
    """si el motor sigue un detalle distinto (aqui: ventana hasta 13:00 en vez de 13:30) la comparacion detecta diferencia."""
    ini, fin = "2026-09-14 18:01:00", "2026-12-11 17:00:00"
    ref, _ = vera_filas(ini, fin, 5, 9, SRC_FROZEN, 13 * 60 + 30)
    M = merc_de(tramo(base().df1, ini, fin))
    r = mo.run(None, "EMA_sola", "P", None, mercado=M, tf=5, ema=9, entry_end="13:00")
    assert filas_motor(r.trades) != ref


# ====================================================================== corridas nuevas: ventana del JSON (13:00)
def test_ca8_ventana_y_plano_en_corridas_con_ENTRY_END_del_json():
    M = merc()
    P = M.P
    ee = par.hhmm(P["ENTRY_END"])    for ema in (9, 20):
        tr = mo.run(None, "EMA_sola", "P", None, mercado=M, tf=5, ema=ema, entry_end="ENTRY_END").trades
        ent = tr["entry_time_ny"].str[11:].map(lambda s: int(s[:2]) * 60 + int(s[3:]))
        assert (ent >= 9 * 60 + 30).all() and (ent < ee).all(), (ent.min(), ent.max())
        sal = tr["exit_time_ny"].str[11:].map(lambda s: int(s[:2]) * 60 + int(s[3:]))
        plano = np.array([M.plano_min(cg.str_dia(d)) for d in tr["trading_date"]])
        assert (sal.to_numpy() <= plano).all()
        # V1 (14:30) sale de la clave, no de una hora fija
        tr1 = mo.run(None, "EMA_sola", "P", None, mercado=M, tf=5, ema=ema, entry_end="ENTRY_END_V1").trades
        ent1 = tr1["entry_time_ny"].str[11:].map(lambda s: int(s[:2]) * 60 + int(s[3:]))
        assert ent1.max() > ee and ent1.max() < par.hhmm(P["ENTRY_END_V1"])
    print("   [ENTRY_END leido del JSON = %s; V1 = %s]" % (P["ENTRY_END"], P["ENTRY_END_V1"]))


def test_ninguna_hora_de_entrada_escrita_en_motor():
    src = open(os.path.join(AQUI, "motor.py"), encoding="utf-8").read()
    for s in ("13:30", "13:00", "14:30", "1330", "13 * 60", "13*60"):
        assert s not in src, s


# ====================================================================== interfaz y salidas
def test_interfaz_senales_sinteticas_y_csv_R23():
    M = merc()
    sen = mo.senales_ema_sola(M, 5, 9)
    sen = sen[(sen["confirm_bar_time"] >= "2026-10-01") & (sen["confirm_bar_time"] < "2026-10-20")].copy()
    sen["zona_id"] = "Z1"; sen["fuentes"] = "PD"; sen["hora_agotamiento"] = "x"
    ev = pd.DataFrame({"event_id": sen["event_id"], "lado": "COMPRAS", "n_llegada": 1, "recuperada_antes": 0,
                       "borde_bajo": 28000.0, "borde_alto": 28010.0, "hora_llegada": "2026-10-01 09:35"})
    r = mo.run(sen, "patron", "P", None, mercado=M, eventos=ev)
    assert list(r.trades.columns) == mo.COLS_TRADES and len(r.trades) > 5
    assert set(r.trades["stop_vs_zona"]) <= {"DENTRO", "FUERA"} and (r.trades["lado_zona"] == "COMPRAS").all()
    assert (r.trades["zona_id"] == "Z1").all() and r.trades["R_resultado"].notna().all()
    rt, rs = mo.escribir_csv(r, SALIDA_TMP, "P", 9, 5)
    leido = pd.read_csv(rt, sep=";")
    assert list(leido.columns) == mo.COLS_TRADES and len(leido) == len(r.trades)
    assert list(pd.read_csv(rs, sep=";").columns) == mo.COLS_SKIPPED
    rf, _ = mo.escribir_csv(r, SALIDA_TMP, "P", 9, 5, fuente="PD")
    assert rf.endswith("trades_P_PD_9_5.csv")
    # un event_id repetido en la misma combinacion no se acepta (R18)
    try:
        mo.run(pd.concat([sen, sen.head(1)]), "patron", "P", None, mercado=M)
        assert False
    except ValueError:
        pass
    # una hora que no es apertura de barra TF se rechaza en vez de inventarla
    mal = sen.head(1).copy(); mal["confirm_bar_time"] = "2026-10-01 10:02"
    try:
        mo.run(mal, "patron", "P", None, mercado=M)
        assert False
    except ValueError:
        pass


def test_solape_y_una_posicion_a_la_vez():
    tr = pd.DataFrame({"timeframe": 5, "ema_period": 9, "_entry_am": [100, 150, 300, 300], "_exit_am": [200, 250, 300, 400]})
    # (100,200) y (150,250) se solapan; (300,300) entra donde nada abierto; (300,400) entra en 300 sin solape con (150,250)
    assert list(mo._solapes(tr))[:2] == ["SI", "SI"]
    t2 = pd.DataFrame({"timeframe": 5, "ema_period": 9, "_entry_am": [100, 200], "_exit_am": [200, 300]})
    assert list(mo._solapes(t2)) == ["NO", "NO"]          # salir y entrar en la misma apertura no es solape
    tt = pd.DataFrame({"timeframe": 5, "ema_period": 9, "hora_llegada": ["2026-01-02 10:00", "2026-01-02 10:30", "2026-01-02 12:00"],
                       "entry_time_ny": ["2026-01-02 10:05", "2026-01-02 10:35", "2026-01-02 12:05"],
                       "exit_time_ny": ["2026-01-02 11:00", "2026-01-02 11:30", "2026-01-02 12:30"]})
    assert list(mo.una_posicion_a_la_vez(tt)["entry_time_ny"]) == ["2026-01-02 10:05", "2026-01-02 12:05"]


# ====================================================================== baseline B1 / B2
def _eventos_prueba():
    if "ev" not in _C:
        e = pd.read_csv(os.path.join(par.RES_ZONAS, "eventos_zona_decision.csv"), sep=";")
        e = e[(e["fecha"] >= "2026-09-14") & (e["n_llegada"] <= 2)].reset_index(drop=True)
        _C["ev"] = e
    return _C["ev"]


def test_baseline_B1_B2_200_semillas_determinista():
    M = merc()
    ev = _eventos_prueba()
    assert len(ev) > 100
    p = {"IS": 0.3, "OOS": 0.3}
    b1 = mo.baseline(ev, M, 5, 9, "B1", p)
    assert M.P["BASELINE_SEEDS"] == 200 and b1["seed"].nunique() == 200 and set(b1["segmento"]) == {"OOS"}
    b1b = mo.baseline(ev, M, 5, 9, "B1", p, semillas=5)
    assert (b1.head(5).reset_index(drop=True).drop(columns=[]).equals(b1b.reset_index(drop=True)))     # misma semilla = mismo resultado
    assert b1["exp_evento_R"].nunique() > 50                                                               # semillas distintas = distinto
    b2 = mo.baseline(ev, M, 5, 9, "B2", p)
    assert not np.allclose(b1["exp_evento_R"].to_numpy(), b2["exp_evento_R"].to_numpy())
    # probabilidad 0: ninguna operacion; 1: operaciones en casi todos los eventos con ventana y stop valido
    z = mo.baseline(ev, M, 5, 9, "B1", 0.0, semillas=3)
    assert (z["n_operaciones"] == 0).all() and (z["exp_evento_R"] == 0).all()
    u = mo.baseline(ev, M, 5, 9, "B1", 1.0, semillas=3)
    assert (u["n_operaciones"] > 0.5 * len(ev)).all(), u["n_operaciones"].tolist()
    rs = mo.resumen_baseline(b1, real={"OOS": (0.0, 0.0)})
    assert rs.loc[0, "exp_evento_R_p5"] <= rs.loc[0, "exp_evento_R_mediana"] <= rs.loc[0, "exp_evento_R_p95"]
    assert 0 <= rs.loc[0, "exp_evento_R_patron_percentil"] <= 1
    rt = mo.escribir_baseline(b1, SALIDA_TMP, 9, 5)
    assert len(pd.read_csv(rt, sep=";")) == len(b1)
    print("   [baseline 5 min EMA 9, %d eventos OOS, p=0.3] B1 exp/evento mediana=%.4f p5=%.4f p95=%.4f ; B2 mediana=%.4f" %
          (len(ev), rs.loc[0, "exp_evento_R_mediana"], rs.loc[0, "exp_evento_R_p5"], rs.loc[0, "exp_evento_R_p95"],
           b2["exp_evento_R"].median()))


def test_baseline_tabla_coincide_con_run_y_B1_usa_la_direccion_de_la_zona():
    M = merc()
    S = M.serie(5, 9)
    mot = mo.Motor(M)
    rng = np.random.default_rng(7)
    js = rng.choice(np.flatnonzero((S.T.ap % 1440 >= 9 * 60 + 30) & (S.T.ap % 1440 < par.hhmm(M.P["ENTRY_END"]))
                                   & (S.T.ap > cg.str_am("2026-09-20"))), 40, replace=False)
    for d in (1, -1):
        tab = mo.tabla_resultados(mot, S, js, d)
        for j, v in zip(js, tab):
            sen = senal(5, 9, "long" if d > 0 else "short", S.T.ap[j - 1])
            r = mo.run(sen, "patron", "P", None, mercado=M).trades
            if len(r) == 0:
                assert np.isnan(v)
            else:
                assert abs(r.iloc[0]["R_resultado"] - v) < 1e-12
    ev = _eventos_prueba().head(60).copy()
    ev["lado"] = "COMPRAS"
    sol = mo.baseline(ev, M, 5, 9, "B1", 1.0, semillas=4)
    ev2 = ev.copy(); ev2["lado"] = "VENTAS"
    sol2 = mo.baseline(ev2, M, 5, 9, "B1", 1.0, semillas=4)
    assert not np.allclose(sol["sum_R"], sol2["sum_R"])


# ====================================================================== runner
def main(filtros):
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    if filtros:
        pruebas = [(n, f) for n, f in pruebas if any(x in n for x in filtros)]
    fallos = 0
    for n, f in pruebas:
        t = time.time()
        try:
            f()
            print("PASS %-66s %6.1fs" % (n, time.time() - t))
        except Exception:
            fallos += 1
            print("FAIL %-66s %6.1fs" % (n, time.time() - t))
            traceback.print_exc()
    print("%d pruebas, %d fallos" % (len(pruebas), fallos))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
