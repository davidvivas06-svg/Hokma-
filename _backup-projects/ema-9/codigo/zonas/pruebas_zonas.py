"""Pruebas de zonas y eventos (tarea 225). Sin pytest:
    python -I pruebas_zonas.py                (todas; las de truncado tardan ~2 min)
    python -I pruebas_zonas.py llegada rota   (solo las que tengan esas palabras en el nombre)
Salida: PASS/FAIL por prueba; codigo de salida 1 si algo falla. La prueba de truncado escribe prueba_truncado.md."""
import os
import sys
import time
import traceback
from types import SimpleNamespace

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import numpy as np                                  # noqa: E402
import pandas as pd                                 # noqa: E402

from zonas import cargador as cg                    # noqa: E402
from zonas import fuentes as fu                     # noqa: E402
from zonas import parametros as par                 # noqa: E402
from zonas import toques as tq                      # noqa: E402
from zonas.base import Base                         # noqa: E402
from zonas.construir import construir, recortar     # noqa: E402

_B = {}


def base():
    if "b" not in _B:
        _B["b"] = Base()
    return _B["b"]


def completo():
    if "r" not in _B:
        _B["r"] = construir(base())
    return _B["r"]


# ------------------------------------------------------------------ ctx sintetico para llegadas y rota
def ctx_sint(c, h=None, l=None, t0=1000, gap=30, tf_rota=None):
    """Serie de 1 min sintetica: cierres c, maximos h, minimos l (por defecto = c), una sola sesion utilizable."""
    n = len(c)
    c = np.asarray(c, dtype=float)
    h = c.copy() if h is None else np.asarray(h, dtype=float)
    l = c.copy() if l is None else np.asarray(l, dtype=float)
    T = t0 + np.arange(n)
    ctx = SimpleNamespace(cierre=T, h=h, l=l, c=c, ses=np.full(n, 5), util=np.ones(n, dtype=bool), gap=gap, recover=30)
    if tf_rota is not None:
        ctx.rb = lambda tf: tf_rota
    return ctx


def zona(lado="COMPRAS", lo=100.0, hi=110.0, nace=1000, rota=()):
    return {"lado": lado, "lo": lo, "hi": hi, "nace": nace, "lim_dia": 6, "rota": list(rota)}


def test_llegada_desde_arriba_cuenta_y_reentrada_dentro_de_30_min_no():
    # cierre 130 (arriba), baja a la franja (llegada 1), sale 10 min, vuelve (no cuenta: < 30 min fuera), sale 40 min, vuelve (llegada 2)
    c = [130] * 5 + [105] * 3 + [125] * 10 + [105] * 3 + [125] * 40 + [105] * 2
    ctx = ctx_sint(c)
    g, prev = tq.llegadas(ctx, zona(), "rango")
    assert list(g) == [5, 5 + 3 + 10 + 3 + 40], list(g)
    assert list(prev) == [130, 125]


def test_llegada_desde_el_lado_equivocado_no_cuenta():
    # COMPRAS exige llegar desde arriba; llegar desde abajo no es llegada
    c = [80] * 5 + [105] * 3 + [80] * 40
    g, _ = tq.llegadas(ctx_sint(c), zona("COMPRAS"), "rango")
    assert len(g) == 0
    g, _ = tq.llegadas(ctx_sint(c), zona("VENTAS"), "rango")
    assert list(g) == [5]


def test_toque_variante_rango_cuenta_mecha_variante_cierre_no():
    c = np.array([130.0] * 5 + [125.0] * 5)
    h = c.copy(); l = c.copy(); l[5] = 108          # mecha que entra a la franja; el cierre queda fuera
    g, _ = tq.llegadas(ctx_sint(c, h, l), zona(), "rango")
    assert list(g) == [5]
    g, _ = tq.llegadas(ctx_sint(c, h, l), zona(), "cierre")
    assert len(g) == 0
    c2 = np.array([130.0] * 5 + [105.0] * 3)         # cierre dentro: cuenta en las dos
    for v in ("rango", "cierre"):
        g, _ = tq.llegadas(ctx_sint(c2), zona(), v)
        assert list(g) == [5], v


