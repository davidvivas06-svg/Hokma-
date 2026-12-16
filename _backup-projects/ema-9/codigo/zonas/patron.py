"""Modulo de patron (tarea 229, etapa 2): maquina de estados por evento de zona, timeframe T (1, 2, 5 min) y EMA N (9, 20).
Spec: specs/backtest-ema-zonas/spec.md R16 a R19 (+ R12, R13, R17, R24). SIN simulacion de operaciones ni de stops: solo
dice si el evento llega a una entrada, cuando, y en que estado termina. El motor (tarea 226) usa las filas con ENTRADA.

Todo valor numerico sale de parametros_zonas_patron.json (congelado, SHA-256 comprobado). Solo barras TF cerradas:
una decision en el cierre de la barra i usa barras <= i (EMA, ATR(30m) de la ultima barra de 30 min ya cerrada,
swing confirmado en k+S). Tiempo 'am' como en cargador.py: minutos desde 1970 en reloj NY, hora de CIERRE de vela.

Maquina (COMPRAS = largo; VENTAS es el espejo exacto). Cada barra hace como maximo una transicion:
    AGOT -> ACUM -> CRUCE -> RETEST -> CONF -> ENTRADA
    cierre mas alla del borde lejano en cualquier estado -> ESPERA (R13); recupera en <= ZB_RECOVER_MIN -> ACUM con cuenta cero
    (recuperada=1); si no -> ROTA.
Estado final unico (R17): ENTRADA, SIN_AGOTAMIENTO, SIN_ACUMULACION, SIN_CRUCE, SIN_RETESTEO, SIN_CONFIRMACION, ROTA, TTL,
FUERA_DE_VENTANA, NO_VALID_STOP.

[SUPUESTO] que tome donde la spec no cierra (todos en LEEME):
 S1 Fin de ventana: min(llegada + EV_TTL_MIN, EntryEnd). Si el evento se acaba por el reloj EV_TTL_MIN -> TTL; si se acaba por
    EntryEnd (o el plano) -> SIN_<etapa en que estaba>. La etapa mas lejana alcanzada queda siempre en `etapa_max`.
 S2 'Tras el agotamiento' / 'tras completar la acumulacion' / 'tras el cruce' = barras ESTRICTAMENTE posteriores.
 S3 Tras recuperar una rota, la barra de recuperacion no cuenta como primera barra de acumulacion (cuenta en cero despues).
 S4 Evento que termina dentro de ROTA_ESPERA (por fin de ventana) = ROTA.
 S5 Rango en agotamiento (b): la ultima barra falla si cierra en el 20 % extremo (c - l <= 0.2 (h - l)); barra sin rango falla.
 S6 ATR(30m) = ATR Wilder (NT8) de la ultima barra de 30 min cerrada al cierre de la barra TF (ZB_TF_MIN, ZB_ATR_N).
 S7 Stop valido: swing confirmado existente y del lado protector del CIERRE de la barra C (R8 etapa 1). Solo se comprueba
    validez; el precio del stop se informa en `stop_swing_px`, la gestion es del motor."""
import hashlib
import json
import os

import numpy as np
import pandas as pd

from . import cargador as cg
from . import indicadores as ind
from . import parametros as par
from .base import Base
from .calendario import Calendario

SEP = ";"
FINALES = ["ENTRADA", "SIN_AGOTAMIENTO", "SIN_ACUMULACION", "SIN_CRUCE", "SIN_RETESTEO", "SIN_CONFIRMACION", "ROTA", "TTL",
           "FUERA_DE_VENTANA", "NO_VALID_STOP"]
ETAPAS = ["LLEGADA", "AGOTAMIENTO", "ACUMULACION", "CRUCE", "RETESTEO", "CONFIRMACION", "ENTRADA"]
_SIN_DE = {"AGOT": "SIN_AGOTAMIENTO", "ACUM": "SIN_ACUMULACION", "CRUCE": "SIN_CRUCE", "RETEST": "SIN_RETESTEO",
           "CONF": "SIN_CONFIRMACION"}

