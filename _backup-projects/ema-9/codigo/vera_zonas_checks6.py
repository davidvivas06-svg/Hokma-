import pandas as pd, os
RZ = r"C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema-zonas"
dj = pd.read_csv(os.path.join(RZ, "eventos_zona_decision.csv"), sep=";")
x = dj[(dj.hasta_1330 == 1) & (dj.segmento == "IS")]
print("IS 13:30 anclas total", len(x), "ll1-2:", int((x.n_llegada <= 2).sum()))
print("ancla n>=3 pero hay un evento fundido con n<=2:", int(((x.n_llegada >= 3) & (x.n_llegada_min <= 2)).sum()))
print("IS ll1-2 si se clasificara por n_llegada_min:", int((x.n_llegada_min <= 2).sum()))
zb = pd.read_csv(os.path.join(RZ, "zonas_B.csv"), sep=";")
print(zb.columns.tolist())
print(zb.estado_final.value_counts().to_dict())
print("ON nace != 09:30:", int(((zb.fuente.isin(["ON", "PD", "PW"])) & (~zb.nace.str.endswith("09:30"))).sum()))
ej = pd.read_csv(os.path.join(RZ, "eventos_zona.csv"), sep=";")
print("eventos fuera de 09:31-14:30:", int(((ej.hora_llegada.str[11:] < "09:31") | (ej.hora_llegada.str[11:] > "14:30")).sum()))
print("hasta_1330=1 con hora > 13:30:", int(((ej.hasta_1330 == 1) & (ej.hora_llegada.str[11:] > "13:30")).sum()))
print("eventos en 13:30 exacto:", int((ej.hora_llegada.str[11:] == "13:30").sum()))
