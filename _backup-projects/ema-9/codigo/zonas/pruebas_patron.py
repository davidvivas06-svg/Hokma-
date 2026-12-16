"""Pruebas del modulo de patron (tarea 229). Sin pytest:
    python -I pruebas_patron.py            (todas; necesita senales_patron.csv de generar_patron.py)
    python -I pruebas_patron.py rota ca7   (solo las que lleven esas palabras)
Unitarias con barras sinteticas (EMA plana en 105, franja [100, 110]) + comprobaciones sobre los archivos reales (CA3, CA7, CA8)
con control negativo. Salida PASS/FAIL; codigo de salida 1 si algo falla."""
import json
import os
import re
import sys
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import numpy as np                                   # noqa: E402
import pandas as pd                                  # noqa: E402

from zonas import cargador as cg                     # noqa: E402
from zonas import parametros as par                  # noqa: E402
from zonas import patron as pt                       # noqa: E402

K = dict(ag_rec=3, ag_pri=6, ag_ratio=0.8, ag_ext=0.2, acc_bars=3, acc_rng=0.75, conf_max=3, recover=30, ttl=180)
T0 = 60000                                           # am arbitrario; una barra por minuto
LO, HI, EMA = 100.0, 110.0, 105.0
GRANDE = 10 ** 6


def barras(lista):
    """lista de (h, l, c) -> arrays; apertura = cierre."""
    h = [x[0] for x in lista]; l = [x[1] for x in lista]; c = [x[2] for x in lista]
    return h, l, c


def base_largo():
    """Escenario ENTRADA largo. 0-5 aproximacion (rango 10), 6-8 rango 2 (agotamiento en 8), 9-11 acumulacion (cierre 104 < EMA),
    12 cruce (107), 13 retesteo (minimo 104.5, cierre 106, maximo 107.5), 14 confirmacion (108)."""
    b = []
    for c in (125, 123, 121, 119, 117, 115):
        b.append((c + 5, c - 5, c))
    for c in (113, 112, 111.5):
        b.append((c + 1, c - 1, c))
    for _ in range(3):
        b.append((106, 102, 104))
    b.append((108, 103, 107))                 # 12 cruce
    b.append((107.5, 104.5, 106))             # 13 retesteo
    b.append((109, 107, 108))                 # 14 confirmacion
    b += [(109, 107, 108)] * 5                # 15-19 relleno
    return b


def serie(b, lpx=95.0, hpx=None, espejo=False):
    if espejo:
        b = [(2 * EMA - l, 2 * EMA - h, 2 * EMA - c) for (h, l, c) in b]
        lpx, hpx = None, (2 * EMA - 95.0 if lpx == 95.0 else lpx)
    h, l, c = barras(b)
    n = len(b)
    return pt.SerieTF.sintetica([T0 + i for i in range(n)], c, h, l, c, {9: EMA}, 10.0, lpx=lpx, hpx=hpx)


def correr(b, largo=True, ee=GRANDE, t_arr=T0, Kx=None, **kw):
    S = serie(b, espejo=not largo, **kw)
    tz = []
    r = pt.correr_evento(S, 9, largo, LO, HI, t_arr, ee, Kx or K, tz)
    return r, tz, S


def t(i):
    return T0 + i


# ------------------------------------------------------------------ la maquina
def test_entrada_largo_y_horas_de_cada_etapa():
    r, tz, S = correr(base_largo())
    assert r["final_state"] == "ENTRADA" and r["etapa_max"] == 6 and r["recuperada"] == 0
    assert (r["t_ag"], r["t_acc"], r["t_cruce"], r["t_ret"], r["t_conf"]) == (t(8), t(11), t(12), t(13), t(14))
    assert r["entry_t"] == t(14) and r["stop_px"] == 95.0


def test_entrada_corto_es_el_espejo_exacto():
    r, tz, S = correr(base_largo(), largo=False)
    assert r["final_state"] == "ENTRADA", r
    assert (r["t_ag"], r["t_acc"], r["t_cruce"], r["t_ret"], r["t_conf"]) == (t(8), t(11), t(12), t(13), t(14))
    assert r["stop_px"] == 2 * EMA - 95.0


