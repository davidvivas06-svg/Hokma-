"""Vida, rota/recuperada, llegadas (toques) y eventos de zona (tarea 225, spec R5, R7, R11, R12, R13, R14).

Causal: el estado de una zona en el minuto t solo usa barras con cierre <= t.
 - Vida: una zona vive `vida` sesiones utilizables desde la sesion de nacimiento (edad < vida) y muere en la apertura de
   la primera sesion de roll posterior a su nacimiento (R5, calendario de la etapa 1). Los topes de PW (la semana) se pasan aparte.
 - Rota: una barra de TF (ZN_BROKEN_TF_MIN para niveles, ZB_TF_MIN para ACUM) cierra mas alla del borde lejano. La zona queda
   en espera ROTA_ESPERA; si otra barra TF cierra DENTRO de la franja en <= ZB_RECOVER_MIN, la zona vuelve (recuperada); si no, muere.
   Durante la espera no hay llegadas (la llegada del mismo minuto en que se conoce la rota si cuenta).
 - Llegada: ver docstring de `llegadas`. Un nivel (PD, PW, ON, S60, S4H) se vuelve DOS zonas, una por lado (COMPRAS llega
   desde arriba, VENTAS desde abajo), cada una con su contador, su rota y su recuperacion. [SUPUESTO] documentado en LEEME."""
import numpy as np

from . import cargador as cg
from . import parametros as par


class Ctx:
    """Arrays de 1 min y de las barras de rota, calculados una vez."""

    def __init__(self, base):
        self.base = base
        P, cal, df = base.P, base.cal, base.df1
        self.P, self.cal = P, cal
        self.cierre = df["cierre"].to_numpy()
        self.h = df["h"].to_numpy(); self.l = df["l"].to_numpy(); self.c = df["c"].to_numpy(); self.v = df["v"].to_numpy()
        self.ses = df["sesion"].to_numpy()
        self.util = cal.utilizable(self.ses)
        self.tod = cg.tod(self.cierre)
        self.gap = int(P["ZB_TOUCH_GAP_MIN"])
        self.recover = int(P["ZB_RECOVER_MIN"])
        self._rb = {}

    def rb(self, tf):
        """Barras de `tf` min para decidir rota: t_known, cierre, sesion y si la sesion es utilizable."""
        if tf not in self._rb:
            b = self.base.barras(tf)
            ses = b["sesion"].to_numpy()
            self._rb[tf] = (b["t_known"].to_numpy(), b["c"].to_numpy(), ses, self.cal.utilizable(ses))
        return self._rb[tf]


def limite_dia(ctx, z):
    """(lim_dia, motivo): las barras con sesion < lim_dia son de la vida de la zona. motivo = 'vida' | 'roll' |
    'datos' (la vida natural pasa del ultimo dato)."""
    U = ctx.cal.dias_utilizables
    p = int(np.searchsorted(U, z["nace_dia"]))
    fin_p = p + z["vida"] - 1
    natural_fuera = fin_p > len(U) - 1
    fin_dia = int(U[min(fin_p, len(U) - 1)])
    if z.get("tope_dia") is not None and z["tope_dia"] < fin_dia:
        fin_dia = int(z["tope_dia"]); natural_fuera = False
    lim, motivo = fin_dia + 1, ("datos" if natural_fuera else "vida")
    r = ctx.cal.primer_roll_posterior(z["nace_dia"])
    if r is not None and r <= fin_dia:
        lim, motivo = r, "roll"
    return lim, motivo


def armado_am(ctx, z, lim_dia):
    """Primer minuto (cierre, am) desde el nacimiento en que el precio cierra del lado de aproximacion de la zona
    (COMPRAS: > borde alto; VENTAS: < borde bajo). Una zona no puede romperse antes de estar armada: un nivel de
    COMPRAS con el precio ya por debajo no es una zona rota, es un nivel que aun no es soporte (y puede ser resistencia
    del otro lado). [SUPUESTO] de Joel, ver LEEME. None si nunca se arma en su vida."""
    i0 = max(int(np.searchsorted(ctx.cierre, z["nace"], side="right")) - 1, 0)
    i1 = int(np.searchsorted(ctx.ses, lim_dia, side="left"))
    if i1 <= i0:
        return None
    C = ctx.c[i0:i1]
    m = ((C > z["hi"]) if z["lado"] == "COMPRAS" else (C < z["lo"])) & ctx.util[i0:i1]
    j = int(np.argmax(m))
    return int(ctx.cierre[i0 + j]) if m[j] else None


