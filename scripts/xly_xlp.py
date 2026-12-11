"""Hugo: ratio XLY/XLP (apetito vs defensivo) con QQQ y VIX como contexto.

Solo biblioteca estandar. Lee data/xly-xlp/input_candles.csv (symbol,t,close;
t = epoch segundos del inicio de la barra diaria). Escribe:
  data/xly-xlp/xly_xlp_daily.csv  (serie alineada por fecha UTC)
  data/xly-xlp/resumen.json       (metricas)
Uso:  python -I scripts/xly_xlp.py
"""
import csv
import json
import math
import os
from collections import defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, "..", "data", "xly-xlp"))
IN_CSV = os.path.join(BASE, "input_candles.csv")
OUT_CSV = os.path.join(BASE, "xly_xlp_daily.csv")
OUT_JSON = os.path.join(BASE, "resumen.json")

SYMS = ["XLY", "XLP", "QQQ", "VIX"]
WEEK, MONTH, QUARTER = 5, 21, 63   # sesiones
YEAR = 252
CORR_WIN = 60


def load(path):
    series = defaultdict(dict)
    dups = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sym = row["symbol"].strip()
            t = int(row["t"])
            c = float(row["close"])
            d = datetime.fromtimestamp(t, tz=timezone.utc).date().isoformat()
            if d in series[sym]:
                dups.append((sym, d))
            series[sym][d] = c
    return series, dups


def pct(a, b):
    return (a / b - 1.0) * 100.0


def mean(xs):
    return sum(xs) / len(xs)


def pearson(x, y):
    n = len(x)
    if n < 3:
        return None, n
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None, n
    return sxy / math.sqrt(sxx * syy), n


def pctile(window, value):
    return 100.0 * sum(1 for v in window if v <= value) / len(window)


