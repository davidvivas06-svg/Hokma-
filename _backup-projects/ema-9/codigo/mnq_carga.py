import os
import pandas as pd, numpy as np
BASE = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\export"
CONTRATOS = ["06-19","09-19","12-19","03-20","06-20","09-20","12-20","03-21","06-21","09-21","12-21",
 "03-22","06-22","09-22","12-22","03-23","06-23","09-23","12-23","03-24","06-24","09-24","12-24",
 "03-25","06-25","09-25","12-25","03-26","06-26","09-26","12-26"]
def carga(c):
    df = pd.read_csv(os.path.join(BASE, "MNQ_" + c + ".csv"), sep=";",
                     dtype={"open":"float64","high":"float64","low":"float64","close":"float64","volume":"int64"})
    df["t"] = pd.to_datetime(df["ny_time_close"], format="%Y-%m-%d %H:%M:%S")
    return df.drop(columns="ny_time_close").set_index("t")
def sesion(idx):
    """Fecha de la sesion de trading: la sesion ETH de CME corre 18:01 (dia previo) a 17:00; cierre 17:00 -> mismo dia."""
    return (idx + pd.Timedelta(hours=6)).normalize()
def rth_mask(idx):
    m = idx.hour*60 + idx.minute
    return (m >= 9*60+31) & (m <= 16*60)   # barras 09:31..16:00 (hora de cierre) = 09:30:00-16:00:00
