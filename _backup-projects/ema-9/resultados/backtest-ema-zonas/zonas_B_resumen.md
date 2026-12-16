# Zonas B: conteos de zonas y eventos para la compuerta de factibilidad (R10)

Tarea 225 (E2-2). **Solo conteos: no hay patron, ni entradas, ni operaciones, ni rendimiento.** Serie unica: copia congelada de NinjaTrader (SHA-256 `646f9df791914186...`), 1,719 sesiones utilizables (IS 1201, OOS 518) tras sacar los dias de roll delgado. Parametros: `parametros_zonas_patron.json` en estado `CONGELADO_2026-12-15_VER_ARCHIVO_SHA256` (borrador, sin congelar). Variante de toque usada: **rango**.

Lectura de las tablas: un **evento** es una llegada del precio a una zona viva, con cierre de minuto entre las 9:30 y la hora final de entradas (13:00; el plano si es medio dia), despues de las primeras 25 sesiones utilizables. Las llegadas fuera de esa ventana cuentan como toque pero no crean evento. Llegadas 1 y 2 = conjunto principal; 3 = tercer toque aparte; 4 o mas = solo conteo. **Las tablas por fuente no se suman entre si**: un mismo movimiento puede estar en varias fuentes; el conjunto de decision es la unica tabla sin duplicados (R9b).

## 1. Compuerta de factibilidad (R10)

| Medida | Valor | Umbral | Resultado |
|---|---|---|---|
| Eventos de llegada 1 y 2, conjunto de decision, IS, ventana 13:00 | **4471** | 300 | pasa el piso de planificacion |
| Idem, OOS | 1916 | (sin umbral) | informativo |
| Idem, IS, ventana 14:30 (variante V1) | 5336 | (sin umbral) | informativo |

Piso de 300 = piso de planificacion de la spec (la tasa de completado del patron se desconoce hasta correrlo): pasar el piso no dice que el patron tenga muestra.

Eventos principales (llegada 1 y 2) por fuente en IS, ventana 13:00 (R10: menos de 100 = "fuente de muestra insuficiente"; se mide igual):

| Fuente | Eventos principales IS | Marca |
|---|---|---|
| PD | 1133 | ok |
| PW | 222 | ok |
| ON | 1661 | ok |
| S60 | 3030 | ok |
| S4H | 1014 | ok |
| ACUM | 309 | ok |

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

## 3. Eventos por fuente (ventana 13:00)

Eventos por fuente y numero de llegada:

| fuente | 1 | 2 | 3 | 4+ | total |
|---|---|---|---|---|---|
| PD | 1379 | 244 | 25 | 1 | 1649 |
| PW | 260 | 63 | 19 | 12 | 354 |
| ON | 2039 | 303 | 37 | 3 | 2382 |
| S60 | 2976 | 1201 | 550 | 426 | 5153 |
| S4H | 1039 | 353 | 132 | 106 | 1630 |
| ACUM | 306 | 168 | 83 | 170 | 727 |

Eventos por fuente y ano (fecha de la llegada):

| fuente | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | total |
|---|---|---|---|---|---|---|---|---|
| PD | 174 | 260 | 236 | 270 | 233 | 239 | 237 | 1649 |
| PW | 34 | 56 | 52 | 60 | 50 | 53 | 49 | 354 |
| ON | 227 | 372 | 360 | 401 | 365 | 340 | 317 | 2382 |
| S60 | 583 | 899 | 722 | 870 | 784 | 713 | 582 | 5153 |
| S4H | 169 | 285 | 211 | 283 | 269 | 232 | 181 | 1630 |
| ACUM | 74 | 109 | 119 | 95 | 110 | 120 | 100 | 727 |

Eventos por fuente, segmento (IS/OOS por fecha de llegada, corte 2024-11-25) y llegada:

| fuente | IS llegada 1 | IS llegada 2 | IS llegada 3 | IS llegada 4+ | OOS llegada 1 | OOS llegada 2 | OOS llegada 3 | OOS llegada 4+ |
|---|---|---|---|---|---|---|---|---|
| PD | 962 | 171 | 18 | 0 | 417 | 73 | 7 | 1 |
| PW | 178 | 44 | 14 | 10 | 82 | 19 | 5 | 2 |
| ON | 1445 | 216 | 28 | 2 | 594 | 87 | 9 | 1 |
| S60 | 2129 | 901 | 421 | 334 | 847 | 300 | 129 | 92 |
| S4H | 746 | 268 | 101 | 81 | 293 | 85 | 31 | 25 |
| ACUM | 203 | 106 | 61 | 130 | 103 | 62 | 22 | 40 |

Eventos por fuente y lado:

| fuente | COMPRAS | VENTAS | total |
|---|---|---|---|
| PD | 864 | 785 | 1649 |
| PW | 180 | 174 | 354 |
| ON | 1228 | 1154 | 2382 |
| S60 | 2825 | 2328 | 5153 |
| S4H | 867 | 763 | 1630 |
| ACUM | 294 | 433 | 727 |

Eventos con llegadas hasta las 14:30 (variante V1, mismos eventos mas los de 13:00 a 14:30): PD 1944, PW 430, ON 2769, S60 6351, S4H 2007, ACUM 863.

Eventos que son recuperados (la zona ya habia sido rota y recuperada antes de la llegada, a nivel de barra de 30 min): PD 6, PW 5, ON 16, S60 243, S4H 59, ACUM 37.

## 4. Conjunto de decision (union de las seis fuentes sin duplicados, R9b; ventana 13:00)

