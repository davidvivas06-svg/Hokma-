# Verificacion a mano del patron (tarea 229, CA5)

**Resultado: 30 de 30 eventos coinciden** (estado final, etapa maxima, recuperada y horas de cada etapa).
Recalculado con `verificacion_patron.py` (python puro, lee el CSV crudo de 1 min congelado, arma 1/2/5/30 min, EMA, ATR y swing por su cuenta y busca el patron etapa por etapa dentro de segmentos separados por las rotas). Se compara contra `senales_patron.csv`.
JSON congelado SHA-256: `aba739c71b29caf7c6aefe5976676bf33affd6c6b065d341f9e1824d1062e924`.
Seleccion determinista por categoria de estado final (elemento del medio por event_id), sin mirar rendimiento.
Los eventos con salida (stop, cruce contrario, plano) NO se verifican aqui: la salida es del motor (tarea 226).

## Timeframe 1 min

### E0005502 | EMA 9 | largo | ACUM | final **ENTRADA** | COINCIDE
zona ACUM-000341 COMPRAS [14751.5, 14841.0], llegada n=2 a las 2022-09-30 11:43 (cierre del minuto), ventana hasta 2022-09-30 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2022-09-30 11:44 (rango medio recientes 11.500, previas 15.000, posicion de cierre 3.75 de 5.75)
- ACUMULACION completa en 2022-09-30 11:59: 15 barras dentro, rango 40.50 <= 0.75 x ATR30 62.084
- CRUCE en 2022-09-30 12:07 o=14798.50 h=14807.00 l=14798.00 c=14802.50 ema9=14802.102
- RETESTEO en 2022-09-30 12:08 o=14803.25 h=14808.25 l=14799.75 c=14803.00 ema9=14802.282; limite de confirmacion 14808.25
- vuelve a CRUCE en 2022-09-30 12:09 o=14802.25 h=14804.75 l=14792.50 c=14795.25 ema9=14800.875
- CRUCE en 2022-09-30 12:11 o=14789.50 h=14806.00 l=14785.75 c=14804.50 ema9=14799.820
- vuelve a CRUCE en 2022-09-30 12:12 o=14804.25 h=14804.75 l=14795.25 c=14797.25 ema9=14799.306
- CRUCE en 2022-09-30 12:14 o=14798.50 h=14803.25 l=14794.75 c=14799.25 ema9=14799.166
- RETESTEO en 2022-09-30 12:15 o=14799.25 h=14807.00 l=14797.75 c=14802.50 ema9=14799.833; limite de confirmacion 14807.00
- CONFIRMACION en 2022-09-30 12:16 o=14802.75 h=14812.75 l=14802.50 c=14812.00 ema9=14802.266
- ENTRADA en la apertura de la barra siguiente (2022-09-30 12:16); swing de stop 14785.75 (k=2022-09-30 12:11)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=0 | agot=2022-09-30 11:44 acum=2022-09-30 11:59 cruce=2022-09-30 12:14 ret=2022-09-30 12:15 conf=2022-09-30 12:16 | stop_swing_px=14785.75 entry=2022-09-30 12:16

### E0006053 | EMA 9 | corto | ACUM | final **ENTRADA** | COINCIDE
zona ACUM-000367 VENTAS [14429.75, 14521.5], llegada n=5 a las 2023-01-06 10:50 (cierre del minuto), ventana hasta 2023-01-06 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-01-06 10:53 (rango medio recientes 9.917, previas 14.333, posicion de cierre 5.00 de 6.75)
- ACUMULACION completa en 2023-01-06 11:13: 15 barras dentro, rango 42.75 <= 0.75 x ATR30 61.230
- CRUCE en 2023-01-06 11:27 o=14449.75 h=14453.50 l=14435.75 c=14438.50 ema9=14445.400
- vuelve a CRUCE en 2023-01-06 11:29 o=14435.75 h=14446.50 l=14433.50 c=14445.50 ema9=14443.836
- CRUCE en 2023-01-06 11:30 o=14445.50 h=14448.25 l=14437.75 c=14440.00 ema9=14443.069
- RETESTEO en 2023-01-06 11:31 o=14440.00 h=14445.75 l=14432.00 c=14433.50 ema9=14441.155; limite de confirmacion 14432.00
- CONFIRMACION en 2023-01-06 11:32 o=14434.00 h=14436.75 l=14426.00 c=14428.50 ema9=14438.624
- ENTRADA en la apertura de la barra siguiente (2023-01-06 11:32); swing de stop 14459.25 (k=2023-01-06 11:25)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=0 | agot=2023-01-06 10:53 acum=2023-01-06 11:13 cruce=2023-01-06 11:30 ret=2023-01-06 11:31 conf=2023-01-06 11:32 | stop_swing_px=14459.25 entry=2023-01-06 11:32