def test_llegada_no_cuenta_en_el_minuto_de_nacimiento_ni_antes():
    c = [105] * 3 + [130] * 40 + [105] * 3
    ctx = ctx_sint(c)
    g, _ = tq.llegadas(ctx, zona(nace=1000 + 1), "rango")       # nace en la vela 1; la 0 y la 1 no cuentan
    assert list(g) == [43]
    # el precio nacio DENTRO de la franja: salir y volver cuenta solo tras 30 min fuera
    c = [105] * 3 + [130] * 10 + [105] * 3 + [130] * 40 + [105] * 3
    g, _ = tq.llegadas(ctx_sint(c), zona(nace=1000 + 1), "rango")
    assert list(g) == [3 + 10 + 3 + 40], list(g)


def test_llegada_bloqueada_en_espera_de_rota_y_libre_tras_recuperar():
    c = [130] * 5 + [105] * 2 + [130] * 40 + [105] * 2 + [130] * 40 + [105] * 2
    base_ = 1000
    t_espera = base_ + 5 + 2 + 40 + 2 + 5                       # llegada 2 dentro de la espera
    # rota conocida en base_+40, reanuda en base_+60: la llegada 2 (indice 47 -> t=1047) cae dentro de (1040, 1060]
    g, _ = tq.llegadas(ctx_sint(c), zona(rota=[(base_ + 40, base_ + 60)]), "rango")
    assert list(g) == [5, 5 + 2 + 40 + 2 + 40], list(g)       # la llegada del indice 47 (t=1047) se pierde; la de 89 si cuenta
    # rota permanente en 1040: la llegada posterior ya no cuenta, la anterior si
    g, _ = tq.llegadas(ctx_sint(c), zona(rota=[(base_ + 40, None)]), "rango")
    assert list(g) == [5], list(g)
    # la llegada del MISMO minuto en que se conoce la rota si cuenta
    g, _ = tq.llegadas(ctx_sint(c), zona(rota=[(base_ + 5, None)]), "rango")
    assert list(g) == [5], list(g)


def test_minutos_de_sesiones_no_utilizables_se_ignoran():
    c = [130] * 5 + [105] * 3
    ctx = ctx_sint(c)
    ctx.util[5:] = False
    g, _ = tq.llegadas(ctx, zona(), "rango")
    assert len(g) == 0


def _rb(cierres, t0=1000, paso=30):
    n = len(cierres)
    tk = t0 + paso * np.arange(n)
    return (tk, np.asarray(cierres, dtype=float), np.full(n, 5), np.ones(n, dtype=bool))


def test_rota_recuperacion_y_muerte():
    ctx = ctx_sint([120] * 3, tf_rota=_rb([120, 120, 95, 105, 120]))      # arma (cierre 120 > 110); rota en la barra 2 (95 < 100); vuelve dentro en la 3
    z = zona(nace=900)
    assert tq.rota_intervalos(ctx, z, 30, 6) == [(1060, 1090)]
    ctx = ctx_sint([120] * 3, tf_rota=_rb([120, 120, 95, 90, 120]))       # no vuelve a la franja: muere
    assert tq.rota_intervalos(ctx, zona(nace=900), 30, 6) == [(1060, None)]
    ctx = ctx_sint([120] * 3, tf_rota=_rb([120, 120, 95, 120, 120, 95, 105]))   # rota, sale por arriba (no dentro) -> muere en la primera
    assert tq.rota_intervalos(ctx, zona(nace=900), 30, 6) == [(1060, None)]
    ctx = ctx_sint([120] * 3, tf_rota=_rb([120, 120, 95, 100, 120, 95, 105]))   # rota, vuelve dentro (cierre = borde bajo cuenta), rota de nuevo, vuelve
    assert tq.rota_intervalos(ctx, zona(nace=900), 30, 6) == [(1060, 1090), (1150, 1180)]


