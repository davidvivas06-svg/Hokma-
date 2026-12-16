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

### E0007850 | EMA 20 | largo | ON | final **SIN_AGOTAMIENTO** | COINCIDE
zona ON-003653 COMPRAS [18226.0, 18236.0], llegada n=2 a las 2023-10-11 12:54 (cierre del minuto), ventana hasta 2023-10-11 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006352 | EMA 9 | corto | S4H | final **SIN_AGOTAMIENTO** | COINCIDE
zona S4H-001866 VENTAS [15709.5, 15719.5], llegada n=1 a las 2023-03-03 12:56 (cierre del minuto), ventana hasta 2023-03-03 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007996 | EMA 20 | largo | PD | final **ROTA** | COINCIDE
zona PD-003642 COMPRAS [17360.0, 17370.0], llegada n=1 a las 2023-10-30 10:12 (cierre del minuto), ventana hasta 2023-10-30 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-10-30 10:16 o=17368.50 h=17371.00 l=17354.25 c=17355.75 ema20=17384.588
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007312 | EMA 20 | corto | S60 | final **ROTA** | COINCIDE
zona S60-007592 VENTAS [18765.75, 18775.75], llegada n=3 a las 2023-07-25 09:32 (cierre del minuto), ventana hasta 2023-07-25 12:32 (TTL), segmento IS

- ROTA_ESPERA en 2023-07-25 09:36 o=18774.50 h=18788.25 l=18767.50 c=18786.00 ema20=18755.997
- RECUPERADA en 2023-07-25 09:39 o=18765.50 h=18772.00 l=18759.00 c=18769.75 ema20=18760.034
- ROTA_ESPERA en 2023-07-25 09:45 o=18772.25 h=18777.50 l=18763.25 c=18777.25 ema20=18765.295
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006643 | EMA 9 | corto | S60 | final **TTL** | COINCIDE
zona S60-006998 VENTAS [16448.0, 16458.0], llegada n=1 a las 2023-04-24 09:38 (cierre del minuto), ventana hasta 2023-04-24 12:38 (TTL), segmento IS

- AGOTAMIENTO en 2023-04-24 09:39 (rango medio recientes 11.833, previas 16.708, posicion de cierre 7.00 de 7.25)
- ROTA_ESPERA en 2023-04-24 09:42 o=16457.25 h=16459.50 l=16450.50 c=16459.00 ema9=16439.641
- RECUPERADA en 2023-04-24 09:43 o=16459.00 h=16465.25 l=16453.00 c=16454.00 ema9=16442.512
- ROTA_ESPERA en 2023-04-24 09:46 o=16456.25 h=16463.00 l=16453.75 c=16461.75 ema9=16450.380
- RECUPERADA en 2023-04-24 09:47 o=16461.25 h=16463.75 l=16453.25 c=16454.25 ema9=16451.154
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=1 | agot=2023-04-24 09:39 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007066 | EMA 9 | corto | ACUM | final **SIN_CRUCE** | COINCIDE
zona ACUM-000425 VENTAS [18249.25, 18297.75], llegada n=1 a las 2023-06-23 12:17 (cierre del minuto), ventana hasta 2023-06-23 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-06-23 12:21 (rango medio recientes 8.083, previas 11.250, posicion de cierre 8.75 de 10.25)
- ACUMULACION completa en 2023-06-23 12:40: 15 barras dentro, rango 29.25 <= 0.75 x ATR30 43.522
- CRUCE en 2023-06-23 12:46 o=18268.75 h=18271.25 l=18263.00 c=18265.00 ema9=18267.614
- RETESTEO en 2023-06-23 12:47 o=18265.25 h=18269.25 l=18259.75 c=18261.00 ema9=18266.292; limite de confirmacion 18259.75
- vuelve a CRUCE en 2023-06-23 12:48 o=18260.75 h=18267.00 l=18259.50 c=18266.75 ema9=18266.383
- CRUCE en 2023-06-23 12:51 o=18271.50 h=18274.25 l=18264.75 c=18265.00 ema9=18266.996
- vuelve a CRUCE en 2023-06-23 12:52 o=18264.50 h=18272.50 l=18263.75 c=18271.75 ema9=18267.947
- CRUCE en 2023-06-23 12:54 o=18272.75 h=18272.75 l=18263.00 c=18263.75 ema9=18267.916
- vuelve a CRUCE en 2023-06-23 12:57 o=18264.50 h=18273.00 l=18262.25 c=18273.00 ema9=18267.077
- FINAL: SIN_CRUCE
- patron.py: final=SIN_CRUCE etapa_max=4 recuperada=0 | agot=2023-06-23 12:21 acum=2023-06-23 12:40 cruce=2023-06-23 12:54 ret=2023-06-23 12:47 conf=- | stop_swing_px= entry=-

