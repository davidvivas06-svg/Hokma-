"""Motor de operaciones del backtest de zonas + EMA (etapa 2, tarea 226). Reglas R18 a R23, R27.

Recibe senales (una por evento, timeframe y EMA) y simula UNA operacion por senal:
  entrada  = mercado en la apertura de la barra TF siguiente a la de confirmacion (R16.7)
  stop     = ultimo swing confirmado fuerza 3 en barras TF, calculado al cierre de la barra de confirmacion (R19)
  salida P = stop; cierre TF contrario a la EMA N (cruce contrario) con salida en la apertura siguiente; plano 15:00 o
             cierre real - 60 (R20). Salida V2 = sin EMA, BE a +1R, stop a entrada + (k-1)R a +kR, plano (R20).
  gestion  = el stop (y los escalones de V2) se vigilan en barras de 1 min con convencion pesimista (R21); el modo
             gestion='TF' replica la convencion de la etapa 1 (vera_sim.run) y solo existe para la regresion CA4.
  costos   = `aplicar_costos`: el UNICO lugar donde se usan slippage, comision, tick y valor del punto (R22, CA9).

Interfaz de senales: DataFrame con event_id, tf (1/2/5), ema (9/20), direction (long/short), source, segment (IS/OOS),
confirm_bar_time (APERTURA de la barra TF de confirmacion, hora NY de reloj de pared; texto 'YYYY-MM-DD HH:MM' o minutos).
Las columnas extra que traiga (zona_id, fuentes, hora_agotamiento, ...) se copian al CSV de trades; si se pasa `eventos`
(eventos_zona*.csv) se unen por event_id las columnas de zona que falten.

Funcion unica: run(senales, modo, salida, costos, ...). modo 'patron' (senales de patron.py) o 'EMA_sola' (la regresion de la
etapa 1: el motor mismo saca las senales de los cruces de la EMA). Baselines B1/B2 (R27): baseline(...).
Todo parametro sale de parametros_zonas_patron.json; aqui no hay ninguna cifra de la spec ni de costos.
"""
import os

import numpy as np
import pandas as pd

from . import cargador as cg
from . import indicadores as ind
from . import parametros as par

# ------------------------------------------------------------------ columnas de salida
COLS_TRADES = [
    # etapa 1 (R14 de la etapa 1)
    "id", "mode", "ema_period", "timeframe", "seed", "direction", "signal_time_ny", "entry_time_ny", "entry_price",
    "stop_price", "swing_time_ny", "swing_age_bars", "stop_distance_pts", "exit_time_ny", "exit_price", "exit_reason",
    "gross_pts", "slippage_usd", "commission_usd", "net_usd", "mae_pts", "mfe_pts", "trading_date", "segment",
    "contracts", "commission_included", "flags",
    # R23
    "event_id", "zona_id", "fuente", "fuentes", "lado_zona", "n_llegada", "recuperada", "hora_llegada",
    "hora_agotamiento", "hora_fin_acumulacion", "hora_cruce", "hora_retesteo", "hora_confirmacion",
    "distancia_stop_pts", "stop_vs_zona", "R_resultado", "solapa",
    # R15 (descriptivas)
    "nace_antes_0930", "edad_zona_ses", "sesgo_diario", "a_favor",
    # del motor
    "salida", "gestion",
]
COLS_SKIPPED = ["event_id", "tf", "ema", "fuente", "segment", "signal_time_ny", "direction", "reason", "detail"]
# columnas de zona/patron que se copian de la tabla de senales o de `eventos` si existen
COLS_PASO = ["zona_id", "fuentes", "lado_zona", "n_llegada", "recuperada", "hora_llegada", "hora_agotamiento",
             "hora_fin_acumulacion", "hora_cruce", "hora_retesteo", "nace_antes_0930", "edad_zona_ses", "sesgo_diario",
             "a_favor"]
COLS_EVENTO = ["zona_id", "fuentes", "lado", "n_llegada", "recuperada_antes", "hora_llegada", "nace_antes_0930",
               "edad_zona_ses", "sesgo_diario", "a_favor", "borde_bajo", "borde_alto"]