def test_rota_no_antes_de_armada():
    # COMPRAS con el precio ya por debajo de la franja desde el nacimiento: no hay rota (la zona aun no esta armada)
    ctx = ctx_sint([90] * 5, tf_rota=_rb([90, 90, 90]))
    assert tq.rota_intervalos(ctx, zona(nace=900), 30, 6) == []
    # el precio sube sobre la franja (armada en el minuto 920) y despues cae por debajo: rota en la barra de 30 min que cierra a las 960
    c = [90] * 20 + [120] * 40
    ctx = ctx_sint(c, t0=900, tf_rota=_rb([90, 120, 90], t0=900))
    assert tq.rota_intervalos(ctx, zona(nace=900), 30, 6) == [(960, None)]


def test_solape():
    assert tq.solape(0, 10, 0, 10) == 1.0
    assert tq.solape(0, 10, 5, 15) == 0.5
    assert tq.solape(0, 10, 12, 20) == 0.0
    assert tq.solape(0, 20, 5, 10) == 1.0        # contra la franja mas angosta
    assert tq.solape(5, 5, 0, 10) == 1.0 and tq.solape(5, 5, 6, 10) == 0.0


# ------------------------------------------------------------------ ACUM con barras sinteticas
def _base_sint(vol_salida, direccion=1, n_dias=40):
    """40 sesiones de barras de 30 min (volumen 100, rango 10 constante) y una barra final de salida con el volumen pedido."""
    P = par.cargar()
    filas = []
    for d in range(n_dias):
        dia = 20000 + d
        for k in range(1, 49):
            cierre = dia * 1440 + 30 * k - 6 * 60 + 6 * 60 * 0   # reloj de pared; la sesion sale de sesion_de
            filas.append((cierre, d, k))
    cierres = np.array([f[0] for f in filas], dtype="int64")
    n = len(cierres)
    c = np.full(n, 1000.0); h = c + 5; l = c - 5; v = np.full(n, 100, dtype="int64")
    ult = n - 1
    # historia quieta (rango 10, ATR 10): la base mas larga son las 8 barras anteriores a la salida (maximo de la spec)
    c[ult] = 1000 + 40 * direccion; h[ult] = c[ult] + 3; l[ult] = c[ult] - 3
    v[ult] = vol_salida
    b = pd.DataFrame({"apertura": cierres - 30, "cierre": cierres, "cierre_nominal": cierres, "t_known": cierres,
                      "o": c, "h": h, "l": l, "c": c, "v": v, "n1": 30, "sesion": cg.sesion_de(cierres), "parcial_fin": False})
    ses = np.unique(b["sesion"].to_numpy())
    cal = SimpleNamespace(dias_utilizables=ses, rolls=np.array([], dtype="int64"),
                          utilizable=lambda s: np.isin(np.asarray(s), ses))
    return SimpleNamespace(P=P, cal=cal, barras=lambda tf: b), b


def test_acum_detecta_salida_con_volumen_y_el_lado():
    for direccion, lado in ((1, "COMPRAS"), (-1, "VENTAS")):
        bs, b = _base_sint(vol_salida=300, direccion=direccion)
        zs = fu.acum_candidatas(bs, {})
        assert len(zs) == 1, zs
        z = zs[0]
        assert z["lado"] == lado and z["n_base"] == 8
        assert abs(z["hi"] - 1005.0) < 1e-9 and abs(z["lo"] - 995.0) < 1e-9
        assert z["nace"] == int(b["t_known"].iloc[-1])               # nace al cierre de la barra de salida, no antes
        assert abs(z["vol_ratio"] - 3.0) < 1e-9


def test_acum_sin_volumen_fuerte_no_hay_zona():
    bs, _ = _base_sint(vol_salida=120)      # razon 1.2 < 1.5
    assert fu.acum_candidatas(bs, {}) == []


def test_acum_no_mira_el_futuro_no_hay_zona_si_la_salida_es_la_barra_siguiente_al_corte():
    bs, b = _base_sint(vol_salida=300)
    b2 = b.iloc[:-1].reset_index(drop=True)          # se corta justo antes de la barra de salida
    bs2 = SimpleNamespace(P=bs.P, cal=bs.cal, barras=lambda tf: b2)
    assert fu.acum_candidatas(bs2, {}) == []