### E0009432 | EMA 20 | corto | ACUM | final **SIN_RETESTEO** | COINCIDE
zona ACUM-000567 VENTAS [22260.5, 22305.5], llegada n=5 a las 2024-06-27 12:11 (cierre del minuto), ventana hasta 2024-06-27 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2024-06-27 12:15 (rango medio recientes 6.250, previas 8.417, posicion de cierre 4.50 de 8.00)
- ACUMULACION completa en 2024-06-27 12:31: 15 barras dentro, rango 18.00 <= 0.75 x ATR30 40.152
- CRUCE en 2024-06-27 12:50 o=22285.00 h=22285.75 l=22278.00 c=22278.00 ema20=22281.038
- vuelve a CRUCE en 2024-06-27 12:51 o=22278.50 h=22284.75 l=22277.50 c=22282.75 ema20=22281.201
- CRUCE en 2024-06-27 12:55 o=22286.50 h=22287.00 l=22280.75 c=22281.50 ema20=22282.492
- vuelve a CRUCE en 2024-06-27 12:56 o=22281.50 h=22284.75 l=22280.00 c=22283.25 ema20=22282.565
- CRUCE en 2024-06-27 12:58 o=22285.50 h=22286.00 l=22277.00 c=22278.25 ema20=22282.471
- FINAL: SIN_RETESTEO
- patron.py: final=SIN_RETESTEO etapa_max=3 recuperada=0 | agot=2024-06-27 12:15 acum=2024-06-27 12:31 cruce=2024-06-27 12:58 ret=- conf=- | stop_swing_px= entry=-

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

### E0007851 | EMA 20 | largo | S60 | final **SIN_AGOTAMIENTO** | COINCIDE
zona S60-008075 COMPRAS [18226.0, 18236.0], llegada n=2 a las 2023-10-11 12:54 (cierre del minuto), ventana hasta 2023-10-11 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006743 | EMA 9 | corto | PD | final **SIN_AGOTAMIENTO** | COINCIDE
zona PD-003143 VENTAS [16418.25, 16428.25], llegada n=2 a las 2023-05-04 12:58 (cierre del minuto), ventana hasta 2023-05-04 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007966 | EMA 20 | largo | PD | final **ROTA** | COINCIDE
zona PD-003629 COMPRAS [17658.25, 17668.25], llegada n=1 a las 2023-10-25 09:32 (cierre del minuto), ventana hasta 2023-10-25 12:32 (TTL), segmento IS

- ROTA_ESPERA en 2023-10-25 09:34 o=17660.75 h=17661.00 l=17638.75 c=17642.25 ema20=17698.521
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007228 | EMA 9 | largo | ON | final **ROTA** | COINCIDE
zona ON-003389 COMPRAS [18323.25, 18333.25], llegada n=1 a las 2023-07-11 09:42 (cierre del minuto), ventana hasta 2023-07-11 12:42 (TTL), segmento IS

- ROTA_ESPERA en 2023-07-11 09:42 o=18379.25 h=18382.25 l=18319.00 c=18319.25 ema9=18358.649
- RECUPERADA en 2023-07-11 09:46 o=18321.50 h=18332.25 l=18311.50 c=18330.50 ema9=18347.075
- ROTA_ESPERA en 2023-07-11 09:48 o=18330.75 h=18331.00 l=18310.75 c=18321.50 ema9=18341.960
- RECUPERADA en 2023-07-11 09:54 o=18308.25 h=18325.00 l=18302.75 c=18323.75 ema9=18328.442
- ROTA_ESPERA en 2023-07-11 09:56 o=18323.75 h=18328.00 l=18307.50 c=18314.25 ema9=18325.603
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006577 | EMA 20 | corto | S4H | final **TTL** | COINCIDE
zona S4H-001940 VENTAS [16532.5, 16542.5], llegada n=7 a las 2023-04-14 09:40 (cierre del minuto), ventana hasta 2023-04-14 12:40 (TTL), segmento IS

