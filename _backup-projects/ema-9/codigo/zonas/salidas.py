"""Escritura de salidas de la tarea 225: zonas_B.csv, eventos_zona.csv, eventos_zona_decision.csv, conteos, resumen de
la compuerta (zonas_B_resumen.md) y cuadro de zonas en el formato de DAVID (CSV y .md). Solo conteos: ningun resultado
de operaciones. Texto sin las palabras prohibidas por R34."""
import numpy as np
import pandas as pd

from . import cargador as cg
from . import parametros as par
from . import toques as tq
from .construir import FUENTES

SEP = ";"
NOTA_NASDAQ = ("Recuerda: el Nasdaq suele manipular las zonas. A veces llega a la zona, la rompe como si fuera a seguir "
               "derecho, y luego vuelve a la zona, se monta en ella y ahi da el movimiento real.")


def _grupo(n):
    return np.where(n >= 4, "4+", n.astype(str))


def md_tabla(df, indice=True):
    d = df.reset_index() if indice else df
    cols = [str(c) for c in d.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in d.iterrows():
        out.append("| " + " | ".join(("%d" % v if isinstance(v, (int, np.integer)) else
                                      ("%.2f" % v if isinstance(v, float) else str(v))) for v in r.values) + " |")
    return "\n".join(out)


def escribir_csv(R, carpeta):
    import os
    ev = R.eventos.drop(columns=["cierre_am"]).copy()
    R.zonas.to_csv(os.path.join(carpeta, "zonas_B.csv"), sep=SEP, index=False)
    ev.to_csv(os.path.join(carpeta, "eventos_zona.csv"), sep=SEP, index=False)
    R.decision.drop(columns=["cierre_am"]).to_csv(os.path.join(carpeta, "eventos_zona_decision.csv"), sep=SEP, index=False)


def conteos_largo(R):
    """Conteos en formato largo: conjunto (fuente o DECISION), segmento, ano, lado, llegada, ventana -> eventos."""
    filas = []
    for nombre, df in [(f, R.eventos[R.eventos["fuente"] == f]) for f in FUENTES] + [("DECISION", R.decision)]:
        if df.empty:
            continue
        g = df.assign(llegada=_grupo(df["n_llegada"].to_numpy()))
        for vent, sub in ((R.base.P["ENTRY_END"], g[g["hasta_1330"] == 1]), (R.base.P["ENTRY_END_V1"], g)):   # hasta_1330 = hasta ENTRY_END base (nombre heredado)
            c = sub.groupby(["segmento", "ano", "lado", "llegada"]).size().reset_index(name="eventos")
            c.insert(0, "ventana", vent); c.insert(0, "conjunto", nombre)
            filas.append(c)
    return pd.concat(filas, ignore_index=True)


def _tab_eventos(df, filtro=None):
    """pivots de eventos de la ventana base (ENTRY_END)."""
    d = df[df["hasta_1330"] == 1]
    return d


def _por(df, fila, col, orden_col=None):
    t = df.groupby([fila, col]).size().unstack(col, fill_value=0)
    if orden_col is not None:
        t = t.reindex(columns=[c for c in orden_col if c in t.columns] + [c for c in t.columns if c not in orden_col], fill_value=0)
    t["total"] = t.sum(axis=1)
    return t


def resumen_md(R, Ralt, carpeta_rel, parametros_estado):
    P = R.base.P
    cal = R.base.cal
    z = R.zonas; ev = R.eventos; dec = R.decision
    e13 = ev[ev["hasta_1330"] == 1].copy(); d13 = dec[dec["hasta_1330"] == 1].copy()
    for d in (e13, d13, ev, dec):
        d["llegada"] = _grupo(d["n_llegada"].to_numpy())
    L = []
    A = L.append
    A("# Zonas B: conteos de zonas y eventos para la compuerta de factibilidad (R10)\n")
    A("Tarea 225 (E2-2). **Solo conteos: no hay patron, ni entradas, ni operaciones, ni rendimiento.** Serie unica: copia congelada "
      "de NinjaTrader (SHA-256 `%s`), %s sesiones utilizables (IS %d, OOS %d) tras sacar los dias de roll delgado. "
      "Parametros: `parametros_zonas_patron.json` en estado `%s` (borrador, sin congelar). Variante de toque usada: **%s**.\n"
      % (P["SERIE_SHA256"][:16] + "...", format(cal.n_utilizables(), ","),
         int(((cal.sesiones["utilizable"]) & (cal.sesiones["segmento"] == "IS")).sum()),
         int(((cal.sesiones["utilizable"]) & (cal.sesiones["segmento"] == "OOS")).sum()), parametros_estado, R.variante))
    A("Lectura de las tablas: un **evento** es una llegada del precio a una zona viva, con cierre de minuto entre las 9:30 y la hora final "
      "de entradas (13:30; el plano si es medio dia), despues de las primeras %d sesiones utilizables. Las llegadas fuera de esa ventana "
      "cuentan como toque pero no crean evento. Llegadas 1 y 2 = conjunto principal; 3 = tercer toque aparte; 4 o mas = solo conteo. "
      "**Las tablas por fuente no se suman entre si**: un mismo movimiento puede estar en varias fuentes; el conjunto de decision es la unica "
      "tabla sin duplicados (R9b).\n" % P["SKIP_FIRST_SES"])

    # ---- compuerta
    prin = d13[(d13["segmento"] == "IS") & (d13["n_llegada"] <= 2)]
    n_is = len(prin)
    A("## 1. Compuerta de factibilidad (R10)\n")
    A("| Medida | Valor | Umbral | Resultado |\n|---|---|---|---|")
    A("| Eventos de llegada 1 y 2, conjunto de decision, IS, ventana 13:30 | **%d** | %d | %s |" % (
        n_is, P["GATE_MIN_EVENTS_IS"], "pasa el piso de planificacion" if n_is >= P["GATE_MIN_EVENTS_IS"] else "NO llega: decidir Diego y DAVID antes de seguir"))
    A("| Idem, OOS | %d | (sin umbral) | informativo |" % len(d13[(d13["segmento"] == "OOS") & (d13["n_llegada"] <= 2)]))
    A("| Idem, IS, ventana 14:30 (variante V1) | %d | (sin umbral) | informativo |" % len(dec[(dec["segmento"] == "IS") & (dec["n_llegada"] <= 2)]))
    A("")
    A("Piso de 300 = piso de planificacion de la spec (la tasa de completado del patron se desconoce hasta correrlo): pasar el piso no dice que el patron tenga muestra.\n")
    A("Eventos principales (llegada 1 y 2) por fuente en IS, ventana 13:30 (R10: menos de %d = \"fuente de muestra insuficiente\"; se mide igual):\n" % P["GATE_MIN_EVENTS_SOURCE_IS"])
    A("| Fuente | Eventos principales IS | Marca |\n|---|---|---|")
    for f in FUENTES:
        n = len(e13[(e13["fuente"] == f) & (e13["segmento"] == "IS") & (e13["n_llegada"] <= 2)])
        A("| %s | %d | %s |" % (f, n, "fuente de muestra insuficiente" if n < P["GATE_MIN_EVENTS_SOURCE_IS"] else "ok"))
    A("")

    # ---- zonas
    A("## 2. Zonas (instancias por lado; los niveles PD, PW, ON, S60 y S4H generan una zona COMPRAS y otra VENTAS, cada una con su contador)\n")
    t = z.groupby(["fuente", "ano"]).size().unstack("ano", fill_value=0).reindex(FUENTES)
    t["total"] = t.sum(axis=1)
    niv = z[z["nivel_id"] != ""].groupby("fuente")["nivel_id"].nunique()
    t["niveles_unicos"] = [int(niv.get(f, 0)) if f != "ACUM" else int((z["fuente"] == "ACUM").sum()) for f in t.index]
    A("Zonas por fuente y ano de nacimiento:\n"); A(md_tabla(t)); A("")
    t = z.groupby(["fuente", "lado"]).size().unstack("lado", fill_value=0).reindex(FUENTES); t["total"] = t.sum(axis=1)
    A("Zonas por fuente y lado:\n"); A(md_tabla(t)); A("")
    t = z.groupby(["fuente", "fin_motivo"]).size().unstack("fin_motivo", fill_value=0).reindex(FUENTES)
    A("Como termina la vida de cada zona (rota = barra de 30 min cerro mas alla del borde lejano y no volvio a la franja en 30 min; "
      "roll = descartada por R5; vida = vencio por sesiones; datos = sigue viva al fin de la serie):\n"); A(md_tabla(t)); A("")
    c = R.cont
    A("Descartes por roll y otros (conteos reales de esta corrida): " + "; ".join("%s = %d" % (k, v) for k, v in sorted(c.items())) + ".\n")
    A("Zonas cuya vida natural fue cortada por el roll siguiente (R5, columna `descartada_roll`): " +
      ", ".join("%s %d" % (f, int(z[z["fuente"] == f]["descartada_roll"].sum())) for f in FUENTES) + ".\n")
    A("Zonas con al menos una recuperacion (rota y de vuelta a la franja en <= %d min, a nivel de barra de 30 min): %d de %d.\n" % (
        P["ZB_RECOVER_MIN"], int((z["recuperada_n"] > 0).sum()), len(z)))

    # ---- eventos por fuente
    A("## 3. Eventos por fuente (ventana 13:30)\n")
    t = _por(e13, "fuente", "llegada", ["1", "2", "3", "4+"]).reindex(FUENTES)
    A("Eventos por fuente y numero de llegada:\n"); A(md_tabla(t)); A("")
    t = _por(e13, "fuente", "ano").reindex(FUENTES)
    A("Eventos por fuente y ano (fecha de la llegada):\n"); A(md_tabla(t)); A("")
    t = e13.groupby(["fuente", "segmento", "llegada"]).size().unstack(["segmento", "llegada"], fill_value=0).reindex(FUENTES)
    t.columns = ["%s llegada %s" % (a, b) for a, b in t.columns]
    A("Eventos por fuente, segmento (IS/OOS por fecha de llegada, corte 2024-11-25) y llegada:\n"); A(md_tabla(t)); A("")
    t = _por(e13, "fuente", "lado").reindex(FUENTES)
    A("Eventos por fuente y lado:\n"); A(md_tabla(t)); A("")
    A("Eventos con llegadas hasta las 14:30 (variante V1, mismos eventos mas los de 13:30 a 14:30): " +
      ", ".join("%s %d" % (f, int((ev["fuente"] == f).sum())) for f in FUENTES) + ".\n")
    A("Eventos que son recuperados (la zona ya habia sido rota y recuperada antes de la llegada, a nivel de barra de 30 min): " +
      ", ".join("%s %d" % (f, int(e13[e13["fuente"] == f]["recuperada_antes"].sum())) for f in FUENTES) + ".\n")

    # ---- decision
    A("## 4. Conjunto de decision (union de las seis fuentes sin duplicados, R9b; ventana 13:30)\n")
    A("Un evento por grupo: mismo lado y sesion, llegadas a <= %d min de la primera del grupo y franja solapada >= %d%% con la de la primera. "
      "Se conserva la hora y el numero de llegada de la primera; la franja es la de la fuente de mayor prioridad (%s).\n" % (
          P["R9B_ARRIVAL_WINDOW_MIN"], int(P["R9B_OVERLAP"] * 100), " > ".join(P["R9B_PRIORIDAD_FRANJA"])))
    A("Eventos de decision: **%d** (de %d eventos por fuente en la misma ventana; %d eventos fundidos).\n" % (
        len(d13), len(e13), len(e13) - len(d13)))
    t = d13.groupby(["llegada", "segmento"]).size().unstack("segmento", fill_value=0); t["total"] = t.sum(axis=1)
    A("Por llegada y segmento:\n"); A(md_tabla(t)); A("")
    t = d13.groupby(["ano", "llegada"]).size().unstack("llegada", fill_value=0); t["total"] = t.sum(axis=1)
    A("Por ano y llegada:\n"); A(md_tabla(t)); A("")
    t = d13.groupby(["lado", "segmento"]).size().unstack("segmento", fill_value=0); t["total"] = t.sum(axis=1)
    A("Por lado y segmento:\n"); A(md_tabla(t)); A("")
    t = d13.groupby("n_fuentes").size().to_frame("eventos")
    A("Cuantas fuentes coinciden en un mismo evento de decision:\n"); A(md_tabla(t)); A("")
    t = d13.groupby("fuente_franja").size().reindex(FUENTES).fillna(0).astype(int).to_frame("eventos")
    A("Fuente que aporta la franja del evento de decision:\n"); A(md_tabla(t)); A("")

    # ---- variante de toque
    if Ralt is not None:
        ea = Ralt.eventos[Ralt.eventos["hasta_1330"] == 1].copy(); da = Ralt.decision[Ralt.decision["hasta_1330"] == 1].copy()
        for d in (ea, da):
            d["llegada"] = _grupo(d["n_llegada"].to_numpy())
        A("## 5. Las dos definiciones de toque (pendiente de DAVID)\n")
        A("La definicion de 'toque' es un [SUPUESTO] pendiente de DAVID (parametro `TOQUE_VARIANTE`). **rango** (la usada arriba): el minuto cuyo "
          "rango intersecta la franja, viniendo de fuera; una mecha basta. **cierre**: el minuto que cierra dentro de la franja, viniendo de fuera. "
          "En ambas hacen falta %d min fuera de la franja entre un toque y el siguiente. Conteos de la variante **%s** (misma ventana 13:30):\n" % (
              P["ZB_TOUCH_GAP_MIN"], Ralt.variante))
        for nom, dfa, dfb in (("Eventos por fuente y llegada", e13, ea),):
            t1 = e13.groupby(["fuente", "llegada"]).size().unstack("llegada", fill_value=0).reindex(FUENTES)
            t2 = ea.groupby(["fuente", "llegada"]).size().unstack("llegada", fill_value=0).reindex(FUENTES)
            for nm, tt in ((R.variante, t1), (Ralt.variante, t2)):
                tt.columns = ["%s ll.%s" % (nm, c) for c in tt.columns]
            both = pd.concat([t1, t2], axis=1).fillna(0).astype(int)
            A(nom + ":\n"); A(md_tabla(both)); A("")
        A("Conjunto de decision, llegadas 1 y 2 en IS (ventana 13:30): %s = %d; %s = %d.\n" % (
            R.variante, n_is, Ralt.variante, len(da[(da["segmento"] == "IS") & (da["n_llegada"] <= 2)])))

    # ---- supuestos
    A("## 6. Que es medido y que es supuesto\n")
    A("**Medido** (conteos de esta corrida, ver tablas). **[SUPUESTO]** (de la spec o mios; cambiarlos exige rehacer todo): franja +/- %s puntos; "
      "vidas %s sesiones; ACUM en barras de %d min con base %d a %d barras, rango <= %s ATR, salida >= %s ATR y volumen >= %s veces el normal; "
      "ATR de NinjaTrader 8 (Wilder) no comparado con un grafico; volumen normal = mediana de la misma franja en 20 sesiones previas "
      "(minimo %d sesiones con dato); definicion de toque (seccion 5); un nivel genera dos zonas, una por lado, y una zona solo puede romperse despues "
      "de armada (el precio cerro alguna vez del lado de aproximacion); rota y recuperada se miden en barras de 30 min (el patron lo repite en su "
      "timeframe, tarea posterior); solape = interseccion / franja mas angosta; en el conjunto de decision se funden eventos aunque sean de la misma fuente; "
      "eventos de las primeras %d sesiones utilizables no existen. Mas detalle en `LEEME.md` del codigo.\n" % (
          P["ZN_BAND_PTS"], P["ZN_LIFE_SES"], P["ZB_TF_MIN"], P["ZB_BASE_MIN"], P["ZB_BASE_MAX"], P["ZB_BASE_RANGE_ATR"],
          P["ZB_EXIT_DISP_ATR"], P["ZB_EXIT_VOL_RATIO"], P["VOLNORM_MIN_OBS"], P["SKIP_FIRST_SES"]))
    A("Limite honesto (R33): estas zonas por regla son una aproximacion numerica a lo que DAVID dibuja con criterio; que PD, PW y ON "
      "(que casi todo el mercado ve) den muchos eventos no las vuelve sus zonas. Las tablas por fuente son descriptivas.\n")
    A("> " + NOTA_NASDAQ + "\n")
    A("Archivos: `zonas_B.csv`, `eventos_zona.csv` (una fila por evento y fuente, con `dec_id` y `es_ancla`), `eventos_zona_decision.csv`, "
      "`conteos_zonas_eventos.csv`, `cuadro_zonas_2026-12-11.md/.csv`, `verificacion_zonas.md`.")
    txt = "\n".join(L) + "\n"     # etiquetas de ventana desde el JSON; la columna hasta_1330 conserva su nombre historico
    return txt.replace("14:30", "@V1@").replace("13:30", P["ENTRY_END"]).replace("@V1@", P["ENTRY_END_V1"])


# ------------------------------------------------------------------ cuadro de zonas (R31)
def cuadro(R, fecha, hora_ref):
    """Zonas vivas a la hora de referencia (cierre del minuto de las 9:30) de la sesion `fecha`, de arriba a abajo.
    Devuelve (DataFrame vivas a las 9:30, DataFrame nacidas despues, precio_ref, lectura)."""
    ctx, cal, P = R.ctx, R.base.cal, R.base.P
    dia = cg.str_dia(fecha)
    t_ref = dia * 1440 + par.hhmm(hora_ref)
    p = float(R.sesion.loc[dia, "p930"])
    t_fin = (dia + 1) * 1440
    filas, tarde = [], []
    for z in R.zonas_l:
        if z["lim_dia"] <= dia or z["nace_dia"] > dia:
            continue
        # muerta antes de la referencia por rota permanente
        perm = [rk for rk, rs in z["rota"] if rs is None]
        espera = [(rk, rs) for rk, rs in z["rota"] if rk < t_ref and (rs is None or t_ref <= rs)]
        if perm and perm[0] < t_ref:
            continue
        lo, hi = z["lo"], z["hi"]
        nivel = z["fuente"] in ("PD", "PW", "ON", "S60", "S4H")
        if nivel:
            if z["lado"] == "COMPRAS" and not hi < p:
                continue
            if z["lado"] == "VENTAS" and not lo > p:
                continue
        T = ctx.cierre[z["gi"]] if len(z["gi"]) else np.empty(0, dtype="int64")
        naceo = z["nace"]
        if naceo <= t_ref:
            toques = int((T <= t_ref).sum()); grupo = filas
        else:
            if naceo >= t_fin:
                continue
            toques = int((T < t_fin).sum()); grupo = tarde
        if z["fuente"] == "ACUM":
            donde = "%s a %s (%d barras de %dm)" % (cg.am_str(z["base_ini"])[5:], cg.am_str(z["base_fin"])[11:], z["n_base"], z["tf"])
            sal = "%.2fx el normal" % z["vol_ratio"]
        else:
            donde = "nivel: " + z["desc"]
            sal = "n/a (nivel)"
        dist = (p - hi) if z["lado"] == "COMPRAS" else (lo - p)
        estado = "rota en espera" if espera else ("recuperada" if any(rs is not None and rs <= t_ref for rk, rs in z["rota"]) else "fresca" if toques == 0 else "con toques")
        grupo.append({"zona_id": z["zona_id"], "fuente": z["fuente"], "operacion": z["lado"], "borde_bajo": lo, "borde_alto": hi,
                      "nace": cg.am_str(naceo), "donde_se_acumulo": donde, "vol_salida": sal, "toques": toques,
                      "distancia_930_pts": round(dist, 2), "estado": estado})
    a = pd.DataFrame(filas); b = pd.DataFrame(tarde)
    for d in (a, b):
        if not d.empty:
            d.sort_values(["borde_alto", "zona_id"], ascending=[False, True], inplace=True)
    rad = float(P["CUADRO_RADIO_PTS"])
    lect = []
    if not a.empty:
        v = a[(a["operacion"] == "VENTAS") & (a["distancia_930_pts"].abs() <= rad)]
        c = a[(a["operacion"] == "COMPRAS") & (a["distancia_930_pts"].abs() <= rad)]
        nv = v["distancia_930_pts"].min() if len(v) else None
        nc = c["distancia_930_pts"].min() if len(c) else None
        peso = "VENTAS" if len(v) > len(c) else ("COMPRAS" if len(c) > len(v) else "empate")
        lect.append("Dentro de +/- %d puntos del precio de las 9:30: %d zonas de VENTAS (arriba) y %d de COMPRAS (abajo). Por numero de zonas pesa mas: **%s**." % (
            rad, len(v), len(c), peso))
        if nv is not None:
            lect.append("La zona de VENTAS mas cercana esta a %.1f puntos arriba." % nv)
        if nc is not None:
            lect.append("La zona de COMPRAS mas cercana esta a %.1f puntos abajo." % nc)
        lect.append("Es un conteo de zonas por regla, no un pronostico: no dice hacia donde va el precio.")
    return a, b, p, lect


def cuadro_md(R, fecha, hora_ref):
    a, b, p, lect = cuadro(R, fecha, hora_ref)
    L = ["# Cuadro de zonas MNQ: sesion %s, precio de referencia %s NY = %.2f\n" % (fecha, hora_ref, p)]
    L.append("Zonas por regla de las seis fuentes (PD dia previo, PW semana previa, ON noche, S60 swing de 60 min, S4H swing de 4 h, ACUM acumulacion "
             "con salida de volumen), vivas a las %s y no rotas, de arriba a abajo. Distancia = del precio de las %s al borde cercano de la zona "
             "(positiva = la zona esta del lado que dice la operacion). Toques = llegadas desde el nacimiento hasta las %s. "
             "Son zonas por regla, una aproximacion; no son las que dibuja DAVID.\n" % (hora_ref, hora_ref, hora_ref))
    mx = float(R.base.P["CUADRO_MD_MAX_PTS"])
    lejos = a[a["distancia_930_pts"].abs() > mx] if not a.empty else a
    a_md = a[a["distancia_930_pts"].abs() <= mx] if not a.empty else a
    L.append("| Zona (franja) | Operacion | Fuente | Donde se acumulo | Salida con volumen (contra el normal) | Toques desde entonces | Distancia al precio 9:30 |")
    L.append("|---|---|---|---|---|---|---|")
    ins = False
    for _, r in a_md.iterrows():
        if not ins and r["borde_alto"] < p:
            L.append("| **PRECIO %s = %.2f** | | | | | | |" % (hora_ref, p)); ins = True
        L.append("| %.2f - %.2f | **%s** | %s | %s | %s | %d | %.1f pts |" % (
            r["borde_bajo"], r["borde_alto"], r["operacion"], r["fuente"], r["donde_se_acumulo"], r["vol_salida"], r["toques"], r["distancia_930_pts"]))
    if not ins:
        L.append("| **PRECIO %s = %.2f** | | | | | | |" % (hora_ref, p))
    L.append("\n**Lectura:** " + " ".join(lect) + "\n")
    L.append("Zonas del dia que nacieron despues de las %s (toques hasta el cierre de la sesion):\n" % hora_ref)
    if b.empty:
        L.append("(ninguna)\n")
    else:
        L.append("| Zona (franja) | Operacion | Fuente | Nacio | Donde se acumulo | Salida con volumen | Toques | Distancia al precio 9:30 |")
        L.append("|---|---|---|---|---|---|---|---|")
        for _, r in b.iterrows():
            L.append("| %.2f - %.2f | **%s** | %s | %s | %s | %s | %d | %.1f pts |" % (
                r["borde_bajo"], r["borde_alto"], r["operacion"], r["fuente"], r["nace"][11:], r["donde_se_acumulo"], r["vol_salida"], r["toques"], r["distancia_930_pts"]))
        L.append("")
    L.append("> " + NOTA_NASDAQ + "\n")
    return "\n".join(L), a, b
