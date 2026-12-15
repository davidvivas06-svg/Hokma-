"""Genera las salidas de la tarea 225 en resultados/backtest-ema-zonas (no toca datos originales).
    python -I generar_salidas.py
Escribe: zonas_B.csv, eventos_zona.csv, eventos_zona_decision.csv, conteos_zonas_eventos.csv, zonas_B_resumen.md,
cuadro_zonas_<fecha>.md/.csv. Solo conteos: sin patron ni operaciones."""
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

from zonas import parametros as par                 # noqa: E402
from zonas import salidas as sa                     # noqa: E402
from zonas.base import Base                         # noqa: E402
from zonas.construir import construir               # noqa: E402


def main():
    t0 = time.time()
    B = Base()
    P = B.P
    log = lambda *a: print("%6.1fs" % (time.time() - t0), *a, flush=True)
    R = construir(B, log=log)
    Ralt = construir(B, variante=P["TOQUE_VARIANTE_ALT"], log=log)
    carpeta = par.RES_ZONAS
    sa.escribir_csv(R, carpeta)
    sa.conteos_largo(R).to_csv(os.path.join(carpeta, "conteos_zonas_eventos.csv"), sep=sa.SEP, index=False)
    sa.conteos_largo(Ralt).assign(variante=Ralt.variante).to_csv(
        os.path.join(carpeta, "conteos_zonas_eventos_variante_%s.csv" % Ralt.variante), sep=sa.SEP, index=False)
    with open(os.path.join(carpeta, "zonas_B_resumen.md"), "w", encoding="utf-8") as f:
        f.write(sa.resumen_md(R, Ralt, carpeta, P["_estado"]))
    md, a, b = sa.cuadro_md(R, P["CUADRO_FECHA"], P["CUADRO_HORA_REF"])
    with open(os.path.join(carpeta, "cuadro_zonas_%s.md" % P["CUADRO_FECHA"]), "w", encoding="utf-8") as f:
        f.write(md)
    a.assign(momento="vivas_a_las_0930").to_csv(os.path.join(carpeta, "cuadro_zonas_%s.csv" % P["CUADRO_FECHA"]), sep=sa.SEP, index=False)
    if not b.empty:
        b.assign(momento="nacidas_despues").to_csv(os.path.join(carpeta, "cuadro_zonas_%s_nacidas_despues.csv" % P["CUADRO_FECHA"]), sep=sa.SEP, index=False)
    log("listo", len(R.zonas), "zonas", len(R.eventos), "eventos", len(R.decision), "decision")


if __name__ == "__main__":
    main()