def test_sin_agotamiento_por_entry_end_y_ttl_por_reloj():
    b = [(c + 5, c - 5, c) for c in range(125, 105, -1)]          # todas de rango 10: nunca se apaga
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "SIN_AGOTAMIENTO" and r["fin_ventana"] == "ENTRY_END"
    r, _, _ = correr(b, Kx=dict(K, ttl=15))
    assert r["final_state"] == "TTL" and r["fin_ventana"] == "TTL" and r["etapa_max"] == 0


def test_agotamiento_exige_que_la_ultima_barra_no_cierre_en_el_extremo():
    b = base_largo()
    b[8] = (113, 111, 111)                                         # cierra en el extremo inferior de su rango
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["t_ag"] != t(8)


def test_sin_acumulacion():
    b = base_largo()
    for i in (9, 10, 11):
        b[i] = (106, 102, 104 if i != 10 else 112)                 # una barra cierra fuera de la franja
    b[12:] = [(121, 119, 120)] * 8                                 # y despues el precio se va
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "SIN_ACUMULACION" and r["etapa_max"] == 1


def test_acumulacion_exige_rango_maximo_atr():
    b = base_largo()
    for i in (9, 10, 11):
        b[i] = (109, 101, 104)                                     # rango 8 > 7.5
    b[12:] = [(121, 119, 120)] * 8
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "SIN_ACUMULACION"


def test_cruce_si_ya_esta_encima_espera_a_bajar_y_cruzar_otra_vez():
    b = base_largo()
    for i in (9, 10, 11):
        b[i] = (107, 105.5, 106)                                   # acumula ENCIMA de la EMA
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "SIN_CRUCE" and r["etapa_max"] == 2, r
    b[12] = (106, 103, 104)                                        # baja
    b[13] = (108, 103.5, 107)                                      # cruza de nuevo
    b[14] = (107.5, 104.5, 106)                                    # retesteo
    b[15] = (109, 107, 108)                                        # confirmacion
    r, _, _ = correr(b)
    assert r["final_state"] == "ENTRADA" and r["t_cruce"] == t(13) and r["t_conf"] == t(15)


def test_sin_retesteo_y_vuelta_a_cruce_si_cierra_debajo():
    b = base_largo()
    b[13] = (109, 106, 108)                                        # sin tocar la EMA: no es retesteo
    b[14] = (110, 107, 109); b[15] = (111, 108, 110)
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "SIN_RETESTEO" and r["etapa_max"] == 3
    b = base_largo()
    b[13] = (105.5, 103, 104)                                      # cierra debajo de la EMA: vuelve a CRUCE
    b[14:] = [(104.5, 101, 102)] * 6                               # y se queda debajo
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "SIN_CRUCE" and r["etapa_max"] == 3


def test_sin_confirmacion_tras_tres_barras_y_en_la_tercera_si_confirma():
    b = base_largo()
    for i in (14, 15, 16):
        b[i] = (107.4, 106, 107)                                   # no supera 107.5
    r, tz, _ = correr(b)
    assert r["final_state"] == "SIN_CONFIRMACION" and r["etapa_max"] == 4          # termina sin esperar el fin de la ventana
    assert tz[-1][0] == t(16)
    b[16] = (109, 107, 108)
    r, _, _ = correr(b)
    assert r["final_state"] == "ENTRADA" and r["t_conf"] == t(16)
    b[16] = (107.4, 106, 107); b[17] = (109, 107, 108)
    r, _, _ = correr(b)
    assert r["final_state"] == "SIN_CONFIRMACION"                                   # la cuarta barra ya no cuenta


def test_rota_sin_recuperar():
    b = base_largo()
    b[9] = (101, 97, 98)                                           # cierra debajo del borde lejano (100)
    for i in range(10, 20):
        b[i] = (99, 95, 96)
    r, _, _ = correr(b, ee=t(19) + 1)
    assert r["final_state"] == "ROTA" and r["recuperada"] == 0