# ------------------------------------------------------------------ datos reales
def test_on_se_fija_a_las_0930_y_pd_pw_nacen_a_las_0930():
    r = completo()
    z = r.zonas
    for f in ("ON", "PD", "PW"):
        horas = z[z["fuente"] == f]["nace"].str[11:].unique()
        assert list(horas) == ["09:30"], (f, horas)


def test_niveles_dos_lados_cada_uno_con_su_contador():
    r = completo()
    z = r.zonas[r.zonas["fuente"] == "PD"]
    g = z.groupby("nivel_id")["lado"].apply(lambda s: sorted(s))
    assert (g.apply(lambda x: x == ["COMPRAS", "VENTAS"])).all()


def test_ninguna_zona_opera_despues_de_un_roll_posterior_a_su_nacimiento():
    r = completo()
    cal = r.base.cal
    for z in r.zonas_l:
        if len(z["gi"]) == 0:
            continue
        ult_dia = int(r.ctx.ses[z["gi"][-1]])
        rp = cal.primer_roll_posterior(z["nace_dia"])
        assert rp is None or ult_dia < rp, (z["zona_id"], ult_dia, rp)


def test_ningun_evento_antes_de_las_0930_ni_despues_del_fin_ni_en_las_primeras_25_sesiones():
    r = completo()
    ev = r.eventos
    cal = r.base.cal
    S = cal.sesiones
    dia = np.array([cg.str_dia(f) for f in ev["fecha"]])
    tod = ev["cierre_am"].to_numpy() % 1440
    assert (tod >= 571).all()
    assert (tod <= S["entry_end_v1_min"].reindex(dia).to_numpy()).all()
    assert (ev["hasta_1330"] == (tod <= S["entry_end_min"].reindex(dia).to_numpy()).astype(int)).all()
    assert S["apta_eventos"].reindex(dia).to_numpy().all()
    assert S["utilizable"].reindex(dia).to_numpy().all()
    primer = cal.dias_utilizables[int(r.base.P["SKIP_FIRST_SES"])]
    assert dia.min() >= primer


def test_numero_de_llegada_es_consecutivo_por_zona_en_todas_las_llegadas():
    r = completo()
    for z in r.zonas_l:
        g = z["gi"]
        assert len(g) == 0 or (np.diff(r.ctx.cierre[g]) >= int(r.base.P["ZB_TOUCH_GAP_MIN"])).all()


def test_segmento_por_fecha_de_llegada():
    r = completo()
    ev = r.eventos
    assert (ev[ev["fecha"] < "2024-11-25"]["segmento"] == "IS").all()
    assert (ev[ev["fecha"] >= "2024-11-25"]["segmento"] == "OOS").all()


def test_decision_sin_duplicados_y_no_mas_que_los_eventos():
    r = completo()
    ev, dec = r.eventos, r.decision
    assert dec["dec_id"].is_unique
    assert len(dec) < len(ev)
    anc = ev[ev["es_ancla"] == 1]
    assert len(anc) == len(dec)
    assert ev.groupby("dec_id")["es_ancla"].sum().eq(1).all()
    # cada grupo: mismo lado y fecha, y todo miembro llega a <= 30 min del ancla
    g = ev.groupby("dec_id")
    assert (g["lado"].nunique() == 1).all() and (g["fecha"].nunique() == 1).all()
    assert ((g["cierre_am"].max() - g["cierre_am"].min()) <= int(r.base.P["R9B_ARRIVAL_WINDOW_MIN"])).all()
    # el ancla es la primera llegada del grupo
    primero = g["cierre_am"].min()
    assert (anc.set_index("dec_id")["cierre_am"] == primero.reindex(anc["dec_id"]).to_numpy()).all()