### E0008273 | EMA 9 | largo | PD | final **SIN_AGOTAMIENTO** | COINCIDE
zona PD-003766 COMPRAS [19321.25, 19331.25], llegada n=1 a las 2023-12-13 13:05 (cierre del minuto), ventana hasta 2023-12-13 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006743 | EMA 20 | corto | PD | final **SIN_AGOTAMIENTO** | COINCIDE
zona PD-003143 VENTAS [16418.25, 16428.25], llegada n=2 a las 2023-05-04 12:58 (cierre del minuto), ventana hasta 2023-05-04 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007965 | EMA 20 | largo | ON | final **ROTA** | COINCIDE
zona ON-003693 COMPRAS [17665.5, 17675.5], llegada n=1 a las 2023-10-25 09:32 (cierre del minuto), ventana hasta 2023-10-25 12:32 (TTL), segmento IS

- ROTA_ESPERA en 2023-10-25 09:32 o=17684.75 h=17686.00 l=17658.00 c=17661.00 ema20=17698.647
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007271 | EMA 9 | corto | PD | final **ROTA** | COINCIDE
zona PD-003356 VENTAS [19177.5, 19187.5], llegada n=2 a las 2023-07-19 10:42 (cierre del minuto), ventana hasta 2023-07-19 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-07-19 10:44 o=19184.75 h=19192.25 l=19184.25 c=19189.75 ema9=19171.280
- RECUPERADA en 2023-07-19 10:47 o=19192.25 h=19192.50 l=19183.00 c=19184.25 ema9=19179.569
- ROTA_ESPERA en 2023-07-19 10:53 o=19183.00 h=19196.25 l=19181.00 c=19194.00 ema9=19182.953
- RECUPERADA en 2023-07-19 10:54 o=19194.25 h=19194.25 l=19185.75 c=19186.75 ema9=19183.712
- ROTA_ESPERA en 2023-07-19 11:13 o=19174.00 h=19189.25 l=19171.25 c=19189.25 ema9=19170.537
- RECUPERADA en 2023-07-19 11:14 o=19188.75 h=19189.00 l=19183.00 c=19185.50 ema9=19173.529
- ROTA_ESPERA en 2023-07-19 11:15 o=19185.00 h=19194.75 l=19181.50 c=19194.00 ema9=19177.624
- RECUPERADA en 2023-07-19 11:22 o=19191.50 h=19192.00 l=19179.75 c=19184.50 ema9=19188.294
- ROTA_ESPERA en 2023-07-19 11:29 o=19186.50 h=19189.50 l=19185.25 c=19188.00 ema9=19183.792
- RECUPERADA en 2023-07-19 11:30 o=19188.25 h=19189.50 l=19182.75 c=19184.50 ema9=19183.934
- ROTA_ESPERA en 2023-07-19 11:33 o=19186.75 h=19194.50 l=19186.50 c=19192.00 ema9=19186.406
- RECUPERADA en 2023-07-19 11:40 o=19193.25 h=19195.00 l=19181.25 c=19183.25 ema9=19190.062
- ROTA_ESPERA en 2023-07-19 11:41 o=19183.00 h=19189.00 l=19177.50 c=19189.00 ema9=19189.849
- RECUPERADA en 2023-07-19 11:42 o=19189.00 h=19189.00 l=19181.25 c=19184.00 ema9=19188.679
- ROTA_ESPERA en 2023-07-19 11:46 o=19182.50 h=19189.00 l=19179.25 c=19188.75 ema9=19186.441
- RECUPERADA en 2023-07-19 11:48 o=19188.50 h=19188.50 l=19181.50 c=19183.50 ema9=19186.262
- ROTA_ESPERA en 2023-07-19 11:51 o=19187.50 h=19194.00 l=19187.25 c=19189.25 ema9=19186.792
- RECUPERADA en 2023-07-19 11:52 o=19189.25 h=19190.75 l=19184.00 c=19186.75 ema9=19186.784
- ROTA_ESPERA en 2023-07-19 11:55 o=19185.50 h=19191.50 l=19185.25 c=19190.75 ema9=19187.135
- RECUPERADA en 2023-07-19 12:00 o=19176.75 h=19180.00 l=19174.00 c=19178.00 ema9=19181.025
- ROTA_ESPERA en 2023-07-19 12:04 o=19179.00 h=19208.75 l=19176.25 c=19192.00 ema9=19182.871
- RECUPERADA en 2023-07-19 12:05 o=19192.00 h=19215.00 l=19184.25 c=19187.25 ema9=19183.747
- ROTA_ESPERA en 2023-07-19 12:06 o=19187.50 h=19207.00 l=19187.00 c=19198.00 ema9=19186.597
- RECUPERADA en 2023-07-19 12:14 o=19199.75 h=19200.00 l=19182.50 c=19185.75 ema9=19194.706
- ROTA_ESPERA en 2023-07-19 12:15 o=19186.50 h=19190.25 l=19180.50 c=19189.25 ema9=19193.615
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0003850 | EMA 20 | corto | S60 | final **ENTRADA** | COINCIDE
zona S60-004008 VENTAS [20226.0, 20236.0], llegada n=4 a las 2021-12-30 10:15 (cierre del minuto), ventana hasta 2021-12-30 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2021-12-30 10:21 (rango medio recientes 8.667, previas 11.125, posicion de cierre 5.25 de 9.50)
- ROTA_ESPERA en 2021-12-30 10:28 o=20234.50 h=20244.75 l=20233.50 c=20242.75 ema20=20223.310
- RECUPERADA en 2021-12-30 10:29 o=20243.00 h=20245.25 l=20233.50 c=20233.75 ema20=20224.305
- ACUMULACION completa en 2021-12-30 10:55: 15 barras dentro, rango 17.25 <= 0.75 x ATR30 26.850
- CRUCE en 2021-12-30 11:19 o=20215.50 h=20217.25 l=20211.25 c=20212.50 ema20=20213.647
- RETESTEO en 2021-12-30 11:20 o=20212.50 h=20215.25 l=20211.25 c=20211.50 ema20=20213.443; limite de confirmacion 20211.25
- CONFIRMACION en 2021-12-30 11:21 o=20211.75 h=20213.25 l=20205.00 c=20207.75 ema20=20212.901
- ENTRADA en la apertura de la barra siguiente (2021-12-30 11:21); swing de stop 20222.00 (k=2021-12-30 11:17)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=1 | agot=2021-12-30 10:21 acum=2021-12-30 10:55 cruce=2021-12-30 11:19 ret=2021-12-30 11:20 conf=2021-12-30 11:21 | stop_swing_px=20222.0 entry=2021-12-30 11:21