- ROTA_ESPERA en 2023-04-14 09:46 o=16534.25 h=16547.75 l=16533.25 c=16545.75 ema20=16491.982
- RECUPERADA en 2023-04-14 10:08 o=16564.75 h=16567.75 l=16534.75 c=16540.25 ema20=16540.165
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0005583 | EMA 20 | corto | ACUM | final **SIN_CRUCE** | COINCIDE
zona ACUM-000343 VENTAS [14491.0, 14580.0], llegada n=6 a las 2022-10-13 11:21 (cierre del minuto), ventana hasta 2022-10-13 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2022-10-13 11:28 (rango medio recientes 48.583, previas 67.208, posicion de cierre 10.50 de 35.75)
- ROTA_ESPERA en 2022-10-13 11:40 o=14543.75 h=14657.50 l=14542.75 c=14620.50 ema20=14439.586
- RECUPERADA en 2022-10-13 11:46 o=14592.75 h=14604.75 l=14556.50 c=14558.00 ema20=14478.653
- ROTA_ESPERA en 2022-10-13 11:54 o=14560.25 h=14596.50 l=14556.25 c=14580.25 ema20=14508.773
- RECUPERADA en 2022-10-13 11:56 o=14580.50 h=14596.50 l=14574.00 c=14577.25 ema20=14515.295
- ROTA_ESPERA en 2022-10-13 12:04 o=14575.00 h=14617.50 l=14569.00 c=14601.75 ema20=14537.843
- RECUPERADA en 2022-10-13 12:06 o=14601.50 h=14612.75 l=14565.75 c=14572.25 ema20=14541.120
- ACUMULACION completa en 2022-10-13 12:28: 8 barras dentro, rango 58.00 <= 0.75 x ATR30 103.470
- CRUCE en 2022-10-13 12:48 o=14526.50 h=14539.00 l=14518.50 c=14521.00 ema20=14521.803
- vuelve a CRUCE en 2022-10-13 12:50 o=14521.50 h=14547.25 l=14521.50 c=14546.50 ema20=14524.155
- FINAL: SIN_CRUCE
- patron.py: final=SIN_CRUCE etapa_max=3 recuperada=1 | agot=2022-10-13 11:28 acum=2022-10-13 12:28 cruce=2022-10-13 12:48 ret=- conf=- | stop_swing_px= entry=-

### E0005232 | EMA 20 | largo | ACUM | final **SIN_RETESTEO** | COINCIDE
zona ACUM-000321 COMPRAS [17047.25, 17100.0], llegada n=1 a las 2022-08-11 11:06 (cierre del minuto), ventana hasta 2022-08-11 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2022-08-11 11:20 o=17054.75 h=17061.50 l=17022.50 c=17023.75 ema20=17096.761
- RECUPERADA en 2022-08-11 11:24 o=17036.00 h=17047.50 l=17034.25 c=17047.50 ema20=17086.812
- ROTA_ESPERA en 2022-08-11 11:26 o=17047.50 h=17051.25 l=17037.25 c=17039.25 ema20=17082.282
- RECUPERADA en 2022-08-11 11:28 o=17039.00 h=17064.00 l=17038.75 c=17061.50 ema20=17080.303
- ACUMULACION completa en 2022-08-11 11:44: 8 barras dentro, rango 27.25 <= 0.75 x ATR30 43.498
- ROTA_ESPERA en 2022-08-11 11:50 o=17054.00 h=17060.25 l=17035.00 c=17040.75 ema20=17067.702
- RECUPERADA en 2022-08-11 11:58 o=17033.00 h=17049.00 l=17030.00 c=17047.50 ema20=17056.312
- ROTA_ESPERA en 2022-08-11 12:00 o=17047.75 h=17050.50 l=17034.75 c=17036.25 ema20=17054.401
- RECUPERADA en 2022-08-11 12:02 o=17036.75 h=17052.00 l=17031.25 c=17048.75 ema20=17053.863
- ROTA_ESPERA en 2022-08-11 12:06 o=17048.00 h=17049.75 l=17036.75 c=17038.75 ema20=17051.854
- RECUPERADA en 2022-08-11 12:30 o=17043.00 h=17054.75 l=17042.00 c=17053.50 ema20=17041.324
- ACUMULACION completa en 2022-08-11 12:46: 8 barras dentro, rango 26.25 <= 0.75 x ATR30 45.069
- CRUCE en 2022-08-11 12:50 o=17054.00 h=17065.00 l=17049.25 c=17060.75 ema20=17056.006
- FINAL: SIN_RETESTEO
- patron.py: final=SIN_RETESTEO etapa_max=3 recuperada=1 | agot=- acum=2022-08-11 12:46 cruce=2022-08-11 12:50 ret=- conf=- | stop_swing_px= entry=-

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

