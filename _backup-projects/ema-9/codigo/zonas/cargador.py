"""Cargador de la serie de 1 min congelada y remuestreo a 2, 5, 30, 60 y 240 min.

Tiempo: todo se maneja como 'am' = minutos enteros desde 1970-01-01 00:00 en HORA DE RELOJ DE NUEVA YORK
(sin zona, igual que la columna ny_time_close, que es la hora de CIERRE de la vela). Las 18:01 a 17:00 son una
sesion de trading; la fecha de sesion es la del dia en que termina (18:01 del domingo -> sesion del lunes).
Fuente unica: el CSV congelado (R1). No se lee ningun otro archivo de precios.
"""
import hashlib
import os

import numpy as np
import pandas as pd

from . import parametros as _par

MIN_DIA = 1440
DESPLAZ_SESION = 6 * 60  # 18:00 + 6 h = 00:00 del dia siguiente


# ------------------------------------------------------------------ utilidades de tiempo
def am_str(am):
    """am (int o array) -> 'YYYY-MM-DD HH:MM'."""
    a = np.asarray(am, dtype="int64")
    s = np.datetime_as_string(a.astype("datetime64[m]"), unit="m").astype(str)
    s = np.char.replace(s, "T", " ")
    return str(s) if a.ndim == 0 else s


def dia_de(am):
    """dias desde 1970 del reloj de pared (no de sesion)."""
    return np.asarray(am, dtype="int64") // MIN_DIA


def tod(am):
    """minuto del dia (0..1439) del reloj de pared."""
    return np.asarray(am, dtype="int64") % MIN_DIA


def sesion_de(am):
    """fecha de sesion (dias desde 1970) de una hora de cierre de vela."""
    return (np.asarray(am, dtype="int64") + DESPLAZ_SESION) // MIN_DIA


def dia_str(d):
    """dias desde 1970 -> 'YYYY-MM-DD'."""
    return str(np.datetime64(int(d), "D"))


def str_dia(s):
    """'YYYY-MM-DD' -> dias desde 1970."""
    return int(np.datetime64(s, "D").astype("int64"))


def str_am(s):
    """'YYYY-MM-DD HH:MM[:SS]' -> am."""
    return int(np.datetime64(s[:16], "m").astype("int64"))


# ------------------------------------------------------------------ verificacion y carga
def sha256_archivo(ruta, bloque=1 << 22):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        while True:
            b = f.read(bloque)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def verificar_hash(P=None):
    """Compara el SHA-256 del CSV con el de parametros y con el archivo .sha256 de la etapa 1."""
    P = P or _par.cargar()
    ruta = _par.ruta_datos(P)
    real = sha256_archivo(ruta)
    esperado = P["SERIE_SHA256"].lower()
    if real != esperado:
        raise RuntimeError("SHA-256 de la serie congelada NO coincide: real %s, esperado %s" % (real, esperado))
    ruta_sha = os.path.splitext(ruta)[0] + ".sha256"
    if os.path.exists(ruta_sha):
        with open(ruta_sha, encoding="utf-8") as f:
            for linea in f:
                if linea.strip() and not linea.startswith("#"):
                    if linea.split()[0].lower() != real:
                        raise RuntimeError("el archivo .sha256 no coincide con el CSV")
                    break
    return real


def cargar_1min(P=None, verificar=True):
    """Serie de 1 min congelada como DataFrame. Columnas: apertura, cierre, cierre_nominal, t_known (am), o, h, l, c, v,
    n1, sesion (dias desde 1970). Para 1 min: apertura = cierre - 1, t_known = cierre_nominal = cierre."""
    P = P or _par.cargar()
    if verificar:
        verificar_hash(P)
    ruta = _par.ruta_datos(P)
    df = pd.read_csv(ruta, sep=";", dtype={"open": "float64", "high": "float64", "low": "float64",
                                           "close": "float64", "volume": "int64"})
    if len(df) != P["SERIE_N_FILAS"]:
        raise RuntimeError("filas %d, esperadas %d" % (len(df), P["SERIE_N_FILAS"]))
    t = pd.to_datetime(df["ny_time_close"], format="%Y-%m-%d %H:%M:%S")
    ns = t.values.astype("datetime64[s]").astype("int64")
    if (ns % 60 != 0).any():
        raise RuntimeError("hay velas con segundos distintos de 0")
    am = ns // 60
    if not (np.diff(am) > 0).all():
        raise RuntimeError("la serie no es estrictamente creciente en el tiempo")
    if am_str(am[-1]) != P["SERIE_ULTIMA_BARRA_NY"][:16]:
        raise RuntimeError("ultima barra %s distinta de %s" % (am_str(am[-1]), P["SERIE_ULTIMA_BARRA_NY"]))
    out = pd.DataFrame({
        "apertura": am - 1, "cierre": am, "cierre_nominal": am, "t_known": am,
        "o": df["open"].to_numpy(), "h": df["high"].to_numpy(), "l": df["low"].to_numpy(),
        "c": df["close"].to_numpy(), "v": df["volume"].to_numpy(),
        "n1": np.ones(len(df), dtype="int64"), "sesion": sesion_de(am),
        "parcial_fin": np.zeros(len(df), dtype=bool),
    })
    return out


# ------------------------------------------------------------------ remuestreo
def remuestrear(df1, tf, P=None):
    """Barras de `tf` minutos a partir de 1 min. El cierre de la barra se alinea al reloj de NY:
    cierre_nominal = multiplo de tf (4 h: 02:00, 06:00, 10:00, 14:00, 18:00, 22:00, ancla de parametros).
    La barra contiene las velas de 1 min con cierre en (cierre_nominal - tf, cierre_nominal].
    `t_known` = cierre de la ultima vela de 1 min que entro (cuando la barra queda conocida);
    `n1` = cuantas velas de 1 min tiene (huecos reales -> menos de tf)."""
    if tf == 1:
        return df1.copy()
    P = P or _par.cargar()
    ancla = _par.hhmm(P["ANCLA_240_NY"]) if tf == 240 else 0
    off = ancla % tf
    am = df1["cierre"].to_numpy()
    cl = -(-(am - off) // tf) * tf + off
    ini = np.flatnonzero(np.r_[True, cl[1:] != cl[:-1]])
    fin = np.r_[ini[1:], len(am)] - 1
    t_known = am[fin]
    out = pd.DataFrame({
        "apertura": cl[ini] - tf, "cierre": cl[ini], "cierre_nominal": cl[ini], "t_known": t_known,
        "o": df1["o"].to_numpy()[ini], "h": np.maximum.reduceat(df1["h"].to_numpy(), ini),
        "l": np.minimum.reduceat(df1["l"].to_numpy(), ini), "c": df1["c"].to_numpy()[fin],
        "v": np.add.reduceat(df1["v"].to_numpy(), ini), "n1": fin - ini + 1,
        "sesion": sesion_de(t_known),
    })
    # `cierre` = momento en que la barra queda cerrada: el nominal, salvo la barra cuyo cierre nominal cae en la
    # reapertura (18:00): no hay velas de 17:01 a 18:00, asi que esa barra (la de 4 h de 14:00 a 18:00) queda cerrada
    # a las 17:00 (fin de sesion) y es parcial (3 h).
    fin_sesion = _par.hhmm(P["SESSION_END_NY"])
    reapertura = _par.hhmm(P["SESSION_START_NY"]) - 1
    nom = cl[ini]
    cierre = np.where(tod(nom) == reapertura, nom - (reapertura - fin_sesion), nom)
    out["cierre"] = cierre
    out["parcial_fin"] = cierre < nom
    return out
