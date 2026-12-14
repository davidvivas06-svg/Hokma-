# Vera: simulacion INDEPENDIENTE de la regla EMA cruce (spec R4-R11b) sobre MNQ_12-26.csv. Solo referencia, no es resultado del backtest.
# Uso: python -I vera_sim.py   (sin argumentos: 5 min, desde 2026-09-14, EMA 9 y 20, EntryEnd 13:30 y 14:30)
import csv, sys, collections
B = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
SRC = B + r"\export\MNQ_12-26.csv"
import datetime as dt
EPOCH = dt.date(2000, 1, 1)
def absmin(t):  # 'YYYY-MM-DD HH:MM:SS' -> minutos desde EPOCH (hora NY, sin zona)
    d = dt.date(int(t[:4]), int(t[5:7]), int(t[8:10]))
    return (d - EPOCH).days * 1440 + int(t[11:13]) * 60 + int(t[14:16])
def fmt(a):
    d = EPOCH + dt.timedelta(days=a // 1440); m = a % 1440
    return "%s %02d:%02d" % (d.isoformat(), m // 60, m % 60)

def load(tf, start, end):
    bars = []  # [open_abs, close_abs, o, h, l, c]
    cur = None
    with open(SRC, encoding="ascii") as f:
        next(f)
        for line in f:
            t = line[:19]
            if t < start: continue
            if t > end: break
            p = line.rstrip("\n").split(";")
            a = absmin(t)
            cl = -(-a // tf) * tf
            o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
            if cur is None or cur[1] != cl:
                if cur: bars.append(cur)
                cur = [cl - tf, cl, o, h, l, c]
            else:
                cur[3] = max(cur[3], h); cur[4] = min(cur[4], l); cur[5] = c
        if cur: bars.append(cur)
    return bars

def ema_series(closes, n):
    a = 2.0 / (n + 1); e = [closes[0]]
    for c in closes[1:]: e.append(a * c + (1 - a) * e[-1])
    return e

def early_days():
    d = {}
    with open(B + r"\early-close-days.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            hh, mm = r["cierre_ultima_barra"].split(":"); d[r["fecha"]] = int(hh) * 60 + int(mm)
    return d
EARLY = early_days()

def tod(a): return a % 1440
def dstr(a): return (EPOCH + dt.timedelta(days=a // 1440)).isoformat()

# ---------- swings: definicion de la spec por fuerza bruta (con confirmacion k+3) ----------
def swings_spec(bars, S=3):
    """last_low[t], last_high[t] = (k, nivel) del ultimo swing con k+S <= t (mayor k)."""
    n = len(bars); lo = [b[4] for b in bars]; hi = [b[3] for b in bars]
    LL = [None] * n; LH = [None] * n
    sl = {}; sh = {}
    for k in range(S, n - S):
        if all(lo[k] < lo[k - j] and lo[k] < lo[k + j] for j in range(1, S + 1)): sl[k + S] = (k, lo[k])
        if all(hi[k] > hi[k - j] and hi[k] > hi[k + j] for j in range(1, S + 1)): sh[k + S] = (k, hi[k])
    a = b = None
    for t in range(n):
        if t in sl: a = sl[t]
        if t in sh: b = sh[t]
        LL[t] = a; LH[t] = b
    return LL, LH

# ---------- swings: port literal de UpdateSwings (indices barsAgo) ----------
def swings_code(bars, S=3):
    n = len(bars); LL = [None] * n; LH = [None] * n; a = b = None
    for cb in range(n):
        if cb >= 2 * S:
            Low = lambda ago: bars[cb - ago][4]; High = lambda ago: bars[cb - ago][3]
            lo, hi = Low(S), High(S); isl = ish = True
            for i in range(1, S + 1):
                if not (lo < Low(S + i)) or not (lo < Low(S - i)): isl = False
                if not (hi > High(S + i)) or not (hi > High(S - i)): ish = False
            if isl: a = (cb - S, lo)
            if ish: b = (cb - S, hi)
        LL[cb] = a; LH[cb] = b
    return LL, LH

def swings_lookahead(bars, S=3):
    """CONTROL NEGATIVO: confirma sin esperar (ve el futuro k+3). Debe dar operaciones distintas."""
    n = len(bars); lo = [b[4] for b in bars]; hi = [b[3] for b in bars]
    LL = [None] * n; LH = [None] * n; a = b = None
    flag_l = {}; flag_h = {}
    for k in range(S, n - S):
        if all(lo[k] < lo[k - j] and lo[k] < lo[k + j] for j in range(1, S + 1)): flag_l[k] = lo[k]
        if all(hi[k] > hi[k - j] and hi[k] > hi[k + j] for j in range(1, S + 1)): flag_h[k] = hi[k]
    for t in range(n):
        if t - 0 in flag_l: a = (t, flag_l[t])  # visible en el propio k (mira 3 barras adelante)
        if t in flag_h: b = (t, flag_h[t])
        LL[t] = a; LH[t] = b
    return LL, LH

# ---------- simulador ----------
def run(bars, period, entry_end, flat, SW, style, warm=200, strict_spec_flat=True, mode_flat_halfday=None):
    """style 'spec': flat de medio dia = 12:00 (R10c). style 'code': cierre - 60 min como EmaCrossBacktest.cs."""
    n = len(bars); cl = [b[5] for b in bars]; em = ema_series(cl, period)
    LL, LH = SW
    def flat_t(a):
        d = dstr(a)
        if d in EARLY: return EARLY[d] - 60   # spec R10c actualizada: una hora antes del cierre real (12:00 o 12:15)
        return flat
    def entry_end_t(a):
        return min(entry_end, flat_t(a))
    state = 0; pos = None; pend = None; pexit = None; trades = []; skipped = []; entry_bar_stop = 0
    for i in range(n):
        o, h, l, c = bars[i][2:6]
        # --- aperturas: salida de mercado y luego entrada pendiente ---
        if pexit:
            pos["xt"] = bars[i][0]; pos["xp"] = o; pos["why"] = pexit; trades.append(pos); pos = None; pexit = None
        if pend:
            pos = dict(pend); pos["et"] = bars[i][0]; pos["ep"] = o; pend = None
            pos["entry_bar"] = i
        # --- stop dentro de la barra (pesimista; vivo desde la barra de entrada) ---
        if pos:
            if pos["dir"] > 0 and l <= pos["stop"]:
                px = o if o <= pos["stop"] else pos["stop"]
            elif pos["dir"] < 0 and h >= pos["stop"]:
                px = o if o >= pos["stop"] else pos["stop"]
            else: px = None
            if px is not None:
                if pos["entry_bar"] == i: entry_bar_stop += 1
                pos["xt"] = bars[i][0]; pos["xp"] = px; pos["why"] = "STOP"; trades.append(pos); pos = None
        # --- cierre de la barra: estado y cruce ---
        cross = 0
        ns = 1 if c > em[i] else (-1 if c < em[i] else state)
        if state == -1 and ns == 1: cross = 1
        elif state == 1 and ns == -1: cross = -1
        state = ns
        if i < warm or i + 1 >= n: continue
        nxt_open = bars[i + 1][0] if style == "spec" else bars[i][1]
        nt = tod(nxt_open); nd = nxt_open
        in_win = (9 * 60 + 30) <= nt < entry_end_t(nd)
        def make_stop(d):
            if d > 0:
                if LL[i] is None: return None, "NO_SWING"
                s = LL[i][1]
                return (s, LL[i][0]) if s < c else (None, "STOP_NOT_PROTECTIVE")
            if LH[i] is None: return None, "NO_SWING"
            s = LH[i][1]
            return (s, LH[i][0]) if s > c else (None, "STOP_NOT_PROTECTIVE")
        def try_enter(d):
            nonlocal pend
            if not in_win: return False
            r = make_stop(d)
            if r[0] is None:
                skipped.append((fmt(bars[i][0]), d, r[1])); return False
            pend = dict(dir=d, sig=bars[i][0], stop=r[0], swk=r[1], age=i - r[1]); return True
        if pos:
            if tod(nxt_open) >= flat_t(nxt_open) and dstr(nxt_open) == dstr(pos["et"]) or (tod(nxt_open) >= flat_t(nxt_open) and tod(nxt_open) < 18 * 60 and dstr(nxt_open) != dstr(pos["et"])):
                pexit = "EARLY_CLOSE" if dstr(nxt_open) in EARLY else "SESSION_END"
            elif cross != 0 and cross == -pos["dir"]:
                if try_enter(cross): pexit = "OPPOSITE_CROSS"
                else: pexit = "OPPOSITE_CROSS"
        elif cross != 0:
            try_enter(cross)
    return trades, skipped, entry_bar_stop, pos

def finish(tr):
    out = []
    for t in tr:
        g = (t["xp"] - t["ep"]) if t["dir"] > 0 else (t["ep"] - t["xp"])
        out.append((fmt(t["sig"]), fmt(t["et"]), "LONG" if t["dir"] > 0 else "SHORT", t["ep"], t["stop"], fmt(t["xt"]), t["xp"], t["why"], round(g, 2), round(abs(t["ep"] - t["stop"]), 2), round(g * 2 - 1.0, 2), t["age"]))
    return out

if __name__ == "__main__":
    tf = 5
    bars = load(tf, "2026-09-14 18:01:00", "2026-12-11 17:00:00")
    print("barras", len(bars), fmt(bars[0][0]), fmt(bars[-1][1]))
    SWs = swings_spec(bars); SWc = swings_code(bars)
    diff = sum(1 for t in range(len(bars)) if SWs[0][t] != SWc[0][t] or SWs[1][t] != SWc[1][t])
    print("barras donde swing(spec por fuerza bruta) != swing(port de UpdateSwings):", diff)
    for period in (9, 20):
        for ee in (13 * 60 + 30, 14 * 60 + 30):
            ts, sk, ebs, op = run(bars, period, ee, 15 * 60, SWs, "spec")
            tc, sk2, ebs2, op2 = run(bars, period, ee, 15 * 60, SWc, "code")
            fs, fc = finish(ts), finish(tc)
            nov = [r for r in fs if r[1].startswith("2026-11")]
            novc = [r for r in fc if r[1].startswith("2026-11")]
            same = fs == fc
            print("EMA", period, "EntryEnd", "%02d:%02d" % divmod(ee, 60), "trades total(spec)", len(fs), "(port codigo)", len(fc), "identicas:", same,
                  "| nov-2026 spec:", len(nov), "bruto pts", round(sum(r[8] for r in nov), 2), "| barra-de-entrada con stop:", ebs, "| omitidas", len(sk))
            if not same:
                a = set(fs); b = set(fc)
                print("  solo spec:", sorted(a - b)[:5]); print("  solo codigo:", sorted(b - a)[:5])
            if ee == 13 * 60 + 30:
                with open(B + r"\vera_referencia_%dmin_EMA%d_entrada1330.csv" % (tf, period), "w", newline="", encoding="utf-8") as fh:
                    w = csv.writer(fh, delimiter=";")
                    w.writerow(["signal_open_NY", "entry_open_NY", "dir", "entry_price", "stop", "exit_open_NY", "exit_price", "reason", "gross_pts", "stop_dist_pts", "net_usd_1tick_sin_comision", "swing_age_bars"])
                    w.writerows(nov)
                print("  motivos nov-2026:", dict(collections.Counter(r[7] for r in nov)), "largo/corto:", dict(collections.Counter(r[2] for r in nov)))
    # --- truncado (CA4) ---
    print("--- prueba de truncado (CA4), EMA 9, 5 min, EntryEnd 13:30 ---")
    full, _, _, _ = run(bars, 9, 13 * 60 + 30, 15 * 60, SWs, "spec"); full = finish(full)
    for D in ("2026-10-15", "2026-11-12", "2026-11-25"):
        cut = [b for b in bars if dstr(b[0]) <= D and not (dstr(b[0]) == D and tod(b[0]) >= 15 * 60)]
        # trunca despues del plano de las 15:00 del dia D (sin posiciones abiertas por construccion)
        tr, _, _, op = run(cut, 9, 13 * 60 + 30, 15 * 60, swings_spec(cut), "spec"); tr = finish(tr)
        limite = D + " 15:00"
        ref = [r for r in full if r[5] <= limite]
        print(D, "operaciones hasta D completa:", len(ref), "truncada:", len(tr), "identicas:", ref == tr)
        # control negativo: swing que mira al futuro
    fl, _, _, _ = run(bars, 9, 13 * 60 + 30, 15 * 60, swings_lookahead(bars), "spec"); fl = finish(fl)
    print("control negativo (swing con mirada al futuro): ops", len(fl), "vs", len(full), "iguales:", fl == full, "-> la prueba distingue")
