"""Pruebas de la base compartida (tarea 224). Sin pytest: corre con
    python -I pruebas_base.py            (todas)
    python -I pruebas_base.py swing ema  (solo las que tengan esas palabras en el nombre)
Las funciones test_* tambien sirven para pytest. Salida: PASS/FAIL por prueba; codigo de salida 1 si algo falla."""
import csv
import importlib.util
import os
import sys
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))          # carpeta codigo\ para poder hacer "import zonas"

import numpy as np                                 # noqa: E402

from zonas import cargador as cg                   # noqa: E402
from zonas import indicadores as ind               # noqa: E402
from zonas import parametros as par                # noqa: E402
from zonas.base import Base                        # noqa: E402
from zonas.calendario import Calendario            # noqa: E402

_B = {}


def base():
    if "b" not in _B:
        _B["b"] = Base()
    return _B["b"]


def _vera():
    """vera_sim.py de la etapa 1, cargado como modulo (referencia independiente)."""
    if "v" not in _B:
        sp = importlib.util.spec_from_file_location("vera_sim", os.path.join(par.PROYECTO, "codigo", "vera_sim.py"))
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        _B["v"] = m
    return _B["v"]


OFF_VERA = (np.datetime64("2000-01-01", "D") - np.datetime64("1970-01-01", "D")).astype(int) * 1440   # EPOCH de vera_sim -> 1970


def _vera_barras(tf, ini, fin):
    v = _vera()
    key = ("vb", tf, ini, fin)
    if key not in _B:
        bars = v.load(tf, ini, fin)
        _B[key] = bars
    return _B[key]


def _linea_crudo(wanted):
    """Lee el CSV congelado con el modulo csv (sin pandas ni numpy) y devuelve {'YYYY-MM-DD HH:MM': (o,h,l,c,v)}
    solo para los minutos pedidos. Es la agregacion 'a mano': independiente del cargador."""
    P = base().P
    out = {}
    with open(par.ruta_datos(P), encoding="ascii") as f:
        next(f)
        for r in csv.reader(f, delimiter=";"):
            k = r[0][:16]
            if k in wanted:
                out[k] = (float(r[1]), float(r[2]), float(r[3]), float(r[4]), int(r[5]))
    return out


def _minutos_barra(cierre_str, tf):
    """Los tf minutos 'YYYY-MM-DD HH:MM' con cierre en (cierre - tf, cierre]."""
    a = cg.str_am(cierre_str)
    return [cg.am_str(a - tf + 1 + i) for i in range(tf)]


# ====================================================================== datos y hash
def test_hash_ok_y_detecta_cambio():
    B = base()
    h = cg.verificar_hash(B.P)
    assert h == B.P["SERIE_SHA256"]
    malo = dict(B.P)
    malo["SERIE_SHA256"] = "0" * 64
    try:
        cg.verificar_hash(malo)
    except RuntimeError:
        return
    raise AssertionError("un hash distinto no fue detectado")


def test_serie_congelada():
    B = base()
    d = B.df1
    assert len(d) == 2670682
    assert cg.am_str(d["cierre"].iloc[-1]) == "2026-12-11 17:00"
    assert (np.diff(d["cierre"].to_numpy()) > 0).all()