### E0006629 | EMA 9 | largo | PD | final **TTL** | COINCIDE
zona PD-003105 COMPRAS [16348.25, 16358.25], llegada n=1 a las 2023-04-21 09:51 (cierre del minuto), ventana hasta 2023-04-21 12:51 (TTL), segmento IS

- ROTA_ESPERA en 2023-04-21 09:56 o=16354.00 h=16354.50 l=16345.75 c=16346.00 ema9=16363.114
- RECUPERADA en 2023-04-21 09:58 o=16344.50 h=16357.00 l=16343.00 c=16352.25 ema9=16357.923
- ROTA_ESPERA en 2023-04-21 09:59 o=16352.00 h=16353.25 l=16342.75 c=16343.50 ema9=16355.039
- RECUPERADA en 2023-04-21 10:12 o=16345.75 h=16353.25 l=16345.75 c=16349.75 ema9=16339.522
- ROTA_ESPERA en 2023-04-21 10:46 o=16351.25 h=16354.50 l=16341.00 c=16344.25 ema9=16367.686
- RECUPERADA en 2023-04-21 10:50 o=16337.25 h=16351.25 l=16335.00 c=16349.50 ema9=16353.896
- ROTA_ESPERA en 2023-04-21 10:51 o=16350.25 h=16352.75 l=16345.25 c=16348.00 ema9=16352.717
- RECUPERADA en 2023-04-21 10:52 o=16347.50 h=16353.75 l=16345.00 c=16351.75 ema9=16352.524
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006834 | EMA 9 | corto | PW | final **TTL** | COINCIDE
zona PW-000620 VENTAS [17255.25, 17265.25], llegada n=1 a las 2023-05-22 09:49 (cierre del minuto), ventana hasta 2023-05-22 12:49 (TTL), segmento IS