# ------------------------------------------------------------------ costos: UN solo punto de aplicacion (R22, CA9)
class Costos:
    """Parametros de costo. Ninguna cifra vive aqui: `desde_parametros` las lee del JSON y los argumentos las pisan."""

    def __init__(self, slippage_ticks, comision_por_lado_usd, tick, valor_punto):
        self.slippage_ticks = slippage_ticks
        self.comision_por_lado_usd = comision_por_lado_usd       # None = vacio (DAVID aun no la da)
        self.tick = tick
        self.valor_punto = valor_punto

    @classmethod
    def desde_parametros(cls, P, slippage_ticks="_P", comision_por_lado_usd="_P"):
        return cls(P["SLIPPAGE_TICKS"] if slippage_ticks == "_P" else slippage_ticks,
                   P["COMMISSION_PER_SIDE_USD"] if comision_por_lado_usd == "_P" else comision_por_lado_usd,
                   P["TICK_SIZE"], P["POINT_VALUE_USD"])


def aplicar_costos(gross_pts, costos, dist_stop=None):
    """UNICO lugar donde se aplican los costos. Devuelve: slip_pts (los dos lados), slippage_usd, commission_usd (None si
    esta vacia), net_usd (sin comision si esta vacia), commission_included ('SI'/'NO'), net_pts (neto de slippage, en
    puntos) y R (net_pts / dist_stop; NaN si dist_stop no es positiva)."""
    slip_pts = 2.0 * costos.slippage_ticks * costos.tick
    slip_usd = slip_pts * costos.valor_punto
    com = None if costos.comision_por_lado_usd is None else 2.0 * costos.comision_por_lado_usd
    net_usd = gross_pts * costos.valor_punto - slip_usd - (0.0 if com is None else com)
    net_pts = gross_pts - slip_pts
    r = net_pts / dist_stop if (dist_stop is not None and dist_stop > 0) else float("nan")
    return {"slip_pts": slip_pts, "slippage_usd": slip_usd, "commission_usd": com, "net_usd": net_usd,
            "commission_included": "NO" if com is None else "SI", "net_pts": net_pts, "R": r}


# ------------------------------------------------------------------ utilidades
def _col_am(s):
    """columna de texto 'YYYY-MM-DD HH:MM[:SS]', fechas o enteros (minutos) -> minutos (am)."""
    if pd.api.types.is_integer_dtype(s.dtype):
        return s.to_numpy(dtype="int64")
    return pd.to_datetime(s).to_numpy().astype("datetime64[m]").astype("int64")


def _dir(x):
    if isinstance(x, (int, float, np.integer, np.floating)):
        return 1 if x > 0 else -1
    x = str(x).strip().lower()
    if x in ("long", "largo", "buy", "compra", "1", "+1"):
        return 1
    if x in ("short", "corto", "sell", "venta", "-1"):
        return -1
    raise ValueError("direction no reconocida: %r" % x)


def _nombre_dir(d):
    return "LONG" if d > 0 else "SHORT"


def _vacio(x):
    return x is None or (isinstance(x, float) and np.isnan(x))


# ------------------------------------------------------------------ mercado: barras TF, EMA, swings y malla de 1 min
class _Tf:
    """Barras de un timeframe con sus swings (no dependen de la EMA)."""

    def __init__(self, b, S):
        self.n = len(b)
        self.ap = b["apertura"].to_numpy()
        self.o = b["o"].to_numpy(); self.h = b["h"].to_numpy(); self.l = b["l"].to_numpy(); self.c = b["c"].to_numpy()
        self.lk, self.lpx, self.hk, self.hpx = ind.swings(self.h, self.l, S)
        self.tf = int((b["cierre_nominal"] - b["apertura"]).iloc[0])


class _Serie:
    """Barras TF + EMA N: estado, cruces y 'proximo cruce' (para la salida por cruce contrario en O(1))."""

    def __init__(self, T, ema_n):
        self.T = T
        self.ema = ind.ema(T.c, ema_n)
        self.estado = ind.estado_ema(T.c, self.ema)
        self.cruce = ind.cruces(self.estado)
        n = T.n
        for nombre, v in (("nxt_up", 1), ("nxt_dn", -1)):
            idx = np.where(self.cruce == v, np.arange(n), n)
            setattr(self, nombre, np.minimum.accumulate(idx[::-1])[::-1])   # primer k >= i con ese cruce, n si no hay


