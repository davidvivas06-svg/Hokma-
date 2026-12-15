# Verificacion a mano de zonas (tarea 225)

Para cada fuente, 5 zonas elegidas repartidas en el tiempo (con al menos una llegada). Cada una se recalcula **directamente del CSV congelado** con codigo aparte (modulo `csv`, listas, `bisect`; sin pandas ni numpy ni los modulos de zonas) y se compara con `zonas_B.csv`. No es independiente: la lista de sesiones excluidas / roll delgado (se lee de los mismos CSV de la etapa 1) y el limite de vida de la zona. ATR (Wilder estilo NinjaTrader 8) y volumen normal (mediana de la misma franja en las 20 sesiones utilizables previas) se reescribieron aparte.

**Resultado: 150 de 150 comprobaciones coinciden** (30 zonas, 5 por fuente).


## PD

### PD-000970 COMPRAS PD | franja 16930.25 a 16940.25 | nace 2021-03-02 09:30 (sesion 2021-03-02)

- Origen segun el codigo: max RTH 2021-03-01.
- Fuente de datos: sesion regular previa 2021-03-01, 390 velas de 1 min. Maximo: **16935.25** a las 2021-03-01 16:00 (vela de 1 min).
- Llegadas hasta 2021-03-02 10:00 (antes de cualquier rota): codigo 03-02 09:31; a mano 03-02 09:31.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PD-002357 COMPRAS PD | franja 16014.50 a 16024.50 | nace 2022-07-22 09:30 (sesion 2022-07-22)

- Origen segun el codigo: min RTH 2022-07-21.
- Fuente de datos: sesion regular previa 2022-07-21, 390 velas de 1 min. Minimo: **16019.50** a las 2022-07-21 10:28 (vela de 1 min).
- Llegadas hasta 2022-07-22 14:30 (antes de cualquier rota): codigo 07-22 13:33; a mano 07-22 13:33.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PD-003721 COMPRAS PD | franja 18934.25 a 18944.25 | nace 2023-11-27 09:30 (sesion 2023-11-27)

- Origen segun el codigo: min RTH 2023-11-24.
- Fuente de datos: sesion regular previa 2023-11-24, 225 velas de 1 min. Minimo: **18939.25** a las 2023-11-24 10:53 (vela de 1 min).
- Llegadas hasta 2024-01-06 09:30 (antes de cualquier rota): codigo 11-27 09:35; a mano 11-27 09:35.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PD-005053 COMPRAS PD | franja 21869.50 a 21879.50 | nace 2025-03-26 09:30 (sesion 2025-03-26)

- Origen segun el codigo: min RTH 2025-03-25.
- Fuente de datos: sesion regular previa 2025-03-25, 390 velas de 1 min. Minimo: **21874.50** a las 2025-03-25 09:49 (vela de 1 min).
- Llegadas hasta 2025-03-26 10:00 (antes de cualquier rota): codigo 03-26 09:54; a mano 03-26 09:54.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PD-006345 COMPRAS PD | franja 29691.50 a 29701.50 | nace 2026-07-16 09:30 (sesion 2026-07-16)

- Origen segun el codigo: min RTH 2026-07-15.
- Fuente de datos: sesion regular previa 2026-07-15, 390 velas de 1 min. Minimo: **29696.50** a las 2026-07-15 12:42 (vela de 1 min).
- Llegadas hasta 2026-07-16 10:00 (antes de cualquier rota): codigo 07-16 09:36; a mano 07-16 09:36.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK


## PW

### PW-000181 COMPRAS PW | franja 17160.75 a 17170.75 | nace 2021-02-15 09:30 (sesion 2021-02-15)

- Origen segun el codigo: min RTH sem 2021-02-08 a 2021-02-12.
- Fuente de datos: semana previa: 2021-02-08 a 2021-02-12 (5 sesiones), 1950 velas de 1 min. Minimo: **17165.75** a las 2021-02-10 10:45 (vela de 1 min).
- Llegadas hasta 2021-02-18 10:30 (antes de cualquier rota): codigo 02-18 10:06; a mano 02-18 10:06.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PW-000481 COMPRAS PW | franja 15659.25 a 15669.25 | nace 2022-09-05 09:30 (sesion 2022-09-05)