- ROTA_ESPERA en 2023-05-22 09:51 o=17259.00 h=17272.75 l=17258.75 c=17269.25 ema9=17248.180
- RECUPERADA en 2023-05-22 09:54 o=17275.50 h=17275.50 l=17264.25 c=17264.75 ema9=17258.818
- ROTA_ESPERA en 2023-05-22 09:55 o=17265.00 h=17271.25 l=17263.50 c=17267.00 ema9=17260.455
- RECUPERADA en 2023-05-22 09:58 o=17273.50 h=17273.75 l=17256.00 c=17256.25 ema9=17263.251
- ROTA_ESPERA en 2023-05-22 10:01 o=17260.25 h=17269.50 l=17258.75 c=17269.00 ema9=17263.848
- RECUPERADA en 2023-05-22 10:02 o=17269.00 h=17269.25 l=17262.50 c=17264.50 ema9=17263.979
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006855 | EMA 9 | corto | ACUM | final **SIN_ACUMULACION** | COINCIDE
zona ACUM-000415 VENTAS [17210.5, 17244.75], llegada n=1 a las 2023-05-23 10:01 (cierre del minuto), ventana hasta 2023-05-23 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-05-23 10:05 (rango medio recientes 8.083, previas 11.000, posicion de cierre 6.75 de 7.25)
- FINAL: SIN_ACUMULACION
- patron.py: final=SIN_ACUMULACION etapa_max=1 recuperada=0 | agot=2023-05-23 10:05 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

## Timeframe 2 min

### E0006322 | EMA 9 | largo | ACUM | final **ENTRADA** | COINCIDE
zona ACUM-000387 COMPRAS [15502.75, 15539.75], llegada n=6 a las 2023-02-28 11:37 (cierre del minuto), ventana hasta 2023-02-28 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-02-28 11:38 (rango medio recientes 8.583, previas 11.333, posicion de cierre 9.25 de 10.25)
- ACUMULACION completa en 2023-02-28 11:58: 8 barras dentro, rango 21.00 <= 0.75 x ATR30 33.643
- CRUCE en 2023-02-28 12:44 o=15563.00 h=15573.25 l=15561.00 c=15571.50 ema9=15569.284
- RETESTEO en 2023-02-28 12:46 o=15571.50 h=15573.75 l=15567.25 c=15573.50 ema9=15570.127; limite de confirmacion 15573.75
- vuelve a CRUCE en 2023-02-28 12:48 o=15573.75 h=15578.00 l=15569.50 c=15569.75 ema9=15570.052
- CRUCE en 2023-02-28 12:50 o=15569.75 h=15579.25 l=15568.00 c=15578.50 ema9=15571.741
- RETESTEO en 2023-02-28 12:52 o=15578.50 h=15591.50 l=15575.25 c=15590.75 ema9=15575.543; limite de confirmacion 15591.50
- CONFIRMACION en 2023-02-28 12:54 o=15590.50 h=15601.50 l=15589.25 c=15595.25 ema9=15579.484
- ENTRADA en la apertura de la barra siguiente (2023-02-28 12:54); swing de stop 15560.75 (k=2023-02-28 12:42)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=0 | agot=2023-02-28 11:38 acum=2023-02-28 11:58 cruce=2023-02-28 12:50 ret=2023-02-28 12:52 conf=2023-02-28 12:54 | stop_swing_px=15560.75 entry=2023-02-28 12:54