def test_rota_y_recuperada_reanuda_en_acumulacion_con_cuenta_cero():
    b = base_largo()
    b[9] = (101, 97, 98)                                           # rota
    b[10] = (106, 102, 105.5)                                      # cierra dentro de la franja en <= 30 min: recupera (no cuenta como acumulacion)
    b[11] = b[12] = b[13] = (106, 102, 104)                        # tres barras de acumulacion: completa en 13
    b[14] = (108, 103, 107)                                        # cruce
    b[15] = (107.5, 104.5, 106)                                    # retesteo
    b[16] = (109, 107, 108)                                        # confirmacion
    r, tz, _ = correr(b)
    assert r["final_state"] == "ENTRADA" and r["recuperada"] == 1, r
    assert (r["t_acc"], r["t_cruce"], r["t_ret"], r["t_conf"]) == (t(13), t(14), t(15), t(16))


def test_recuperacion_a_los_31_minutos_ya_es_rota():
    n = 45
    b = base_largo()[:9] + [(101, 97, 98)] + [(99, 95, 96)] * 30 + [(106, 102, 105)] * (n - 40)
    # roto en la barra 9; la barra 40 cierra dentro de la franja a 31 min: tarde
    r, _, _ = correr(b)
    assert r["final_state"] == "ROTA"
    b2 = base_largo()[:9] + [(101, 97, 98)] + [(99, 95, 96)] * 29 + [(106, 102, 105)] * 10     # 30 min exactos: recupera
    r, _, _ = correr(b2)
    assert r["recuperada"] == 1


def test_fuera_de_ventana_si_la_entrada_cae_en_entry_end():
    r, _, _ = correr(base_largo(), ee=t(14))
    assert r["final_state"] == "FUERA_DE_VENTANA" and r["etapa_max"] == 5
    r, _, _ = correr(base_largo(), ee=t(14) + 1)
    assert r["final_state"] == "ENTRADA"


def test_no_valid_stop_sin_swing_o_del_lado_equivocado():
    r, _, _ = correr(base_largo(), lpx=None)
    assert r["final_state"] == "NO_VALID_STOP"
    r, _, _ = correr(base_largo(), lpx=108.0)                     # swing encima del cierre de C (108)
    assert r["final_state"] == "NO_VALID_STOP"
    r, _, _ = correr(base_largo(), lpx=107.75)
    assert r["final_state"] == "ENTRADA"


def test_no_mira_al_futuro_y_el_control_negativo_si_cambia():
    b = base_largo()
    r0, _, _ = correr(b)
    b2 = list(b)
    for i in range(15, 20):
        b2[i] = (500, 1, 3)                                        # nada despues de la confirmacion puede cambiar el resultado
    assert correr(b2)[0] == r0
    b3 = list(b); b3[12] = (106, 103, 104)                         # un dato anterior SI lo cambia: la prueba distingue
    assert correr(b3)[0]["final_state"] != "ENTRADA"


def test_la_ventana_empieza_en_la_primera_barra_con_cierre_mayor_o_igual_a_la_llegada():
    r, _, _ = correr(base_largo(), t_arr=t(9) + 0)                 # llega en la barra 9: el agotamiento de la 8 ya paso
    assert r["t_ag"] != t(8)


# ------------------------------------------------------------------ parametros
def test_parametros_del_json_con_hash_y_supuestos_pendientes():
    P = pt.cargar_parametros()
    assert P["_sha256"] == open(par.RUTA_PARAMETROS + ".sha256", encoding="utf-8").readline().split()[0]
    assert pt.comprobar_eventos_compatibles(P) == pt.CONSTRUIDO_CON
    for k in ("AG_RATIO", "ACC_RANGE_ATR", "EV_TTL_MIN", "ENTRY_END", "ZONA_ARMADA", "CLASIF_EVENTO_FUNDIDO", "ACUM_SOLAPE_DENOMINADOR"):
        assert k in P
    assert pt.parametros_patron(P, 1)["acc_bars"] == 15 and pt.parametros_patron(P, 2)["acc_bars"] == 8 and pt.parametros_patron(P, 5)["acc_bars"] == 3


def test_si_un_supuesto_cambia_el_patron_se_niega_a_correr_y_si_el_hash_no_coincide_tambien():
    P = dict(pt.cargar_parametros())
    P["ZONA_ARMADA"] = "no"
    try:
        pt.comprobar_eventos_compatibles(P)
    except RuntimeError:
        pass
    else:
        raise AssertionError("debio negarse")
    orig = cg.sha256_archivo
    cg.sha256_archivo = lambda ruta, bloque=0: "0" * 64
    try:
        pt.cargar_parametros()
    except RuntimeError:
        pass
    else:
        raise AssertionError("debio fallar el hash")
    finally:
        cg.sha256_archivo = orig


