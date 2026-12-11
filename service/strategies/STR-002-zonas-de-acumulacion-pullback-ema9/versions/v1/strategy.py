import numpy as np
import pandas as pd

# Constantes (fuera del optimizador)
ATR_N = 14        # ATR para medir la base y el desplazamiento
IMP_N = 3         # velas que tiene la salida para desplazarse
EMA_N = 9         # EMA del disparo y de todos los marcos
SETUP_BARS = 15   # velas para completar el pullback tras tocar la zona
USE_5M = True     # la ultima vela cerrada de 5m debe estar del lado de su EMA9

PARAMS = {
    "base_n":        {"default": 6,   "min": 3,   "max": 20,  "step": 1,    "type": "int"},
    "base_atr_mult": {"default": 2.0, "min": 0.5, "max": 3.0, "step": 0.25, "type": "float"},
    "disp_atr_mult": {"default": 1.5, "min": 1.0, "max": 4.0, "step": 0.5,  "type": "float"},
    "max_touches":   {"default": 1,   "min": 0,   "max": 2,   "step": 1,    "type": "int"},
    "bias_mode":     {"default": 0,   "min": 0,   "max": 2,   "step": 1,    "type": "int"},
    "n_confirm":     {"default": 1,   "min": 0,   "max": 3,   "step": 1,    "type": "int"},
    "win_start_pt":  {"default": 15,  "min": 0,   "max": 23,  "step": 1,    "type": "int"},
    "win_len_h":     {"default": 6,   "min": 1,   "max": 12,  "step": 1,    "type": "int"},
    "allow_ny":      {"default": 0,   "min": 0,   "max": 1,   "step": 1,    "type": "int"},
    "gap_min_pts":   {"default": 0,   "min": 0,   "max": 50,  "step": 5,    "type": "int"},
    "stop_pts":      {"default": 25,  "min": 10,  "max": 60,  "step": 5,    "type": "int"},
    "target_pts":    {"default": 50,  "min": 30,  "max": 150, "step": 10,   "type": "int"},
}