Un evento por grupo: mismo lado y sesion, llegadas a <= 30 min de la primera del grupo y franja solapada >= 50% con la de la primera. Se conserva la hora y el numero de llegada de la primera; la franja es la de la fuente de mayor prioridad (ACUM > S4H > S60 > PW > PD > ON).

Eventos de decision: **7277** (de 11895 eventos por fuente en la misma ventana; 4618 eventos fundidos).

Por llegada y segmento:

| llegada | IS | OOS | total |
|---|---|---|---|
| 1 | 3490 | 1520 | 5010 |
| 2 | 981 | 396 | 1377 |
| 3 | 352 | 130 | 482 |
| 4+ | 318 | 90 | 408 |

Por ano y llegada:

| ano | 1 | 2 | 3 | 4+ | total |
|---|---|---|---|---|---|
| 2020 | 480 | 156 | 54 | 61 | 751 |
| 2021 | 782 | 209 | 89 | 71 | 1151 |
| 2022 | 741 | 183 | 62 | 62 | 1048 |
| 2023 | 825 | 218 | 75 | 68 | 1186 |
| 2024 | 735 | 239 | 77 | 60 | 1111 |
| 2025 | 768 | 196 | 73 | 38 | 1075 |
| 2026 | 679 | 176 | 52 | 48 | 955 |

Por lado y segmento:

| lado | IS | OOS | total |
|---|---|---|---|
| COMPRAS | 2704 | 1108 | 3812 |
| VENTAS | 2437 | 1028 | 3465 |

Cuantas fuentes coinciden en un mismo evento de decision:

| n_fuentes | eventos |
|---|---|
| 1 | 4329 |
| 2 | 2081 |
| 3 | 742 |
| 4 | 116 |
| 5 | 9 |

Fuente que aporta la franja del evento de decision:

| fuente_franja | eventos |
|---|---|
| PD | 771 |
| PW | 140 |
| ON | 1143 |
| S60 | 2982 |
| S4H | 1514 |
| ACUM | 727 |

## 5. Las dos definiciones de toque (pendiente de DAVID)

La definicion de 'toque' es un [SUPUESTO] pendiente de DAVID (parametro `TOQUE_VARIANTE`). **rango** (la usada arriba): el minuto cuyo rango intersecta la franja, viniendo de fuera; una mecha basta. **cierre**: el minuto que cierra dentro de la franja, viniendo de fuera. En ambas hacen falta 30 min fuera de la franja entre un toque y el siguiente. Conteos de la variante **cierre** (misma ventana 13:00):

Eventos por fuente y llegada:

| fuente | rango ll.1 | rango ll.2 | rango ll.3 | rango ll.4+ | cierre ll.1 | cierre ll.2 | cierre ll.3 | cierre ll.4+ |
|---|---|---|---|---|---|---|---|---|
| PD | 1379 | 244 | 25 | 1 | 1253 | 185 | 18 | 0 |
| PW | 260 | 63 | 19 | 12 | 230 | 54 | 15 | 7 |
| ON | 2039 | 303 | 37 | 3 | 1853 | 252 | 25 | 0 |
| S60 | 2976 | 1201 | 550 | 426 | 2782 | 949 | 367 | 266 |
| S4H | 1039 | 353 | 132 | 106 | 936 | 272 | 93 | 66 |
| ACUM | 306 | 168 | 83 | 170 | 302 | 172 | 89 | 141 |

Conjunto de decision, llegadas 1 y 2 en IS (ventana 13:00): rango = 4471; cierre = 4188.

## 6. Que es medido y que es supuesto

**Medido** (conteos de esta corrida, ver tablas). **[SUPUESTO]** (de la spec o mios; cambiarlos exige rehacer todo): franja +/- 5 puntos; vidas {'PD': 1, 'PW': 5, 'ON': 1, 'S60': 10, 'S4H': 20} sesiones; ACUM en barras de 30 min con base 3 a 8 barras, rango <= 2.0 ATR, salida >= 1.0 ATR y volumen >= 1.5 veces el normal; ATR de NinjaTrader 8 (Wilder) no comparado con un grafico; volumen normal = mediana de la misma franja en 20 sesiones previas (minimo 10 sesiones con dato); definicion de toque (seccion 5); un nivel genera dos zonas, una por lado, y una zona solo puede romperse despues de armada (el precio cerro alguna vez del lado de aproximacion); rota y recuperada se miden en barras de 30 min (el patron lo repite en su timeframe, tarea posterior); solape = interseccion / franja mas angosta; en el conjunto de decision se funden eventos aunque sean de la misma fuente; eventos de las primeras 25 sesiones utilizables no existen. Mas detalle en `LEEME.md` del codigo.

Limite honesto (R33): estas zonas por regla son una aproximacion numerica a lo que DAVID dibuja con criterio; que PD, PW y ON (que casi todo el mercado ve) den muchos eventos no las vuelve sus zonas. Las tablas por fuente son descriptivas.

> Recuerda: el Nasdaq suele manipular las zonas. A veces llega a la zona, la rompe como si fuera a seguir derecho, y luego vuelve a la zona, se monta en ella y ahi da el movimiento real.

Archivos: `zonas_B.csv`, `eventos_zona.csv` (una fila por evento y fuente, con `dec_id` y `es_ancla`), `eventos_zona_decision.csv`, `conteos_zonas_eventos.csv`, `cuadro_zonas_2026-12-11.md/.csv`, `verificacion_zonas.md`.
