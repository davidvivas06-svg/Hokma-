# Zonas B: conteos de zonas y eventos para la compuerta de factibilidad (R10)

Tarea 225 (E2-2). **Solo conteos: no hay patron, ni entradas, ni operaciones, ni rendimiento.** Serie unica: copia congelada de NinjaTrader (SHA-256 `646f9df791914186...`), 1,719 sesiones utilizables (IS 1201, OOS 518) tras sacar los dias de roll delgado. Parametros: `parametros_zonas_patron.json` en estado `BORRADOR_SIN_CONGELAR` (borrador, sin congelar). Variante de toque usada: **rango**.

Lectura de las tablas: un **evento** es una llegada del precio a una zona viva, con cierre de minuto entre las 9:30 y la hora final de entradas (13:30; el plano si es medio dia), despues de las primeras 25 sesiones utilizables. Las llegadas fuera de esa ventana cuentan como toque pero no crean evento. Llegadas 1 y 2 = conjunto principal; 3 = tercer toque aparte; 4 o mas = solo conteo. **Las tablas por fuente no se suman entre si**: un mismo movimiento puede estar en varias fuentes; el conjunto de decision es la unica tabla sin duplicados (R9b).

## 1. Compuerta de factibilidad (R10)

| Medida | Valor | Umbral | Resultado |
|---|---|---|---|
| Eventos de llegada 1 y 2, conjunto de decision, IS, ventana 13:30 | **4759** | 300 | pasa el piso de planificacion |
| Idem, OOS | 2056 | (sin umbral) | informativo |
| Idem, IS, ventana 14:30 (variante V1) | 5336 | (sin umbral) | informativo |

Piso de 300 = piso de planificacion de la spec (la tasa de completado del patron se desconoce hasta correrlo): pasar el piso no dice que el patron tenga muestra.

Eventos principales (llegada 1 y 2) por fuente en IS, ventana 13:30 (R10: menos de 100 = "fuente de muestra insuficiente"; se mide igual):

| Fuente | Eventos principales IS | Marca |
|---|---|---|
| PD | 1196 | ok |
| PW | 234 | ok |
| ON | 1748 | ok |
| S60 | 3247 | ok |
| S4H | 1100 | ok |
| ACUM | 324 | ok |

## 2. Zonas (instancias por lado; los niveles PD, PW, ON, S60 y S4H generan una zona COMPRAS y otra VENTAS, cada una con su contador)

Zonas por fuente y ano de nacimiento:

| fuente | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | total | niveles_unicos |
|---|---|---|---|---|---|---|---|---|---|
| PD | 804 | 996 | 1004 | 1008 | 1012 | 988 | 952 | 6764 | 3382 |
| PW | 156 | 192 | 192 | 192 | 196 | 188 | 188 | 1304 | 652 |
| ON | 824 | 1012 | 1020 | 1024 | 1028 | 1004 | 964 | 6876 | 3438 |
| S60 | 1820 | 2212 | 2296 | 2232 | 2166 | 2094 | 2026 | 14846 | 7423 |
| S4H | 498 | 626 | 656 | 648 | 650 | 640 | 556 | 4274 | 2137 |
| ACUM | 103 | 130 | 131 | 135 | 139 | 161 | 140 | 939 | 939 |

Zonas por fuente y lado:

| fuente | COMPRAS | VENTAS | total |
|---|---|---|---|
| PD | 3382 | 3382 | 6764 |
| PW | 652 | 652 | 1304 |
| ON | 3438 | 3438 | 6876 |
| S60 | 7423 | 7423 | 14846 |
| S4H | 2137 | 2137 | 4274 |
| ACUM | 362 | 577 | 939 |

Como termina la vida de cada zona (rota = barra de 30 min cerro mas alla del borde lejano y no volvio a la franja en 30 min; roll = descartada por R5; vida = vencio por sesiones; datos = sigue viva al fin de la serie):

| fuente | datos | roll | rota | vida |
|---|---|---|---|---|
| PD | 0 | 0 | 2031 | 4733 |
| PW | 0 | 26 | 565 | 713 |
| ON | 0 | 0 | 2819 | 4057 |
| S60 | 22 | 593 | 11987 | 2244 |
| S4H | 12 | 410 | 3215 | 637 |
| ACUM | 4 | 37 | 721 | 177 |

Descartes por roll y otros (conteos reales de esta corrida): ACUM_candidatas = 1088; ACUM_duplicadas = 149; ACUM_nace_sesion_no_utilizable = 8; PD_descartado_roll = 27; PW_descartado_roll = 27; PW_sin_semana_previa = 1; S4H_descartado_roll = 25; S4H_nace_sesion_no_utilizable = 272; S60_descartado_roll = 19; S60_nace_sesion_no_utilizable = 1097.