class Mercado:
    """Serie de 1 min + calendario de planos. `desde_base(B)` usa la base compartida; con `df1` propio sirve para pruebas
    sinteticas y para la regresion (cualquier tramo de la serie)."""

    def __init__(self, df1, P, early, barras_fn=None):
        self.P = P
        self.df1 = df1
        self.ap1 = df1["apertura"].to_numpy()
        self.o1 = df1["o"].to_numpy(); self.h1 = df1["h"].to_numpy(); self.l1 = df1["l"].to_numpy()
        self.early = dict(early)                                        # 'YYYY-MM-DD' -> minuto del cierre real
        self.flat_def = par.hhmm(P["FLAT_TIME"])
        self.abre = par.hhmm(P["SESSION_OPEN_NY"])
        self.antes = P["EARLY_FLAT_BEFORE_CLOSE_MIN"]
        self._plano = {cg.str_dia(f): m - self.antes for f, m in self.early.items()}
        self._barras = barras_fn or (lambda tf: cg.remuestrear(df1, tf, P))
        self._tfs = {}
        self._series = {}

    @classmethod
    def desde_base(cls, B):
        return cls(B.df1, B.P, B.cal.early, barras_fn=B.barras)

    def plano_min(self, dia):
        """minuto del dia del plano de la fecha `dia` (dias desde 1970): 15:00 o cierre real - 60."""
        return self._plano.get(int(dia), self.flat_def)

    def fin_entradas_min(self, dia, clave="ENTRY_END"):
        # clave del JSON ('ENTRY_END', 'ENTRY_END_V1') o, solo para la regresion con la etapa 1, una hora explicita 'HH:MM'
        return min(par.hhmm(self.P[clave] if clave in self.P else clave), self.plano_min(dia))

    def tf(self, tf):
        if tf not in self._tfs:
            self._tfs[tf] = _Tf(self._barras(tf), self.P["SWING_STRENGTH"])
        return self._tfs[tf]

    def serie(self, tf, ema_n):
        k = (tf, ema_n)
        if k not in self._series:
            self._series[k] = _Serie(self.tf(tf), ema_n)
        return self._series[k]


# ------------------------------------------------------------------ resultado
class Resultado:
    def __init__(self, trades, skipped, resumen):
        self.trades = trades
        self.skipped = skipped
        self.resumen = resumen