def atr(df, n):
    prev = df.close.shift(1)
    tr = pd.concat([df.high - df.low, (df.high - prev).abs(), (df.low - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False).mean()


def htf_side(close, bucket, n):
    """+1 / -1 / 0 segun la ultima vela CERRADA del marco superior frente a su EMA."""
    g = close.groupby(bucket, sort=False).last()
    e = g.ewm(span=n, adjust=False).mean()
    side = np.sign(g - e).shift(1)
    return pd.Series(side.reindex(bucket).values, index=close.index).fillna(0.0)


def generate_signals(df, params):
    idx = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
    close = df.close
    ema = close.ewm(span=EMA_N, adjust=False).mean()
    a = atr(df, ATR_N)

    def side(minutes):
        return htf_side(close, idx.floor(f"{minutes}min"), EMA_N)

    s5, s15, s30, s60, s240 = side(5), side(15), side(30), side(60), side(240)
    sday = htf_side(close, pd.Index(df.session_id.values), EMA_N)

    bm = int(params["bias_mode"])
    hi_tf = s60 if bm == 0 else (s240 if bm == 1 else sday)
    bias_up = (s60 > 0) & (hi_tf > 0)
    bias_dn = (s60 < 0) & (hi_tf < 0)

    nc = int(params["n_confirm"])
    conf_up = pd.Series(True, index=df.index)
    conf_dn = pd.Series(True, index=df.index)
    for s in [s15, s30, s60][:nc]:
        conf_up &= s > 0
        conf_dn &= s < 0
    if USE_5M:
        conf_up &= s5 > 0
        conf_dn &= s5 < 0

    pt = idx.tz_convert("America/Los_Angeles")
    h = pd.Series(pt.hour + pt.minute / 60.0, index=df.index)
    in_win = ((h - params["win_start_pt"]) % 24) < params["win_len_h"]
    if int(params["allow_ny"]) == 1:
        in_win |= (h >= 6.5) & (h < 8.5)
    flat_time = (h >= 13.75) & (h < 15.0)
    in_win &= ~flat_time

    sid = df.session_id
    first_bar = sid != sid.shift(1)
    sess_open = df.open.groupby(sid, sort=False).transform("first")
    prev_close = close.shift(1).where(first_bar).groupby(sid, sort=False).transform("first")
    gap = (sess_open - prev_close).fillna(0.0)
    gmin = params["gap_min_pts"]
    gap_up_ok = (gap >= gmin) if gmin > 0 else pd.Series(True, index=df.index)
    gap_dn_ok = (gap <= -gmin) if gmin > 0 else pd.Series(True, index=df.index)

    bn = int(params["base_n"])
    b_hi = df.high.rolling(bn).max().shift(IMP_N)
    b_lo = df.low.rolling(bn).min().shift(IMP_N)
    a_b = a.shift(IMP_N)
    tight = (b_hi - b_lo) <= params["base_atr_mult"] * a_b
    dem = tight & ((close - b_hi) >= params["disp_atr_mult"] * a_b)
    sup = tight & ((b_lo - close) >= params["disp_atr_mult"] * a_b)
    dem = dem & ~dem.shift(1, fill_value=False)
    sup = sup & ~sup.shift(1, fill_value=False)

    O, H, L, C = df.open.values, df.high.values, df.low.values, close.values
    E = ema.values
    DEM, SUP = dem.values, sup.values
    BHI, BLO = b_hi.values, b_lo.values
    ok_l = (bias_up & conf_up & in_win & gap_up_ok).values
    ok_s = (bias_dn & conf_dn & in_win & gap_dn_ok).values
    maxt = int(params["max_touches"])

    n = len(df)
    el = np.zeros(n, dtype=bool)
    es = np.zeros(n, dtype=bool)
    d_alive = s_alive = False
    d_lo = d_hi = s_lo = s_hi = np.nan
    d_t = s_t = 0
    d_in = s_in = False
    l_touch = l_cross = s_touch = s_cross = -1
    for i in range(n):
        if DEM[i]:
            d_alive, d_lo, d_hi, d_t, d_in, l_touch, l_cross = True, BLO[i], BHI[i], 0, False, -1, -1
        if SUP[i]:
            s_alive, s_lo, s_hi, s_t, s_in, s_touch, s_cross = True, BLO[i], BHI[i], 0, False, -1, -1

        if d_alive and not DEM[i]:
            if C[i] < d_lo:
                d_alive, l_touch, l_cross = False, -1, -1
            elif L[i] <= d_hi:
                if not d_in:
                    d_t += 1
                    if d_t - 1 <= maxt:
                        l_touch, l_cross = i, -1
                d_in = True
            else:
                d_in = False
        if l_touch >= 0 and i - l_touch > SETUP_BARS:
            l_touch, l_cross = -1, -1
        if l_touch >= 0 and i > 0:
            if l_cross < 0 and C[i] > E[i] and C[i - 1] <= E[i - 1]:
                l_cross = i
            elif l_cross >= 0 and i > l_cross and L[i] <= E[i] and C[i] > E[i] and C[i] > O[i]:
                if ok_l[i]:
                    el[i] = True
                    l_touch, l_cross = -1, -1

        if s_alive and not SUP[i]:
            if C[i] > s_hi:
                s_alive, s_touch, s_cross = False, -1, -1
            elif H[i] >= s_lo:
                if not s_in:
                    s_t += 1
                    if s_t - 1 <= maxt:
                        s_touch, s_cross = i, -1
                s_in = True
            else:
                s_in = False
        if s_touch >= 0 and i - s_touch > SETUP_BARS:
            s_touch, s_cross = -1, -1
        if s_touch >= 0 and i > 0:
            if s_cross < 0 and C[i] < E[i] and C[i - 1] >= E[i - 1]:
                s_cross = i
            elif s_cross >= 0 and i > s_cross and H[i] >= E[i] and C[i] < E[i] and C[i] < O[i]:
                if ok_s[i]:
                    es[i] = True
                    s_touch, s_cross = -1, -1

    out = pd.DataFrame(index=df.index)
    out["entry_long"] = el
    out["entry_short"] = es
    out["exit_long"] = flat_time.values
    out["exit_short"] = flat_time.values
    sp, tp = float(params["stop_pts"]), float(params["target_pts"])
    out["stop"] = np.where(el, C - sp, np.where(es, C + sp, np.nan))
    out["target"] = np.where(el, C + tp, np.where(es, C - tp, np.nan))
    return out