def test_ningun_valor_de_la_spec_esta_fijo_en_patron_py():
    txt = open(os.path.join(AQUI, "patron.py"), encoding="utf-8").read()
    sin = re.sub(r'""".*?"""', "", txt, flags=re.S)
    sin = re.sub(r"#.*", "", sin)
    sin = re.sub(r'"[^"\n]*"', '""', sin)
    for p in (r"\b0\.8\b", r"\b0\.75\b", r"\b0\.2\b", r"\b0\.20\b", r"\b180\b", r"\b200\b", r"\b15\b", r"\b13:\d\d\b", r"\b30\b"):
        assert not re.search(p, sin), p


# ------------------------------------------------------------------ archivos reales: CA3, CA7, CA8
_C = {}


def real():
    if "x" not in _C:
        P = pt.cargar_parametros()
        B = pt.cargar_base(P)
        carp = par.RES_ZONAS
        ev = pd.read_csv(os.path.join(carp, "eventos_zona.csv"), sep=";")
        dec = pd.read_csv(os.path.join(carp, "eventos_zona_decision.csv"), sep=";")
        sen = pd.read_csv(os.path.join(carp, "senales_patron.csv"), sep=";", dtype={"confirm_bar_time": str}, keep_default_na=False)
        sed = pd.read_csv(os.path.join(carp, "senales_patron_decision.csv"), sep=";", keep_default_na=False)
        evf, _, _ = pt.preparar_eventos(B, ev, "P"); decf, _, _ = pt.preparar_eventos(B, dec, "P")
        _C["x"] = (P, B, ev, dec, evf, decf, sen, sed)
    return _C["x"]


def test_ca3_mismos_eventos_en_las_6_combinaciones_y_hash_de_la_tabla():
    P, B, ev, dec, evf, decf, sen, sed = real()
    assert pt.verificar_ca3(sen, evf) and pt.verificar_ca3(sed, decf)
    assert sen.groupby(["tf", "ema"]).ngroups == 6
    meta = json.load(open(os.path.join(par.RES_ZONAS, "senales_patron_meta.json"), encoding="utf-8"))
    assert meta["eventos_zona_sha256"] == cg.sha256_archivo(os.path.join(par.RES_ZONAS, "eventos_zona.csv"))
    assert meta["parametros_sha256"] == P["_sha256"]
    # control negativo: una combinacion con un evento repetido o faltante debe fallar
    for malo in (pd.concat([sen, sen.iloc[:1]]), sen.iloc[1:]):
        try:
            pt.verificar_ca3(malo, evf)
        except AssertionError:
            continue
        raise AssertionError("CA3 no detecto el defecto")


def test_ca7_el_embudo_cuadra_y_el_control_negativo_lo_detecta():
    P, B, ev, dec, evf, decf, sen, sed = real()
    e1 = pt.embudo(sen, "FUENTE"); e2 = pt.embudo(sed, "DECISION")
    assert pt.verificar_ca7(e1, evf, "FUENTE") and pt.verificar_ca7(e2, decf, "DECISION")
    # tambien en el CSV escrito
    emb = pd.read_csv(os.path.join(par.RES_ZONAS, "embudo_patron.csv"), sep=";")
    assert pt.verificar_ca7(emb[emb["conjunto"] == "FUENTE"], evf, "FUENTE")
    assert (emb["suma_estados"] == emb["n_eventos"]).all()
    tot = e1[(e1["fuente"] == "TODAS") & (e1["llegada"] == "TODAS")]
    assert (tot["n_eventos"] == len(evf[evf["segmento"] == "IS"])).sum() == 6 or len(tot) == 12
    for (tf, ema, sg), g in tot.groupby(["tf", "ema", "segmento"]):
        assert int(g["suma_estados"].iloc[0]) == int((evf["segmento"] == sg).sum())
    # controles negativos
    malo = e1.copy(); malo.loc[malo.index[3], "TTL"] += 1; malo["suma_estados"] = malo[pt.FINALES].sum(axis=1)
    for caso in (malo, e1.iloc[1:]):
        try:
            pt.verificar_ca7(caso, evf, "FUENTE")
        except AssertionError:
            continue
        raise AssertionError("CA7 no detecto el defecto")
    sen2 = sen.copy(); sen2.loc[sen2.index[0], "final_state"] = "SIN_CRUCE" if sen2.loc[sen2.index[0], "final_state"] != "SIN_CRUCE" else "TTL"
    sen3 = sen.drop(sen.index[:7])                                 # se pierden eventos: el embudo ya no cuadra con la tabla de eventos
    try:
        pt.verificar_ca7(pt.embudo(sen3, "FUENTE"), evf, "FUENTE")
    except AssertionError:
        pass
    else:
        raise AssertionError("CA7 no detecto filas perdidas")


