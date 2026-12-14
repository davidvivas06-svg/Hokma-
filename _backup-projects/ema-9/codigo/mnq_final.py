import sys; sys.path.insert(0, r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo")
import pandas as pd, csv
OUT = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema"
R = pd.read_pickle(r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\codigo\_res3.pkl")
roll = pd.read_csv(OUT+r"\roll-fechas.csv", sep=";", parse_dates=["sesion_roll"])
rolls = " | ".join(f"{r.sesion_roll:%Y-%m-%d} MNQ {r.contrato_viejo}->{r.contrato_nuevo}" for r in roll.itertuples())
ca = pd.read_csv(OUT+r"\early-close-days.csv", sep=";")
falt = ("21 laborables sin barras: 17 con regla de feriado (1-ene 25-dic Viernes Santo y observados) y 4 HUECO REAL sin regla de feriado (2025-12-26 2025-12-29 2025-12-30 2025-12-31; el dia 2025-12-24 termina 09:16 y la siguiente barra es 2026-01-01 18:01); "
        "7 sesiones sin RTH (2020-10-23 ultima barra 05:49; 2021-04-02 09:15; 2023-04-07 09:15; 2025-01-09 09:30; 2025-10-31 09:08; 2025-12-24 09:16; 2026-04-03 09:15); "
        "1 truncada (2023-04-05 ultima barra 14:03 y siguiente 20:01); 15 sesiones con 5 o mas minutos seguidos sin barra en RTH (12 desde 2020-03-02); "
        "28 huecos de 30 min o mas dentro de sesion (21 desde 2020-03-02; mayores: 2022-11-06 19:00 a 2022-11-07 05:34 y 2025-11-27 21:45 a 2025-11-28 08:31); detalle en auditoria-sesiones.csv huecos-intradia.csv sesiones-sin-barras.csv sesiones-excluidas.csv")
falt = falt.replace(";", ",")
hdr = ["timeframe_min","primera_barra_NY","ultima_barra_NY","n_barras","n_sesiones","sesiones_faltantes_o_incompletas","fechas_de_roll","proveedor","merge_policy","medios_dias","fuente_y_estado",
       "rango_prueba_inicio_NY","rango_prueba_fin_NY","n_barras_rango_prueba","fin_calentamiento_200_barras_NY","n_sesiones_trading_rango_prueba","n_sesiones_IS","n_sesiones_OOS","oos_start","construccion"]
rows=[]
for N in (1,2,5):
    f0,f1,fn = R["full_tf"][N]; r = R["res"][N]
    rows.append([N, f0, f1, fn, 1964, falt, rolls, "Rithmic y Tradovate segun DAVID; por tramo no verificable en los CSV", "pendiente de DAVID (Tools > Options > Market data)",
        f"{len(ca)} (13:00: 51, 13:15: 15; lista en early-close-days.csv)", "COMPLETO desde MNQ_12-26.csv (serie continua; ultima sesion completa 2026-12-11; la sesion 2026-12-14 tiene 44 barras de 1 min y se descarta)",
        R["t0"] if N==1 else (R["t0"] if N==1 else R["t0"]), R["t1"], r["n_barras_rango"], r["warm_end"], r["n_ses"], r["n_is"], r["n_oos"], r["oos_start"].date(),
        "1 min directo del CSV" if N==1 else f"agrupado desde 1 min por cierre alineado a reloj NY (cierre = techo de la hora de cierre al multiplo de {N} min; sesion abre 18:00 y 9:30 es multiplo)"])
with open(OUT+r"\data-range.csv","w",newline="",encoding="utf-8") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(hdr); w.writerows(rows)
print(open(OUT+r"\data-range.csv",encoding="utf-8").read()[:1500])
