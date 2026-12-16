"""Lectura de parametros_zonas_patron.json. Ningun valor de la spec (seccion 6) vive en el codigo."""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
HOKMA = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
PROYECTO = os.path.join(HOKMA, "projects", "ema-9")
RES_ETAPA1 = os.path.join(PROYECTO, "resultados", "backtest-ema")
RES_ZONAS = os.path.join(PROYECTO, "resultados", "backtest-ema-zonas")
RUTA_PARAMETROS = os.path.join(RES_ZONAS, "parametros_zonas_patron.json")


def cargar(ruta=None):
    """Devuelve un dict plano {NOMBRE: valor}. Falla si falta 'valor' en algun parametro."""
    with open(ruta or RUTA_PARAMETROS, encoding="utf-8") as f:
        crudo = json.load(f)
    P = {}
    for grupo, cont in crudo.items():
        if grupo.startswith("_") or grupo == "origen":
            continue
        for nombre, d in cont.items():
            if nombre.startswith("_"):          # '_nota' internas del JSON congelado
                continue
            if not isinstance(d, dict) or "valor" not in d:
                raise ValueError("parametro sin 'valor': %s.%s" % (grupo, nombre))
            if nombre in P:
                if P[nombre] != d["valor"]:
                    raise ValueError("parametro repetido con otro valor: " + nombre)
                continue                        # mismo valor en dos grupos (p. ej. TOQUE_VARIANTE): se acepta
            P[nombre] = d["valor"]
    P["_estado"] = crudo.get("_estado")
    return P


def hhmm(s):
    """'09:30' -> 570 (minutos desde la medianoche)."""
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def ruta_datos(P, nombre="SERIE_1MIN"):
    return os.path.join(HOKMA, *P[nombre].split("/"))
