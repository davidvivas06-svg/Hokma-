import numpy as np
import pandas as pd

# EMA9 MNQ intradia v1. Corre sobre velas de 5 min: arma internamente las de 15 min (senal),
# las de 60 min (zonas), las diarias (sesion Globex) y las semanales (sesgo). Solo velas completas.
# bias_filter = 1 es la regla v1 (sesgo semanal/diario). 0 apaga el sesgo y solo existe para la prueba
# de 10 sesiones, donde el sesgo semanal no se puede calcular. Todo backtest de v1 va con bias_filter=1.
PARAMS = {
    "bias_filter": {"default": 0, "min": 0, "max": 1, "step": 1, "type": "int"},
    "ema_n": {"default": 9, "min": 5, "max": 21, "step": 1, "type": "int"},
    "acc_bars": {"default": 3, "min": 2, "max": 6, "step": 1, "type": "int"},
    "acc_range": {"default": 40.0, "min": 20.0, "max": 80.0, "step": 5.0, "type": "float"},
    "zone_width": {"default": 10.0, "min": 4.0, "max": 20.0, "step": 2.0, "type": "float"},
    "b_expiry": {"default": 8, "min": 4, "max": 12, "step": 1, "type": "int"},
    "max_stop": {"default": 125.0, "min": 62.5, "max": 200.0, "step": 12.5, "type": "float"},
}

STOP_PAD = 0.25          # puntos mas alla del extremo de la vela de impulso
MAX_ENTRIES_DAY = 2
BAR_NS = 5 * 60 * 10**9  # la estrategia esta escrita para velas de 5 min
NY = "America/New_York"
WIN_START, WIN_END = 9 * 60 + 20, 11 * 60   # hora de entrada (cierre de la vela de 15 min)
FORCE_EXIT_BAR = 15 * 60 + 50                # senal al cierre de 15:50 -> sale al open de 15:55


def _agg(keys, o, h, l, c):
    f = pd.DataFrame({"k": keys, "o": o, "h": h, "l": l, "c": c, "p": np.arange(len(o))})
    return f.groupby("k", sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"),
                                         c=("c", "last"), first=("p", "min"), last=("p", "max"))


def _swings(high, low, n):
    # ultimo y penultimo swing high / low confirmados (pivote de n velas a cada lado) al cierre de cada fila
    m = len(high)
    lsh, psh, lsl, psl = (np.full(m, np.nan) for _ in range(4))
    sh, sl = [], []
    for j in range(m):
        p = j - n
        if p - n >= 0:
            if high[p] > high[p - n:p].max() and high[p] >= high[p + 1:j + 1].max():
                sh.append(high[p])
            if low[p] < low[p - n:p].min() and low[p] <= low[p + 1:j + 1].min():
                sl.append(low[p])
        if len(sh) >= 1: lsh[j] = sh[-1]
        if len(sh) >= 2: psh[j] = sh[-2]
        if len(sl) >= 1: lsl[j] = sl[-1]
        if len(sl) >= 2: psl[j] = sl[-2]
    return lsh, psh, lsl, psl


def _bias(close, high, low, ema_n, piv):
    ema = pd.Series(close).ewm(span=ema_n, adjust=False).mean().to_numpy()
    lsh, psh, lsl, psl = _swings(high, low, piv)
    with np.errstate(invalid="ignore"):
        up = (close > ema) & (lsh > psh) & (lsl > psl)
        dn = (close < ema) & (lsh < psh) & (lsl < psl)
    return np.where(up, 1, np.where(dn, -1, 0))


def _accumulation(levels, h15, l15, j, half, nmin, maxr):
    # >= nmin velas de 15 min consecutivas (terminando en j-1) que tocan la franja, rango conjunto <= maxr
    best = None
    for lev in levels:
        if not np.isfinite(lev):
            continue
        lo, hi = lev - half, lev + half
        k, i = 0, j - 1
        while i >= 0 and k < 40 and h15[i] >= lo and l15[i] <= hi:
            k += 1
            i -= 1
        if k < nmin:
            continue
        for m in range(k, nmin - 1, -1):
            rh, rl = h15[j - m:j].max(), l15[j - m:j].min()
            if rh - rl <= maxr:
                if best is None or m > best[0]:
                    best = (m, rl, rh)
                break
    return None if best is None else (best[1], best[2])