# ------------------------------------------------------------------ el motor
class Motor:
    def __init__(self, mercado, salida="P", costos=None, gestion="1min", entry_end="ENTRY_END"):
        if salida not in ("P", "V2"):
            raise ValueError("salida debe ser 'P' o 'V2'")
        if gestion not in ("1min", "TF"):
            raise ValueError("gestion debe ser '1min' o 'TF'")
        self.M = mercado
        self.P = mercado.P
        self.salida = salida
        self.gestion = gestion
        self.entry_end = entry_end
        self.costos = costos or Costos.desde_parametros(mercado.P)
        self.buf = self.P["STOP_BUFFER_TICKS"] * self.P["TICK_SIZE"]

    # --- ventana de entrada (R16.7, CA8)
    def en_ventana(self, ap_entrada):
        dia = ap_entrada // 1440
        t = ap_entrada % 1440
        return self.M.abre <= t < self.M.fin_entradas_min(dia, self.entry_end)

    # --- stop por swing fuerza 3 al cierre de la barra de confirmacion c (R19)
    def stop_en(self, T, c, d):
        """(stop, edad_en_barras, indice_swing) o (None, motivo, None)."""
        if d > 0:
            k = int(T.lk[c])
            if k < 0:
                return None, "NO_SWING", None
            s = T.lpx[c] - self.buf
            if not s < T.c[c]:
                return None, "STOP_NOT_PROTECTIVE", None
        else:
            k = int(T.hk[c])
            if k < 0:
                return None, "NO_SWING", None
            s = T.hpx[c] + self.buf
            if not s > T.c[c]:
                return None, "STOP_NOT_PROTECTIVE", None
        return float(s), c - k, k

    # --- una operacion
    def simular(self, S, e, d, stop):
        """Simula una operacion que entra en la apertura de la barra TF `e` en direccion d con el stop dado.
        Devuelve dict o None si no hay barra de salida (los datos terminan con la posicion abierta)."""
        T, M = S.T, self.M
        n = T.n
        ap_e = int(T.ap[e])
        dia = ap_e // 1440
        flat_abs = dia * 1440 + M.plano_min(dia)
        jf = int(np.searchsorted(T.ap, flat_abs, "left"))             # primera barra TF que abre en o despues del plano
        jx, motivo = jf, None
        if self.salida == "P":
            k = int(S.nxt_dn[e] if d > 0 else S.nxt_up[e])             # cruce contrario en el cierre de la barra k (k >= e)
            jc = k + 1                                                 # sale en la apertura de la barra siguiente
            if jc < jf:
                jx, motivo = jc, "OPPOSITE_CROSS"
        if motivo is None:
            motivo = "EARLY_CLOSE" if cg.dia_str(dia) in M.early else "SESSION_END"
        if jx >= n:
            return None
        if self.gestion == "TF":
            ap, o, h, l = T.ap, T.o, T.h, T.l
            g0, xg = e, jx
        else:
            ap, o, h, l = M.ap1, M.o1, M.h1, M.l1
            g0 = int(np.searchsorted(ap, ap_e, "left"))
            xg = int(np.searchsorted(ap, T.ap[jx], "left"))
        entry = float(o[g0])
        flags = []
        if (d > 0 and entry <= stop) or (d < 0 and entry >= stop):
            flags.append("ENTRY_GAP_BEYOND_STOP")
        stop_t = None
        if self.salida == "V2" and abs(entry - stop) > 0 and ((d > 0 and entry > stop) or (d < 0 and entry < stop)):
            R = abs(entry - stop)
            if d > 0:
                prev = np.r_[-np.inf, np.maximum.accumulate(h[g0:xg])[:-1]]
                kk = np.floor((prev - entry) / R)
                stop_t = np.maximum(np.where(kk >= 1, entry + (kk - 1) * R, stop), stop)
            else:
                prev = np.r_[np.inf, np.minimum.accumulate(l[g0:xg])[:-1]]
                kk = np.floor((entry - prev) / R)
                stop_t = np.minimum(np.where(kk >= 1, entry - (kk - 1) * R, stop), stop)
        if d > 0:
            hit = l[g0:xg] <= (stop if stop_t is None else stop_t)
        else:
            hit = h[g0:xg] >= (stop if stop_t is None else stop_t)
        s = int(np.argmax(hit)) if hit.any() else -1
        if s >= 0:
            gi = g0 + s
            nivel = stop if stop_t is None else float(stop_t[s])
            px = min(float(o[gi]), nivel) if d > 0 else max(float(o[gi]), nivel)
            if px != nivel:
                flags.append("GAP_BEYOND_STOP")
            if nivel != stop:
                flags.append("STOP_MOVIDO")
            xt, why, fin = int(ap[gi]), "STOP", gi + 1
        else:
            px = float(o[xg])
            xt, why, fin = int(T.ap[jx]), motivo, xg
        seg_l, seg_h = l[g0:fin], h[g0:fin]
        if d > 0:
            mae, mfe = entry - float(seg_l.min()), float(seg_h.max()) - entry
        else:
            mae, mfe = float(seg_h.max()) - entry, entry - float(seg_l.min())
        return {"entry": entry, "exit": px, "xt": xt, "why": why, "mae": max(mae, 0.0), "mfe": max(mfe, 0.0),
                "flags": flags}