### E0005943 | EMA 20 | corto | ACUM | final **ENTRADA** | COINCIDE
zona ACUM-000362 VENTAS [14635.75, 14681.25], llegada n=2 a las 2022-12-20 10:02 (cierre del minuto), ventana hasta 2022-12-20 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2022-12-20 10:04 (rango medio recientes 21.417, previas 29.167, posicion de cierre 16.25 de 18.75)
- ROTA_ESPERA en 2022-12-20 10:32 o=14666.25 h=14685.00 l=14666.25 c=14682.00 ema20=14636.121
- RECUPERADA en 2022-12-20 10:42 o=14681.75 h=14688.25 l=14662.50 c=14664.75 ema20=14653.637
- ACUMULACION completa en 2022-12-20 10:58: 8 barras dentro, rango 27.00 <= 0.75 x ATR30 39.833
- CRUCE en 2022-12-20 11:00 o=14672.25 h=14672.50 l=14643.75 c=14646.00 ema20=14663.048
- RETESTEO en 2022-12-20 11:04 o=14645.50 h=14662.75 l=14641.75 c=14659.50 ema20=14661.155; limite de confirmacion 14641.75
- CONFIRMACION en 2022-12-20 11:10 o=14650.25 h=14650.75 l=14634.75 c=14635.00 ema20=14656.330
- ENTRADA en la apertura de la barra siguiente (2022-12-20 11:10); swing de stop 14683.00 (k=2022-12-20 10:50)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=1 | agot=2022-12-20 10:04 acum=2022-12-20 10:58 cruce=2022-12-20 11:00 ret=2022-12-20 11:04 conf=2022-12-20 11:10 | stop_swing_px=14683.0 entry=2022-12-20 11:10

### E0008182 | EMA 9 | largo | PD | final **SIN_AGOTAMIENTO** | COINCIDE
zona PD-003730 COMPRAS [19024.0, 19034.0], llegada n=2 a las 2023-11-29 13:09 (cierre del minuto), ventana hasta 2023-11-29 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006759 | EMA 20 | corto | S60 | final **SIN_AGOTAMIENTO** | COINCIDE
zona S60-007098 VENTAS [16656.0, 16666.0], llegada n=3 a las 2023-05-08 12:55 (cierre del minuto), ventana hasta 2023-05-08 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007969 | EMA 9 | largo | S60 | final **ROTA** | COINCIDE
zona S60-008163 COMPRAS [17651.75, 17661.75], llegada n=1 a las 2023-10-25 09:32 (cierre del minuto), ventana hasta 2023-10-25 12:32 (TTL), segmento IS

- ROTA_ESPERA en 2023-10-25 09:34 o=17660.75 h=17661.00 l=17638.75 c=17642.25 ema9=17684.837
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007392 | EMA 9 | corto | PD | final **ROTA** | COINCIDE
zona PD-003404 VENTAS [18671.25, 18681.25], llegada n=2 a las 2023-08-04 10:55 (cierre del minuto), ventana hasta 2023-08-04 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-08-04 11:04 o=18680.50 h=18689.25 l=18677.00 c=18688.75 ema9=18669.300
- RECUPERADA en 2023-08-04 11:14 o=18687.00 h=18687.00 l=18676.75 c=18681.25 ema9=18682.994
- ROTA_ESPERA en 2023-08-04 11:16 o=18682.00 h=18689.25 l=18678.75 c=18683.75 ema9=18683.145
- RECUPERADA en 2023-08-04 11:20 o=18684.25 h=18685.00 l=18673.00 c=18679.75 ema9=18682.643
- ROTA_ESPERA en 2023-08-04 11:22 o=18680.25 h=18685.50 l=18674.50 c=18683.25 ema9=18682.764
- RECUPERADA en 2023-08-04 11:24 o=18682.50 h=18688.75 l=18679.25 c=18680.50 ema9=18682.312
- ROTA_ESPERA en 2023-08-04 11:26 o=18680.25 h=18692.50 l=18678.25 c=18692.50 ema9=18684.349
- RECUPERADA en 2023-08-04 11:38 o=18691.50 h=18700.50 l=18676.25 c=18677.50 ema9=18687.492
- ROTA_ESPERA en 2023-08-04 11:42 o=18681.25 h=18684.50 l=18677.25 c=18682.25 ema9=18685.445
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006754 | EMA 9 | largo | ON | final **ENTRADA** | COINCIDE
zona ON-003205 COMPRAS [16614.0, 16624.0], llegada n=1 a las 2023-05-08 09:32 (cierre del minuto), ventana hasta 2023-05-08 12:32 (TTL), segmento IS