def test_ningun_valor_numerico_de_la_spec_esta_fijo_en_el_codigo_de_zonas():
    import re
    prohibidos = [r"\b1\.5\b", r"\b0\.75\b", r"\b2\.0\b", r"\b180\b", r"\b13:30\b", r"\b25\b(?!\d)"]
    for nombre in ("fuentes.py", "toques.py", "construir.py"):
        txt = open(os.path.join(AQUI, nombre), encoding="utf-8").read()
        sin_doc = re.sub(r'""".*?"""', "", txt, flags=re.S)
        sin_doc = re.sub(r"#.*", "", sin_doc)
        sin_doc = re.sub(r'"[^"\n]*"', '""', sin_doc)
        for p in prohibidos:
            assert not re.search(p, sin_doc), (nombre, p)


# ------------------------------------------------------------------ truncado
def _clave_zonas(R, corte):
    return {(z["fuente"], z["lado"], round(z["lo"], 4), round(z["hi"], 4), z["nace"]) for z in R.zonas_l if z["nace"] <= corte}


def _eventos_hasta(R, corte):
    cols = ["fuente", "lado", "borde_bajo", "borde_alto", "cierre_am", "n_llegada", "dist_previo_pts", "precio_930", "dist_930_pts",
            "vol_llegada", "vol30_ratio_prev", "nace", "nace_antes_0930", "edad_zona_ses", "sesgo_diario", "a_favor",
            "recuperada_antes", "hasta_1330", "fecha", "segmento"]
    d = R.eventos[R.eventos["cierre_am"] <= corte][cols]
    return d.sort_values(["cierre_am", "fuente", "lado", "borde_bajo"]).reset_index(drop=True)


def _rota_hasta(R, corte):
    out = set()
    for z in R.zonas_l:
        if z["nace"] > corte:
            continue
        for rk, rs in z["rota"]:
            if rk <= corte:
                out.add((z["fuente"], z["lado"], round(z["lo"], 4), z["nace"], rk, rs if (rs is not None and rs <= corte) else None))
    return out


def _decision_hasta(R, corte, ventana):
    d = R.decision
    d = d[d["cierre_am"] <= corte - ventana]
    return d[["fecha", "hora_llegada", "lado", "n_llegada", "fuentes"]].sort_values(["hora_llegada", "lado"]).reset_index(drop=True)


def comparar_corte(corte, control=False):
    """(zonas distintas, rotas distintas, filas de eventos distintas, decision distinta, n zonas, n eventos) entre la corrida completa
    y la recortada en `corte`; solo lo conocido hasta el corte."""
    b = base()
    if control:
        if "full_ctrl" not in _B:
            _B["full_ctrl"] = construir(b, control_futuro=True)
        full = _B["full_ctrl"]
    else:
        full = completo()
    tr = construir(recortar(b, corte), control_futuro=control)
    kf, kt = _clave_zonas(full, corte), _clave_zonas(tr, corte)
    zdif = len(kf ^ kt)
    rdif = len(_rota_hasta(full, corte) ^ _rota_hasta(tr, corte))
    ef, et = _eventos_hasta(full, corte), _eventos_hasta(tr, corte)
    edif = 0 if ef.equals(et) else max(len(ef), len(et)) if len(ef) != len(et) else int((ef != et).any(axis=1).sum())
    w = int(b.P["R9B_ARRIVAL_WINDOW_MIN"])
    ddif = 0 if _decision_hasta(full, corte, w).equals(_decision_hasta(tr, corte, w)) else 1
    return zdif, rdif, edif, ddif, len(kf), len(ef)