# ====================================================================== CA14: alineacion a mano
def _cierres_a_probar(tf):
    b = base().barras(tf)
    pedidos = ["2026-12-11 09:30", "2026-12-11 09:35", "2026-12-11 17:00", "2020-03-02 18:05", "2020-03-02 18:10",
               "2024-03-11 09:30",   # lunes tras el cambio de hora de primavera
               "2024-11-04 09:35",   # lunes tras el cambio de hora de otono
               "2023-04-05 14:00"]   # sesion truncada
    c = b["cierre"].to_numpy()
    sel = []
    for s in pedidos:
        a = -(-cg.str_am(s) // tf) * tf                   # al multiplo de tf que cierra esa barra
        i = int(np.searchsorted(c, a))
        if i < len(c) and c[i] == a and cg.am_str(a) not in sel:
            sel.append(cg.am_str(a))
    # una barra con huecos (menos de tf velas de 1 min) en RTH
    rth = (cg.tod(c) > 9 * 60 + 30) & (cg.tod(c) <= 16 * 60) & (b["n1"].to_numpy() < tf) & (b["n1"].to_numpy() > 0)
    if rth.any():
        sel.append(cg.am_str(c[np.flatnonzero(rth)[0]]))
    rng = np.random.default_rng(12345)
    while len(sel) < 10:
        sel.append(cg.am_str(c[int(rng.integers(1000, len(c) - 1000))]))
    return sel[:10]


def _comprobar_barras_a_mano(tf):
    b = base().barras(tf)
    sel = _cierres_a_probar(tf)
    assert len(set(sel)) == 10, sel
    mins = {m for s in sel for m in _minutos_barra(s, tf)}
    crudo = _linea_crudo(mins)
    c = b["cierre"].to_numpy()
    for s in sel:
        a = cg.str_am(s)
        i = int(np.searchsorted(c, a))
        assert c[i] == a, "no existe la barra de %d min que cierra %s" % (tf, s)
        velas = [(m, crudo[m]) for m in _minutos_barra(s, tf) if m in crudo]
        assert velas, "sin velas de 1 min para " + s
        o = velas[0][1][0]; cl = velas[-1][1][3]
        h = max(x[1][1] for x in velas); l = min(x[1][2] for x in velas); v = sum(x[1][4] for x in velas)
        fila = b.iloc[i]
        assert (fila["o"], fila["h"], fila["l"], fila["c"], fila["v"], fila["n1"]) == (o, h, l, cl, v, len(velas)), \
            "barra %s: codigo %s, a mano %s" % (s, tuple(fila[["o", "h", "l", "c", "v", "n1"]]), (o, h, l, cl, v, len(velas)))
        assert fila["apertura"] == a - tf and fila["cierre_nominal"] == a
    return sel


def test_ca14_barras_2min_a_mano():
    _comprobar_barras_a_mano(2)


def test_ca14_barras_5min_a_mano():
    _comprobar_barras_a_mano(5)


def test_alineacion_30_60_240_y_conservacion():
    B = base()
    d = B.df1
    for tf in (2, 5, 30, 60):
        b = B.barras(tf)
        assert (b["cierre_nominal"].to_numpy() % tf == 0).all(), tf
        assert int(b["n1"].sum()) == len(d), "cada vela de 1 min debe caer en una sola barra (%d)" % tf
        assert int(b["v"].sum()) == int(d["v"].sum())
        assert (b["h"].to_numpy() >= b["l"].to_numpy()).all()
    b4 = B.barras(240)
    horas = set(np.unique(cg.tod(b4["cierre_nominal"].to_numpy()) // 60).tolist())
    assert horas == {2, 6, 10, 14, 18, 22}, horas              # 4 h alineada a las 18:00 NY
    assert int(b4["n1"].sum()) == len(d) and int(b4["v"].sum()) == int(d["v"].sum())
    # la barra 14:00-18:00 solo llega a las 17:00: parcial de 3 h, cerrada a las 17:00
    ult = b4[b4["parcial_fin"]]
    assert len(ult) > 1000 and (cg.tod(ult["cierre"].to_numpy()) == 17 * 60).all()
    # 4 h a mano: cierre 2026-12-11 14:00 y la parcial de ese dia
    for cierre, esperado_n1 in (("2026-12-11 14:00", 240), ("2026-12-11 18:00", 180)):
        mins = [cg.am_str(cg.str_am(cierre) - 240 + 1 + i) for i in range(240)]
        crudo = _linea_crudo(set(mins))
        velas = [crudo[m] for m in mins if m in crudo]
        a = cg.str_am(cierre)
        fila = b4[b4["cierre_nominal"] == a].iloc[0]
        assert len(velas) == esperado_n1 == fila["n1"], (cierre, len(velas), fila["n1"])
        assert (fila["o"], fila["h"], fila["l"], fila["c"], fila["v"]) == (
            velas[0][0], max(x[1] for x in velas), min(x[2] for x in velas), velas[-1][3], sum(x[4] for x in velas))


def test_barras_coinciden_con_vera_sim():
    """Las barras de 2 y 5 min del paquete son identicas a las de vera_sim.load (etapa 1) en un tramo."""
    B = base()
    ini, fin = "2026-09-14 18:01:00", "2026-12-11 17:00:00"
    a0, a1 = cg.str_am(ini), cg.str_am(fin)
    for tf in (2, 5):
        vb = _vera_barras(tf, ini, fin)
        b = B.barras(tf)
        b = b[(b["cierre"] >= a0) & (b["cierre"] <= a1)]
        assert len(b) == len(vb), (tf, len(b), len(vb))
        assert (b["cierre"].to_numpy() == np.array([x[1] for x in vb]) + OFF_VERA).all()
        for j, col in enumerate(("o", "h", "l", "c")):
            assert (b[col].to_numpy() == np.array([x[2 + j] for x in vb])).all(), (tf, col)


# ====================================================================== EMA, ATR
def test_ema_formula_a_mano():
    e = ind.ema([10, 11, 12], 3)           # alfa = 0.5
    assert list(e) == [10.0, 10.5, 11.25]
    e9 = ind.ema([1, 2], 9)                # alfa = 0.2
    assert abs(e9[1] - (0.2 * 2 + 0.8 * 1)) < 1e-15


def test_ema_coincide_con_vera_sim():
    B = base()
    ini, fin = "2026-09-14 18:01:00", "2026-12-11 17:00:00"
    a0, a1 = cg.str_am(ini), cg.str_am(fin)
    v = _vera()
    for tf in (5, 2):
        vb = _vera_barras(tf, ini, fin)
        cl = [x[5] for x in vb]
        b = B.barras(tf)
        seg = b[(b["cierre"] >= a0) & (b["cierre"] <= a1)]
        for n in (9, 20):
            ref = np.array(v.ema_series(cl, n))
            assert (ind.ema(seg["c"].to_numpy(), n) == ref).all(), "EMA %d en %d min: no es identica sobre el tramo" % (n, tf)
        # sobre la serie completa (arranca en 2019) el tramo coincide salvo el residuo de arranque (se disipa)
        full = ind.ema(b["c"].to_numpy(), 9)
        i0 = int(np.flatnonzero(b["cierre"].to_numpy() >= a0)[0])
        dif = np.abs(full[i0 + 1000:i0 + len(seg)] - np.array(v.ema_series(cl, 9))[1000:])
        assert dif.max() < 1e-9, dif.max()


def test_estado_y_cruces():
    c = np.array([10, 10, 9, 9, 11, 11, 8.0]); e = np.array([10, 9, 10, 9, 10, 11, 10.0])
    est = ind.estado_ema(c, e)
    assert list(est) == [0, 1, -1, -1, 1, 1, -1], list(est)       # iguales conservan el estado; el primero queda en 0
    assert list(ind.cruces(est)) == [0, 0, -1, 0, 1, 0, -1]


def test_atr_a_mano():
    a = ind.atr([10, 12, 11], [8, 9, 9], [9, 11, 10], 2)
    assert list(a) == [2.0, 2.5, 2.25], list(a)
    s = ind.atr([10, 12, 11], [8, 9, 9], [9, 11, 10], 2, metodo="sma")
    assert np.isnan(s[0]) and s[1] == 2.5 and s[2] == 2.5


def test_ema_atr_no_miran_al_futuro_truncado():
    b = base().barras(30)
    h, l, c = b["h"].to_numpy(), b["l"].to_numpy(), b["c"].to_numpy()
    e = ind.ema(c, 9); a = ind.atr(h, l, c, 14)
    for t in (5000, 41234, 77777):
        assert (ind.ema(c[:t + 1], 9) == e[:t + 1]).all()
        assert (ind.atr(h[:t + 1], l[:t + 1], c[:t + 1], 14) == a[:t + 1]).all()


# ====================================================================== swing
def _swing_vera(bars, S):
    v = _vera()
    LL, LH = v.swings_spec(bars, S)
    n = len(bars)
    lk = np.array([x[0] if x else -1 for x in LL]); lp = np.array([x[1] if x else np.nan for x in LL])
    hk = np.array([x[0] if x else -1 for x in LH]); hp = np.array([x[1] if x else np.nan for x in LH])
    return lk, lp, hk, hp


def _igual(a, b):
    return np.array_equal(a, b, equal_nan=True)


def test_swing_coincide_con_etapa1():
    """Misma definicion que vera_sim.swings_spec (fuerza bruta) y su port de UpdateSwings, barra por barra."""
    S = base().P["SWING_STRENGTH"]
    ini, fin = "2026-09-14 18:01:00", "2026-12-11 17:00:00"
    v = _vera()
    for tf in (5, 2):
        vb = _vera_barras(tf, ini, fin)
        h = np.array([x[3] for x in vb]); l = np.array([x[4] for x in vb])
        ours = ind.swings(h, l, S)
        ref = _swing_vera(vb, S)
        for a, b_, nombre in zip(ours, ref, ("lk", "lpx", "hk", "hpx")):
            assert _igual(a, b_), "swing %s distinto de vera_sim.swings_spec en %d min" % (nombre, tf)
        LL, LH = v.swings_code(vb, S)       # el port literal del codigo de NinjaScript tambien
        lk = np.array([x[0] if x else -1 for x in LL]); hk = np.array([x[0] if x else -1 for x in LH])
        assert _igual(ours[0], lk) and _igual(ours[2], hk), "distinto del port de UpdateSwings"


def test_swing_a_mano():
    h = np.array([1, 2, 3, 9, 3, 2, 1, 5.0]); l = h - 0.5
    lk, lp, hk, hp = ind.swings(h, l, 3)
    assert list(hk) == [-1, -1, -1, -1, -1, -1, 3, 3]      # swing high en k=3, se conoce en k+3 = 6
    assert hp[5] != hp[5] and hp[6] == 9.0                 # en t=5 todavia no existe (NaN)
    assert list(lk) == [-1] * 8                            # el 1.0 del final no tiene 3 barras a la derecha


def test_swing_no_mira_al_futuro_truncado_y_control_negativo():
    S = base().P["SWING_STRENGTH"]
    b = base().barras(5)
    h, l = b["h"].to_numpy(), b["l"].to_numpy()
    full = ind.swings(h, l, S)
    for t in (3000, 150000, 400001):
        cut = ind.swings(h[:t + 1], l[:t + 1], S)
        for a, c_ in zip(full, cut):
            assert _igual(a[:t + 1], c_), "el swing cambia al truncar los datos en %d: mira al futuro" % t
    # control negativo: la version que ve el swing sin esperar k+S SI cambia con el truncado
    fl = ind.swings_con_mirada_al_futuro(h, l, S)
    t = 150000
    cl_ = ind.swings_con_mirada_al_futuro(h[:t + 1], l[:t + 1], S)
    cambio = any(not _igual(a[:t + 1], c_) for a, c_ in zip(fl, cl_))
    assert cambio, "el control negativo no detecto nada: la prueba no distingue"


# ====================================================================== calendario
def test_calendario_conteos_etapa1():
    cal = base().cal
    assert cal.n_candidatas() == 1731                    # sesiones de split.json / data-range.csv
    assert cal.n_utilizables() == 1719                   # menos los 12 dias de roll delgado (sensibilidad de split-explicacion)
    s = cal.sesiones
    assert int(s[s["roll_delgado"] & s["candidata"]].shape[0]) == 12
    assert int((s["utilizable"] & (s["segmento"] == "IS")).sum()) > 0
    assert cal.sesiones.loc[cal.dias_utilizables[0], "fecha"] >= "2020-03-02"


def test_dias_excluidos_quedan_fuera():
    B = base(); cal = B.cal
    util = set(cg.dia_str(d) for d in cal.dias_utilizables)
    with open(os.path.join(par.RES_ETAPA1, "sesiones-excluidas.csv"), encoding="utf-8") as f:
        excl = [r["fecha"] for r in csv.DictReader(f, delimiter=";")]
    assert len(excl) == 39
    assert not (set(excl) & util)
    with open(os.path.join(par.RES_ETAPA1, "roll-sesiones-solape.csv"), encoding="utf-8") as f:
        delg = [r["sesion"] for r in csv.DictReader(f, delimiter=";") if r["contrato_delgado"] == "True"]
    delg_rango = [d for d in delg if d >= B.P["USABLE_START"]]
    assert len(delg_rango) == 13 and not (set(delg_rango) & util)    # 13 en el rango; uno (2020-03-12) ya estaba excluido
    # los 4 dias laborables sin velas (hueco real) y una sesion con hueco RTH no entran en ningun conteo
    for f_ in ("2025-12-26", "2025-12-31", "2026-07-17", "2023-04-05", "2020-03-09"):
        assert f_ not in util
    # no entran en el volumen normal: la ventana de la sesion siguiente salta el dia excluido
    d_sig = cg.str_dia("2020-03-10")
    prev = [cg.dia_str(d) for d in cal.previas_utilizables(d_sig, 5)]
    assert "2020-03-09" not in prev and (not prev or prev[-1] < "2020-03-10")
    # las primeras 25 sesiones utilizables no generan eventos
    s = cal.sesiones
    assert int(s["apta_eventos"].sum()) == cal.n_utilizables() - B.P["SKIP_FIRST_SES"]
    primeras = s[s["utilizable"]].sort_values("dia").head(B.P["SKIP_FIRST_SES"])
    assert not primeras["apta_eventos"].any()


def test_medios_dias_y_plano():
    cal = base().cal; P = base().P
    s = cal.sesiones
    h = s[s["medio_dia"] & s["utilizable"]]
    assert len(h) >= 50
    assert ((h["cierre_real_min"] == 13 * 60) & (h["plano_min"] == 12 * 60)).any()
    r = h[h["cierre_real_min"] == 13 * 60 + 15]
    assert len(r) > 0 and (r["plano_min"] == 12 * 60 + 15).all()
    assert (h["entry_end_min"] == h["plano_min"]).all()                 # ENTRY_END (13:00) cae despues del plano de un medio dia (12:00 o 12:15): se corta en el plano
    normal = s[s["utilizable"] & ~s["medio_dia"]]
    assert (normal["plano_min"] == 15 * 60).all() and (normal["entry_end_min"] == par.hhmm(P["ENTRY_END"])).all()
    assert (normal["entry_end_v1_min"] == 14 * 60 + 30).all()


def test_split_y_rolls():
    cal = base().cal
    assert cal.segmento(cg.str_dia("2024-11-22")) == "IS" and cal.segmento(cg.str_dia("2024-11-25")) == "OOS"
    r = cal.primer_roll_posterior(cg.str_dia("2024-12-10"))
    assert cg.dia_str(r) == "2024-12-16"
    assert cal.primer_roll_posterior(cg.str_dia("2026-12-11")) is None
    assert cg.dia_str(cal.primer_roll_posterior(cg.str_dia("2026-09-13"))) == "2026-09-14"
    assert cal.primer_roll_posterior(cg.str_dia("2026-09-14")) is None      # estrictamente posterior: el del dia no cuenta


def test_hora_930_ny_en_invierno_y_verano():
    """La vela que cierra a las 09:31 (la de 09:30) existe en dias de invierno, verano y de cambio de hora."""
    d = base().df1
    c = d["cierre"].to_numpy()
    for dia in ("2024-01-16", "2024-07-16", "2024-03-11", "2024-11-04", "2025-03-10", "2025-11-03"):
        a = cg.str_am(dia + " 09:31")
        i = int(np.searchsorted(c, a))
        assert c[i] == a, dia
    # la sesion del lunes 2024-03-11 abre el domingo 18:01 (primera vela)
    sd = cg.str_dia("2024-03-11")
    primera = c[np.flatnonzero(d["sesion"].to_numpy() == sd)[0]]
    assert cg.am_str(primera)[-5:] in ("18:01", "18:02", "18:03", "18:04", "18:05") and cg.am_str(primera)[:10] == "2024-03-10"


# ====================================================================== volumen normal (CA10)
def _vol_a_mano(B, cierre_nominal_str, n=20):
    """Volumen normal de la barra de 30 min que cierra a esa hora, a mano: suma de las 30 velas de 1 min de la
    misma franja en cada una de las n sesiones utilizables previas, y mediana. Independiente de volumen_normal()."""
    d = B.df1
    am = d["cierre"].to_numpy(); v = d["v"].to_numpy(); ses = d["sesion"].to_numpy()
    a = cg.str_am(cierre_nominal_str)
    sd = int(cg.sesion_de(a))
    vals = []
    for s_prev in B.cal.previas_utilizables(sd, n):
        # misma hora de reloj en la sesion s_prev: de 18:30 a 23:30 cae el dia calendario anterior; el resto, el mismo
        tod_ = a % 1440
        dia_cal = s_prev - 1 if tod_ >= 18 * 60 else s_prev
        cn = dia_cal * 1440 + tod_
        m = (am > cn - 30) & (am <= cn) & (ses == s_prev)
        if m.any():
            vals.append(int(v[m].sum()))
    return float(np.median(vals)) if len(vals) >= B.P["VOLNORM_MIN_OBS"] else float("nan")


def test_ca10_volumen_normal_a_mano():
    B = base()
    b = B.barras(30)
    normal, ratio = ind.volumen_normal(b, B.cal, B.P)
    c = b["cierre_nominal"].to_numpy()
    for s in ("2026-12-11 10:00", "2026-12-11 13:30", "2024-03-11 09:30", "2023-06-14 22:30", "2021-02-10 03:00"):
        i = int(np.searchsorted(c, cg.str_am(s)))
        assert c[i] == cg.str_am(s), s
        esperado = _vol_a_mano(B, s)
        assert normal[i] == esperado, "%s: codigo %s, a mano %s" % (s, normal[i], esperado)
        assert abs(ratio[i] - b["v"].iloc[i] / esperado) < 1e-12


def test_ca10_dato_futuro_no_cambia_el_volumen_normal_pasado():
    B = base(); P = B.P
    cols = ["cierre", "o", "h", "l", "c", "v", "sesion", "apertura", "cierre_nominal", "t_known", "n1", "parcial_fin"]
    n_full, _ = ind.volumen_normal(B.barras(30), B.cal, P)
    for corte in ("2021-06-16", "2024-02-14", "2026-03-25"):
        D = cg.str_dia(corte)
        d = B.df1[cols].copy()
        fut = d["sesion"].to_numpy() > D
        # 1) valores futuros multiplicados por 1000
        d1 = d.copy(); d1.loc[fut, "v"] = d1.loc[fut, "v"] * 1000
        b1 = cg.remuestrear(d1, 30, P); cal1 = Calendario(d1, P)
        n1, _ = ind.volumen_normal(b1, cal1, P)
        # 2) datos futuros eliminados (truncado)
        d2 = d[~fut]
        b2 = cg.remuestrear(d2, 30, P); cal2 = Calendario(d2, P)
        n2, _ = ind.volumen_normal(b2, cal2, P)
        pas = B.barras(30)["sesion"].to_numpy() <= D
        assert _igual(n_full[pas], n1[pas]), "un dato futuro cambio el volumen normal de un dia pasado (%s)" % corte
        assert _igual(n_full[pas], n2[:int(pas.sum())]), "el truncado cambio el volumen normal (%s)" % corte
        # control negativo: una ventana corrida hacia adelante (usa la sesion propia y futuras) SI cambia
        neg_a, _ = ind.volumen_normal(B.barras(30), B.cal, P, _desfase=2)
        neg_b, _ = ind.volumen_normal(b1, cal1, P, _desfase=2)
        assert not _igual(neg_a[pas], neg_b[pas]), "el control negativo no distingue"


# ====================================================================== parametros
SECCION6 = ["ZN_BAND_PTS", "PD", "PW", "ON", "S60", "S4H", "ZB_TF_MIN", "ZB_ATR_N", "ZB_BASE_MIN", "ZB_BASE_MAX",
            "ZB_BASE_RANGE_ATR", "ZB_EXIT_BARS_MAX", "ZB_EXIT_DISP_ATR", "ZB_EXIT_VOL_RATIO", "ZB_VOL_NORMAL",
            "ZB_MAX_AGE_SES", "ZB_TOUCH_GAP_MIN", "ZB_DEDUP_OVERLAP", "ZB_RECOVER_MIN", "SKIP_FIRST_SES",
            "EV_TTL_MIN", "AG_RECENT_BARS", "AG_PRIOR_BARS", "AG_RATIO", "AG_EXTREME_PCT", "ACC_MIN_MIN",
            "ACC_RANGE_ATR", "CONF_BARS_MAX", "EMA_WARMUP_BARS", "SLIPPAGE_TICKS", "COMMISSION_PER_SIDE_USD",
            "ENTRY_END", "FLAT_TIME", "BOOT_RESAMPLES", "BASELINE_SEEDS", "ENTRY_END_V1", "ZB_TF_MIN_V3"]


def test_parametros_completos_y_borrador():
    P = par.cargar()
    faltan = [k for k in SECCION6 if k not in P]
    assert not faltan, faltan
    assert P["_estado"].startswith("CONGELADO")      # el JSON se congelo (tarea 227); antes era BORRADOR_SIN_CONGELAR
    assert P["ZN_BAND_PTS"] == 5 and P["ZB_BASE_RANGE_ATR"] == 2.0 and P["ACC_MIN_MIN"] == 15
    assert P["COMMISSION_PER_SIDE_USD"] is None
    assert P["ENTRY_END"] == "13:00" and P["FLAT_TIME"] == "15:00" and P["BOOT_RESAMPLES"] == 10000


def test_cambiar_parametro_cambia_el_resultado():
    """Prueba de que el valor viene del JSON y no del codigo: otra fuerza de swing da otro resultado."""
    b = base().barras(5)
    h, l = b["h"].to_numpy()[:50000], b["l"].to_numpy()[:50000]
    a = ind.swings(h, l, 3); c = ind.swings(h, l, 2)
    assert not _igual(a[0], c[0])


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
            print("PASS %-62s %5.1fs" % (n, time.time() - t))
        except Exception:
            fallos += 1
            print("FAIL %-62s %5.1fs" % (n, time.time() - t))
            traceback.print_exc()
    print("%d pruebas, %d fallos" % (len(pruebas), fallos))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