- ROTA_ESPERA en 2023-05-08 09:42 o=16620.25 h=16626.75 l=16609.00 c=16611.50 ema9=16622.752
- RECUPERADA en 2023-05-08 10:02 o=16602.00 h=16615.75 l=16596.00 c=16614.50 ema9=16605.876
- ROTA_ESPERA en 2023-05-08 10:06 o=16615.25 h=16616.50 l=16609.50 c=16612.00 ema9=16608.561
- RECUPERADA en 2023-05-08 10:24 o=16613.50 h=16619.25 l=16611.75 c=16618.50 ema9=16610.096
- ROTA_ESPERA en 2023-05-08 10:26 o=16618.50 h=16618.75 l=16609.25 c=16611.25 ema9=16610.327
- RECUPERADA en 2023-05-08 10:48 o=16610.50 h=16616.75 l=16605.25 c=16615.50 ema9=16607.494
- ACUMULACION completa en 2023-05-08 11:06: 8 barras dentro, rango 13.25 <= 0.75 x ATR30 20.224
- CRUCE en 2023-05-08 11:36 o=16623.50 h=16630.25 l=16623.25 c=16628.25 ema9=16625.547
- RETESTEO en 2023-05-08 11:38 o=16628.00 h=16631.75 l=16626.00 c=16631.00 ema9=16626.638; limite de confirmacion 16631.75
- CONFIRMACION en 2023-05-08 11:42 o=16630.50 h=16635.00 l=16629.00 c=16632.75 ema9=16628.438
- ENTRADA en la apertura de la barra siguiente (2023-05-08 11:42); swing de stop 16610.50 (k=2023-05-08 11:32)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=1 | agot=- acum=2023-05-08 11:06 cruce=2023-05-08 11:36 ret=2023-05-08 11:38 conf=2023-05-08 11:42 | stop_swing_px=16610.5 entry=2023-05-08 11:42

### E0006446 | EMA 9 | largo | ON | final **TTL** | COINCIDE
zona ON-003065 COMPRAS [15659.5, 15669.5], llegada n=1 a las 2023-03-16 09:32 (cierre del minuto), ventana hasta 2023-03-16 12:32 (TTL), segmento IS

- AGOTAMIENTO en 2023-03-16 10:18 (rango medio recientes 17.000, previas 27.125, posicion de cierre 7.50 de 17.00)
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=0 | agot=2023-03-16 10:18 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006641 | EMA 20 | corto | PD | final **TTL** | COINCIDE
zona PD-003112 VENTAS [16448.0, 16458.0], llegada n=1 a las 2023-04-24 09:38 (cierre del minuto), ventana hasta 2023-04-24 12:38 (TTL), segmento IS

- ROTA_ESPERA en 2023-04-24 09:42 o=16439.25 h=16463.25 l=16437.25 c=16459.00 ema20=16423.401
- RECUPERADA en 2023-04-24 09:44 o=16459.00 h=16465.25 l=16449.50 c=16456.75 ema20=16426.577
- ROTA_ESPERA en 2023-04-24 09:46 o=16456.50 h=16463.00 l=16453.50 c=16461.75 ema20=16429.927
- RECUPERADA en 2023-04-24 09:48 o=16461.25 h=16463.75 l=16448.25 c=16451.75 ema20=16432.006
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006841 | EMA 20 | largo | S60 | final **SIN_ACUMULACION** | COINCIDE
zona S60-007195 COMPRAS [17205.5, 17215.5], llegada n=2 a las 2023-05-22 10:46 (cierre del minuto), ventana hasta 2023-05-22 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-05-22 10:56 (rango medio recientes 9.917, previas 12.833, posicion de cierre 8.00 de 9.25)
- FINAL: SIN_ACUMULACION
- patron.py: final=SIN_ACUMULACION etapa_max=1 recuperada=0 | agot=2023-05-22 10:56 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

## Timeframe 5 min