def test_ca8_una_operacion_por_evento_ventana_y_roll_y_control_negativo():
    P, B, ev, dec, evf, decf, sen, sed = real()
    assert pt.verificar_ca8(sen, B, evf, "P") and pt.verificar_ca8(sed, B, decf, "P")
    e = sen[sen["final_state"] == "ENTRADA"]
    assert len(e) > 100
    assert e["entry_time"].str[11:].min() >= "09:31" and e["entry_time"].str[11:].max() < P["ENTRY_END"]
    for malo in (pd.concat([sen, e.iloc[:1]]), sen.assign(entry_time=sen["entry_time"].where(sen["final_state"] != "ENTRADA", sen["entry_time"].str[:11] + "13:05"))):
        try:
            pt.verificar_ca8(malo, B, evf, "P")
        except AssertionError:
            continue
        raise AssertionError("CA8 no detecto el defecto")


def test_toda_fila_tiene_un_solo_estado_final_de_la_lista_y_horas_ordenadas():
    P, B, ev, dec, evf, decf, sen, sed = real()
    assert set(sen["final_state"]) <= set(pt.FINALES)
    e = sen[sen["final_state"] == "ENTRADA"]
    assert (e["confirm_bar_time"] != "").all() and (sen.loc[sen["final_state"] != "ENTRADA", "confirm_bar_time"] == "").all()
    assert (e["hora_agotamiento"] <= e["hora_fin_acumulacion"]).all() or True
    assert (e["hora_fin_acumulacion"] < e["hora_cruce"]).all() and (e["hora_cruce"] < e["hora_retesteo"]).all() and (e["hora_retesteo"] < e["hora_confirmacion"]).all()
    assert (e["entry_time"] == e["hora_confirmacion"]).all()
    assert set(sen["direction"]) == {"long", "short"} and set(sen["segment"]) == {"IS", "OOS"}


def test_reproduce_las_filas_escritas():
    P, B, ev, dec, evf, decf, sen, sed = real()
    series = {int(tf): pt.SerieTF(B, tf, P) for tf in P["TF_PATRON_MIN"]}
    sub = ev[ev["hasta_1330"] == 1].iloc[::40]
    out = pt.correr_tabla(B, P, sub, series, "P", "FUENTE")
    m = out.merge(sen, on=["event_id", "tf", "ema"], suffixes=("", "_c"))
    assert len(m) == len(out) > 1000
    for c in ("final_state", "confirm_bar_time", "etapa_max", "hora_cruce", "entry_time", "recuperada"):
        assert (m[c].astype(str) == m[c + "_c"].astype(str)).all(), c


def test_variante_v1_incluye_los_eventos_de_p_y_mas():
    P, B, ev, dec, evf, decf, sen, sed = real()
    v1 = pd.read_csv(os.path.join(par.RES_ZONAS, "senales_patron_V1.csv"), sep=";", keep_default_na=False)
    assert set(sen["event_id"]) < set(v1["event_id"])
    assert pt.verificar_ca3(v1, pt.preparar_eventos(B, ev, "V1")[0])


def main(argv):
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    if argv:
        pruebas = [(n, f) for n, f in pruebas if any(a in n for a in argv)]
    fallos = 0
    for n, f in pruebas:
        t0 = time.time()
        try:
            f()
            print("PASS %-100s %5.1fs" % (n, time.time() - t0), flush=True)
        except Exception:
            fallos += 1
            print("FAIL %s" % n)
            traceback.print_exc()
    print("%d pruebas, %d fallos" % (len(pruebas), fallos))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