- Origen segun el codigo: min RTH sem 2022-08-29 a 2022-09-02.
- Fuente de datos: semana previa: 2022-08-29 a 2022-09-02 (5 sesiones), 1949 velas de 1 min. Minimo: **15664.25** a las 2022-09-01 12:58 (vela de 1 min).
- Llegadas hasta 2022-09-06 10:30 (antes de cualquier rota): codigo 09-06 09:56; a mano 09-06 09:56.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PW-000738 COMPRAS PW | franja 19615.25 a 19625.25 | nace 2024-01-08 09:30 (sesion 2024-01-08)

- Origen segun el codigo: max RTH sem 2024-01-02 a 2024-01-05.
- Fuente de datos: semana previa: 2024-01-02 a 2024-01-05 (4 sesiones), 1560 velas de 1 min. Maximo: **19620.25** a las 2024-01-02 09:32 (vela de 1 min).
- Llegadas hasta 2024-01-10 06:30 (antes de cualquier rota): codigo 01-10 05:23; a mano 01-10 05:23.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PW-000970 COMPRAS PW | franja 21674.75 a 21684.75 | nace 2025-03-24 09:30 (sesion 2025-03-24)

- Origen segun el codigo: max RTH sem 2025-03-17 a 2025-03-21.
- Fuente de datos: semana previa: 2025-03-17 a 2025-03-21 (5 sesiones), 1950 velas de 1 min. Maximo: **21679.75** a las 2025-03-17 14:49 (vela de 1 min).
- Llegadas hasta 2025-03-26 13:00 (antes de cualquier rota): codigo 03-26 11:57; a mano 03-26 11:57.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### PW-001238 COMPRAS PW | franja 30368.00 a 30378.00 | nace 2026-08-10 09:30 (sesion 2026-08-10)

- Origen segun el codigo: max RTH sem 2026-08-03 a 2026-08-07.
- Fuente de datos: semana previa: 2026-08-03 a 2026-08-07 (5 sesiones), 1950 velas de 1 min. Maximo: **30373.00** a las 2026-08-05 09:46 (vela de 1 min).
- Llegadas hasta 2026-08-14 12:00 (antes de cualquier rota): codigo 08-14 11:23; a mano 08-14 11:23.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK


## ON

### ON-001046 COMPRAS ON | franja 16773.25 a 16783.25 | nace 2021-03-23 09:30 (sesion 2021-03-23)

- Origen segun el codigo: max noche.
- Fuente de datos: noche 2021-03-22 18:01 a 2021-03-23 09:30, 930 velas de 1 min. Maximo: **16778.25** a las 2021-03-23 09:25 (vela de 1 min).
- Llegadas hasta 2021-03-23 10:30 (antes de cualquier rota): codigo ninguna; a mano ninguna.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (0) OK

### ON-002397 COMPRAS ON | franja 16036.25 a 16046.25 | nace 2022-07-21 09:30 (sesion 2022-07-21)

- Origen segun el codigo: min noche.
- Fuente de datos: noche 2022-07-20 18:01 a 2022-07-21 09:30, 930 velas de 1 min. Minimo: **16041.25** a las 2022-07-20 21:31 (vela de 1 min).
- Llegadas hasta 2022-08-30 09:30 (antes de cualquier rota): codigo 07-21 10:26; a mano 07-21 10:26.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### ON-003697 COMPRAS ON | franja 17209.75 a 17219.75 | nace 2023-10-26 09:30 (sesion 2023-10-26)

