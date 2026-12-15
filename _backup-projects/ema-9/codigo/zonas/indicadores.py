"""Indicadores de la base compartida: EMA estandar NinjaTrader, ATR, swing fuerza S confirmado en k+S,
volumen normal por franja con las N sesiones utilizables previas. Todo sin mirar al futuro: el valor en la
posicion t usa solo posiciones <= t (swing: confirmado en k+S; volumen normal: solo sesiones anteriores).
Parametros: siempre desde parametros_zonas_patron.json (se pasan como argumento o se leen de P)."""
import warnings

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from . import parametros as par


# ------------------------------------------------------------------ EMA
def ema(c, n):
    """EMA estandar NinjaTrader: alfa = 2/(n+1), primer valor = primer cierre, recursiva sobre toda la serie."""
    c = np.asarray(c, dtype="float64")
    a = 2.0 / (n + 1)
    b = 1.0 - a
    out = np.empty(len(c))
    e = c[0]
    out[0] = e
    for i in range(1, len(c)):
        e = a * c[i] + b * e
        out[i] = e
    return out


def estado_ema(c, e):
    """+1 si cierre > EMA, -1 si cierre < EMA, igual a la barra anterior si son iguales; empieza en 0 (R4 etapa 1)."""
    raw = np.sign(np.asarray(c) - np.asarray(e)).astype("int64")
    idx = np.where(raw != 0, np.arange(len(raw)), 0)
    np.maximum.accumulate(idx, out=idx)
    est = raw[idx]
    est[(raw == 0) & (idx == 0)] = 0
    return est


def cruces(estado):
    """+1 en la barra donde el estado pasa de -1 a +1 (cruce alcista), -1 de +1 a -1 (R5 etapa 1); 0 en el resto."""
    prev = np.r_[0, estado[:-1]]
    x = np.zeros(len(estado), dtype="int64")
    x[(prev == -1) & (estado == 1)] = 1
    x[(prev == 1) & (estado == -1)] = -1
    return x


# ------------------------------------------------------------------ ATR
def rango_verdadero(h, l, c):
    h = np.asarray(h, dtype="float64"); l = np.asarray(l, dtype="float64"); c = np.asarray(c, dtype="float64")
    tr = h - l
    cp = c[:-1]
    tr[1:] = np.maximum(tr[1:], np.maximum(np.abs(h[1:] - cp), np.abs(l[1:] - cp)))
    return tr


def atr(h, l, c, n, metodo="wilder_nt8"):
    """ATR de verdadero rango. 'wilder_nt8': igual que el ATR de NinjaTrader 8 (media acumulada en las primeras n
    barras y luego suavizado de Wilder). 'sma': media simple de n (NaN las primeras n-1)."""
    tr = rango_verdadero(h, l, c)
    out = np.empty(len(tr))
    if metodo == "sma":
        cs = np.cumsum(np.r_[0.0, tr])
        out[:] = np.nan
        out[n - 1:] = (cs[n:] - cs[:-n]) / n
        return out
    if metodo != "wilder_nt8":
        raise ValueError("metodo de ATR desconocido: " + str(metodo))
    a = tr[0]
    out[0] = a
    for i in range(1, len(tr)):
        a = (a * i + tr[i]) / (i + 1) if i < n else (a * (n - 1) + tr[i]) / n
        out[i] = a
    return out


# ------------------------------------------------------------------ swings
def _marcas_swing(h, l, S):
    """k es swing high/low (estricto, fuerza S) si supera a las S barras de cada lado. Devuelve bool por k
    (sin confirmar: solo para tests y para el control negativo; los consumidores usan swings())."""
    h = np.asarray(h, dtype="float64"); l = np.asarray(l, dtype="float64")
    n = len(h)
    sh = np.zeros(n, dtype=bool); sl = np.zeros(n, dtype=bool)
    if n < 2 * S + 1:
        return sh, sl
    core = slice(S, n - S)
    ch = np.ones(n - 2 * S, dtype=bool); cl_ = np.ones(n - 2 * S, dtype=bool)
    for j in range(1, S + 1):
        ch &= h[core] > h[S - j:n - S - j]
        ch &= h[core] > h[S + j:n - S + j]
        cl_ &= l[core] < l[S - j:n - S - j]
        cl_ &= l[core] < l[S + j:n - S + j]
    sh[core] = ch; sl[core] = cl_
    return sh, sl