# Valores con los que se construyo eventos_zona.csv (tarea 225). Si el JSON dice otra cosa, los eventos hay que rehacerlos:
# el patron se niega a correr sobre eventos hechos con otra definicion.
CONSTRUIDO_CON = {"ZONA_ARMADA": "si", "CLASIF_EVENTO_FUNDIDO": "llegada_del_ancla",
                  "ACUM_SOLAPE_DENOMINADOR": "franja_mas_angosta", "TOQUE_VARIANTE": "rango"}


# ------------------------------------------------------------------ parametros
def cargar_parametros(ruta=None):
    """Lee el JSON congelado y comprueba su SHA-256 contra el archivo .sha256 de al lado. Devuelve dict plano {NOMBRE: valor}
    (incluye los cuatro supuestos de DAVID del grupo supuestos_pendientes_DAVID). `par.cargar` no sirve con el JSON congelado
    (falla en las claves '_nota' internas); no se toco ese archivo."""
    ruta = ruta or par.RUTA_PARAMETROS
    real = cg.sha256_archivo(ruta)
    with open(ruta + ".sha256", encoding="utf-8") as f:
        esperado = f.readline().split()[0].lower()
    if real != esperado:
        raise RuntimeError("SHA-256 de parametros_zonas_patron.json NO coincide: real %s, esperado %s" % (real, esperado))
    with open(ruta, encoding="utf-8") as f:
        crudo = json.load(f)
    P = {}
    for grupo, cont in crudo.items():
        if grupo.startswith("_") or grupo == "origen":
            continue
        for nombre, d in cont.items():
            if nombre.startswith("_"):
                continue
            if not isinstance(d, dict) or "valor" not in d:
                raise ValueError("parametro sin 'valor': %s.%s" % (grupo, nombre))
            if nombre in P:
                if P[nombre] != d["valor"]:
                    raise ValueError("parametro repetido con otro valor: " + nombre)
                continue
            P[nombre] = d["valor"]
    P["_estado"] = crudo.get("_estado")
    P["_sha256"] = real
    return P


def comprobar_eventos_compatibles(P):
    """ZONA_ARMADA, CLASIF_EVENTO_FUNDIDO, ACUM_SOLAPE_DENOMINADOR y TOQUE_VARIANTE se LEEN del JSON; eventos_zona.csv se
    construyo con CONSTRUIDO_CON. Si no coinciden, no se corre."""
    malos = {k: (P.get(k), v) for k, v in CONSTRUIDO_CON.items() if P.get(k) != v}
    if malos:
        raise RuntimeError("el JSON cambio supuestos que definen los eventos (leido, construido con): %s. "
                           "Rehacer eventos_zona.csv (generar_salidas.py) antes de correr el patron." % malos)
    return {k: P[k] for k in CONSTRUIDO_CON}


def cargar_base(P):
    """Equivalente a Base() pero con los parametros leidos por cargar_parametros (Base() usa par.cargar, que no lee el JSON congelado)."""
    b = object.__new__(Base)
    b.P = P
    b.df1 = cg.cargar_1min(P, verificar=True)
    b.cal = Calendario(b.df1, P)
    b._cache = {1: b.df1}
    return b


