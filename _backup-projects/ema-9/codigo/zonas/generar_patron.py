"""Genera las salidas del patron (tarea 229) en resultados/backtest-ema-zonas. No toca datos originales.
    python -I generar_patron.py            # P (EntryEnd = ENTRY_END del JSON, hoy 13:00); ~ minutos
    python -I generar_patron.py V1         # ademas la variante V1 (EntryEnd 14:30)
Escribe: senales_patron.csv (eventos_zona.csv), senales_patron_decision.csv (conjunto de decision R9b), embudo_patron.csv,
senales_patron_meta.json y, con V1, los mismos archivos con sufijo _V1. Sin simulacion de operaciones."""
import json
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import pandas as pd                                  # noqa: E402

from zonas import cargador as cg                     # noqa: E402
from zonas import parametros as par                  # noqa: E402
from zonas import patron as pt                       # noqa: E402

SEP = pt.SEP


def generar(variantes=("P",), log=print):
    t0 = time.time()
    P = pt.cargar_parametros()
    conf = pt.comprobar_eventos_compatibles(P)
    log("%6.1fs" % (time.time() - t0), "parametros OK, sha256", P["_sha256"], conf)
    B = pt.cargar_base(P)
    series = {int(tf): pt.SerieTF(B, tf, P) for tf in P["TF_PATRON_MIN"]}
    log("%6.1fs" % (time.time() - t0), "series TF listas")
    carpeta = par.RES_ZONAS
    r_ev = os.path.join(carpeta, "eventos_zona.csv"); r_dec = os.path.join(carpeta, "eventos_zona_decision.csv")
    ev = pd.read_csv(r_ev, sep=SEP); dec = pd.read_csv(r_dec, sep=SEP)
    meta = {"parametros_sha256": P["_sha256"], "eventos_zona_sha256": cg.sha256_archivo(r_ev),
            "eventos_zona_decision_sha256": cg.sha256_archivo(r_dec), "supuestos_leidos_del_json": conf, "variantes": {}}
    for v in variantes:
        suf = "" if v == "P" else "_" + v
        evf, _, _ = pt.preparar_eventos(B, ev, v)
        decf, _, _ = pt.preparar_eventos(B, dec, v)
        sen = pt.correr_tabla(B, P, ev, series, v, "FUENTE")
        log("%6.1fs" % (time.time() - t0), v, "senales por fuente:", len(sen))
        sed = pt.correr_tabla(B, P, dec, series, v, "DECISION")
        log("%6.1fs" % (time.time() - t0), v, "senales conjunto de decision:", len(sed))
        for s, e_, conj in ((sen, evf, "FUENTE"), (sed, decf, "DECISION")):
            pt.verificar_ca3(s, e_)
            pt.verificar_ca8(s, B, e_, v)
        emb = pd.concat([pt.embudo(sen, "FUENTE"), pt.embudo(sed, "DECISION")], ignore_index=True)
        pt.verificar_ca7(emb[emb["conjunto"] == "FUENTE"], evf, "FUENTE")
        pt.verificar_ca7(emb[emb["conjunto"] == "DECISION"], decf, "DECISION")
        sen.to_csv(os.path.join(carpeta, "senales_patron%s.csv" % suf), sep=SEP, index=False)
        sed.to_csv(os.path.join(carpeta, "senales_patron_decision%s.csv" % suf), sep=SEP, index=False)
        emb.to_csv(os.path.join(carpeta, "embudo_patron%s.csv" % suf), sep=SEP, index=False)
        meta["variantes"][v] = {"eventos_fuente": len(evf), "eventos_decision": len(decf), "filas_senales": len(sen),
                                "filas_senales_decision": len(sed),
                                "entradas_fuente": int((sen["final_state"] == "ENTRADA").sum()),
                                "entradas_decision": int((sed["final_state"] == "ENTRADA").sum())}
        log("%6.1fs" % (time.time() - t0), v, "CA3, CA7 y CA8 comprobados; escrito", meta["variantes"][v])
    with open(os.path.join(carpeta, "senales_patron_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    return meta


if __name__ == "__main__":
    generar(("P", "V1") if "V1" in sys.argv[1:] else ("P",))