def swings(h, l, S):
    """Ultimo swing CONFIRMADO en cada barra t: el de mayor k con k + S <= t (se conoce al cierre de la barra k+S).
    Devuelve (lk, lpx, hk, hpx): indice k y precio del ultimo swing low / high; -1 y NaN si aun no hay.
    Es la definicion de la etapa 1 (vera_sim.swings_spec). Solo usa barras <= t."""
    h = np.asarray(h, dtype="float64"); l = np.asarray(l, dtype="float64")
    n = len(h)
    sh, sl = _marcas_swing(h, l, S)

    def ultimo(marca, px):
        k = np.flatnonzero(marca)
        a = np.full(n, -1, dtype="int64")
        if len(k):
            a[k + S] = k                       # se conoce en k + S (k + S < n por construccion)
        np.maximum.accumulate(a, out=a)
        p = np.where(a >= 0, px[np.maximum(a, 0)], np.nan)
        return a, p

    lk, lpx = ultimo(sl, l)
    hk, hpx = ultimo(sh, h)
    return lk, lpx, hk, hpx


def swings_con_mirada_al_futuro(h, l, S):
    """CONTROL NEGATIVO: el swing se ve en k, sin esperar a k+S (mira S barras al futuro). No usar en nada real."""
    h = np.asarray(h, dtype="float64"); l = np.asarray(l, dtype="float64")
    n = len(h)
    sh, sl = _marcas_swing(h, l, S)

    def ultimo(marca, px):
        a = np.where(marca, np.arange(n), -1)
        np.maximum.accumulate(a, out=a)
        return a, np.where(a >= 0, px[np.maximum(a, 0)], np.nan)
    lk, lpx = ultimo(sl, l)
    hk, hpx = ultimo(sh, h)
    return lk, lpx, hk, hpx


# ------------------------------------------------------------------ volumen normal
def volumen_normal(b, cal, P=None, slot_min=None, n_sesiones=None, min_obs=None, _desfase=0):
    """Volumen normal de cada barra de `b` (DataFrame de remuestrear, con tf = slot_min): mediana del volumen de
    la MISMA franja (hora de cierre en reloj NY) en las `n_sesiones` sesiones utilizables ANTERIORES a la sesion de
    la barra. Solo cuentan sesiones utilizables (excluidas y roll delgado no entran). NaN si hay menos de
    `min_obs` sesiones con dato en esa franja. `_desfase` > 0 es un CONTROL NEGATIVO (corre la ventana hacia
    adelante: usa la sesion propia y futuras); 0 en todo uso real.
    Devuelve (normal, ratio) con ratio = v / normal."""
    P = P or par.cargar()
    slot_min = slot_min or P["VOLNORM_SLOT_MIN"]
    n_ses = n_sesiones or P["VOLNORM_SESSIONS"]
    min_obs = min_obs or P["VOLNORM_MIN_OBS"]
    per = int((b["cierre_nominal"] - b["apertura"]).iloc[0])
    if per != slot_min:
        raise ValueError("las barras son de %d min y la franja pide %d" % (per, slot_min))
    nslot = 1440 // slot_min
    slot = ((b["cierre_nominal"].to_numpy() % 1440) // slot_min).astype("int64")
    ses = b["sesion"].to_numpy()
    U = cal.dias_utilizables
    m = len(U)
    row = np.searchsorted(U, ses, side="left")
    en_u = (row < m) & (U[np.minimum(row, m - 1)] == ses)
    d = int(_desfase)
    V = np.full((n_ses + m + d, nslot), np.nan)      # n_ses filas de relleno arriba
    V[row[en_u] + n_ses, slot[en_u]] = b["v"].to_numpy()[en_u]
    W = sliding_window_view(V, n_ses, axis=0)        # ventana p = V[p:p+n_ses] = las n_ses sesiones utilizables previas a la p-esima
    W = W[d:d + m + 1]                               # d = 0 en todo uso real
    cnt = (~np.isnan(W)).sum(axis=2)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        N = np.nanmedian(W, axis=2)
    N[cnt < min_obs] = np.nan
    normal = N[row, slot]
    with np.errstate(all="ignore"):
        ratio = np.where(normal > 0, b["v"].to_numpy() / normal, np.nan)
    return normal, ratio