# ------------------------------------------------------------------ senales de la regresion (modo 'EMA_sola')
def senales_ema_sola(mercado, tf, ema_n, desde=None, hasta=None):
    """Todos los cruces de la EMA N en barras de tf min (>= EMA_WARMUP_BARS y con barra siguiente) como tabla de senales
    (misma interfaz que la del patron). La ventana de entrada la decide el motor (FUERA_DE_VENTANA)."""
    S = mercado.serie(tf, ema_n)
    T = S.T
    i = np.flatnonzero((S.cruce != 0) & (np.arange(T.n) >= mercado.P["EMA_WARMUP_BARS"]) & (np.arange(T.n) + 1 < T.n))
    ap = T.ap[i]
    oos = cg.str_dia(mercado.P["OOS_START"]) * 1440
    return pd.DataFrame({
        "event_id": ["EMA-%d-%d-%d" % (tf, ema_n, k) for k in range(len(i))],
        "tf": tf, "ema": ema_n,
        "direction": np.where(S.cruce[i] > 0, "long", "short"),
        "source": "EMA_SOLA",
        "segment": np.where(ap // 1440 * 1440 < oos, "IS", "OOS"),
        "confirm_bar_time": cg.am_str(ap),
    })


# ------------------------------------------------------------------ run
def run(senales, modo="patron", salida="P", costos=None, *, mercado, gestion=None, entry_end="ENTRY_END", eventos=None,
        tf=None, ema=None):
    """Simula una operacion por senal. Una llamada = una corrida (una salida, un EntryEnd).
    modo     : 'patron' (senales de patron.py) o 'EMA_sola' (regresion con la etapa 1; usa tf y ema y saca los cruces)
    salida   : 'P' (stop, cruce contrario, plano) o 'V2' (BE a 1R, stop a (k-1)R, plano)
    costos   : Costos (por defecto los del JSON). gestion: '1min' (R21, defecto) o 'TF' (regresion; defecto en EMA_sola)
    entry_end: clave del JSON ('ENTRY_END' o 'ENTRY_END_V1'; el valor se lee del JSON). Una hora 'HH:MM' explicita
               solo la usa la regresion CA4 (las operaciones de la etapa 1 se generaron con otra hora); las corridas
               nuevas usan siempre la clave
    eventos  : DataFrame opcional (eventos_zona*.csv) para completar columnas de zona por event_id
    Devuelve Resultado(trades, skipped, resumen)."""
    if modo not in ("patron", "EMA_sola"):
        raise ValueError("modo debe ser 'patron' o 'EMA_sola'")
    if gestion is None:
        gestion = "TF" if modo == "EMA_sola" else "1min"
    if modo == "EMA_sola":
        if senales is None:
            if tf is None or ema is None:
                raise ValueError("EMA_sola sin senales necesita tf y ema")
            senales = senales_ema_sola(mercado, tf, ema)
    elif senales is None:
        raise ValueError("modo patron necesita la tabla de senales")
    M = mercado
    mot = Motor(M, salida, costos, gestion, entry_end)
    cs = mot.costos
    sen = senales.reset_index(drop=True)
    for c in ("event_id", "tf", "ema", "direction", "confirm_bar_time"):
        if c not in sen.columns:
            raise ValueError("a la tabla de senales le falta la columna " + c)
    if sen.duplicated(["event_id", "tf", "ema"]).any():
        raise ValueError("un event_id aparece mas de una vez en la misma combinacion (R18: maximo una operacion por evento)")
    if eventos is not None:
        ev = eventos.drop_duplicates("event_id").set_index("event_id")
        falta = [c for c in COLS_EVENTO if c in ev.columns and c not in sen.columns and c not in
                 {"lado", "recuperada_antes"}]
        add = ev.reindex(sen["event_id"])[falta].reset_index(drop=True) if falta else None
        if add is not None:
            sen = pd.concat([sen, add], axis=1)
        for c_ev, c_out in (("lado", "lado_zona"), ("recuperada_antes", "recuperada")):
            if c_ev in ev.columns and c_out not in sen.columns:
                sen[c_out] = ev.reindex(sen["event_id"])[c_ev].to_numpy()
    t_conf = _col_am(sen["confirm_bar_time"])
    dirs = np.array([_dir(x) for x in sen["direction"]])
    filas, saltadas = [], []
    n_fuera = 0
    for tf_v in sorted(sen["tf"].unique()):
        for ema_v in sorted(sen["ema"].unique()):
            m = ((sen["tf"] == tf_v) & (sen["ema"] == ema_v)).to_numpy()
            if not m.any():
                continue
            S = M.serie(int(tf_v), int(ema_v))
            T = S.T
            for r in np.flatnonzero(m):
                c = int(np.searchsorted(T.ap, t_conf[r], "left"))
                if c >= T.n or T.ap[c] != t_conf[r]:
                    raise ValueError("confirm_bar_time %s no es la apertura de una barra de %d min" %
                                     (sen["confirm_bar_time"].iloc[r], tf_v))
                d = int(dirs[r])
                fila = sen.iloc[r]
                base_sk = {"event_id": fila["event_id"], "tf": int(tf_v), "ema": int(ema_v),
                           "fuente": fila.get("source", fila.get("fuente", "")), "segment": fila.get("segment", ""),
                           "signal_time_ny": cg.am_str(T.ap[c]), "direction": _nombre_dir(d)}
                e = c + 1
                if e >= T.n:
                    saltadas.append({**base_sk, "reason": "SIN_BARRA_SIGUIENTE", "detail": ""})
                    continue
                if not mot.en_ventana(int(T.ap[e])):
                    n_fuera += 1
                    saltadas.append({**base_sk, "reason": "FUERA_DE_VENTANA", "detail": cg.am_str(T.ap[e])})
                    continue
                stop, edad, k = mot.stop_en(T, c, d)
                if stop is None:
                    saltadas.append({**base_sk, "reason": "NO_VALID_STOP", "detail": edad})
                    continue
                sim = mot.simular(S, e, d, stop)
                if sim is None:
                    saltadas.append({**base_sk, "reason": "ABIERTA_AL_FIN_DE_DATOS", "detail": ""})
                    continue
                filas.append((fila, int(tf_v), int(ema_v), d, c, e, stop, edad, k, T, sim))
    # --- armar trades
    rows = []
    for fila, tf_v, ema_v, d, c, e, stop, edad, k, T, sim in filas:
        entry, px = sim["entry"], sim["exit"]
        gross = (px - entry) * d
        dist = abs(entry - stop)
        co = aplicar_costos(gross, cs, dist)
        flags = list(sim["flags"])
        if not dist > 0:
            flags.append("STOP_DIST_CERO")
        ap_e = int(T.ap[e])
        z0, z1 = fila.get("borde_bajo"), fila.get("borde_alto")
        if _vacio(z0) or _vacio(z1):
            svz = ""
        else:
            svz = "DENTRO" if min(z0, z1) <= stop <= max(z0, z1) else "FUERA"
        r = {
            "mode": "EmaSola" if modo == "EMA_sola" else "ZonaEMA", "ema_period": ema_v, "timeframe": tf_v, "seed": "",
            "direction": _nombre_dir(d), "signal_time_ny": cg.am_str(T.ap[c]), "entry_time_ny": cg.am_str(ap_e),
            "entry_price": entry, "stop_price": stop, "swing_time_ny": cg.am_str(T.ap[k]), "swing_age_bars": edad,
            "stop_distance_pts": dist, "exit_time_ny": cg.am_str(sim["xt"]), "exit_price": px,
            "exit_reason": sim["why"], "gross_pts": gross, "slippage_usd": co["slippage_usd"],
            "commission_usd": co["commission_usd"], "net_usd": co["net_usd"], "mae_pts": sim["mae"],
            "mfe_pts": sim["mfe"], "trading_date": cg.dia_str(ap_e // 1440), "segment": fila.get("segment", ""),
            "contracts": 1, "commission_included": co["commission_included"], "flags": ";".join(flags),
            "event_id": fila["event_id"], "fuente": fila.get("source", fila.get("fuente", "")),
            "hora_confirmacion": cg.am_str(T.ap[c]), "distancia_stop_pts": dist, "stop_vs_zona": svz,
            "R_resultado": co["R"], "salida": salida, "gestion": gestion, "_entry_am": ap_e, "_exit_am": sim["xt"],
        }
        for col in COLS_PASO:
            if col in fila.index:
                r[col] = fila[col]
        if "lado_zona" not in r and "lado" in fila.index:
            r["lado_zona"] = fila["lado"]
        if "recuperada" not in r and "recuperada_antes" in fila.index:
            r["recuperada"] = fila["recuperada_antes"]
        rows.append(r)
    tr = pd.DataFrame(rows)
    if len(tr):
        tr = tr.sort_values(["timeframe", "ema_period", "_entry_am", "event_id"], kind="stable").reset_index(drop=True)
        tr["solapa"] = _solapes(tr)
        tr["id"] = np.arange(1, len(tr) + 1)
        tr = tr.drop(columns=["_entry_am", "_exit_am"])
    else:
        tr = pd.DataFrame(columns=COLS_TRADES)
    for c in COLS_TRADES:
        if c not in tr.columns:
            tr[c] = ""
    tr = tr[COLS_TRADES]
    sk = pd.DataFrame(saltadas, columns=COLS_SKIPPED)
    res = {"senales": len(sen), "operaciones": len(tr), "fuera_de_ventana": n_fuera,
           "omitidas": sk["reason"].value_counts().to_dict() if len(sk) else {}}
    return Resultado(tr, sk, res)


def _solapes(tr):
    """'SI' si la operacion se solapa en el tiempo con otra de la misma combinacion (tf, ema); entrar en la misma apertura
    en que sale otra NO es solape (R18)."""
    out = np.full(len(tr), "NO", dtype=object)
    for _, g in tr.groupby(["timeframe", "ema_period"], sort=False):
        ix = g.index.to_numpy()
        a = g["_entry_am"].to_numpy(); b = g["_exit_am"].to_numpy()
        o = np.argsort(a, kind="stable")
        a_s, b_s = a[o], b[o]
        prev_max = np.r_[-np.inf, np.maximum.accumulate(b_s)[:-1]]
        ov = (prev_max > a_s) | (np.r_[a_s[1:], np.inf] < b_s)
        out[ix[o]] = np.where(ov, "SI", "NO")
    return out


def una_posicion_a_la_vez(trades):
    """Version descriptiva de R18: se omiten las operaciones cuyo evento llega (hora_llegada si existe, si no la entrada) con
    otra posicion abierta de la misma combinacion. Recorre en orden de llegada."""
    if not len(trades):
        return trades
    t = trades.copy()
    llegada = t["hora_llegada"].where(t["hora_llegada"].astype(str) != "", t["entry_time_ny"])
    t["_ll"] = _col_am(pd.Series(llegada.astype(str)))
    t["_en"] = _col_am(t["entry_time_ny"]); t["_ex"] = _col_am(t["exit_time_ny"])
    keep = []
    for _, g in t.groupby(["timeframe", "ema_period"], sort=False):
        g = g.sort_values(["_ll", "_en"], kind="stable")
        libre = -np.inf
        for ix, ll, en, ex in zip(g.index, g["_ll"], g["_en"], g["_ex"]):
            if ll >= libre:
                keep.append(ix)
                libre = ex
    return trades.loc[sorted(keep)].reset_index(drop=True)


# ------------------------------------------------------------------ CSV
def escribir_csv(res, carpeta, corrida, ema, tf, fuente=None, sep=";"):
    """trades_{corrida}_{ema}_{tf}.csv y skipped_... (con fuente: trades_{corrida}_{fuente}_{ema}_{tf}.csv)."""
    os.makedirs(carpeta, exist_ok=True)
    mid = corrida if fuente is None else "%s_%s" % (corrida, fuente)
    rt = os.path.join(carpeta, "trades_%s_%s_%s.csv" % (mid, ema, tf))
    rs = os.path.join(carpeta, "skipped_%s_%s_%s.csv" % (mid, ema, tf))
    res.trades.to_csv(rt, sep=sep, index=False)
    res.skipped.to_csv(rs, sep=sep, index=False)
    return rt, rs


# ------------------------------------------------------------------ baseline B1 / B2 (R27)
class _Ventanas:
    """Ventana de cada evento: barras TF de entrada candidatas desde la llegada hasta min(EV_TTL, EntryEnd, plano)."""

    def __init__(self, mot, S, eventos):
        T, M = S.T, mot.M
        t_ll = _col_am(eventos["hora_llegada"])
        dia = t_ll // 1440
        fin = np.empty(len(t_ll), dtype="int64")
        for i, (dd, tl) in enumerate(zip(dia, t_ll)):
            fin[i] = min(tl + mot.P["EV_TTL_MIN"], dd * 1440 + M.fin_entradas_min(dd, mot.entry_end))
        self.lo = np.searchsorted(T.ap, t_ll, "left")
        self.hi = np.searchsorted(T.ap, fin, "left")
        self.n = np.maximum(self.hi - self.lo, 0)


def tabla_resultados(mot, S, js, d):
    """R neto de slippage (y NaN si no hay operacion valida) de entrar en la apertura de la barra j en direccion d, para cada
    j de `js`. Misma regla de stop (R19), misma salida (R20) y mismos costos que `run`."""
    T = S.T
    out = np.full(len(js), np.nan)
    for q, j in enumerate(js):
        c = int(j) - 1
        if c < 0 or not mot.en_ventana(int(T.ap[j])):
            continue
        stop, _, _ = mot.stop_en(T, c, d)
        if stop is None:
            continue
        sim = mot.simular(S, int(j), d, stop)
        if sim is None:
            continue
        gross = (sim["exit"] - sim["entry"]) * d
        out[q] = aplicar_costos(gross, mot.costos, abs(sim["entry"] - stop))["R"]
    return out


def baseline(eventos, mercado, tf, ema, tipo, p_completado, *, salida="P", costos=None, gestion="1min",
             entry_end="ENTRY_END", semillas=None, semilla_base=None):
    """Tasa base aleatoria (R27) de una combinacion (tf, ema) sobre una tabla de eventos (conjunto de decision o una fuente).
    B1: en cada evento, con probabilidad p_completado[segmento], entrada en una barra TF al azar de la ventana del evento,
        en la direccion de la zona (COMPRAS = largo, VENTAS = corto).
    B2: igual, con direccion al azar 50/50.
    p_completado: dict {'IS': p, 'OOS': p} o numero (tasa de completado de esa combinacion: senales / eventos del segmento).
    Cada semilla es independiente y reproducible: SeedSequence([semilla_base, semilla, tf, ema, tipo]).
    Devuelve DataFrame: una fila por semilla y segmento (eventos, operaciones, sum_R, expectativa por evento y por operacion en
    R; evento sin operacion = 0 R). Los eventos sin barras candidatas o con stop no valido cuentan como evento sin operacion."""
    if tipo not in ("B1", "B2"):
        raise ValueError("tipo debe ser 'B1' o 'B2'")
    P = mercado.P
    mot = Motor(mercado, salida, costos, gestion, entry_end)
    S = mercado.serie(tf, ema)
    nsem = P["BASELINE_SEEDS"] if semillas is None else semillas
    base = P["BOOT_SEED"] if semilla_base is None else semilla_base
    ev = eventos.reset_index(drop=True)
    V = _Ventanas(mot, S, ev)
    lado = np.where(ev["lado"].to_numpy() == "COMPRAS", 1, -1)
    seg = ev["segmento"].to_numpy()
    segs = [s for s in ("IS", "OOS") if (seg == s).any()]
    pc = np.array([p_completado[s] if isinstance(p_completado, dict) else p_completado for s in seg], dtype=float)
    # tabla de resultados por barra y direccion, solo para las barras que alguna ventana puede elegir
    usar = np.zeros(S.T.n + 1, dtype=bool)
    for lo, hi in zip(V.lo[V.n > 0], V.hi[V.n > 0]):
        usar[lo:hi] = True
    js = np.flatnonzero(usar[:S.T.n])
    R = {}
    for d in ((1, -1) if tipo == "B2" else tuple(sorted(set(lado.tolist())))):
        full = np.full(S.T.n, np.nan)
        full[js] = tabla_resultados(mot, S, js, d)
        R[d] = full
    codigo = {"B1": 1, "B2": 2}[tipo]
    filas = []
    for s in range(nsem):
        rng = np.random.default_rng(np.random.SeedSequence([int(base), s, int(tf), int(ema), codigo]))
        u = rng.random(len(ev)); v = rng.random(len(ev)); w = rng.random(len(ev))
        hay = (u < pc) & (V.n > 0)
        j = V.lo + np.floor(v * np.maximum(V.n, 1)).astype("int64")
        j = np.minimum(j, S.T.n - 1)
        d = lado if tipo == "B1" else np.where(w < 0.5, 1, -1)
        val = np.full(len(ev), np.nan)
        for dd in R:
            mm = hay & (d == dd)
            val[mm] = R[dd][j[mm]]
        op = ~np.isnan(val)
        for sg in segs:
            m = seg == sg
            n_ev, n_op = int(m.sum()), int((op & m).sum())
            sr = float(val[op & m].sum())
            filas.append({"tipo": tipo, "tf": tf, "ema": ema, "seed": s, "segmento": sg, "n_eventos": n_ev,
                          "n_operaciones": n_op, "sum_R": sr, "exp_evento_R": sr / n_ev if n_ev else np.nan,
                          "exp_operacion_R": sr / n_op if n_op else np.nan})
    return pd.DataFrame(filas)


def resumen_baseline(df, real=None):
    """Mediana y percentiles 5 y 95 de las dos expectativas por segmento. `real` = {segmento: (exp_evento, exp_operacion)}
    del patron: agrega el percentil donde cae (fraccion de semillas con valor <= al real)."""
    filas = []
    for sg, g in df.groupby("segmento"):
        f = {"tipo": g["tipo"].iloc[0], "tf": g["tf"].iloc[0], "ema": g["ema"].iloc[0], "segmento": sg,
             "semillas": len(g), "n_eventos": int(g["n_eventos"].iloc[0])}
        for col in ("exp_evento_R", "exp_operacion_R"):
            x = g[col].to_numpy(dtype=float)
            x = x[~np.isnan(x)]
            f[col + "_mediana"] = float(np.median(x)) if len(x) else np.nan
            f[col + "_p5"] = float(np.percentile(x, 5)) if len(x) else np.nan
            f[col + "_p95"] = float(np.percentile(x, 95)) if len(x) else np.nan
            if real and sg in real:
                val = real[sg][0 if col == "exp_evento_R" else 1]
                f[col + "_patron"] = val
                f[col + "_patron_percentil"] = float((x <= val).mean()) if len(x) else np.nan
        filas.append(f)
    return pd.DataFrame(filas)


def escribir_baseline(df, carpeta, ema, tf, fuente=None, sep=";"):
    os.makedirs(carpeta, exist_ok=True)
    tipo = df["tipo"].iloc[0]
    mid = tipo if fuente is None else "%s_%s" % (tipo, fuente)
    ruta = os.path.join(carpeta, "baseline_%s_%s_%s.csv" % (mid, ema, tf))
    df.to_csv(ruta, sep=sep, index=False)
    return ruta
