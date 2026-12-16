"""Conteos de la compuerta R10 con la ventana ENTRY_END del JSON (hoy 13:00) y los cuatro supuestos pendientes de DAVID con su
alternativa. Solo conteos de eventos, sin patron ni operaciones. Contraste independiente: usa el pipeline de zonas de Vera
(`codigo/vera_zonas_main.py`, otro codigo) cargado con su hora final de entradas cambiada al valor del JSON (sin editar su archivo),
y compara la cifra base con la de `eventos_zona_decision.csv` (codigo de la tarea 225).
    python -I conteos_supuestos.py      # ~5 min; escribe resultados/backtest-ema-zonas/conteos_supuestos_ENTRY_END.md"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import numpy as np                                   # noqa: E402
import pandas as pd                                  # noqa: E402

from zonas import parametros as par                  # noqa: E402
from zonas import patron as pt                       # noqa: E402

CODIGO = os.path.dirname(AQUI)


def cargar_vera(ee_base, ee_v1):
    src = open(os.path.join(CODIGO, "vera_zonas_main.py"), encoding="utf-8").read()
    assert "min(810, plano)" in src and "min(870, plano)" in src
    src = src.replace("min(810, plano)", "min(%d, plano)" % ee_base).replace("min(870, plano)", "min(%d, plano)" % ee_v1)
    G = {"__name__": "lib", "__file__": os.path.join(CODIGO, "vera_zonas_main.py")}
    exec(compile(src, "vera_zonas_main(ee_json)", "exec"), G)
    return G


def main():
    P = pt.cargar_parametros()
    eb, e1 = par.hhmm(P["ENTRY_END"]), par.hhmm(P["ENTRY_END_V1"])
    G = cargar_vera(eb, e1)
    d = G["cargar"](); pipeline = G["pipeline"]; eventos_df = G["eventos_df"]; d2s = G["d2s"]; OOS = G["OOS"]; solape = G["solape"]
    FUENTES = G["FUENTES"]

    def grupos(ev):
        """Conjunto de decision (misma regla que construir.conjunto_decision, orden de desempate de Joel). Devuelve el DataFrame
        de eventos con columnas cl (cluster), anc (1 si es ancla)."""
        e = ev.copy(); e["nace"] = [k[4] for k in e.key]
        e = e.sort_values(["T", "fuente", "nace", "lado", "lo"], kind="stable").reset_index(drop=True)
        t = e["T"].to_numpy(); lo = e["lo"].to_numpy(); hi = e["hi"].to_numpy(); la = e["lado"].to_numpy(); di = e["dia"].to_numpy()
        ab = {}; cl = np.zeros(len(e), dtype=int); anc = np.zeros(len(e), dtype=int); nc = 0
        for i in range(len(e)):
            lst = ab.setdefault((di[i], la[i]), [])
            while lst and t[i] - t[lst[0][0]] > 30:
                lst.pop(0)
            h = -1
            for a, c in lst:
                if solape(dict(lo=lo[i], hi=hi[i]), dict(lo=lo[a], hi=hi[a])) >= 0.5:
                    h = c; break
            if h < 0:
                h = nc; nc += 1; lst.append((i, h)); anc[i] = 1
            cl[i] = h
        e["cl"] = cl; e["anc"] = anc
        return e

    def contar(ev):
        e = grupos(ev)
        is_ = e["dia"].map(d2s) < OOS
        a = e[(e.anc == 1) & (e.h1330 == 1) & is_ & (e.n <= 2)]
        mn = e.groupby("cl")["n"].transform("min")
        e["nmin"] = mn
        b = e[(e.anc == 1) & (e.h1330 == 1) & is_ & (e.nmin <= 2)]
        src = {f: int(((ev.fuente == f) & (ev.h1330 == 1) & (ev["dia"].map(d2s) < OOS) & (ev.n <= 2)).sum()) for f in FUENTES}
        return len(a), len(b), src, int((ev.h1330 == 1).sum())

    res = {}
    R0 = pipeline(d); ev0 = eventos_df(R0, d)
    res["base"] = contar(ev0)
    acum0 = sum(1 for z in R0.zs if z["fuente"] == "ACUM")
    # SIN armada (rota literal desde el nacimiento), misma funcion que uso Vera
    def rota_literal(d_, cal_, b, z, lim):
        a = int(np.searchsorted(b.tk, z["nace"], side="right")); e = int(np.searchsorted(b.ses, lim, side="left"))
        if e <= a:
            return []
        tk = b.tk[a:e]; Cb = b.c[a:e]; ok = np.isin(b.ses[a:e], cal_.U)
        rot = ((Cb < z["lo"]) if z["lado"] == "COMPRAS" else (Cb > z["hi"])) & ok
        pos_ = np.flatnonzero(rot); out = []; i = 0
        while True:
            q = int(np.searchsorted(pos_, i))
            if q >= len(pos_):
                break
            j = int(pos_[q]); rk = int(tk[j]); k = j + 1; re = None
            while k < len(tk) and tk[k] <= rk + int(P["ZB_RECOVER_MIN"]):
                if ok[k] and z["lo"] <= Cb[k] <= z["hi"]:
                    re = int(tk[k]); break
                k += 1
            if re is None:
                out.append((rk, None)); break
            out.append((rk, re)); i = k + 1
        return out
    orig = G["rota_int"]
    pipeline.__globals__["rota_int"] = rota_literal
    RL = pipeline(d); res["sin_armada"] = contar(eventos_df(RL, d))
    pipeline.__globals__["rota_int"] = orig
    zon = {}
    dec_modo = {}
    for modo in ("min", "nueva", "max", "union"):
        Rs = pipeline(d, modo_solape=modo)
        zon[modo] = sum(1 for z in Rs.zs if z["fuente"] == "ACUM")
        dec_modo[modo] = contar(eventos_df(Rs, d))[0]

    # contraste con el codigo de la tarea 225
    dj = pd.read_csv(os.path.join(par.RES_ZONAS, "eventos_zona_decision.csv"), sep=";")
    ej = pd.read_csv(os.path.join(par.RES_ZONAS, "eventos_zona.csv"), sep=";")
    mio = int(((dj.hasta_1330 == 1) & (dj.segmento == "IS") & (dj.n_llegada <= 2)).sum())
    alt = pd.read_csv(os.path.join(par.RES_ZONAS, "conteos_zonas_eventos_variante_cierre.csv"), sep=";")
    cierre = int(alt[(alt.conjunto == "DECISION") & (alt.ventana == P["ENTRY_END"]) & (alt.segmento == "IS") & (alt.llegada.astype(str).isin(["1", "2"]))].eventos.sum())
    srcj = {f: int(((ej.fuente == f) & (ej.hasta_1330 == 1) & (ej.segmento == "IS") & (ej.n_llegada <= 2)).sum()) for f in FUENTES}
    nd = res["base"]
    L = ["# Conteos con ENTRY_END = %s (tarea 229, re-congelado de DAVID)" % P["ENTRY_END"], "",
         "Solo conteos de eventos (sin patron, sin operaciones). JSON congelado SHA-256 `%s`. Los conteos anteriores (4.759 / 3.912 / 4.466 / 4.916) eran con 13:30." % P["_sha256"], "",
         "## Compuerta R10 (eventos de llegada 1 y 2 en IS)", "",
         "| Medida | Valor | Umbral | Resultado |", "|---|---|---|---|",
         "| Conjunto de decision, IS, llegadas 1 y 2 (codigo de la tarea 225, `eventos_zona_decision.csv`) | **%d** | 300 | %s |" % (mio, "pasa" if mio >= 300 else "NO PASA"),
         "| Idem, recalculado con el codigo independiente de Vera | %d | | %s |" % (nd[0], "coincide" if nd[0] == mio else "DIFIERE"), "",
         "Por fuente (tablas por fuente, no se suman; umbral 100):", "", "| Fuente | codigo 225 | codigo de Vera | Marca |", "|---|---|---|---|"]
    for f in FUENTES:
        L.append("| %s | %d | %d | %s |" % (f, srcj[f], nd[2][f], "ok" if srcj[f] >= 100 else "MUESTRA INSUFICIENTE"))
    L += ["", "Eventos totales de la ventana base (todas las fuentes, IS+OOS, todas las llegadas): %d (codigo 225) y %d (Vera)." % (int(ej.hasta_1330.sum()), nd[3]), "",
          "## Los cuatro supuestos pendientes de DAVID (decision IS, llegadas 1 y 2, ventana %s)" % P["ENTRY_END"], "",
          "| Supuesto | Defecto (congelado) | Conteo defecto | Alternativa | Conteo alternativa | Efecto |", "|---|---|---|---|---|---|"]
    sa = res["sin_armada"]
    L.append("| ZONA_ARMADA | si | %d | no (rota literal desde el nacimiento) | %d | %+.0f %%; eventos totales de la ventana %d contra %d |" % (
        mio, sa[0], 100.0 * (sa[0] - nd[0]) / nd[0], nd[3], sa[3]))
    L.append("| TOQUE_VARIANTE | rango | %d | cierre | %d | %+.0f %% |" % (mio, cierre, 100.0 * (cierre - mio) / mio))
    L.append("| ACUM_SOLAPE_DENOMINADOR | franja_mas_angosta | %d zonas ACUM; decision %d | nueva / mas_ancha / union | zonas %d / %d / %d; decision %d / %d / %d | solo ACUM y su dedup |" % (
        zon["min"], dec_modo["min"], zon["nueva"], zon["max"], zon["union"], dec_modo["nueva"], dec_modo["max"], dec_modo["union"]))
    L.append("| CLASIF_EVENTO_FUNDIDO | llegada_del_ancla | %d | menor_llegada_del_grupo | %d | %+d eventos |" % (nd[0], nd[1], nd[1] - nd[0]))
    L += ["", "Notas: las alternativas las calcula el codigo de Vera (no estan conmutadas en el codigo de produccion; produccion usa solo el defecto, y `patron.py` se niega a correr si el JSON pide otro). "
          "ZONA_ARMADA, CLASIF_EVENTO_FUNDIDO, ACUM_SOLAPE_DENOMINADOR y TOQUE_VARIANTE se leen del JSON y se comprueban contra los valores con que se construyo `eventos_zona.csv`.",
          "Las cifras de ACUM_SOLAPE (zonas) coinciden con las anteriores porque no dependen de la hora de entradas."]
    with open(os.path.join(par.RES_ZONAS, "conteos_supuestos_ENTRY_END.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if mio >= 300 and min(srcj.values()) >= 100 else 2


if __name__ == "__main__":
    sys.exit(main())