# ------------------------------------------------------------------ series por timeframe
class SerieTF:
    """Arrays de las barras de T min (cerradas) con EMA, cruces, swing confirmado y ATR(30m) alineado. `cierre` = hora de cierre."""

    def __init__(self, base, tf, P):
        b = base.barras(tf)
        self.tf = int(tf)
        self.cierre = b["cierre"].to_numpy(); self.o = b["o"].to_numpy(); self.h = b["h"].to_numpy()
        self.l = b["l"].to_numpy(); self.c = b["c"].to_numpy()
        S = int(P["SWING_STRENGTH"])
        self.lk, self.lpx, self.hk, self.hpx = ind.swings(self.h, self.l, S)
        warm = int(P["EMA_WARMUP_BARS"])
        self.ema, self.cruz = {}, {}
        for n in P["EMA_PERIODOS"]:
            e = ind.ema(self.c, int(n))
            cr = ind.cruces(ind.estado_ema(self.c, e))
            cr[:warm] = 0
            self.ema[int(n)] = e; self.cruz[int(n)] = cr
        b30 = base.barras(int(P["ZB_TF_MIN"]))
        a30 = ind.atr(b30["h"].to_numpy(), b30["l"].to_numpy(), b30["c"].to_numpy(), int(P["ZB_ATR_N"]), P["ATR_METODO"])
        k = np.searchsorted(b30["cierre"].to_numpy(), self.cierre, side="right") - 1      # ultima barra de 30 min ya cerrada
        self.atr = np.where(k >= 0, a30[np.maximum(k, 0)], np.nan)

    @classmethod
    def sintetica(cls, cierre, o, h, l, c, ema, atr, lpx=None, hpx=None, tf=1):
        """Para pruebas: arrays dados a mano. `ema` = {n: array}; cruces por la misma regla R4/R5; sin calentamiento."""
        s = object.__new__(cls)
        s.tf = int(tf)
        s.cierre = np.asarray(cierre, dtype="int64"); s.o = np.asarray(o, float); s.h = np.asarray(h, float)
        s.l = np.asarray(l, float); s.c = np.asarray(c, float)
        n = len(s.c)
        s.ema, s.cruz = {}, {}
        for k, e in ema.items():
            e = np.asarray(e, float) if np.ndim(e) else np.full(n, float(e))
            s.ema[int(k)] = e; s.cruz[int(k)] = ind.cruces(ind.estado_ema(s.c, e))
        s.atr = np.full(n, float(atr)) if np.ndim(atr) == 0 else np.asarray(atr, float)
        s.lpx = np.full(n, np.nan) if lpx is None else (np.full(n, float(lpx)) if np.ndim(lpx) == 0 else np.asarray(lpx, float))
        s.hpx = np.full(n, np.nan) if hpx is None else (np.full(n, float(hpx)) if np.ndim(hpx) == 0 else np.asarray(hpx, float))
        s.lk = np.where(np.isnan(s.lpx), -1, 0); s.hk = np.where(np.isnan(s.hpx), -1, 0)
        return s