- Origen segun el codigo: min noche.
- Fuente de datos: noche 2023-10-25 18:01 a 2023-10-26 09:30, 930 velas de 1 min. Minimo: **17214.75** a las 2023-10-26 03:33 (vela de 1 min).
- Llegadas hasta 2023-10-26 12:30 (antes de cualquier rota): codigo 10-26 11:24; a mano 10-26 11:24.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### ON-005093 COMPRAS ON | franja 21571.75 a 21581.75 | nace 2025-03-10 09:30 (sesion 2025-03-10)

- Origen segun el codigo: min noche.
- Fuente de datos: noche 2025-03-09 18:01 a 2025-03-10 09:30, 930 velas de 1 min. Minimo: **21576.75** a las 2025-03-10 08:36 (vela de 1 min).
- Llegadas hasta 2025-03-10 10:00 (antes de cualquier rota): codigo 03-10 09:31; a mano 03-10 09:31.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK

### ON-006533 COMPRAS ON | franja 30419.00 a 30429.00 | nace 2026-08-14 09:30 (sesion 2026-08-14)

- Origen segun el codigo: min noche.
- Fuente de datos: noche 2026-08-13 18:01 a 2026-08-14 09:30, 930 velas de 1 min. Minimo: **30424.00** a las 2026-08-13 21:14 (vela de 1 min).
- Llegadas hasta 2026-08-14 11:30 (antes de cualquier rota): codigo 08-14 10:32; a mano 08-14 10:32.
- Comprobaciones: nivel OK, nace 09:30 OK, franja +/-5 OK, llegadas (1) OK


## S60

### S60-002137 COMPRAS S60 | franja 16900.50 a 16910.50 | nace 2021-02-23 20:00 (sesion 2021-02-24)

- Origen segun el codigo: swing high 60m barra 2021-02-23 16:00.
- Barra del swing: cierre 2021-02-23 16:00, maximo = **16905.50**. Barras vecinas (3 antes y 3 despues) maximos: 16664.25, 16711.25, 16777.00, 16905.50, 16847.25, 16837.75, 16838.00. Estricto: SI.
- Nace al cierre de la barra k+3 = 2021-02-23 20:00 (coincide).
- Llegadas hasta 2021-02-24 08:30 (antes de cualquier rota): codigo 02-24 08:19; a mano 02-24 08:19.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK

### S60-005109 COMPRAS S60 | franja 15148.75 a 15158.75 | nace 2022-06-21 03:00 (sesion 2022-06-21)

- Origen segun el codigo: swing high 60m barra 2022-06-21 00:00.
- Barra del swing: cierre 2022-06-21 00:00, maximo = **15153.75**. Barras vecinas (3 antes y 3 despues) maximos: 15105.50, 15103.75, 15114.25, 15153.75, 15140.00, 15144.00, 15127.25. Estricto: SI.
- Nace al cierre de la barra k+3 = 2022-06-21 03:00 (coincide).
- Llegadas hasta 2022-06-21 07:30 (antes de cualquier rota): codigo 06-21 04:42, 06-21 05:54; a mano 06-21 04:42, 06-21 05:54.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (2) OK

### S60-008045 COMPRAS S60 | franja 17797.00 a 17807.00 | nace 2023-10-06 00:00 (sesion 2023-10-06)

- Origen segun el codigo: swing low 60m barra 2023-10-05 21:00.
- Barra del swing: cierre 2023-10-05 21:00, minimo = **17802.00**. Barras vecinas (3 antes y 3 despues) minimos: 17808.00, 17811.25, 17806.50, 17802.00, 17809.75, 17816.75, 17811.75. Estricto: SI.
- Nace al cierre de la barra k+3 = 2023-10-06 00:00 (coincide).
- Llegadas hasta 2023-10-06 02:00 (antes de cualquier rota): codigo 10-06 01:11; a mano 10-06 01:11.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK

### S60-011213 COMPRAS S60 | franja 21510.00 a 21520.00 | nace 2025-03-26 22:00 (sesion 2025-03-27)