Zonas cuya vida natural fue cortada por el roll siguiente (R5, columna `descartada_roll`): PD 0, PW 26, ON 0, S60 593, S4H 410, ACUM 37.

Zonas con al menos una recuperacion (rota y de vuelta a la franja en <= 30 min, a nivel de barra de 30 min): 2034 de 35003.

## 3. Eventos por fuente (ventana 13:30)

Eventos por fuente y numero de llegada:

| fuente | 1 | 2 | 3 | 4+ | total |
|---|---|---|---|---|---|
| PD | 1438 | 277 | 33 | 1 | 1749 |
| PW | 273 | 71 | 21 | 13 | 378 |
| ON | 2114 | 355 | 50 | 5 | 2524 |
| S60 | 3187 | 1310 | 591 | 467 | 5555 |
| S4H | 1114 | 396 | 140 | 116 | 1766 |
| ACUM | 322 | 175 | 93 | 181 | 771 |

Eventos por fuente y ano (fecha de la llegada):

| fuente | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | total |
|---|---|---|---|---|---|---|---|---|
| PD | 182 | 276 | 252 | 282 | 250 | 256 | 251 | 1749 |
| PW | 35 | 57 | 56 | 62 | 55 | 59 | 54 | 378 |
| ON | 240 | 391 | 380 | 425 | 385 | 367 | 336 | 2524 |
| S60 | 620 | 969 | 773 | 927 | 845 | 784 | 637 | 5555 |
| S4H | 187 | 305 | 229 | 300 | 295 | 251 | 199 | 1766 |
| ACUM | 78 | 118 | 128 | 102 | 112 | 125 | 108 | 771 |

Eventos por fuente, segmento (IS/OOS por fecha de llegada, corte 2024-11-25) y llegada:

| fuente | IS llegada 1 | IS llegada 2 | IS llegada 3 | IS llegada 4+ | OOS llegada 1 | OOS llegada 2 | OOS llegada 3 | OOS llegada 4+ |
|---|---|---|---|---|---|---|---|---|
| PD | 1000 | 196 | 22 | 0 | 438 | 81 | 11 | 1 |
| PW | 185 | 49 | 14 | 11 | 88 | 22 | 7 | 2 |
| ON | 1495 | 253 | 33 | 4 | 619 | 102 | 17 | 1 |
| S60 | 2272 | 975 | 449 | 360 | 915 | 335 | 142 | 107 |
| S4H | 798 | 302 | 105 | 88 | 316 | 94 | 35 | 28 |
| ACUM | 213 | 111 | 69 | 138 | 109 | 64 | 24 | 43 |

Eventos por fuente y lado:

| fuente | COMPRAS | VENTAS | total |
|---|---|---|---|
| PD | 909 | 840 | 1749 |
| PW | 193 | 185 | 378 |
| ON | 1301 | 1223 | 2524 |
| S60 | 3035 | 2520 | 5555 |
| S4H | 932 | 834 | 1766 |
| ACUM | 311 | 460 | 771 |

Eventos con llegadas hasta las 14:30 (variante V1, mismos eventos mas los de 13:30 a 14:30): PD 1944, PW 430, ON 2769, S60 6351, S4H 2007, ACUM 863.

Eventos que son recuperados (la zona ya habia sido rota y recuperada antes de la llegada, a nivel de barra de 30 min): PD 12, PW 5, ON 23, S60 273, S4H 71, ACUM 42.

## 4. Conjunto de decision (union de las seis fuentes sin duplicados, R9b; ventana 13:30)

Un evento por grupo: mismo lado y sesion, llegadas a <= 30 min de la primera del grupo y franja solapada >= 50% con la de la primera. Se conserva la hora y el numero de llegada de la primera; la franja es la de la fuente de mayor prioridad (ACUM > S4H > S60 > PW > PD > ON).

Eventos de decision: **7799** (de 12743 eventos por fuente en la misma ventana; 4944 eventos fundidos).

Por llegada y segmento:

| llegada | IS | OOS | total |
|---|---|---|---|
| 1 | 3669 | 1614 | 5283 |
| 2 | 1090 | 442 | 1532 |
| 3 | 388 | 150 | 538 |
| 4+ | 345 | 101 | 446 |

Por ano y llegada:

| ano | 1 | 2 | 3 | 4+ | total |
|---|---|---|---|---|---|
| 2020 | 508 | 172 | 57 | 65 | 802 |
| 2021 | 824 | 235 | 99 | 78 | 1236 |
| 2022 | 779 | 201 | 69 | 68 | 1117 |
| 2023 | 861 | 245 | 82 | 73 | 1261 |
| 2024 | 771 | 264 | 88 | 66 | 1189 |
| 2025 | 825 | 222 | 82 | 40 | 1169 |
| 2026 | 715 | 193 | 61 | 56 | 1025 |

Por lado y segmento:

| lado | IS | OOS | total |
|---|---|---|---|
| COMPRAS | 2879 | 1199 | 4078 |
| VENTAS | 2613 | 1108 | 3721 |

Cuantas fuentes coinciden en un mismo evento de decision:

| n_fuentes | eventos |
|---|---|
| 1 | 4645 |
| 2 | 2231 |
| 3 | 787 |
| 4 | 127 |
| 5 | 9 |

Fuente que aporta la franja del evento de decision:

| fuente_franja | eventos |
|---|---|
| PD | 818 |
| PW | 148 |
| ON | 1205 |
| S60 | 3217 |
| S4H | 1639 |
| ACUM | 772 |

## 5. Las dos definiciones de toque (pendiente de DAVID)

La definicion de 'toque' es un [SUPUESTO] pendiente de DAVID (parametro `TOQUE_VARIANTE`). **rango** (la usada arriba): el minuto cuyo rango intersecta la franja, viniendo de fuera; una mecha basta. **cierre**: el minuto que cierra dentro de la franja, viniendo de fuera. En ambas hacen falta 30 min fuera de la franja entre un toque y el siguiente. Conteos de la variante **cierre** (misma ventana 13:30):

Eventos por fuente y llegada:

| fuente | rango ll.1 | rango ll.2 | rango ll.3 | rango ll.4+ | cierre ll.1 | cierre ll.2 | cierre ll.3 | cierre ll.4+ |
|---|---|---|---|---|---|---|---|---|
| PD | 1438 | 277 | 33 | 1 | 1312 | 208 | 22 | 1 |
| PW | 273 | 71 | 21 | 13 | 242 | 60 | 15 | 8 |
| ON | 2114 | 355 | 50 | 5 | 1929 | 301 | 33 | 1 |
| S60 | 3187 | 1310 | 591 | 467 | 2994 | 1044 | 403 | 286 |
| S4H | 1114 | 396 | 140 | 116 | 1013 | 306 | 98 | 73 |
| ACUM | 322 | 175 | 93 | 181 | 318 | 183 | 97 | 154 |

Conjunto de decision, llegadas 1 y 2 en IS (ventana 13:30): rango = 4759; cierre = 4466.

## 6. Que es medido y que es supuesto

**Medido** (conteos de esta corrida, ver tablas). **[SUPUESTO]** (de la spec o mios; cambiarlos exige rehacer todo): franja +/- 5 puntos; vidas {'PD': 1, 'PW': 5, 'ON': 1, 'S60': 10, 'S4H': 20} sesiones; ACUM en barras de 30 min con base 3 a 8 barras, rango <= 2.0 ATR, salida >= 1.0 ATR y volumen >= 1.5 veces el normal; ATR de NinjaTrader 8 (Wilder) no comparado con un grafico; volumen normal = mediana de la misma franja en 20 sesiones previas (minimo 10 sesiones con dato); definicion de toque (seccion 5); un nivel genera dos zonas, una por lado, y una zona solo puede romperse despues de armada (el precio cerro alguna vez del lado de aproximacion); rota y recuperada se miden en barras de 30 min (el patron lo repite en su timeframe, tarea posterior); solape = interseccion / franja mas angosta; en el conjunto de decision se funden eventos aunque sean de la misma fuente; eventos de las primeras 25 sesiones utilizables no existen. Mas detalle en `LEEME.md` del codigo.

Limite honesto (R33): estas zonas por regla son una aproximacion numerica a lo que DAVID dibuja con criterio; que PD, PW y ON (que casi todo el mercado ve) den muchos eventos no las vuelve sus zonas. Las tablas por fuente son descriptivas.

> Recuerda: el Nasdaq suele manipular las zonas. A veces llega a la zona, la rompe como si fuera a seguir derecho, y luego vuelve a la zona, se monta en ella y ahi da el movimiento real.

Archivos: `zonas_B.csv`, `eventos_zona.csv` (una fila por evento y fuente, con `dec_id` y `es_ancla`), `eventos_zona_decision.csv`, `conteos_zonas_eventos.csv`, `cuadro_zonas_2026-12-11.md/.csv`, `verificacion_zonas.md`.