### E0007192 | EMA 9 | largo | S60 | final **ENTRADA** | COINCIDE
zona S60-007471 COMPRAS [18504.0, 18514.0], llegada n=1 a las 2023-07-05 11:21 (cierre del minuto), ventana hasta 2023-07-05 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-07-05 11:35 (rango medio recientes 15.417, previas 20.833, posicion de cierre 10.50 de 18.00)
- ACUMULACION completa en 2023-07-05 12:15: 3 barras dentro, rango 19.25 <= 0.75 x ATR30 28.860
- CRUCE en 2023-07-05 12:20 o=18508.25 h=18525.75 l=18506.25 c=18520.50 ema9=18515.764
- RETESTEO en 2023-07-05 12:25 o=18520.50 h=18520.75 l=18505.25 c=18516.25 ema9=18515.861; limite de confirmacion 18520.75
- CONFIRMACION en 2023-07-05 12:30 o=18516.50 h=18527.50 l=18515.50 c=18522.75 ema9=18517.239
- ENTRADA en la apertura de la barra siguiente (2023-07-05 12:30); swing de stop 18491.00 (k=2023-07-05 12:05)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=0 | agot=2023-07-05 11:35 acum=2023-07-05 12:15 cruce=2023-07-05 12:20 ret=2023-07-05 12:25 conf=2023-07-05 12:30 | stop_swing_px=18491.0 entry=2023-07-05 12:30

### E0008502 | EMA 20 | corto | ACUM | final **ENTRADA** | COINCIDE
zona ACUM-000504 VENTAS [19741.5, 19779.75], llegada n=5 a las 2024-01-16 10:25 (cierre del minuto), ventana hasta 2024-01-16 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2024-01-16 10:35 (rango medio recientes 23.833, previas 33.625, posicion de cierre 5.25 de 14.25)
- ACUMULACION completa en 2024-01-16 11:00: 3 barras dentro, rango 26.00 <= 0.75 x ATR30 39.297
- CRUCE en 2024-01-16 11:05 o=19761.00 h=19770.00 l=19681.00 c=19710.50 ema20=19712.022
- vuelve a CRUCE en 2024-01-16 11:10 o=19710.00 h=19736.00 l=19699.50 c=19716.00 ema20=19712.401
- CRUCE en 2024-01-16 11:50 o=19738.00 h=19742.75 l=19719.25 c=19726.25 ema20=19728.413
- RETESTEO en 2024-01-16 11:55 o=19726.00 h=19730.75 l=19702.25 c=19703.50 ema20=19726.040; limite de confirmacion 19702.25
- CONFIRMACION en 2024-01-16 12:00 o=19703.25 h=19714.50 l=19687.75 c=19696.50 ema20=19723.227
- ENTRADA en la apertura de la barra siguiente (2024-01-16 12:00); swing de stop 19770.25 (k=2024-01-16 11:25)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=0 | agot=2024-01-16 10:35 acum=2024-01-16 11:00 cruce=2024-01-16 11:50 ret=2024-01-16 11:55 conf=2024-01-16 12:00 | stop_swing_px=19770.25 entry=2024-01-16 12:00