- Origen segun el codigo: swing low 60m barra 2025-03-26 19:00.
- Barra del swing: cierre 2025-03-26 19:00, minimo = **21515.00**. Barras vecinas (3 antes y 3 despues) minimos: 21562.00, 21553.25, 21593.00, 21515.00, 21524.25, 21560.75, 21582.50. Estricto: SI.
- Nace al cierre de la barra k+3 = 2025-03-26 22:00 (coincide).
- Llegadas hasta 2025-03-27 16:00 (antes de cualquier rota): codigo 03-27 09:31, 03-27 12:59, 03-27 15:53; a mano 03-27 09:31, 03-27 12:59, 03-27 15:53.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (3) OK

### S60-014143 COMPRAS S60 | franja 29808.75 a 29818.75 | nace 2026-08-18 15:00 (sesion 2026-08-18)

- Origen segun el codigo: swing low 60m barra 2026-08-18 12:00.
- Barra del swing: cierre 2026-08-18 12:00, minimo = **29813.75**. Barras vecinas (3 antes y 3 despues) minimos: 29980.50, 29904.75, 29836.50, 29813.75, 29903.25, 29865.25, 29847.00. Estricto: SI.
- Nace al cierre de la barra k+3 = 2026-08-18 15:00 (coincide).
- Llegadas hasta 2026-08-19 01:00 (antes de cualquier rota): codigo 08-18 18:55, 08-18 20:01, 08-18 22:36, 08-18 23:46; a mano 08-18 18:55, 08-18 20:01, 08-18 22:36, 08-18 23:46.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (4) OK


## S4H

### S4H-000585 COMPRAS S4H | franja 16601.50 a 16611.50 | nace 2021-02-25 02:00 (sesion 2021-02-25)

- Origen segun el codigo: swing low 240m barra 2021-02-24 14:00.
- Barra del swing: cierre 2021-02-24 14:00, minimo = **16606.50**. Barras vecinas (3 antes y 3 despues) minimos: 16676.00, 16705.75, 16650.25, 16606.50, 16856.75, 16923.25, 16942.50. Estricto: SI.
- Nace al cierre de la barra k+3 = 2021-02-25 02:00 (coincide).
- Llegadas hasta 2021-02-25 12:30 (antes de cualquier rota): codigo 02-25 12:11; a mano 02-25 12:11.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK

### S4H-001479 COMPRAS S4H | franja 15877.00 a 15887.00 | nace 2022-07-20 22:00 (sesion 2022-07-21)

- Origen segun el codigo: swing low 240m barra 2022-07-20 10:00.
- Barra del swing: cierre 2022-07-20 10:00, minimo = **15882.00**. Barras vecinas (3 antes y 3 despues) minimos: 15944.25, 15955.00, 15922.00, 15882.00, 15918.00, 16020.50, 16041.25. Estricto: SI.
- Nace al cierre de la barra k+3 = 2022-07-20 22:00 (coincide).
- Llegadas hasta 2022-07-26 10:30 (antes de cualquier rota): codigo 07-26 09:33; a mano 07-26 09:33.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK

### S4H-002317 COMPRAS S4H | franja 17258.75 a 17268.75 | nace 2023-10-31 02:00 (sesion 2023-10-31)

- Origen segun el codigo: swing low 240m barra 2023-10-30 14:00.
- Barra del swing: cierre 2023-10-30 14:00, minimo = **17263.75**. Barras vecinas (3 antes y 3 despues) minimos: 17283.25, 17294.75, 17292.25, 17263.75, 17357.00, 17315.25, 17283.50. Estricto: SI.
- Nace al cierre de la barra k+3 = 2023-10-31 02:00 (coincide).
- Llegadas hasta 2023-12-10 02:00 (antes de cualquier rota): codigo 10-31 09:54; a mano 10-31 09:54.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK

### S4H-003259 COMPRAS S4H | franja 20245.50 a 20255.50 | nace 2025-04-15 02:00 (sesion 2025-04-15)

