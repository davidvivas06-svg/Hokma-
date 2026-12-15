"""Prueba a mano de zonas (tarea 225): para al menos 5 zonas por fuente, recalcula nivel, franja, hora de nacimiento, lado y
primeras llegadas DIRECTAMENTE del CSV congelado, con otro codigo (modulo csv, listas y bisect; sin pandas, sin numpy,
sin ninguno de los modulos de zonas salvo para LEER las zonas a comprobar). Escribe resultados\\backtest-ema-zonas\\verificacion_zonas.md.

    python -I verificacion_a_mano.py

Lo que NO es independiente (se dice en el reporte): la lista de sesiones excluidas y de roll delgado (se leen de los CSV de la
etapa 1, igual que el calendario) y la hora limite de vida de cada zona (`lim_dia`)."""
import bisect
import csv
import datetime
import os
import sys
from array import array

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

from zonas import parametros as par                  # noqa: E402

_E = datetime.date(1970, 1, 1).toordinal()
_cache = {}


def dnum(s10):
    if s10 not in _cache:
        _cache[s10] = datetime.date(int(s10[:4]), int(s10[5:7]), int(s10[8:10])).toordinal() - _E
    return _cache[s10]


def fmt(am):
    d, m = divmod(am, 1440)
    return "%s %02d:%02d" % (datetime.date.fromordinal(d + _E).isoformat(), m // 60, m % 60)


def sesion(am):
    return (am + 360) // 1440


def cargar_crudo(P):
    T = array("q"); O = array("d"); H = array("d"); L = array("d"); C = array("d"); V = array("q")
    with open(par.ruta_datos(P), encoding="ascii", newline="") as f:
        next(f)
        for line in f:
            s = line.rstrip("\r\n").split(";")
            ts = s[0]
            T.append(dnum(ts[:10]) * 1440 + int(ts[11:13]) * 60 + int(ts[14:16]))
            O.append(float(s[1])); H.append(float(s[2])); L.append(float(s[3])); C.append(float(s[4])); V.append(int(s[5]))
    return T, O, H, L, C, V


def leer_csv(nombre):
    with open(os.path.join(par.RES_ETAPA1, nombre), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


class Crudo:
    def __init__(self, P):
        self.P = P
        self.T, self.O, self.H, self.L, self.C, self.V = cargar_crudo(P)
        n = len(self.T)
        ex = {r["fecha"] for r in leer_csv("sesiones-excluidas.csv")}
        thin = {r["sesion"] for r in leer_csv("roll-sesiones-solape.csv") if r["contrato_delgado"] == "True"}
        self.excl = ex | thin
        self.rolls = sorted(dnum(r["sesion_roll"]) for r in leer_csv("roll-fechas.csv"))
        # sesiones con velas RTH (9:31 a 16:00) y utilizables
        rth = {}
        for i in range(n):
            m = self.T[i] % 1440
            if 571 <= m <= 960:
                rth[sesion(self.T[i])] = rth.get(sesion(self.T[i]), 0) + 1
        ini = dnum(P["USABLE_START"])
        self.usable = sorted(d for d in rth if d >= ini and datetime.date.fromordinal(d + _E).isoformat() not in self.excl)
        self.usable_set = set(self.usable)

    def idx(self, am):
        """indice de la ultima vela con cierre <= am"""
        return bisect.bisect_right(self.T, am) - 1

    def filas(self, a, b):
        """indices de velas con a < cierre <= b"""
        return range(bisect.bisect_right(self.T, a), bisect.bisect_right(self.T, b))

    def barras(self, tf, off=0):
        """barras de tf min, cierre nominal = multiplo de tf (+off); (nominal, o, h, l, c, v, t_known, sesion)"""
        out = []
        cur = None
        for i in range(len(self.T)):
            t = self.T[i]
            nom = -(-(t - off) // tf) * tf + off
            if cur is None or cur[0] != nom:
                if cur:
                    out.append(tuple(cur))
                cur = [nom, self.O[i], self.H[i], self.L[i], self.C[i], self.V[i], t]
            else:
                cur[2] = max(cur[2], self.H[i]); cur[3] = min(cur[3], self.L[i]); cur[4] = self.C[i]; cur[5] += self.V[i]; cur[6] = t
        out.append(tuple(cur))
        return [b + (sesion(b[6]),) for b in out]


def llegadas_a_mano(K, z, gap, variante, hasta):
    """Llegadas (hora de cierre) de la zona z hasta la hora `hasta`, sin considerar rota. Un minuto cuenta si: sesion
    utilizable; el cierre anterior esta fuera de la franja por el lado de aproximacion; el minuto 'dentro' (rango que cruza la franja,
    o cierre dentro); y pasaron >= gap minutos desde el ultimo minuto 'dentro'."""
    lo, hi, lado = z["lo"], z["hi"], z["lado"]
    i = K.idx(z["nace"])
    if i < 0:
        return []
    prev_t, prev_c = K.T[i], K.C[i]

    def dentro(k):
        return (K.L[k] <= hi and K.H[k] >= lo) if variante == "rango" else (lo <= K.C[k] <= hi)
    last_in = K.T[i] if dentro(i) else -10 ** 12
    out = []
    for k in range(i + 1, len(K.T)):
        t = K.T[k]
        s = sesion(t)
        if s >= z["lim_dia"] or t > hasta:
            break
        if s not in K.usable_set:
            continue
        d = dentro(k)
        aprox = prev_c > hi if lado == "COMPRAS" else prev_c < lo
        if d and aprox and prev_t - last_in >= gap:
            out.append(t)
        if d:
            last_in = t
        prev_t, prev_c = t, K.C[k]
    return out


def elegir(zonas, fuente, n=5):
    """n zonas de la fuente repartidas en el tiempo; con al menos una llegada si se puede; niveles: una sola zona por nivel."""
    c = [z for z in zonas if z["fuente"] == fuente and (fuente == "ACUM" or z["lado"] == "COMPRAS") and len(z["gi"]) >= 1]
    c = [z for z in c if z["nace_dia"] >= dnum("2020-09-01")]
    pos = [int(len(c) * q) for q in (0.08, 0.30, 0.52, 0.74, 0.95)][:n]
    return [c[p] for p in pos]


def main():
    from zonas.base import Base
    from zonas.construir import construir
    B = Base()
    P = B.P
    R = construir(B)
    K = Crudo(P)
    gap = int(P["ZB_TOUCH_GAP_MIN"]); band = float(P["ZN_BAND_PTS"])
    abre = 570
    L = ["# Verificacion a mano de zonas (tarea 225)\n",
         "Para cada fuente, 5 zonas elegidas repartidas en el tiempo (con al menos una llegada). Cada una se recalcula **directamente del CSV congelado** "
         "con codigo aparte (modulo `csv`, listas, `bisect`; sin pandas ni numpy ni los modulos de zonas) y se compara con `zonas_B.csv`. "
         "No es independiente: la lista de sesiones excluidas / roll delgado (se lee de los mismos CSV de la etapa 1) y el limite de vida de la zona. "
         "ATR (Wilder estilo NinjaTrader 8) y volumen normal (mediana de la misma franja en las 20 sesiones utilizables previas) se reescribieron aparte.\n"]
    total = ok_total = 0
    barras = {}

    def get_barras(tf, off=0):
        if (tf, off) not in barras:
            barras[(tf, off)] = K.barras(tf, off)
        return barras[(tf, off)]

    for fuente in ["PD", "PW", "ON", "S60", "S4H", "ACUM"]:
        L.append("\n## %s\n" % fuente)
        for z in elegir(R.zonas_l, fuente):
            D = z["nace_dia"]
            lines = []
            oks = []
            if fuente in ("PD", "PW", "ON"):
                if fuente == "PD":
                    prev = max(d for d in K.usable if d < D)
                    ventana = (prev * 1440 + abre, prev * 1440 + 960)
                    ref = "sesion regular previa %s" % fmt(prev * 1440)[:10]
                    rows = [k for k in K.filas(*ventana)]
                elif fuente == "PW":
                    w = (D + 3) // 7
                    src = [d for d in K.usable if (d + 3) // 7 == w - 1]
                    ref = "semana previa: %s a %s (%d sesiones)" % (fmt(src[0] * 1440)[:10], fmt(src[-1] * 1440)[:10], len(src))
                    rows = [k for d in src for k in K.filas(d * 1440 + abre, d * 1440 + 960)]
                else:
                    ref = "noche %s 18:01 a %s 09:30" % (fmt((D - 1) * 1440)[:10], fmt(D * 1440)[:10])
                    rows = [k for k in K.filas((D - 1) * 1440 + 1080, D * 1440 + abre)]
                hmax = max(rows, key=lambda k: K.H[k]); lmin = min(rows, key=lambda k: K.L[k])
                es_max = "max" in z["desc"]
                k = hmax if es_max else lmin
                px = K.H[k] if es_max else K.L[k]
                lines.append("- Fuente de datos: %s, %d velas de 1 min. %s: **%.2f** a las %s (vela de 1 min)." % (
                    ref, len(rows), "Maximo" if es_max else "Minimo", px, fmt(K.T[k])))
                oks.append(("nivel", abs(px - z["nivel"]) < 1e-6 or (fuente in ("PD", "PW", "ON") and False)))
                oks.append(("nace 09:30", z["nace"] == D * 1440 + abre))
                oks.append(("franja +/-%g" % band, abs(z["lo"] - (px - band)) < 1e-6 and abs(z["hi"] - (px + band)) < 1e-6))
                nm = "fundido" in z["desc"]
            elif fuente in ("S60", "S4H"):
                tf, off = (60, 0) if fuente == "S60" else (240, 120)
                bb = get_barras(tf, off)
                # barra del swing: la de la descripcion "swing high 60m barra YYYY-MM-DD HH:MM" (cierre)
                txt = z["desc"].split("barra ")[1]
                tk_ = dnum(txt[:10]) * 1440 + int(txt[11:13]) * 60 + int(txt[14:16])
                nom_map = {b_[0]: i_ for i_, b_ in enumerate(bb)}
                tk_map = {b_[6]: i_ for i_, b_ in enumerate(bb)}
                kk = nom_map.get(tk_, tk_map.get(tk_))
                es_h = "high" in z["desc"]
                vec = [bb[kk + j] for j in range(-3, 4)]
                xs = [b[2] for b in vec] if es_h else [b[3] for b in vec]
                c = xs[3]
                estricto = all(c > xs[j] for j in (0, 1, 2, 4, 5, 6)) if es_h else all(c < xs[j] for j in (0, 1, 2, 4, 5, 6))
                lines.append("- Barra del swing: cierre %s, %s = **%.2f**. Barras vecinas (3 antes y 3 despues) %s: %s. Estricto: %s." % (
                    fmt(bb[kk][6]), "maximo" if es_h else "minimo", c, "maximos" if es_h else "minimos",
                    ", ".join("%.2f" % x for x in xs), "SI" if estricto else "NO"))
                oks.append(("swing estricto fuerza 3", estricto))
                oks.append(("nivel", abs(c - z["nivel"]) < 1e-6))
                oks.append(("franja", abs(z["lo"] - (c - band)) < 1e-6 and abs(z["hi"] - (c + band)) < 1e-6))
                nace_m = bb[kk + 3][6]
                lines.append("- Nace al cierre de la barra k+3 = %s (%s)." % (fmt(nace_m), z["nace"] == nace_m and "coincide" or "NO coincide con %s" % fmt(z["nace"])))
                oks.append(("nace en k+3", z["nace"] == nace_m))
            else:   # ACUM
                bb = get_barras(30, 0)
                noms = [b[0] for b in bb]
                a_ = bisect.bisect_left(noms, int(z["base_ini"]) + 30)      # cierre nominal de la primera barra de la base
                b_ = bisect.bisect_left(noms, int(z["base_fin"]))           # cierre de la ultima barra de la base
                base_b = bb[a_:b_ + 1]
                L_ = len(base_b)
                lo_ = min(b[3] for b in base_b); hi_ = max(b[2] for b in base_b)
                # ATR Wilder (NT8): tr; media acumulada en las primeras n
                n_atr = int(P["ZB_ATR_N"])
                a0 = None
                if "_atr" not in barras:
                    at = []; a = 0.0
                    for i_, b in enumerate(bb):
                        tr = b[2] - b[3] if i_ == 0 else max(b[2] - b[3], abs(b[2] - bb[i_ - 1][4]), abs(b[3] - bb[i_ - 1][4]))
                        a = tr if i_ == 0 else ((a * i_ + tr) / (i_ + 1) if i_ < n_atr else (a * (n_atr - 1) + tr) / n_atr)
                        at.append(a)
                    barras["_atr"] = at
                    # volumen por (sesion, franja)
                    vs = {}
                    for b in bb:
                        vs[(b[7], b[0] % 1440)] = b[5]
                    barras["_vs"] = vs
                a0 = barras["_atr"][a_ - 1]
                vs = barras["_vs"]
                ex = bb[b_ + 1: b_ + 1 + z["n_salida"]] if "n_salida" in z else []
                # volumen normal de cada barra de salida: mediana de la misma franja en las 20 sesiones utilizables previas
                def normal(b):
                    prev_s = [s for s in K.usable if s < b[7]][-20:]
                    xs_ = sorted(vs[(s, b[0] % 1440)] for s in prev_s if (s, b[0] % 1440) in vs)
                    if len(xs_) < int(P["VOLNORM_MIN_OBS"]):
                        return float("nan")
                    m = len(xs_)
                    return xs_[m // 2] if m % 2 else (xs_[m // 2 - 1] + xs_[m // 2]) / 2
                nv = sum(normal(b) for b in ex); vv = sum(b[5] for b in ex)
                ratio = vv / nv if nv else float("nan")
                lines.append("- Base: %d barras de 30 min, %s a %s. Rango %.2f - %.2f = %.2f puntos; ATR(14) antes de la base = %.2f; rango / ATR = %.2f (limite %.1f)." % (
                    L_, fmt(base_b[0][0] - 30), fmt(base_b[-1][0]), lo_, hi_, hi_ - lo_, a0, (hi_ - lo_) / a0, P["ZB_BASE_RANGE_ATR"]))
                for b in ex:
                    lines.append("  - Barra de salida %s: cierre %.2f (borde %s %.2f, %+.2f ATR), volumen %d, normal %.0f." % (
                        fmt(b[0]), b[4], "alto" if z["lado"] == "COMPRAS" else "bajo", hi_ if z["lado"] == "COMPRAS" else lo_,
                        ((b[4] - hi_) if z["lado"] == "COMPRAS" else (lo_ - b[4])) / a0, b[5], normal(b)))
                lines.append("- Razon de volumen de salida: %d / %.0f = **%.2f** (minimo %.1f). Lado: %s." % (vv, nv, ratio, P["ZB_EXIT_VOL_RATIO"], z["lado"]))
                oks.append(("n barras base", L_ == z["n_base"]))
                oks.append(("franja = min/max de la base", abs(lo_ - z["lo"]) < 1e-6 and abs(hi_ - z["hi"]) < 1e-6))
                oks.append(("rango <= 2.0 ATR", (hi_ - lo_) <= P["ZB_BASE_RANGE_ATR"] * a0 + 1e-9))
                oks.append(("ATR", abs(a0 - z["atr"]) < 1e-6))
                oks.append(("razon de volumen", abs(ratio - z["vol_ratio"]) < 1e-6 and ratio >= P["ZB_EXIT_VOL_RATIO"]))
                last = ex[-1]
                oks.append(("salida >= 1.0 ATR", (last[4] >= hi_ + P["ZB_EXIT_DISP_ATR"] * a0 if z["lado"] == "COMPRAS" else last[4] <= lo_ - P["ZB_EXIT_DISP_ATR"] * a0)))
                oks.append(("nace al cierre de la ultima barra de salida", z["nace"] == last[6]))
            # llegadas: independiente
            primera_rota = min([rk for rk, _ in z["rota"]], default=10 ** 12)
            hasta = min(primera_rota, z["nace"] + 40 * 1440)
            mano = llegadas_a_mano(K, z, gap, R.variante, hasta)
            pip = [int(R.ctx.cierre[g]) for g in z["gi"] if R.ctx.cierre[g] <= hasta]
            lines.append("- Llegadas hasta %s (antes de cualquier rota): codigo %s; a mano %s." % (
                fmt(hasta) if hasta < 10 ** 11 else "fin de vida",
                ", ".join(fmt(t)[5:] for t in pip[:4]) or "ninguna", ", ".join(fmt(t)[5:] for t in mano[:4]) or "ninguna"))
            oks.append(("llegadas (%d)" % len(pip), pip == mano))
            sub = "### %s %s %s | franja %.2f a %.2f | nace %s (sesion %s)" % (z["zona_id"], z["lado"], z["fuente"], z["lo"], z["hi"], fmt(z["nace"]), fmt(D * 1440)[:10])
            L.append(sub + "\n")
            L.append("- Origen segun el codigo: %s." % z["desc"])
            L += lines
            res = ", ".join("%s %s" % (n, "OK" if v else "**FALLA**") for n, v in oks)
            L.append("- Comprobaciones: " + res + "\n")
            total += len(oks); ok_total += sum(1 for _, v in oks if v)
    L.insert(2, "**Resultado: %d de %d comprobaciones coinciden** (30 zonas, 5 por fuente).\n" % (ok_total, total))
    out = os.path.join(par.RES_ZONAS, "verificacion_zonas.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("verificacion: %d de %d comprobaciones coinciden -> %s" % (ok_total, total, out))
    return ok_total, total


if __name__ == "__main__":
    ok, tot = main()
    sys.exit(0 if ok == tot else 1)