def rota_intervalos(ctx, z, tf_rota, lim_dia):
    """Lista de (rota_conocida_am, reanuda_am | None). Cierre de barra TF mas alla del borde lejano = rota (solo despues de
    armada la zona, ver armado_am); si otra barra cierra dentro de la franja en <= ZB_RECOVER_MIN = reanuda; si no,
    None y la zona muere."""
    arm = armado_am(ctx, z, lim_dia)
    if arm is None:
        return []
    tk, C, ses, ok = ctx.rb(tf_rota)
    a = int(np.searchsorted(tk, max(z["nace"], arm), side="right"))
    b = int(np.searchsorted(ses, lim_dia, side="left"))
    if b <= a:
        return []
    tk = tk[a:b]; C = C[a:b]; ok = ok[a:b]
    lo, hi = z["lo"], z["hi"]
    rot = ((C < lo) if z["lado"] == "COMPRAS" else (C > hi)) & ok
    pos = np.flatnonzero(rot)
    out = []
    i = 0
    n = len(tk)
    while True:
        q = int(np.searchsorted(pos, i))
        if q >= len(pos):
            break
        j = int(pos[q])
        rk = int(tk[j]); k = j + 1; reanuda = None
        while k < n and tk[k] <= rk + ctx.recover:
            if ok[k] and lo <= C[k] <= hi:
                reanuda = int(tk[k]); break
            k += 1
        if reanuda is None:
            out.append((rk, None)); break
        out.append((rk, reanuda)); i = k + 1
    return out


def viva_en(z, t):
    """La zona (con `lim_am`, `rota`) esta viva y no rota en el minuto t (para deduplicar ACUM)."""
    if t < z["nace"] or int(cg.sesion_de(t)) >= z["lim_dia"]:
        return False
    for rk, rs in z["rota"]:
        if rk < t and (rs is None or t <= rs):
            return False
    return True


def llegadas(ctx, z, variante):
    """Llegadas (toques) de la zona z (con `lado`, lo, hi, nace, lim_dia, rota).

    variante 'rango'  (R11 literal): el minuto cuyo rango [min, max] intersecta la franja, con el cierre del minuto anterior
        fuera de la franja por el lado de aproximacion (COMPRAS: > borde alto; VENTAS: < borde bajo).
    variante 'cierre': el minuto que CIERRA dentro de la franja con el cierre anterior fuera por el lado de aproximacion
        (una mecha sola no cuenta).
    En ambas: ZB_TOUCH_GAP_MIN minutos fuera (ningun minuto 'dentro', segun la variante) antes de la llegada, el minuto es
    posterior al nacimiento, solo minutos de sesiones utilizables, y fuera de la espera de rota.
    Devuelve (indices globales de 1 min, cierre anterior) de las llegadas aceptadas."""
    i0 = int(np.searchsorted(ctx.cierre, z["nace"], side="right")) - 1
    if i0 < 0:
        return np.empty(0, dtype="int64"), np.empty(0)
    i1 = int(np.searchsorted(ctx.ses, z["lim_dia"], side="left"))
    if i1 <= i0 + 1:
        return np.empty(0, dtype="int64"), np.empty(0)
    m = ctx.util[i0:i1]
    gidx = np.flatnonzero(m) + i0
    if len(gidx) < 2:
        return np.empty(0, dtype="int64"), np.empty(0)
    T = ctx.cierre[gidx]; H = ctx.h[gidx]; L = ctx.l[gidx]; C = ctx.c[gidx]
    lo, hi = z["lo"], z["hi"]
    if variante == "rango":
        dentro = (L <= hi) & (H >= lo)
    elif variante == "cierre":
        dentro = (C >= lo) & (C <= hi)
    else:
        raise ValueError("TOQUE_VARIANTE desconocida: " + str(variante))
    ultimo = np.maximum.accumulate(np.where(dentro, T, -10 ** 12))
    afuera = (T[:-1] - ultimo[:-1]) >= ctx.gap
    aprox = (C[:-1] > hi) if z["lado"] == "COMPRAS" else (C[:-1] < lo)
    cand = dentro[1:] & aprox & afuera
    j = np.flatnonzero(cand) + 1
    if len(j) and z["rota"]:
        Tj = T[j]
        bloq = np.zeros(len(j), dtype=bool)
        for rk, rs in z["rota"]:
            bloq |= (Tj > rk) if rs is None else ((Tj > rk) & (Tj <= rs))
        j = j[~bloq]
    return gidx[j], C[j - 1]


def solape(a_lo, a_hi, b_lo, b_hi):
    """Fraccion de solape = interseccion / ancho de la franja MAS ANGOSTA (SUPUESTO unico para ZB_DEDUP_OVERLAP y R9b)."""
    inter = min(a_hi, b_hi) - max(a_lo, b_lo)
    w = min(a_hi - a_lo, b_hi - b_lo)
    if w <= 0:
        return 1.0 if inter >= 0 else 0.0
    return max(0.0, inter) / w