- Origen segun el codigo: swing low 240m barra 2025-04-14 14:00.
- Barra del swing: cierre 2025-04-14 14:00, minimo = **20250.50**. Barras vecinas (3 antes y 3 despues) minimos: 20516.00, 20536.00, 20499.00, 20250.50, 20302.75, 20321.75, 20372.50. Estricto: SI.
- Nace al cierre de la barra k+3 = 2025-04-15 02:00 (coincide).
- Llegadas hasta 2025-04-15 19:30 (antes de cualquier rota): codigo 04-15 18:01; a mano 04-15 18:01.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK

### S4H-004091 COMPRAS S4H | franja 30319.75 a 30329.75 | nace 2026-08-17 02:00 (sesion 2026-08-17)

- Origen segun el codigo: swing low 240m barra 2026-08-14 14:00.
- Barra del swing: cierre 2026-08-14 14:00, minimo = **30324.75**. Barras vecinas (3 antes y 3 despues) minimos: 30427.75, 30445.50, 30469.75, 30324.75, 30362.25, 30466.00, 30485.50. Estricto: SI.
- Nace al cierre de la barra k+3 = 2026-08-17 02:00 (coincide).
- Llegadas hasta 2026-08-17 22:00 (antes de cualquier rota): codigo 08-17 21:49; a mano 08-17 21:49.
- Comprobaciones: swing estricto fuerza 3 OK, nivel OK, franja OK, nace en k+3 OK, llegadas (1) OK


## ACUM

### ACUM-000131 COMPRAS ACUM | franja 16354.50 a 16433.25 | nace 2021-03-10 09:00 (sesion 2021-03-10)

- Origen segun el codigo: base 4x30m 2021-03-10 06:30 a 2021-03-10 08:30.
- Base: 4 barras de 30 min, 2021-03-10 06:30 a 2021-03-10 08:30. Rango 16354.50 - 16433.25 = 78.75 puntos; ATR(14) antes de la base = 40.24; rango / ATR = 1.96 (limite 2.0).
  - Barra de salida 2021-03-10 09:00: cierre 16531.50 (borde alto 16433.25, +2.44 ATR), volumen 72267, normal 21112.
- Razon de volumen de salida: 72267 / 21112 = **3.42** (minimo 1.5). Lado: COMPRAS.
- Llegadas hasta 2021-04-19 09:00 (antes de cualquier rota): codigo 03-10 10:40, 03-10 11:43, 03-10 12:29, 03-10 15:18; a mano 03-10 10:40, 03-10 11:43, 03-10 12:29, 03-10 15:18.
- Comprobaciones: n barras base OK, franja = min/max de la base OK, rango <= 2.0 ATR OK, ATR OK, razon de volumen OK, salida >= 1.0 ATR OK, nace al cierre de la ultima barra de salida OK, llegadas (4) OK

### ACUM-000319 COMPRAS ACUM | franja 16329.25 a 16410.75 | nace 2022-07-28 16:30 (sesion 2022-07-28)

- Origen segun el codigo: base 5x30m 2022-07-28 13:30 a 2022-07-28 16:00.
- Base: 5 barras de 30 min, 2022-07-28 13:30 a 2022-07-28 16:00. Rango 16329.25 - 16410.75 = 81.50 puntos; ATR(14) antes de la base = 54.51; rango / ATR = 1.50 (limite 2.0).
  - Barra de salida 2022-07-28 16:30: cierre 16475.50 (borde alto 16410.75, +1.19 ATR), volumen 33977, normal 15460.
- Razon de volumen de salida: 33977 / 15460 = **2.20** (minimo 1.5). Lado: COMPRAS.
- Llegadas hasta 2022-09-06 16:30 (antes de cualquier rota): codigo 07-29 09:36; a mano 07-29 09:36.
- Comprobaciones: n barras base OK, franja = min/max de la base OK, rango <= 2.0 ATR OK, ATR OK, razon de volumen OK, salida >= 1.0 ATR OK, nace al cierre de la ultima barra de salida OK, llegadas (1) OK

### ACUM-000515 COMPRAS ACUM | franja 20320.75 a 20371.25 | nace 2024-01-29 15:30 (sesion 2024-01-29)