### E0008070 | EMA 9 | largo | S4H | final **SIN_AGOTAMIENTO** | COINCIDE
zona S4H-002295 COMPRAS [18261.75, 18271.75], llegada n=2 a las 2023-11-09 13:07 (cierre del minuto), ventana hasta 2023-11-09 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006759 | EMA 20 | corto | S60 | final **SIN_AGOTAMIENTO** | COINCIDE
zona S60-007098 VENTAS [16656.0, 16666.0], llegada n=3 a las 2023-05-08 12:55 (cierre del minuto), ventana hasta 2023-05-08 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007884 | EMA 20 | largo | S4H | final **ROTA** | COINCIDE
zona S4H-002285 COMPRAS [18168.75, 18178.75], llegada n=2 a las 2023-10-13 10:52 (cierre del minuto), ventana hasta 2023-10-13 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-10-13 10:55 o=18211.50 h=18213.75 l=18144.25 c=18166.00 ema20=18245.646
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006996 | EMA 9 | corto | S60 | final **ROTA** | COINCIDE
zona S60-007344 VENTAS [18299.25, 18309.25], llegada n=1 a las 2023-06-14 10:16 (cierre del minuto), ventana hasta 2023-06-14 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-06-14 10:35 o=18297.50 h=18319.25 l=18296.25 c=18316.00 ema9=18292.105
- RECUPERADA en 2023-06-14 11:00 o=18314.25 h=18314.25 l=18297.50 c=18301.00 ema9=18306.557
- ROTA_ESPERA en 2023-06-14 11:10 o=18297.25 h=18317.50 l=18290.50 c=18316.50 ema9=18307.017
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0008126 | EMA 9 | largo | S60 | final **ENTRADA** | COINCIDE
zona S60-008327 COMPRAS [18892.5, 18902.5], llegada n=2 a las 2023-11-21 10:25 (cierre del minuto), ventana hasta 2023-11-21 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-11-21 10:30 o=18902.50 h=18909.50 l=18879.00 c=18884.25 ema9=18930.121
- RECUPERADA en 2023-11-21 10:45 o=18881.75 h=18900.00 l=18879.50 c=18894.00 ema9=18909.054
- ACUMULACION completa en 2023-11-21 11:05: 3 barras dentro, rango 18.25 <= 0.75 x ATR30 24.721
- CRUCE en 2023-11-21 11:25 o=18894.25 h=18905.50 l=18893.00 c=18903.50 ema9=18900.409
- RETESTEO en 2023-11-21 11:30 o=18903.25 h=18910.25 l=18895.25 c=18904.75 ema9=18901.278; limite de confirmacion 18910.25
- vuelve a CRUCE en 2023-11-21 11:40 o=18904.75 h=18906.75 l=18897.25 c=18897.50 ema9=18901.038
- CRUCE en 2023-11-21 11:50 o=18896.25 h=18912.75 l=18896.00 c=18912.00 ema9=18902.424
- RETESTEO en 2023-11-21 12:25 o=18920.50 h=18927.50 l=18914.75 c=18927.00 ema9=18917.606; limite de confirmacion 18927.50
- CONFIRMACION en 2023-11-21 12:30 o=18926.75 h=18932.25 l=18924.50 c=18929.25 ema9=18919.935
- ENTRADA en la apertura de la barra siguiente (2023-11-21 12:30); swing de stop 18887.00 (k=2023-11-21 11:45)
- FINAL: ENTRADA
- patron.py: final=ENTRADA etapa_max=6 recuperada=1 | agot=- acum=2023-11-21 11:05 cruce=2023-11-21 11:50 ret=2023-11-21 12:25 conf=2023-11-21 12:30 | stop_swing_px=18887.0 entry=2023-11-21 12:30

### E0006692 | EMA 20 | largo | S60 | final **TTL** | COINCIDE
zona S60-007037 COMPRAS [16514.0, 16524.0], llegada n=3 a las 2023-04-28 09:42 (cierre del minuto), ventana hasta 2023-04-28 12:42 (TTL), segmento IS

- AGOTAMIENTO en 2023-04-28 10:25 (rango medio recientes 22.333, previas 28.333, posicion de cierre 22.25 de 24.25)
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=0 | agot=2023-04-28 10:25 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006527 | EMA 9 | corto | S4H | final **TTL** | COINCIDE
zona S4H-001916 VENTAS [16408.0, 16418.0], llegada n=1 a las 2023-03-30 09:33 (cierre del minuto), ventana hasta 2023-03-30 12:33 (TTL), segmento IS

- ROTA_ESPERA en 2023-03-30 10:30 o=16410.75 h=16434.75 l=16405.25 c=16424.50 ema9=16398.141
- RECUPERADA en 2023-03-30 10:35 o=16424.50 h=16440.25 l=16409.50 c=16414.75 ema9=16401.463
- ROTA_ESPERA en 2023-03-30 10:40 o=16414.75 h=16421.50 l=16406.25 c=16420.25 ema9=16405.220
- RECUPERADA en 2023-03-30 10:55 o=16405.25 h=16419.00 l=16397.00 c=16414.50 ema9=16408.741
- ROTA_ESPERA en 2023-03-30 11:05 o=16416.00 h=16423.50 l=16406.75 c=16419.50 ema9=16411.974
- RECUPERADA en 2023-03-30 11:25 o=16432.00 h=16437.75 l=16414.50 c=16416.00 ema9=16418.820
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006842 | EMA 20 | corto | PD | final **SIN_ACUMULACION** | COINCIDE
zona PD-003192 VENTAS [17255.25, 17265.25], llegada n=2 a las 2023-05-22 11:25 (cierre del minuto), ventana hasta 2023-05-22 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-05-22 11:30 (rango medio recientes 14.167, previas 17.833, posicion de cierre 11.50 de 15.00)
- FINAL: SIN_ACUMULACION
- patron.py: final=SIN_ACUMULACION etapa_max=1 recuperada=0 | agot=2023-05-22 11:30 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