def generate_signals(df, params):
    bias_on = int(params["bias_filter"]) == 1
    ema_n = int(params["ema_n"]); nmin = int(params["acc_bars"]); maxr = float(params["acc_range"])
    half = float(params["zone_width"]) / 2.0; b_exp = int(params["b_expiry"]); max_stop = float(params["max_stop"])
    n = len(df)
    idx = df.index
    utc = idx.tz_convert("UTC") if idx.tz is not None else idx.tz_localize("UTC")
    ny = utc.tz_convert(NY)
    o = df["open"].to_numpy(float); h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float); c = df["close"].to_numpy(float)
    t_ns = utc.asi8
    tod = ny.hour.to_numpy() * 60 + ny.minute.to_numpy()
    dkey = ny.year.to_numpy() * 10000 + ny.month.to_numpy() * 100 + ny.day.to_numpy()

    # sesiones Globex (dia de trading) en orden, causal
    sess = df["session_id"].to_numpy()
    new_s = np.r_[True, sess[1:] != sess[:-1]] if n else np.array([], bool)
    sk = np.cumsum(new_s) - 1
    D = _agg(sk, o, h, l, c)
    dbias_s = _bias(D.c.to_numpy(float), D.h.to_numpy(float), D.l.to_numpy(float), 20, 3)
    dh_s, dl_s = D.h.to_numpy(float), D.l.to_numpy(float)

    # semanas (fecha de trading = hora NY + 6 h; semana que empieza el lunes), causal
    td = (ny + pd.Timedelta(hours=6))
    daynum = td.tz_localize(None).normalize().asi8 // (86400 * 10**9)
    wk = daynum - td.dayofweek.to_numpy()
    new_w = np.r_[True, wk[1:] != wk[:-1]] if n else np.array([], bool)
    wo = np.cumsum(new_w) - 1
    W = _agg(wo, o, h, l, c)
    wbias_w = _bias(W.c.to_numpy(float), W.h.to_numpy(float), W.l.to_numpy(float), 10, 2)

    # velas de 15 min completas (la ultima de 5 min cierra en el fin del bloque)
    b15 = utc.floor("15min")
    A15 = _agg(b15, o, h, l, c)
    end15 = A15.index.asi8 + 15 * 60 * 10**9
    last15 = A15["last"].to_numpy()
    ok15 = t_ns[last15] + BAR_NS == end15
    A15 = A15[ok15]; last15 = last15[ok15]; end15 = end15[ok15]
    o15, h15, l15, c15 = (A15[x].to_numpy(float) for x in ("o", "h", "l", "c"))
    e15 = pd.Series(c15).ewm(span=ema_n, adjust=False).mean().to_numpy()

    # velas de 60 min completas y sus swings (pivote 3) confirmados
    b60 = utc.floor("60min")
    A60 = _agg(b60, o, h, l, c)
    end60 = A60.index.asi8 + 3600 * 10**9
    last60 = A60["last"].to_numpy()
    ok60 = t_ns[last60] + BAR_NS == end60
    A60 = A60[ok60]; end60 = end60[ok60]
    hh, hl = A60.h.to_numpy(float), A60.l.to_numpy(float)
    hs = sk[A60["first"].to_numpy()]
    piv = []
    for j in range(len(hh)):
        p = j - 3
        if p - 3 >= 0:
            if hh[p] > hh[p - 3:p].max() and hh[p] >= hh[p + 1:j + 1].max():
                piv.append((end60[j], hs[p], hh[p], 1))
            if hl[p] < hl[p - 3:p].min() and hl[p] <= hl[p + 1:j + 1].min():
                piv.append((end60[j], hs[p], hl[p], -1))

    # senales en velas de 15 min
    sig_dir = np.zeros(n, dtype=int)
    sig_stop = np.full(n, np.nan)
    pend = {1: None, -1: None}
    pi, active = 0, []
    for j in range(len(c15)):
        row = last15[j]
        K = sk[row]
        while pi < len(piv) and piv[pi][0] <= end15[j]:
            active.append(piv[pi]); pi += 1
        active = [x for x in active if x[1] >= K - 4]          # sesion actual y 4 anteriores
        if bias_on:
            wb = wbias_w[wo[row] - 1] if wo[row] >= 1 else 0
            db = dbias_s[K - 1] if K >= 1 else 0
            d = wb if (wb != 0 and db != -wb) else 0
            dirs = [d] if d != 0 else []
        else:
            dirs = [1, -1]
        t_close = tod[row] + 5
        signal, is_a = 0, False
        # setup B pendiente
        for dd in (1, -1):
            p = pend[dd]
            if p is None:
                continue
            sj, rl, rh = p
            if j - sj > b_exp or (dd == 1 and c15[j] <= rh) or (dd == -1 and c15[j] >= rl):
                pend[dd] = None
            elif dd in dirs and signal == 0 and (
                    (dd == 1 and l15[j] <= e15[j] and c15[j] > e15[j] and c15[j] > o15[j]) or
                    (dd == -1 and h15[j] >= e15[j] and c15[j] < e15[j] and c15[j] < o15[j])):
                signal = dd; pend[dd] = None
        # acumulacion, setup A y ruptura que arma el B
        if j >= 1 and K >= 1:
            for dd in dirs:
                if dd == 1:
                    levels = [dl_s[K - 1]] + [x[2] for x in active if x[3] == -1]
                else:
                    levels = [dh_s[K - 1]] + [x[2] for x in active if x[3] == 1]
                acc = _accumulation(levels, h15, l15, j, half, nmin, maxr)
                if acc is None:
                    continue
                rl, rh = acc
                cross = (dd == 1 and c15[j] > e15[j] and c15[j - 1] <= e15[j - 1]) or \
                        (dd == -1 and c15[j] < e15[j] and c15[j - 1] >= e15[j - 1])
                if cross and not is_a:
                    signal, is_a = dd, True                     # A manda sobre B
                if (dd == 1 and c15[j] > rh) or (dd == -1 and c15[j] < rl):
                    pend[dd] = (j, rl, rh)
        if signal != 0 and WIN_START <= t_close <= WIN_END:
            sig_dir[row] = signal
            sig_stop[row] = l15[j] - STOP_PAD if signal == 1 else h15[j] + STOP_PAD

    # gestion en velas de 5 min: una posicion, 2 entradas por dia, escalones de R, cierre 15:55
    el = np.zeros(n, bool); es = np.zeros(n, bool); xl = np.zeros(n, bool); xs = np.zeros(n, bool)
    stop = np.full(n, np.nan)
    pos, entry, R, cur, init, ent_sess = 0, np.nan, np.nan, np.nan, np.nan, -1
    pend_entry = None
    count = {}
    for i in range(n):
        exited = False
        if pend_entry is not None:
            pos, init = pend_entry
            entry = o[i]; R = abs(entry - init); cur = init; ent_sess = sk[i]
            pend_entry = None
        if pos != 0:
            hit = (pos == 1 and l[i] <= cur) or (pos == -1 and h[i] >= cur)
            if hit:
                if cur != init:                     # stop movido: el motor no lo conoce, sale al open siguiente
                    if pos == 1: xl[i] = True
                    else: xs[i] = True
                    exited = True
                pos = 0
            else:
                if R > 0:
                    k = np.floor(((h[i] - entry) if pos == 1 else (entry - l[i])) / R)
                    if k >= 1:
                        ns = entry + pos * (k - 1) * R
                        cur = max(cur, ns) if pos == 1 else min(cur, ns)
                if (FORCE_EXIT_BAR <= tod[i] < 18 * 60) or sk[i] != ent_sess:
                    if pos == 1: xl[i] = True
                    else: xs[i] = True
                    pos = 0; exited = True
        if pos == 0 and not exited and sig_dir[i] != 0:
            dd = sig_dir[i]; s = sig_stop[i]
            dist = (c[i] - s) * dd
            day = dkey[i]
            if 0 < dist <= max_stop and count.get(day, 0) < MAX_ENTRIES_DAY:
                if dd == 1: el[i] = True
                else: es[i] = True
                stop[i] = s
                pend_entry = (dd, s)
                count[day] = count.get(day, 0) + 1

    out = pd.DataFrame(index=df.index)
    out["entry_long"] = el
    out["entry_short"] = es
    out["exit_long"] = xl
    out["exit_short"] = xs
    out["stop"] = stop
    return out