def _cortes(b):
    """Tres cortes pedidos por la spec (CA2) mas uno: un dia de roll, un medio dia y dos dias normales. Hora de corte en el borde de
    las barras de 4 h (10:00 o 14:00 NY) para que ninguna barra quede incompleta."""
    cal = b.cal
    roll = int(cal.rolls[len(cal.rolls) // 2])                        # sesion de roll (el roll ocurre en su apertura)
    medio = sorted(cg.str_dia(f) for f in cal.early)[len(cal.early) // 2]
    return [("dia de roll %s 10:00" % cg.dia_str(roll), roll * 1440 + 600),
            ("medio dia %s 10:00" % cg.dia_str(medio), medio * 1440 + 600),
            ("dia normal 2023-05-17 14:00", cg.str_dia("2023-05-17") * 1440 + 840),
            ("dia normal 2025-02-11 10:00", cg.str_dia("2025-02-11") * 1440 + 600)]


def test_truncado_zonas_eventos_y_decision_no_cambian():
    b = base()
    filas = []
    for nombre, corte in _cortes(b):
        zd, rd, ed, dd, nz, ne = comparar_corte(corte)
        filas.append((nombre, zd, rd, ed, dd, nz, ne))
        assert zd == 0 and rd == 0 and ed == 0 and dd == 0, (nombre, zd, rd, ed, dd)
    _B["trunc"] = filas


def test_truncado_control_negativo_una_version_que_mira_al_futuro_SI_cambia():
    """S60 y S4H nacen en k (sin esperar k+3): al truncar, esa version debe dar resultados distintos en al menos un corte."""
    b = base()
    filas = []
    for nombre, corte in _cortes(b):
        zd, rd, ed, dd, nz, ne = comparar_corte(corte, control=True)
        filas.append((nombre, zd, rd, ed, dd, nz, ne))
    _B["trunc_ctrl"] = filas
    assert sum(f[1] for f in filas) > 0, filas


def escribir_truncado():
    if "trunc" not in _B:
        return
    L = ["# Prueba de truncado de zonas y eventos (tarea 225, CA2)\n",
         "Se corta la serie de 1 min en el corte indicado (borde de las barras de 30, 60 y 240 min), se recalculan zonas, llegadas, eventos y conjunto de decision "
         "desde cero y se compara con la corrida completa **solo lo que ya era conocido en el corte** (zonas con nacimiento <= corte, eventos con llegada <= corte, "
         "rotas y recuperaciones <= corte, anclas de decision con llegada <= corte - 30 min). Distintas = cuantas filas difieren (0 = identico).\n",
         "| Corte | Zonas distintas | Rotas distintas | Eventos distintos | Decision distinta | Zonas comparadas | Eventos comparados |", "|---|---|---|---|---|---|---|"]
    for f in _B["trunc"]:
        L.append("| %s | %d | %d | %d | %d | %d | %d |" % f)
    if "trunc_ctrl" in _B:
        L.append("\n**Control negativo**: version que mira 3 barras al futuro (los swings S60 y S4H nacen en la barra k, no en k+3). "
                 "Debe dar diferencias; si diera 0 en todo, la prueba no detectaria nada.\n")
        L.append("| Corte | Zonas distintas | Rotas distintas | Eventos distintos | Decision distinta | Zonas comparadas | Eventos comparados |")
        L.append("|---|---|---|---|---|---|---|")
        for f in _B["trunc_ctrl"]:
            L.append("| %s | %d | %d | %d | %d | %d | %d |" % f)
    L.append("\nLimite: el calendario de rolls (`roll-fechas.csv`) y la lista de sesiones excluidas se leen completos tambien en la corrida recortada "
             "(son un calendario conocido de antemano, no precios). Cortes en el borde de las barras de 4 h: un corte a mitad de una barra no se prueba.")
    with open(os.path.join(par.RES_ZONAS, "prueba_truncado.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main(argv):
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    # las de truncado al final y en orden
    pruebas.sort(key=lambda x: (x[0].startswith("test_truncado"), x[0] == "test_truncado_control_negativo_una_version_que_mira_al_futuro_SI_cambia"))
    if argv:
        pruebas = [(n, f) for n, f in pruebas if any(a in n for a in argv)]
    fallos = 0
    for n, f in pruebas:
        t = time.time()
        try:
            f()
            print("PASS %-95s %5.1fs" % (n, time.time() - t), flush=True)
        except Exception:
            fallos += 1
            print("FAIL %s" % n)
            traceback.print_exc()
    escribir_truncado()
    print("%d pruebas, %d fallos" % (len(pruebas), fallos))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