def main():
    series, dups = load(IN_CSV)
    all_dates_union = set()
    for s in SYMS:
        all_dates_union |= set(series[s])
    common = sorted(set.intersection(*[set(series[s]) for s in SYMS]))
    missing = {
        s: sorted(all_dates_union - set(series[s]))
        for s in SYMS
    }

    # Gaps entre fechas comunes (mas de 4 dias calendario = hueco sospechoso)
    gaps = []
    for a, b in zip(common, common[1:]):
        da = datetime.fromisoformat(a)
        db = datetime.fromisoformat(b)
        if (db - da).days > 4:
            gaps.append((a, b, (db - da).days))

    xly = [series["XLY"][d] for d in common]
    xlp = [series["XLP"][d] for d in common]
    qqq = [series["QQQ"][d] for d in common]
    vix = [series["VIX"][d] for d in common]
    ratio = [a / b for a, b in zip(xly, xlp)]
    n = len(common)

    rret = [None] + [pct(ratio[i], ratio[i - 1]) for i in range(1, n)]
    qret = [None] + [pct(qqq[i], qqq[i - 1]) for i in range(1, n)]

    # Extremos diarios (para revisar, no para corregir)
    big_moves = []
    for i in range(1, n):
        if abs(rret[i]) > 3:
            big_moves.append(("ratio", common[i], round(rret[i], 2)))
        if abs(qret[i]) > 4:
            big_moves.append(("QQQ", common[i], round(qret[i], 2)))
        if abs(pct(vix[i], vix[i - 1])) > 20:
            big_moves.append(("VIX", common[i], round(pct(vix[i], vix[i - 1]), 2)))

    # Escribe serie diaria alineada
    ma50 = [None] * n
    ma200 = [None] * n
    for i in range(n):
        if i + 1 >= 50:
            ma50[i] = mean(ratio[i - 49:i + 1])
        if i + 1 >= 200:
            ma200[i] = mean(ratio[i - 199:i + 1])
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "XLY", "XLP", "QQQ", "VIX", "ratio_XLY_XLP",
                    "ratio_ret_pct", "QQQ_ret_pct", "ma50_ratio", "ma200_ratio"])
        for i, d in enumerate(common):
            w.writerow([
                d, xly[i], xlp[i], qqq[i], vix[i], round(ratio[i], 6),
                "" if rret[i] is None else round(rret[i], 4),
                "" if qret[i] is None else round(qret[i], 4),
                "" if ma50[i] is None else round(ma50[i], 6),
                "" if ma200[i] is None else round(ma200[i], 6),
            ])

    # 1) Ratio XLY/XLP
    r_now = ratio[-1]
    r1w = pct(r_now, ratio[-1 - WEEK])
    r1m = pct(r_now, ratio[-1 - MONTH])
    r3m = pct(r_now, ratio[-1 - QUARTER])
    yr = ratio[-YEAR:]
    p_year = pctile(yr, r_now)
    ma50_now = ma50[-1]
    ma200_now = ma200[-1]

    # 2) Correlacion y liderazgo, ventana de 60 retornos
    m = n - 1
    R = rret[1:]
    Q = qret[1:]
    W = list(range(m - CORR_WIN, m))
    corr0, n0 = pearson([R[i] for i in W], [Q[i] for i in W])
    lead = {}
    for k in (1, 2, 3):
        pr = [(R[i], Q[i + k]) for i in W if i + k < m]
        pq = [(Q[i], R[i + k]) for i in W if i + k < m]
        c_r, nr = pearson([a for a, _ in pr], [b for _, b in pr])
        c_q, nq = pearson([a for a, _ in pq], [b for _, b in pq])
        lead[f"ratio_antes_QQQ_{k}d"] = {"corr": c_r, "N": nr}
        lead[f"QQQ_antes_ratio_{k}d"] = {"corr": c_q, "N": nq}

    # 3) VIX
    v_now = vix[-1]
    v_pct = pctile(vix[-YEAR:], v_now)
    v3m_pct = pct(v_now, vix[-1 - QUARTER])
    v3m_pts = v_now - vix[-1 - QUARTER]

    # 5) Ultima semana
    last5 = []
    for i in range(n - 5, n):
        last5.append({
            "fecha": common[i],
            "XLY": round(xly[i], 2),
            "XLP": round(xlp[i], 2),
            "QQQ": round(qqq[i], 2),
        })

    gaps_all = {s: missing[s] for s in SYMS}
    resumen = {
        "fuente": "Yahoo Finance via mcp__hokma__market_candles, 1D, limit 300",
        "primera_fecha": common[0],
        "ultima_fecha": common[-1],
        "sesiones_comunes": n,
        "notas_datos": {
            "duplicados": dups,
            "fechas_faltantes_por_simbolo": {s: len(v) for s, v in gaps_all.items()},
            "fechas_faltantes_ejemplo": {s: v[:8] for s, v in gaps_all.items()},
            "huecos_mayores_4_dias": gaps,
            "movimientos_extremos": big_moves[:20],
        },
        "1_ratio_XLY_XLP": {
            "hoy": round(r_now, 6),
            "cambio_1s_pct": round(r1w, 2),
            "cambio_1m_pct": round(r1m, 2),
            "cambio_3m_pct": round(r3m, 2),
            "percentil_1a": round(p_year, 1),
            "min_1a": round(min(yr), 6),
            "max_1a": round(max(yr), 6),
            "ma50": round(ma50_now, 6),
            "ma200": round(ma200_now, 6),
            "vs_ma50_pct": round(pct(r_now, ma50_now), 2),
            "vs_ma200_pct": round(pct(r_now, ma200_now), 2),
            "sobre_ma50": r_now > ma50_now,
            "sobre_ma200": r_now > ma200_now,
        },
        "2_correlacion_QQQ": {
            "ventana_retornos": CORR_WIN,
            "corr_mismo_dia": None if corr0 is None else round(corr0, 3),
            "N_mismo_dia": n0,
            "liderazgo": {
                k: {"corr": None if v["corr"] is None else round(v["corr"], 3),
                    "N": v["N"]}
                for k, v in lead.items()
            },
        },
        "3_VIX": {
            "hoy": round(v_now, 2),
            "percentil_1a": round(v_pct, 1),
            "min_1a": round(min(vix[-YEAR:]), 2),
            "max_1a": round(max(vix[-YEAR:]), 2),
            "cambio_3m_pct": round(v3m_pct, 2),
            "cambio_3m_puntos": round(v3m_pts, 2),
        },
        "5_ultima_semana": last5,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2)

    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