def parametros_patron(P, tf):
    """Parametros del patron para un timeframe, todos del JSON."""
    return {
        "ag_rec": int(P["AG_RECENT_BARS"]), "ag_pri": int(P["AG_PRIOR_BARS"]), "ag_ratio": float(P["AG_RATIO"]),
        "ag_ext": float(P["AG_EXTREME_PCT"]), "acc_bars": -(-int(P["ACC_MIN_MIN"]) // int(tf)),
        "acc_rng": float(P["ACC_RANGE_ATR"]), "conf_max": int(P["CONF_BARS_MAX"]), "recover": int(P["ZB_RECOVER_MIN"]),
        "ttl": int(P["EV_TTL_MIN"]),
    }


# ------------------------------------------------------------------ la maquina
def correr_evento(S, n, largo, lo, hi, t_arr, ee_abs, K, traza=None):
    """Corre la maquina de UN evento. S = SerieTF, n = EMA, largo = COMPRAS, [lo, hi] = franja, t_arr = hora de cierre del minuto
    de la llegada (am), ee_abs = EntryEnd de esa sesion (am), K = parametros_patron. `traza` = lista donde se anotan las
    transiciones (am, texto). Devuelve dict con el estado final y las horas (am, -1 si no hubo)."""
    ttl_fin = t_arr + K["ttl"]
    W = min(ttl_fin, ee_abs)
    por_ttl = ttl_fin < ee_abs
    i0 = int(np.searchsorted(S.cierre, t_arr, side="left"))       # primera barra TF con cierre >= llegada
    i1 = int(np.searchsorted(S.cierre, W, side="right"))          # barras con cierre <= W
    back = K["ag_rec"] + K["ag_pri"]
    a = max(i0 - back, 0)
    T = S.cierre[a:i1].tolist(); C = S.c[a:i1].tolist(); H = S.h[a:i1].tolist(); L = S.l[a:i1].tolist()
    E = S.ema[n][a:i1].tolist(); AT = S.atr[a:i1].tolist()
    sg = 1 if largo else -1
    X = (S.cruz[n][a:i1] * sg).tolist()
    rngs = [h - l for h, l in zip(H, L)]
    cs = [0.0]
    for r in rngs:
        cs.append(cs[-1] + r)                                      # suma de rangos hasta la barra j (prefijo)
    rec_n, pri_n = K["ag_rec"], K["ag_pri"]
    k_acc = K["acc_bars"]
    lg = (lambda t, m: traza.append((t, m))) if traza is not None else (lambda t, m: None)

    st = "AGOT"; etapa = 0; recuperada = 0; t_rota = 0; run = 0; nconf = 0; r_lim = 0.0
    tag = tacc = tcruce = tret = tconf = -1
    j_conf = -1; fin = None
    for j in range(i0 - a, len(T)):
        c = C[j]; t = T[j]; e = E[j]
        if st == "ESPERA":
            if t > t_rota + K["recover"]:
                fin = "ROTA"; lg(t, "ROTA: sin recuperar en %d min" % K["recover"]); break
            if lo <= c <= hi:
                st = "ACUM"; run = 0; recuperada = 1; etapa = max(etapa, 1)    # reanudar en ACUMULACION da por cumplido el agotamiento
                lg(t, "RECUPERADA: cierra %.2f dentro de la franja; reanuda en ACUMULACION con cuenta 0" % c)
            continue
        if (c < lo) if largo else (c > hi):
            st = "ESPERA"; t_rota = t; run = 0
            lg(t, "ROTA_ESPERA: cierre %.2f mas alla del borde lejano %.2f" % (c, lo if largo else hi))
            continue
        if st == "AGOT":
            if j >= back - 1:
                m_rec = (cs[j + 1] - cs[j + 1 - rec_n]) / rec_n
                m_pri = (cs[j + 1 - rec_n] - cs[j + 1 - back]) / pri_n
                rng = H[j] - L[j]
                ext = ((c - L[j]) if largo else (H[j] - c)) > K["ag_ext"] * rng
                if m_rec <= K["ag_ratio"] * m_pri and ext:
                    st = "ACUM"; run = 0; etapa = max(etapa, 1); tag = t
                    lg(t, "AGOTAMIENTO: rango medio 3 ult %.3f <= %.2f x rango medio 6 previas %.3f; cierre fuera del extremo" % (
                        m_rec, K["ag_ratio"], m_pri))
        elif st == "ACUM":
            run = run + 1 if lo <= c <= hi else 0
            if run >= k_acc:
                w0 = j - k_acc + 1
                rg = max(H[w0:j + 1]) - min(L[w0:j + 1])
                at = AT[j]
                if at == at and rg <= K["acc_rng"] * at:
                    st = "CRUCE"; etapa = max(etapa, 2); tacc = t
                    lg(t, "ACUMULACION completa: %d barras dentro de la franja, rango %.2f <= %.2f x ATR30 %.3f" % (
                        k_acc, rg, K["acc_rng"], at))
        elif st == "CRUCE":
            if X[j] == 1:
                st = "RETEST"; etapa = max(etapa, 3); tcruce = t
                lg(t, "CRUCE %s: cierre %.2f cruza la EMA%d %.3f" % ("alcista" if largo else "bajista", c, n, e))
        elif st == "RETEST":
            if (c < e) if largo else (c > e):
                st = "CRUCE"; lg(t, "vuelve a CRUCE: cierre %.2f del lado contrario de la EMA %.3f antes del retesteo" % (c, e))
            elif ((L[j] <= e and c > e) if largo else (H[j] >= e and c < e)):
                st = "CONF"; etapa = max(etapa, 4); tret = t; nconf = 0
                r_lim = H[j] if largo else L[j]
                lg(t, "RETESTEO: %s %.2f toca la EMA %.3f y cierra %.2f del lado bueno; maximo/minimo de R = %.2f" % (
                    "minimo" if largo else "maximo", L[j] if largo else H[j], e, c, r_lim))
        elif st == "CONF":
            nconf += 1
            if (c < e) if largo else (c > e):
                st = "CRUCE"; lg(t, "vuelve a CRUCE: cierre %.2f del lado contrario de la EMA %.3f antes de confirmar" % (c, e))
            elif (c > r_lim) if largo else (c < r_lim):
                etapa = max(etapa, 5); tconf = t; j_conf = j
                lg(t, "CONFIRMACION: cierre %.2f supera %.2f de la barra de retesteo (barra %d de %d)" % (c, r_lim, nconf, K["conf_max"]))
                break
            elif nconf >= K["conf_max"]:
                fin = "SIN_CONFIRMACION"; lg(t, "SIN_CONFIRMACION: %d barras sin superar %.2f" % (nconf, r_lim)); break

    stop_px = np.nan; entry_t = -1
    if j_conf >= 0:
        gi = a + j_conf
        entry_t = tconf
        if entry_t >= ee_abs:
            fin = "FUERA_DE_VENTANA"; lg(tconf, "FUERA_DE_VENTANA: la entrada seria en %s, EntryEnd %s" % (cg.am_str(entry_t), cg.am_str(ee_abs)))
        else:
            px = S.lpx[gi] if largo else S.hpx[gi]
            kk = S.lk[gi] if largo else S.hk[gi]
            ok = kk >= 0 and not np.isnan(px) and ((px < S.c[gi]) if largo else (px > S.c[gi]))
            stop_px = px if (kk >= 0 and not np.isnan(px)) else np.nan
            if ok:
                fin = "ENTRADA"; etapa = 6
                lg(tconf, "ENTRADA: apertura de la barra siguiente (%s); swing de stop %.2f del lado protector del cierre %.2f" % (
                    cg.am_str(entry_t), px, S.c[gi]))
            else:
                fin = "NO_VALID_STOP"
                lg(tconf, "NO_VALID_STOP: swing %s, cierre de C %.2f" % ("inexistente" if np.isnan(stop_px) else "%.2f" % px, S.c[gi]))
    if fin is None:
        if st == "ESPERA":
            fin = "ROTA"; lg(W, "ROTA: la ventana termino con la zona rota sin recuperar")
        elif por_ttl:
            fin = "TTL"; lg(W, "TTL: vencio EV_TTL_MIN (%d min) en la etapa %s" % (K["ttl"], st))
        else:
            fin = _SIN_DE[st]; lg(W, "%s: la ventana termino en EntryEnd/plano en la etapa %s" % (fin, st))
    return {"final_state": fin, "etapa_max": etapa, "recuperada": recuperada, "t_ag": tag, "t_acc": tacc, "t_cruce": tcruce,
            "t_ret": tret, "t_conf": tconf, "entry_t": entry_t if fin == "ENTRADA" else -1, "stop_px": stop_px,
            "conf_bar_close": tconf, "fin_ventana": "TTL" if por_ttl else "ENTRY_END"}


# ------------------------------------------------------------------ correr una tabla de eventos
def preparar_eventos(base, ev, variante="P"):
    """Eventos de la variante: P = los de llegada hasta EntryEnd base (hasta_1330 = 1); V1 = todos (EntryEnd 14:30).
    Devuelve (ev filtrado, t_arr, ee_abs)."""
    if variante not in ("P", "V1"):
        raise ValueError("variante de patron desconocida: " + str(variante))
    if variante == "P":
        ev = ev[ev["hasta_1330"] == 1]
    ev = ev.reset_index(drop=True)
    dia = np.array([cg.str_dia(f) for f in ev["fecha"]], dtype="int64")
    col = "entry_end_min" if variante == "P" else "entry_end_v1_min"
    ee = base.cal.sesiones[col].reindex(dia).to_numpy().astype("int64")
    t_arr = np.array([cg.str_am(s) for s in ev["hora_llegada"]], dtype="int64")
    return ev, t_arr, dia * 1440 + ee


def correr_tabla(base, P, ev, series, variante="P", conjunto="FUENTE", trazas=None):
    """Una fila por evento x tf x ema. ev = eventos_zona.csv (conjunto='FUENTE') o eventos_zona_decision.csv ('DECISION').
    Devuelve el DataFrame de senales. `trazas` = dict opcional {(event_id, tf, ema): lista} que se llena con las transiciones."""
    ev, t_arr, ee_abs = preparar_eventos(base, ev, variante)
    largo = (ev["lado"] == "COMPRAS").to_numpy()
    lo = ev["borde_bajo"].to_numpy(float); hi = ev["borde_alto"].to_numpy(float)
    ids = ev["event_id"].tolist()
    filas = []
    for tf in P["TF_PATRON_MIN"]:
        S = series[int(tf)]
        K = parametros_patron(P, tf)
        for n in P["EMA_PERIODOS"]:
            n = int(n)
            for q in range(len(ev)):
                tz = [] if trazas is not None and (ids[q], int(tf), n) in trazas else None
                r = correr_evento(S, n, bool(largo[q]), float(lo[q]), float(hi[q]), int(t_arr[q]), int(ee_abs[q]), K, tz)
                if tz is not None:
                    trazas[(ids[q], int(tf), n)] = tz
                r["q"] = q; r["tf"] = int(tf); r["ema"] = n
                filas.append(r)
    R = pd.DataFrame(filas)
    q = R["q"].to_numpy()
    out = pd.DataFrame({"event_id": ev["event_id"].to_numpy()[q], "tf": R["tf"].to_numpy(), "ema": R["ema"].to_numpy(),
                        "direction": np.where(largo[q], "long", "short")})
    if conjunto == "DECISION":
        out["source"] = ev["fuentes"].to_numpy()[q]
    else:
        out["source"] = ev["fuente"].to_numpy()[q]
    out["segment"] = ev["segmento"].to_numpy()[q]
    ent = (R["final_state"] == "ENTRADA").to_numpy()
    tfv = R["tf"].to_numpy()
    out["confirm_bar_time"] = np.where(ent, cg.am_str(np.where(ent, R["t_conf"].to_numpy() - tfv, 0)), "")
    out["final_state"] = R["final_state"].to_numpy()
    out["conjunto"] = conjunto
    out["zona_id"] = ev["zona_id"].to_numpy()[q]
    out["lado_zona"] = ev["lado"].to_numpy()[q]
    out["n_llegada"] = ev["n_llegada"].to_numpy()[q]
    out["hora_llegada"] = ev["hora_llegada"].to_numpy()[q]
    out["recuperada"] = R["recuperada"].to_numpy()
    out["etapa_max"] = R["etapa_max"].to_numpy()
    out["fin_ventana"] = R["fin_ventana"].to_numpy()
    for col, k in (("hora_agotamiento", "t_ag"), ("hora_fin_acumulacion", "t_acc"), ("hora_cruce", "t_cruce"),
                   ("hora_retesteo", "t_ret"), ("hora_confirmacion", "t_conf")):
        v = R[k].to_numpy()
        out[col] = np.where(v >= 0, cg.am_str(np.where(v >= 0, v, 0)), "")
    et = R["entry_t"].to_numpy()
    out["entry_time"] = np.where(et >= 0, cg.am_str(np.where(et >= 0, et, 0)), "")
    out["stop_swing_px"] = R["stop_px"].to_numpy()
    if conjunto == "DECISION":
        for c in ("dec_id", "fuente_franja", "n_fuentes"):
            out[c] = ev[c].to_numpy()[q]
    out = out.sort_values(["tf", "ema", "event_id"], kind="stable").reset_index(drop=True)
    return out


# ------------------------------------------------------------------ embudo y comprobaciones (CA3, CA7, CA8)
def grupo_llegada(n):
    return np.where(n <= 2, "1-2", np.where(n == 3, "3", "4+"))


def embudo(sen, conjunto):
    """Embudo por (fuente, tf, ema, segmento, grupo de llegada). Filas 'TODAS' = todas las fuentes (descriptiva: las fuentes
    no se suman entre si en el reporte) y grupo 'TODAS' = 1-2 + 3 + 4+. Columnas de estados finales + 'pasa_*' (acumulado por etapa_max)."""
    s = sen.copy()
    s["fuente"] = "DECISION" if conjunto == "DECISION" else s["source"]
    s["llegada"] = grupo_llegada(s["n_llegada"].to_numpy())
    partes = []
    for fu_sel in (None, "TODAS"):
        base_ = s if fu_sel is None else s.assign(fuente="TODAS")
        if fu_sel == "TODAS" and conjunto == "DECISION":
            continue
        for lg_sel in (None, "TODAS"):
            b = base_ if lg_sel is None else base_.assign(llegada="TODAS")
            partes.append(b)
    s = pd.concat(partes, ignore_index=True)
    g = s.groupby(["fuente", "tf", "ema", "segment", "llegada"], sort=True)
    out = g.size().rename("n_eventos").to_frame()
    for f in FINALES:
        out[f] = g["final_state"].apply(lambda x, f=f: int((x == f).sum()))
    out["suma_estados"] = out[FINALES].sum(axis=1)
    out["cuadra"] = (out["suma_estados"] == out["n_eventos"])
    em = g["etapa_max"]
    for k, nom in enumerate(("agotamiento", "acumulacion", "cruce", "retesteo", "confirmacion"), start=1):
        out["pasa_" + nom] = em.apply(lambda x, k=k: int((x >= k).sum()))
    out["recuperadas"] = g["recuperada"].sum().astype(int)
    out = out.reset_index().rename(columns={"segment": "segmento"})
    out.insert(0, "conjunto", conjunto)
    return out


def verificar_ca7(emb, ev_filtrado, conjunto, control=False):
    """CA7: para cada combinacion (fuente, tf, ema, segmento, grupo de llegada) la suma de estados finales = numero de eventos
    contado DIRECTAMENTE en la tabla de eventos (no en las senales). Lanza AssertionError si algo no cuadra."""
    fu = ev_filtrado["fuentes"] if conjunto == "DECISION" else ev_filtrado["fuente"]
    d = pd.DataFrame({"fuente": "DECISION" if conjunto == "DECISION" else fu, "segmento": ev_filtrado["segmento"],
                      "llegada": grupo_llegada(ev_filtrado["n_llegada"].to_numpy())})
    esperado = {}
    for (f, sg, lg), n in d.groupby(["fuente", "segmento", "llegada"]).size().items():
        for ff in {f, "TODAS"} if conjunto != "DECISION" else {f}:
            for ll in (lg, "TODAS"):
                esperado[(ff, sg, ll)] = esperado.get((ff, sg, ll), 0) + int(n)
    if (emb["suma_estados"] != emb["n_eventos"]).any():
        raise AssertionError("CA7: suma de estados finales distinta del numero de eventos en: %s" %
                             emb.loc[emb["suma_estados"] != emb["n_eventos"], ["fuente", "tf", "ema", "segmento", "llegada"]].to_dict("records")[:5])
    for r in emb.itertuples(index=False):
        k = (r.fuente, r.segmento, r.llegada)
        if esperado.get(k, 0) != r.n_eventos:
            raise AssertionError("CA7: %s tiene %d eventos en el embudo y %d en la tabla de eventos" % (k, r.n_eventos, esperado.get(k, 0)))
    n_comb = emb[["tf", "ema"]].drop_duplicates().shape[0]
    for (f, sg, ll), n in esperado.items():
        sub = emb[(emb["fuente"] == f) & (emb["segmento"] == sg) & (emb["llegada"] == ll)]
        if len(sub) == 0 or (sub["n_eventos"] != n).any():
            raise AssertionError("CA7: falta o difiere la fila %s" % ((f, sg, ll),))
        if sub[["tf", "ema"]].drop_duplicates().shape[0] != len(sub):
            raise AssertionError("CA7: filas repetidas en %s" % ((f, sg, ll),))
        if len(sub) != n_comb:
            raise AssertionError("CA7: faltan combinaciones (tf, ema) en %s: %d de %d" % ((f, sg, ll), len(sub), n_comb))
    return True


def verificar_ca3(sen, ev_filtrado):
    """CA3: cada combinacion (tf, ema) tiene exactamente los mismos event_id que la tabla de eventos (misma tabla para las 6
    combinaciones) y ninguno repetido."""
    ids = set(ev_filtrado["event_id"])
    if len(ids) != len(ev_filtrado):
        raise AssertionError("CA3: event_id repetido en la tabla de eventos")
    for (tf, ema), g in sen.groupby(["tf", "ema"]):
        if not g["event_id"].is_unique:
            raise AssertionError("CA3: event_id repetido en la combinacion %s" % ((tf, ema),))
        if set(g["event_id"]) != ids:
            raise AssertionError("CA3: la combinacion %s no tiene los mismos eventos" % ((tf, ema),))
    return True


def verificar_ca8(sen, base, ev_filtrado, variante="P"):
    """CA8: una sola fila por (event_id, tf, ema); ninguna entrada antes de las 9:30, a partir de EntryEnd, ni despues del plano;
    ninguna zona entra en una sesion >= primer roll posterior a su nacimiento (R5)."""
    if sen.duplicated(["event_id", "tf", "ema"]).any():
        raise AssertionError("CA8: dos filas del mismo evento en una combinacion")
    e = sen[sen["final_state"] == "ENTRADA"]
    if len(e) == 0:
        return True
    t = np.array([cg.str_am(s) for s in e["entry_time"]], dtype="int64")
    ses = cg.sesion_de(t)
    S = base.cal.sesiones
    col = "entry_end_min" if variante == "P" else "entry_end_v1_min"
    tod = cg.tod(t)
    apertura = par_hhmm(base.P["SESSION_OPEN_NY"])
    if (tod < apertura).any():
        raise AssertionError("CA8: entrada antes de las 9:30")
    if (tod >= S[col].reindex(ses).to_numpy()).any():
        raise AssertionError("CA8: entrada a partir de EntryEnd")
    if (tod >= S["plano_min"].reindex(ses).to_numpy()).any():
        raise AssertionError("CA8: entrada a partir del plano")
    nace = ev_filtrado.set_index("event_id")["nace"]
    nd = cg.sesion_de(np.array([cg.str_am(s) for s in nace.reindex(e["event_id"]).to_numpy()], dtype="int64"))
    for sesion_entrada, nace_dia in zip(ses, nd):
        r = base.cal.primer_roll_posterior(int(nace_dia))
        if r is not None and sesion_entrada >= r:
            raise AssertionError("CA8: entrada en la sesion %s de una zona nacida el %s, con roll en %s" % (
                cg.dia_str(sesion_entrada), cg.dia_str(nace_dia), cg.dia_str(r)))
    return True


def par_hhmm(s):
    return par.hhmm(s)


def sha256_texto(ruta):
    return cg.sha256_archivo(ruta)
