"""Verificacion a mano del patron (tarea 229, CA5): recalcula con OTRO codigo (python puro, sin pandas ni el paquete zonas)
10 eventos por timeframe desde el CSV crudo de 1 min y compara estado final, etapa maxima y horas con senales_patron.csv.
Estructura distinta de patron.py: aqui se busca etapa por etapa dentro de segmentos separados por las rotas, no una maquina
de estados barra a barra. Escribe resultados/backtest-ema-zonas/traza_patron_verificacion_a_mano.md.
    python -I verificacion_patron.py
Limite: ambas implementaciones salen de la misma lectura de la spec; esto prueba el codigo, no la interpretacion."""
import csv
import datetime
import hashlib
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
HOKMA = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
RES = os.path.join(HOKMA, "projects", "ema-9", "resultados", "backtest-ema-zonas")
RES1 = os.path.join(HOKMA, "projects", "ema-9", "resultados", "backtest-ema")

_DIA = {}


def am_de(s):
    d = _DIA.get(s[:10])
    if d is None:
        d = datetime.date(int(s[0:4]), int(s[5:7]), int(s[8:10])).toordinal() - 719163
        _DIA[s[:10]] = d
    return d * 1440 + int(s[11:13]) * 60 + int(s[14:16])


def am_txt(am):
    d, m = divmod(am, 1440)
    f = datetime.date.fromordinal(d + 719163)
    return "%s %02d:%02d" % (f.isoformat(), m // 60, m % 60)


def param(crudo, nombre):
    for g, c in crudo.items():
        if isinstance(c, dict) and nombre in c and isinstance(c[nombre], dict) and "valor" in c[nombre]:
            return c[nombre]["valor"]
    raise KeyError(nombre)


# ------------------------------------------------------------------ datos
def leer_1min(ruta):
    out = []
    with open(ruta, encoding="utf-8", newline="") as f:
        r = csv.reader(f, delimiter=";")
        next(r)
        for row in r:
            out.append((am_de(row[0]), float(row[1]), float(row[2]), float(row[3]), float(row[4])))
    return out


def agregar(b1, tf):
    """Barras de tf min con cierre alineado al reloj NY: velas con cierre en (cierre_nominal - tf, cierre_nominal]."""
    if tf == 1:
        return [(t, o, h, l, c) for (t, o, h, l, c) in b1]
    out = []
    cur = None
    for (t, o, h, l, c) in b1:
        cl = -(-t // tf) * tf
        if cur is None or cur[0] != cl:
            if cur is not None:
                out.append(tuple(cur))
            cur = [cl, o, h, l, c]
        else:
            cur[2] = max(cur[2], h); cur[3] = min(cur[3], l); cur[4] = c
    out.append(tuple(cur))
    return out


def ema_lista(cierres, n):
    a = 2.0 / (n + 1)
    e = cierres[0]
    out = [e]
    for c in cierres[1:]:
        e = a * c + (1 - a) * e
        out.append(e)
    return out


def atr_lista(bars, n):
    tr = []
    for i, (t, o, h, l, c) in enumerate(bars):
        v = h - l
        if i:
            pc = bars[i - 1][4]
            v = max(v, abs(h - pc), abs(l - pc))
        tr.append(v)
    out = []
    a = 0.0
    for i, v in enumerate(tr):
        a = v if i == 0 else ((a * i + v) / (i + 1) if i < n else (a * (n - 1) + v) / n)
        out.append(a)
    return out


class Serie:
    def __init__(self, b1, tf, crudo, atr30_bars):
        self.tf = tf
        self.b = agregar(b1, tf)
        self.T = [x[0] for x in self.b]
        self.O = [x[1] for x in self.b]; self.H = [x[2] for x in self.b]; self.L = [x[3] for x in self.b]; self.C = [x[4] for x in self.b]
        self.E = {n: ema_lista(self.C, n) for n in param(crudo, "EMA_PERIODOS")}
        a30 = atr_lista(atr30_bars, param(crudo, "ZB_ATR_N"))
        self.T30 = [x[0] for x in atr30_bars]
        self.A30 = a30
        self.S = param(crudo, "SWING_STRENGTH")

    def idx_cierre_ge(self, t):
        lo, hi = 0, len(self.T)
        while lo < hi:
            m = (lo + hi) // 2
            if self.T[m] >= t:
                hi = m
            else:
                lo = m + 1
        return lo

    def idx_cierre_le(self, t):
        return self.idx_cierre_ge(t + 1) - 1

    def atr(self, i):
        t = self.T[i]
        lo, hi = 0, len(self.T30)
        while lo < hi:
            m = (lo + hi) // 2
            if self.T30[m] <= t:
                lo = m + 1
            else:
                hi = m
        return self.A30[lo - 1] if lo else float("nan")

    def estado(self, n, i):
        """+1 / -1 por el ultimo cierre distinto de la EMA hasta i (0 si ninguno)."""
        while i >= 0:
            d = self.C[i] - self.E[n][i]
            if d > 0:
                return 1
            if d < 0:
                return -1
            i -= 1
        return 0

    def swing_stop(self, i, largo):
        """Ultimo swing confirmado (fuerza S, estricto) con k + S <= i: (k, precio) o None."""
        S = self.S
        arr = self.L if largo else self.H
        for k in range(i - S, S - 1, -1):
            ok = True
            for j in range(1, S + 1):
                if largo:
                    ok = ok and arr[k] < arr[k - j] and arr[k] < arr[k + j]
                else:
                    ok = ok and arr[k] > arr[k - j] and arr[k] > arr[k + j]
                if not ok:
                    break
            if ok:
                return k, arr[k]
        return None


# ------------------------------------------------------------------ patron etapa por etapa
def verificar(S, n, largo, lo, hi, t_arr, ee_abs, K, warm):
    """Devuelve (final, etapa_max, tiempos, lineas). Segmentos separados por las rotas; dentro de un segmento se busca cada
    etapa en orden."""
    T, C, H, L, E = S.T, S.C, S.H, S.L, S.E[n]
    ttl_fin = t_arr + K["ttl"]
    W = min(ttl_fin, ee_abs)
    por_ttl = ttl_fin < ee_abs
    s = S.idx_cierre_ge(t_arr)
    e = S.idx_cierre_le(W)                       # ultima barra de la ventana (inclusive)
    lines = []
    tiempos = {"ag": -1, "acc": -1, "cruce": -1, "ret": -1, "conf": -1}
    etapa = 0
    ag_total = K["ag_rec"] + K["ag_pri"]

    def bar(i):
        return "%s o=%.2f h=%.2f l=%.2f c=%.2f ema%d=%.3f" % (am_txt(T[i]), S.O[i], H[i], L[i], C[i], n, E[i])

    def lejos(i):
        return C[i] < lo if largo else C[i] > hi

    def agot(i):
        if i - (ag_total - 1) < 0:
            return False, ""
        rec = [H[k] - L[k] for k in range(i - K["ag_rec"] + 1, i + 1)]
        pri = [H[k] - L[k] for k in range(i - ag_total + 1, i - K["ag_rec"] + 1)]
        mr = sum(rec) / len(rec); mp = sum(pri) / len(pri)
        rng = H[i] - L[i]
        pos = (C[i] - L[i]) if largo else (H[i] - C[i])
        return (mr <= K["ag_ratio"] * mp and pos > K["ag_ext"] * rng), "rango medio recientes %.3f, previas %.3f, posicion de cierre %.2f de %.2f" % (mr, mp, pos, rng)

    def cruce(i):
        if i < warm or i == 0:
            return False
        a = S.estado(n, i - 1); b = S.estado(n, i)
        return (a == -1 and b == 1) if largo else (a == 1 and b == -1)

    def pipeline(pos, fin, desde_acum):
        """Busca etapas en barras pos..fin (inclusive). Devuelve ('C', i_conf) o ('INC', etapa_en_curso) o ('SINCONF', i)."""
        nonlocal etapa
        if not desde_acum:
            i = pos
            while i <= fin:
                ok, txt = agot(i)
                if ok:
                    etapa = max(etapa, 1); tiempos["ag"] = T[i]
                    lines.append("AGOTAMIENTO en %s (%s)" % (am_txt(T[i]), txt)); pos = i + 1; break
                i += 1
            else:
                return ("INC", "AGOT")
        k = K["acc_bars"]
        i = pos + k - 1
        done = False
        while i <= fin:
            win = range(i - k + 1, i + 1)
            if all(lo <= C[q] <= hi for q in win):
                rg = max(H[q] for q in win) - min(L[q] for q in win)
                at = S.atr(i)
                if at == at and rg <= K["acc_rng"] * at:
                    etapa = max(etapa, 2); tiempos["acc"] = T[i]
                    lines.append("ACUMULACION completa en %s: %d barras dentro, rango %.2f <= %.2f x ATR30 %.3f" % (am_txt(T[i]), k, rg, K["acc_rng"], at))
                    pos = i + 1; done = True; break
            i += 1
        if not done:
            return ("INC", "ACUM")
        while True:
            i = pos
            while i <= fin and not cruce(i):
                i += 1
            if i > fin:
                return ("INC", "CRUCE")
            etapa = max(etapa, 3); tiempos["cruce"] = T[i]
            lines.append("CRUCE en " + bar(i)); pos = i + 1
            # retesteo
            r = None
            i = pos
            while i <= fin:
                if (C[i] < E[i]) if largo else (C[i] > E[i]):
                    lines.append("vuelve a CRUCE en " + bar(i)); pos = i + 1; break
                if (L[i] <= E[i] and C[i] > E[i]) if largo else (H[i] >= E[i] and C[i] < E[i]):
                    r = i; break
                i += 1
            else:
                return ("INC", "RETEST")
            if r is None:
                continue
            etapa = max(etapa, 4); tiempos["ret"] = T[r]
            lim = H[r] if largo else L[r]
            lines.append("RETESTEO en %s; limite de confirmacion %.2f" % (bar(r), lim))
            # confirmacion: las siguientes conf_max barras
            volver = False
            for q in range(r + 1, r + 1 + K["conf_max"]):
                if q > fin:
                    return ("INC", "CONF")
                if (C[q] < E[q]) if largo else (C[q] > E[q]):
                    lines.append("vuelve a CRUCE en " + bar(q)); pos = q + 1; volver = True; break
                if (C[q] > lim) if largo else (C[q] < lim):
                    etapa = max(etapa, 5); tiempos["conf"] = T[q]
                    lines.append("CONFIRMACION en " + bar(q))
                    return ("C", q)
            if volver:
                continue
            lines.append("SIN_CONFIRMACION: %d barras sin superar %.2f" % (K["conf_max"], lim))
            return ("SINCONF", r)

    # segmentos
    pos = s
    desde_acum = False
    final = None
    resultado = None
    while True:
        b = None
        for i in range(pos, e + 1):
            if lejos(i):
                b = i; break
        fin_seg = (b - 1) if b is not None else e
        resultado = pipeline(pos, fin_seg, desde_acum)
        if resultado[0] != "INC" or b is None:
            break
        # termina el segmento por una rota en b
        lines.append("ROTA_ESPERA en " + bar(b))
        rec_i = None
        for i in range(b + 1, e + 1):
            if T[i] > T[b] + K["recover"]:
                break
            if lo <= C[i] <= hi:
                rec_i = i; break
        if rec_i is None:
            final = "ROTA"; lines.append("ROTA: sin recuperacion en %d min" % K["recover"]); break
        lines.append("RECUPERADA en " + bar(rec_i))
        etapa = max(etapa, 1)
        pos = rec_i + 1; desde_acum = True
    recup = any(l.startswith("RECUPERADA") for l in lines)
    if final is None:
        tipo = resultado[0]
        if tipo == "C":
            q = resultado[1]
            if T[q] >= ee_abs:
                final = "FUERA_DE_VENTANA"
            else:
                sw = S.swing_stop(q, largo)
                if sw is not None and ((sw[1] < C[q]) if largo else (sw[1] > C[q])):
                    final = "ENTRADA"; etapa = 6
                    lines.append("ENTRADA en la apertura de la barra siguiente (%s); swing de stop %.2f (k=%s)" % (am_txt(T[q]), sw[1], am_txt(T[sw[0]])))
                else:
                    final = "NO_VALID_STOP"
        elif tipo == "SINCONF":
            final = "SIN_CONFIRMACION"
        else:
            if por_ttl:
                final = "TTL"
            else:
                final = {"AGOT": "SIN_AGOTAMIENTO", "ACUM": "SIN_ACUMULACION", "CRUCE": "SIN_CRUCE", "RETEST": "SIN_RETESTEO",
                         "CONF": "SIN_CONFIRMACION"}[resultado[1]]
    lines.append("FINAL: " + final)
    return final, etapa, tiempos, lines, recup, (S.T[e] if e >= s else None)


# ------------------------------------------------------------------ main
def main():
    crudo = json.load(open(os.path.join(RES, "parametros_zonas_patron.json"), encoding="utf-8"))
    sha = hashlib.sha256(open(os.path.join(RES, "parametros_zonas_patron.json"), "rb").read()).hexdigest()
    assert sha == open(os.path.join(RES, "parametros_zonas_patron.json.sha256"), encoding="utf-8").readline().split()[0]
    K0 = {k: param(crudo, v) for k, v in (("ag_rec", "AG_RECENT_BARS"), ("ag_pri", "AG_PRIOR_BARS"), ("ag_ratio", "AG_RATIO"),
                                          ("ag_ext", "AG_EXTREME_PCT"), ("acc_rng", "ACC_RANGE_ATR"), ("conf_max", "CONF_BARS_MAX"),
                                          ("recover", "ZB_RECOVER_MIN"), ("ttl", "EV_TTL_MIN"))}
    warm = param(crudo, "EMA_WARMUP_BARS")
    ruta_csv = os.path.join(HOKMA, *param(crudo, "SERIE_1MIN").split("/"))
    assert hashlib.sha256(open(ruta_csv, "rb").read()).hexdigest() == param(crudo, "SERIE_SHA256")
    print("leyendo CSV crudo ...", flush=True)
    b1 = leer_1min(ruta_csv)
    print(len(b1), "velas de 1 min", flush=True)
    b30 = agregar(b1, param(crudo, "ZB_TF_MIN"))
    series = {tf: Serie(b1, tf, crudo, b30) for tf in param(crudo, "TF_PATRON_MIN")}
    # medios dias
    early = {}
    with open(os.path.join(RES1, "early-close-days.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            h, m = r["cierre_ultima_barra"].split(":")
            early[r["fecha"]] = int(h) * 60 + int(m)
    h, m = param(crudo, "ENTRY_END").split(":"); ee_base = int(h) * 60 + int(m)
    h, m = param(crudo, "FLAT_TIME").split(":"); plano_base = int(h) * 60 + int(m)
    back = param(crudo, "EARLY_FLAT_BEFORE_CLOSE_MIN")

    def ee_abs_de(fecha):
        plano = early[fecha] - back if fecha in early else plano_base
        return am_de(fecha + " 00:00") + min(ee_base, plano)

    eventos = {}
    with open(os.path.join(RES, "eventos_zona.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            eventos[r["event_id"]] = r
    sen = {}
    cats = {}
    with open(os.path.join(RES, "senales_patron.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            sen[(r["event_id"], int(r["tf"]), int(r["ema"]))] = r
    for (eid, tf, ema), r in sen.items():
        cats.setdefault((tf, r["final_state"], r["direction"], r["recuperada"]), []).append((eid, ema))

    # seleccion determinista (sin mirar rendimiento): por timeframe, una muestra de cada categoria, el elemento del medio
    pedidos = [("ENTRADA", "long", None), ("ENTRADA", "short", None), ("ENTRADA", None, "1"), ("SIN_AGOTAMIENTO", "long", None),
               ("SIN_AGOTAMIENTO", "short", None), ("ROTA", None, "0"), ("ROTA", None, "1"), ("TTL", None, None),
               ("SIN_CRUCE", None, None), ("SIN_RETESTEO", None, None), ("SIN_CONFIRMACION", None, None), ("SIN_ACUMULACION", None, None),
               ("FUERA_DE_VENTANA", None, None), ("NO_VALID_STOP", None, None)]
    sel = {}
    for tf in series:
        elegidos = []
        usados = set()
        for (fs, di, rc) in pedidos:
            if len(elegidos) >= 10:
                break
            lista = sorted(x for (t, f, d, rcc), v in cats.items() if t == tf and f == fs and (di is None or d == di) and (rc is None or rcc == rc)
                           for x in v)
            lista = [x for x in lista if x[0] not in usados]
            if lista:
                x = lista[len(lista) // 2]
                usados.add(x[0]); elegidos.append((fs, x[0], x[1]))
        # completar hasta 10 con ENTRADA / otras en orden
        extra = sorted((eid, ema) for (eid, t, ema), r in sen.items() if t == tf and eid not in usados and r["final_state"] in ("ENTRADA", "ROTA", "TTL"))
        j = len(extra) // 3
        while len(elegidos) < 10 and j < len(extra):
            usados.add(extra[j][0]); elegidos.append(("extra", extra[j][0], extra[j][1])); j += max(1, len(extra) // 40)
        sel[tf] = elegidos[:10]

    out = ["# Verificacion a mano del patron (tarea 229, CA5)", "",
           "Recalculado con `verificacion_patron.py` (python puro, lee el CSV crudo de 1 min congelado, arma 1/2/5/30 min, EMA, ATR y swing "
           "por su cuenta y busca el patron etapa por etapa dentro de segmentos separados por las rotas). Se compara contra `senales_patron.csv`.",
           "JSON congelado SHA-256: `%s`." % sha, "Seleccion determinista por categoria de estado final (elemento del medio por event_id), sin mirar rendimiento.",
           "Los eventos con salida (stop, cruce contrario, plano) NO se verifican aqui: la salida es del motor (tarea 226).", ""]
    total = ok_total = 0
    for tf in sorted(series):
        out.append("## Timeframe %d min" % tf)
        for (cat, eid, ema) in sel[tf]:
            ev = eventos[eid]; s = sen[(eid, tf, ema)]
            largo = ev["lado"] == "COMPRAS"
            K = dict(K0); K["acc_bars"] = -(-param(crudo, "ACC_MIN_MIN") // tf)
            t_arr = am_de(ev["hora_llegada"] + ":00")
            fin, et, tm, lines, recup, tend = verificar(series[tf], ema, largo, float(ev["borde_bajo"]), float(ev["borde_alto"]), t_arr,
                                                        ee_abs_de(ev["fecha"]), K, warm)
            esp = {"ag": s["hora_agotamiento"], "acc": s["hora_fin_acumulacion"], "cruce": s["hora_cruce"], "ret": s["hora_retesteo"], "conf": s["hora_confirmacion"]}
            mios = {k: (am_txt(v) if v >= 0 else "") for k, v in tm.items()}
            difs = []
            if fin != s["final_state"]:
                difs.append("estado final %s != %s" % (fin, s["final_state"]))
            if et != int(s["etapa_max"]):
                difs.append("etapa_max %d != %s" % (et, s["etapa_max"]))
            if int(recup) != int(s["recuperada"]):
                difs.append("recuperada %d != %s" % (int(recup), s["recuperada"]))
            if fin == "ENTRADA" and s["confirm_bar_time"] != am_txt(tm["conf"] - tf):
                difs.append("confirm_bar_time %s != %s" % (am_txt(tm["conf"] - tf), s["confirm_bar_time"]))
            for k in esp:
                # las horas de la maquina son las de la ULTIMA vez que se cumplio cada etapa; la busqueda por segmentos tambien
                if esp[k] != mios[k]:
                    difs.append("hora %s %s != %s" % (k, mios[k] or "-", esp[k] or "-"))
            total += 1; ok_total += (not difs)
            out.append("")
            out.append("### %s | EMA %d | %s | %s | final **%s** | %s" % (eid, ema, "largo" if largo else "corto", ev["fuente"], s["final_state"],
                                                                         "COINCIDE" if not difs else "DIFIERE: " + "; ".join(difs)))
            out.append("zona %s %s [%s, %s], llegada n=%s a las %s (cierre del minuto), ventana hasta %s (%s), segmento %s" % (
                ev["zona_id"], ev["lado"], ev["borde_bajo"], ev["borde_alto"], ev["n_llegada"], ev["hora_llegada"],
                am_txt(min(t_arr + K["ttl"], ee_abs_de(ev["fecha"]))), "TTL" if t_arr + K["ttl"] < ee_abs_de(ev["fecha"]) else "EntryEnd", ev["segmento"]))
            out.append("")
            for l in lines:
                out.append("- " + l)
            out.append("- patron.py: final=%s etapa_max=%s recuperada=%s | agot=%s acum=%s cruce=%s ret=%s conf=%s | stop_swing_px=%s entry=%s" % (
                s["final_state"], s["etapa_max"], s["recuperada"], s["hora_agotamiento"] or "-", s["hora_fin_acumulacion"] or "-",
                s["hora_cruce"] or "-", s["hora_retesteo"] or "-", s["hora_confirmacion"] or "-", s["stop_swing_px"], s["entry_time"] or "-"))
        out.append("")
    out.insert(2, "**Resultado: %d de %d eventos coinciden** (estado final, etapa maxima, recuperada y horas de cada etapa)." % (ok_total, total))
    with open(os.path.join(RES, "traza_patron_verificacion_a_mano.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("coinciden %d de %d" % (ok_total, total))
    for tf in sorted(sel):
        print(tf, [(c, e, m) for c, e, m in sel[tf]])
    return 0 if ok_total == total else 1


if __name__ == "__main__":
    sys.exit(main())