### E0007919 | EMA 20 | largo | S4H | final **SIN_AGOTAMIENTO** | COINCIDE
zona S4H-002265 COMPRAS [17908.25, 17918.25], llegada n=3 a las 2023-10-19 12:35 (cierre del minuto), ventana hasta 2023-10-19 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006743 | EMA 9 | corto | PD | final **SIN_AGOTAMIENTO** | COINCIDE
zona PD-003143 VENTAS [16418.25, 16428.25], llegada n=2 a las 2023-05-04 12:58 (cierre del minuto), ventana hasta 2023-05-04 13:00 (EntryEnd), segmento IS

- FINAL: SIN_AGOTAMIENTO
- patron.py: final=SIN_AGOTAMIENTO etapa_max=0 recuperada=0 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0007950 | EMA 20 | corto | S60 | final **ROTA** | COINCIDE
zona S60-008156 VENTAS [17661.5, 17671.5], llegada n=1 a las 2023-10-23 11:02 (cierre del minuto), ventana hasta 2023-10-23 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-10-23 11:05 (rango medio recientes 24.750, previas 33.583, posicion de cierre 12.25 de 18.75)
- ROTA_ESPERA en 2023-10-23 11:15 o=17657.00 h=17684.50 l=17653.75 c=17682.50 ema20=17621.720
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=0 | agot=2023-10-23 11:05 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006649 | EMA 20 | largo | PW | final **ROTA** | COINCIDE
zona PW-000601 COMPRAS [16309.0, 16319.0], llegada n=1 a las 2023-04-24 11:43 (cierre del minuto), ventana hasta 2023-04-24 13:00 (EntryEnd), segmento IS

- ROTA_ESPERA en 2023-04-24 11:55 o=16312.25 h=16316.00 l=16298.50 c=16301.50 ema20=16349.326
- RECUPERADA en 2023-04-24 12:00 o=16301.75 h=16311.75 l=16300.00 c=16310.25 ema20=16345.605
- ROTA_ESPERA en 2023-04-24 12:15 o=16315.00 h=16321.75 l=16307.25 c=16307.75 ema20=16337.594
- ROTA: sin recuperacion en 30 min
- FINAL: ROTA
- patron.py: final=ROTA etapa_max=1 recuperada=1 | agot=- acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006597 | EMA 20 | corto | ON | final **TTL** | COINCIDE
zona ON-003152 VENTAS [16624.75, 16634.75], llegada n=1 a las 2023-04-18 09:49 (cierre del minuto), ventana hasta 2023-04-18 12:49 (TTL), segmento IS

- AGOTAMIENTO en 2023-04-18 10:20 (rango medio recientes 18.917, previas 31.042, posicion de cierre 9.75 de 17.00)
- FINAL: TTL
- patron.py: final=TTL etapa_max=1 recuperada=0 | agot=2023-04-18 10:20 acum=- cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0006177 | EMA 20 | largo | S60 | final **SIN_CRUCE** | COINCIDE
zona S60-006495 COMPRAS [15469.0, 15479.0], llegada n=2 a las 2023-01-30 11:55 (cierre del minuto), ventana hasta 2023-01-30 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2023-01-30 12:15 (rango medio recientes 13.000, previas 27.167, posicion de cierre 15.00 de 15.75)
- ACUMULACION completa en 2023-01-30 13:00: 3 barras dentro, rango 29.25 <= 0.75 x ATR30 41.166
- FINAL: SIN_CRUCE
- patron.py: final=SIN_CRUCE etapa_max=2 recuperada=0 | agot=2023-01-30 12:15 acum=2023-01-30 13:00 cruce=- ret=- conf=- | stop_swing_px= entry=-

### E0004238 | EMA 20 | corto | ACUM | final **SIN_RETESTEO** | COINCIDE
zona ACUM-000265 VENTAS [17900.75, 17957.0], llegada n=1 a las 2022-02-28 10:44 (cierre del minuto), ventana hasta 2022-02-28 13:00 (EntryEnd), segmento IS

- AGOTAMIENTO en 2022-02-28 11:00 (rango medio recientes 37.750, previas 49.583, posicion de cierre 19.00 de 34.25)
- ACUMULACION completa en 2022-02-28 11:40: 3 barras dentro, rango 45.50 <= 0.75 x ATR30 80.634
- CRUCE en 2022-02-28 12:10 o=17929.75 h=17931.00 l=17855.50 c=17861.75 ema20=17887.859
- FINAL: SIN_RETESTEO
- patron.py: final=SIN_RETESTEO etapa_max=3 recuperada=0 | agot=2022-02-28 11:00 acum=2022-02-28 11:40 cruce=2022-02-28 12:10 ret=- conf=- | stop_swing_px= entry=-