- Origen segun el codigo: base 5x30m 2024-01-29 12:00 a 2024-01-29 14:30.
- Base: 5 barras de 30 min, 2024-01-29 12:00 a 2024-01-29 14:30. Rango 20320.75 - 20371.25 = 50.50 puntos; ATR(14) antes de la base = 27.04; rango / ATR = 1.87 (limite 2.0).
  - Barra de salida 2024-01-29 15:00: cierre 20372.50 (borde alto 20371.25, +0.05 ATR), volumen 35460, normal 36970.
  - Barra de salida 2024-01-29 15:30: cierre 20451.25 (borde alto 20371.25, +2.96 ATR), volumen 81355, normal 38169.
- Razon de volumen de salida: 116815 / 75139 = **1.55** (minimo 1.5). Lado: COMPRAS.
- Llegadas hasta 2024-01-30 13:00 (antes de cualquier rota): codigo 01-30 10:02, 01-30 10:54, 01-30 12:16; a mano 01-30 10:02, 01-30 10:54, 01-30 12:16.
- Comprobaciones: n barras base OK, franja = min/max de la base OK, rango <= 2.0 ATR OK, ATR OK, razon de volumen OK, salida >= 1.0 ATR OK, nace al cierre de la ultima barra de salida OK, llegadas (3) OK

### ACUM-000711 VENTAS ACUM | franja 23167.00 a 23245.00 | nace 2025-06-23 07:30 (sesion 2025-06-23)

- Origen segun el codigo: base 5x30m 2025-06-23 04:00 a 2025-06-23 06:30.
- Base: 5 barras de 30 min, 2025-06-23 04:00 a 2025-06-23 06:30. Rango 23167.00 - 23245.00 = 78.00 puntos; ATR(14) antes de la base = 45.63; rango / ATR = 1.71 (limite 2.0).
  - Barra de salida 2025-06-23 07:00: cierre 23157.75 (borde bajo 23167.00, +0.20 ATR), volumen 11336, normal 8392.
  - Barra de salida 2025-06-23 07:30: cierre 23113.75 (borde bajo 23167.00, +1.17 ATR), volumen 19617, normal 12012.
- Razon de volumen de salida: 30953 / 20405 = **1.52** (minimo 1.5). Lado: VENTAS.
- Llegadas hasta 2025-06-23 10:30 (antes de cualquier rota): codigo 06-23 08:38; a mano 06-23 08:38.
- Comprobaciones: n barras base OK, franja = min/max de la base OK, rango <= 2.0 ATR OK, ATR OK, razon de volumen OK, salida >= 1.0 ATR OK, nace al cierre de la ultima barra de salida OK, llegadas (1) OK

### ACUM-000894 VENTAS ACUM | franja 29927.00 a 29999.75 | nace 2026-09-04 09:00 (sesion 2026-09-04)

- Origen segun el codigo: base 5x30m 2026-09-04 06:00 a 2026-09-04 08:30.
- Base: 5 barras de 30 min, 2026-09-04 06:00 a 2026-09-04 08:30. Rango 29927.00 - 29999.75 = 72.75 puntos; ATR(14) antes de la base = 39.03; rango / ATR = 1.86 (limite 2.0).
  - Barra de salida 2026-09-04 09:00: cierre 29846.25 (borde bajo 29927.00, +2.07 ATR), volumen 110577, normal 37098.
- Razon de volumen de salida: 110577 / 37098 = **2.98** (minimo 1.5). Lado: VENTAS.
- Llegadas hasta 2026-09-07 22:00 (antes de cualquier rota): codigo 09-04 09:35, 09-07 01:45, 09-07 09:26, 09-07 10:44; a mano 09-04 09:35, 09-07 01:45, 09-07 09:26, 09-07 10:44.
- Comprobaciones: n barras base OK, franja = min/max de la base OK, rango <= 2.0 ATR OK, ATR OK, razon de volumen OK, salida >= 1.0 ATR OK, nace al cierre de la ultima barra de salida OK, llegadas (5) OK

