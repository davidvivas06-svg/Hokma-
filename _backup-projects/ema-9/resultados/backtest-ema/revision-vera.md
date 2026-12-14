# Revision de Vera: backtest EMA 9 contra EMA 20 (tarea 218)

Fecha: 2026-12-14. Revisado: `codigo/EmaCrossBacktest.cs` + `LEEME.md` (tareas 216/217), `ExportMnqMinute.cs` y datos/auditoria de la tarea 215. No revise nada que yo escribiera. Bugs registrados: #1 (medio), #2 (bajo), #3 (bajo).

## Veredicto: RECHAZADO en esta ronda (1 de 2), un cambio concreto
La logica del codigo cumple la spec en todo lo que se puede comprobar sin NinjaTrader. Lo que bloquea es de integracion: la lista de medios dias que entrego 215 no entra en el parametro de la estrategia y, con los dias de cierre 13:15, el plano sale a las 12:15 y no a las 12:00 de R10c (bug #1). El resto son pendientes que solo se cierran en NinjaTrader (seccion 4); no son fallas del codigo.

## 1. Cambios exigidos
1. (BLOQUEA, bug #1) `EarlyCloseDays`: dejar de entregar solo un `HashSet<DateTime>`. Poner como valor por defecto (o entregar en LEEME para pegar) la cadena `yyyy-MM-dd=13:00;...` con los 66 dias detectados, todos con 13:00 para que el plano sea 12:00 en todos (spec R10c). La cadena ya esta generada desde `early-close-days.csv`: `vera_EarlyCloseDays_param_propuesta.txt` (1.121 caracteres, 66 dias; 57 caen en el rango de prueba). Corregir la frase del LEEME "la lista empieza vacia". Alternativa: parametro de hora de plano absoluta para medios dias. Si DAVID prefiere plano a 12:15 en los dias 13:15, que lo diga y se cambia la spec.
2. (Sugerido, bug #2) La regla `gapped` (L390, L418-424) trata un minuto sin vela como interrupcion de sesion: 48 casos en 22 dias del rango (25 de un solo minuto, 32 en 2020), medido solo en 1 min (en 2 y 5 min no lo medi). Limitarla a huecos que cruzan el cierre de sesion o superan un umbral.
3. (Sugerido, bug #3) Fijar el corte de `export/MNQ_12-26.csv` (el archivo sigue creciendo: hoy llega a 2026-12-14 10:31) con hash o copia hasta 2026-12-11, y corregir las cifras de redaccion (1.662 contra 1.674 dias; "siempre 09:31").
4. (Sugerido, menor) `ProcessFills` solo corre en el siguiente `OnBarUpdate`: una salida ejecutada en la ultima barra de los datos saldria como `OPEN_AT_END`. No afecta si el rango termina plano (viernes 17:00).

## 2. Requisito contra codigo (lineas de `EmaCrossBacktest.cs`)
| Req | Hallazgo | Estado |
|---|---|---|
| R4 EMA estandar sobre cierre | L144 `EMA(EmaPeriod)`, L401 `ema[0]`. El grafico 24 h depende de DAVID | OK codigo; plantilla ETH no verificable |
| R5 OnBarClose, igualdad | L101; L402 `c < e ? -1 : sideState` (igualdad conserva el estado); cruce L403-404 | OK |
| R6 calentamiento 200 | L121 y L408 `CurrentBar < WarmupBars` (primera senal en la barra indice 200). El estado y los swings se actualizan antes (correcto) | OK |
| R7 hora NY explicita | L171-179 zona plataforma y NY; L307-319 `ConvertTime`; L322 apertura = cierre - tf; L413-414 ventana `[09:30, EntryEnd)` sobre la apertura de la barra siguiente; cruce fuera de ventana no se guarda (L461) | OK. Zona real de NT8: no verificable |
| R7 EntryEnd 13:30 / 14:30 | L126 parametro; L337-341 `min(EntryEnd, plano)`; entrada de las 13:30 exacta queda fuera (`<`) | OK |
| R8 swing fuerza 3 estricto, k+3, ubicado en k | L347-360: `Low[S]` contra `Low[S+i]` (anteriores) y `Low[S-i]` (posteriores), `<` estricto, evaluado en `CurrentBar = k+3`, `swLowBar = CurrentBar - S`. Verificado con codigo propio: 0 barras de 17.571 donde difiere de la definicion de la spec por fuerza bruta (seccion 3) | OK |
| R8 ultimo swing confirmado, stop valido, NO_VALID_STOP | L362-381 (`stopPx < Close[0]` largo, `>` corto), L463-468 anota `NO_VALID_STOP` en skipped; stop se fija una vez (L481) | OK |
| R8 buffer | L365 `StopBufferTicks * TickSizeParam`, defecto 0, redondeo a tick | OK |
| R9 distancia | L596 `abs(entrada real - stop)` | OK |
| R10a stop | `SetStopLoss` L481, stop fijo; motivo `STOP` por `OrderType.StopMarket` (L500, L543) | OK (fill real: pendiente) |
| R10b cruce contrario a mercado en t+1 | L431-437, `ExitLong/ExitShort` L489-490 | OK |
| R10c plano 15:00 NY, apertura >= plano | L425-428 `nextOpenNY.TimeOfDay >= flatT`; el plano se evalua antes del cruce (no hay reversa en la barra de las 14:55) | OK |
| R10c medios dias 12:00, `EARLY_CLOSE` | L328-334 y L427: plano = cierre - 60, motivo `EARLY_CLOSE` solo si el dia esta en la lista; lista vacia por defecto; con 13:15 sale 12:15 | **ERROR de integracion (bug #1)** |
| R11 reversa | L435-436, L478; fuera de ventana solo cierra (`TryEnter` devuelve false); stop no valido: solo cierra y anota | OK |
| R11 tras stop no se reabre hasta el siguiente cruce | L441-445: sin posicion solo entra con `cross != 0`. Un cruce en la misma barra que el stop si abre (el stop se procesa antes, L393). Coincide con mi lectura de la spec | OK (interpretacion a confirmar con Diego) |
| R11b pesimista y hueco | L535-536 marca `ENTRY_GAP_BEYOND_STOP`; L564-570 marca `ENTRY_BAR_STOP_NOT_FILLED`. Solo detecta, no corrige | No verificable (depende de NT8) |
| R12 RandomEntry | L204-209 semilla `new Random(Seed)`, 0 inhabilitado; L446-455 un sorteo por barra elegible, 50/50, misma ventana, misma regla de stop; sin cruce (`useEma` falso); archivo por semilla (L236). Semillas consecutivas en `System.Random` correlacionan las primeras salidas; sugerencia menor: derivar la semilla con un mezclado | OK; reproducibilidad real: pendiente |
| R13 costos en un lugar, parametros, sin comision inventada | L593-595 unico punto; comision en blanco = campo vacio y `commission_included=NO` (L194-202, L619, L626). Busqueda de cifras en el fuente: solo defaults 0.25, 2.0 y 1 en `SetDefaults` (L131-133) y el factor 2.0 = dos lados. CA8 cumple. CA7 cumple en codigo | OK |
| R14 columnas | L219-223 y L600-627: las de R14 mas `contracts`, `commission_included`, `flags`; 27 columnas tambien en la fila `OPEN_AT_END` (contadas) | OK |
| R15 skipped | L224, L631-634: hora, direccion, motivo, detalle | OK |
| R3 / `split.json` | La regex de L289 devuelve 2024-11-25 para tf 1, 2 y 5 sobre el archivo real (probado) | OK |
| CA1 | `split.json` 2026-12-13 17:39 (SHA256 `4290d521f8d2d434af24f18e17b0ff370a774391066b4ad380f03760c2bebc42`); `data-range.csv` reescrito 2026-12-14 12:34 con el mismo oos_start; no existe ningun `trades_*.csv`/`skipped_*.csv` aun | OK hoy; repetir al correr 219 |
| CA2 | solo `EmaPeriod` cambia entre corridas | OK en codigo |
| CA3, CA5, CA6, CA11 | requieren NinjaTrader | No verificable |
| CA4 truncado | Prueba propia (seccion 3) | OK sobre la regla; falta repetirla en NT |

Errores logicos buscados y no encontrados: off-by-one del swing, orden de eventos (fills, swing, cruce, salidas), estado que no se reinicia (sideState y swings se conservan a proposito: R4 y R8 no piden reinicio), entrada fuera de ventana, reversa fuera de ventana, doble conteo de costos (la estrategia aplica los costos una vez; el Analyzer debe ir en 0).

## 3. Reproduccion independiente (solo referencia, no es un resultado del backtest)
Scripts propios en `codigo/`: `vera_sim.py` (simulador de la spec y port literal del codigo), `vera_auditoria.py`, `vera_hora.py`, `vera_huecos.py`, `vera_medios_dias.py`. Salidas: `vera_referencia_5min_EMA9_entrada1330.csv`, `vera_referencia_5min_EMA20_entrada1330.csv`.

- Datos: barras de 5 min armadas desde 1 min por cierre alineado al reloj NY, MNQ 12-26 (contrato vigente desde el roll del 2026-09-14), 2026-09-14 a 2026-12-11. EMA sembrada con la primera barra, mismas reglas de la spec, 1 tick de slippage por lado, sin comision. El patron se lista desde 2026-11-02 (la EMA ya convergio).
- Swing: el port literal de `UpdateSwings` y la definicion de la spec por fuerza bruta dan el mismo swing en las 17.571 barras (0 diferencias).
- Truncado (CA4): cortando los datos en 2026-10-15, 2026-11-12 y 2026-11-25 (despues del plano de las 15:00), las operaciones hasta ese dia son identicas (221, 395, 485). Control negativo: un swing que mira 3 barras al futuro da 608 operaciones contra 587 y distintas, o sea que la prueba distingue.
- Simulador de la spec contra port de la logica del codigo: identicos salvo el 2026-11-27 (cierre 13:15): el codigo da plano 12:15 y abre 2 operaciones de EMA 9 entre 12:00 y 12:15 que la spec no admite (bug #1). Fuera de ese dia, las operaciones coinciden una a una.
- Patron esperado, 5 min, entradas hasta 13:30, noviembre 2026 (referencia para NT, no es resultado):

| EMA | Operaciones | Salidas | Largo/Corto | Stop mediana | Stops en la barra de entrada (3 meses) |
|---|---|---|---|---|---|
| 9 | 187 (587 en 3 meses; 758 con entradas hasta 14:30) | 169 cruce, 16 stop, 1 plano, 1 medio dia | 93/94 | 125 pts (4 <25, 39 en 25-70, 144 >70) | 47 de 587 |
| 20 | 106 (380 en 3 meses; 485 con 14:30) | 91 cruce, 11 stop, 2 plano, 2 medio dia | 54/52 | 134 pts (2 <25, 21 en 25-70, 83 >70) | 32 de 380 |

  Ejemplos de EMA 20 para comparar en el grafico (hora de APERTURA NY de la barra de 5 min; el tooltip de NT muestra el cierre, +5 min):
  - Corto, cruce: senal 2026-11-02 09:25, entra 09:30 a 28721.25, stop 28843.25, sale 10:15 a 28770.00 (`OPPOSITE_CROSS`).
  - Corto, plano: senal 2026-11-02 10:50, entra 10:55 a 28757.50, stop 28891.50, sale 15:00 a 28322.00 (`SESSION_END`).
  - Largo, stop: senal 2026-11-18 09:55, entra 10:00 a 27243.75, stop 27176.00, sale 10:05 a 27176.00 (`STOP`).
  - Largo, plano: senal 2026-11-25 11:50, entra 11:55 a 25192.75, stop 25062.50, sale 15:00 a 26017.75.
  - Largo, medio dia: senal 2026-11-27 10:35, entra 10:40 a 26562.50, stop 26211.00; sale 12:00 a 26606.25 (`EARLY_CLOSE`) si la lista lleva 13:00.
  - Stop en la misma barra de entrada: largo senal 2026-11-03 09:30, entra 09:35 a 28317.00, stop 28279.00, sale 09:35 a 28279.00.
- Advertencia: el 8 % de las operaciones (47 de 587) se paran en la propia barra de entrada. Si NT8 no llena el stop en esa barra, el CSV lo marca `ENTRY_BAR_STOP_NOT_FILLED` y el resultado seria optimista: 219 no debe seguir hasta resolverlo.
- Horario: con 5 min y `EntryEnd` 13:30 la ultima barra de entrada permitida abre a las 13:25; en la de 13:30 no se entra (L414 `<`).

### Auditoria de datos, cifras comprobadas con codigo propio (`MNQ_12-26.csv`)
| Cifra | Publicada | Mia | Estado |
|---|---|---|---|
| Barras 1 min hasta 2026-12-11 17:00 | 2.670.682 | 2.670.682 | OK |
| Sesiones con barras | 1.964 | 1.964 | OK |
| Barras del rango de prueba (desde 2020-03-01 18:01) | 2.388.527 | 2.388.527 | OK |
| Sesiones de trading TF1 y reparto 70/30 | 1.731 -> 1.212 IS / 519 OOS (70,02 %) | 1.731 -> 1.212 / 519; TF5 1.730 -> 1.211 / 519 | OK |
| `oos_start` | 2024-11-25 (1, 2, 5) | 2024-11-25 (TF1 y TF5, por redondeo de 0,7 x n) | OK |
| Huecos 2025-12-26/29/30/31 | sin barras; 12-24 termina 09:16 | 0 barras en esas 4 sesiones; 12-24 ultima 09:16 | OK |
| Volumen acumulado hasta 13:30 / 14:30 / 15:00 | 72,40 / 82,62 / 87,81 % | 72,40 / 82,61 / 87,81 % (1.674 dias, no 1.662) | OK en porcentaje; dias no reproducidos exacto (bug #3) |
| Medios dias | 66 (51 a 13:00, 15 a 13:15) | 66 identicos, mismas fechas | OK |
| Hora de cierre de vela, sin desplazamiento | pico 09:31, EST y EDT | en 14 lunes tras cambio de hora, 09:29-09:30 con 0-3.800 contratos y 09:31 con 302 (2020-03-09, dia con hueco) a 19.751; sin salto de una hora | OK (la palabra "siempre" es exagerada) |
| Merge policy y proveedor por tramo | pendientes | no se ven en CSV | Pendiente de DAVID (R1 incompleto en esas dos columnas) |

Observaciones de datos sin cambio exigido: el rango de prueba empieza en 2020-03-02 por un umbral de liquidez de 500 contratos que Joel eligio (marcado [SUPUESTO]; la sensibilidad mueve el OOS de 2024-08 a 2025-04); el split se calculo sin 12 sesiones con hueco y la estrategia las operara igual (el segmento se asigna por fecha, no se rompe nada); 2 y 5 min los armo Joel desde 1 min y NT los armara por su cuenta, hay que cotejarlos.

## 4. Lo que NO puedo verificar sin NinjaTrader (pendiente de DAVID)
Compilacion real (`NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo` no se probo; `ExportMnqMinute.cs` usa la misma propiedad y sus 31 CSV existen, indicio de que compila, no prueba); fill del stop en la barra de entrada; stop con hueco (CA6); zona horaria de la plataforma y prueba con el PC en otra zona (CA5); orden de `OnExecutionUpdate` frente a `OnBarUpdate`; reversa con `EnterShort` sobre posicion larga en una sola apertura; EMA sobre 24 h; CA3 (10 operaciones por timeframe a mano); CA11 (CSV contra Strategy Analyzer); semilla reproducible en NT.

### Pasos exactos para DAVID (tras el cambio 1 de Joel)
1. Copiar `codigo/EmaCrossBacktest.cs` a `Documents\NinjaTrader 8\bin\Custom\Strategies\`, abrir el NinjaScript Editor y pulsar F5. Si falla, copiar el texto del error a Joel (si es la linea de `GeneralOptions.TimeZoneInfo`, llenar el parametro "Zona de la plataforma" no basta: hay que quitar esa linea).
2. Strategy Analyzer: MNQ continuo, horario "CME US Index Futures ETH", Minuto 5, **Slippage 0, sin comision**, EMA 20, `EntryEndTime` 13:30, `EarlyCloseDays` con la cadena corregida. Rango piloto 2026-09-14 a 2026-11-30.
3. Comparar el CSV `trades_EmaCross_20_5.csv` desde 2026-11-02 con `vera_referencia_5min_EMA20_entrada1330.csv`: deben salir 106 operaciones y las mismas horas, precios y stops. Mirar la ventana de salida de NinjaScript: `stop de barra de entrada sin llenar` debe ser 0, `anomalias` 0. Si no, parar y avisar a Joel.
4. CA3: abrir el grafico MNQ de 5 min, y repetirlo en 1 y 2 min, y comprobar a mano 10 operaciones por timeframe (largo y corto; por stop, cruce y plano). Recordar que el CSV da la apertura de la barra y NT muestra el cierre.
5. CA5: con el PC en otra zona horaria (por ejemplo Madrid o Los Angeles), correr 1 dia de invierno, 1 de verano, un lunes tras el cambio de marzo (2026-03-09) y uno tras el de noviembre (2026-11-02): la primera entrada posible abre 09:30 NY. Medio dia: 2026-11-26 (12:00, `EARLY_CLOSE`) y 2026-11-27.
6. CA6: en una corrida larga IS buscar en el CSV filas `STOP` cuyo `exit_price` sea distinto de `stop_price`, o con flag `ENTRY_GAP_BEYOND_STOP`: el precio de salida debe ser la apertura.
7. CA11: correr la misma configuracion en el Analyzer y comparar operaciones y resultado bruto con el CSV (0 de diferencia). Con comision en blanco, la columna de comision debe salir vacia.
8. Dos corridas iguales de RandomEntry con la misma semilla deben dar CSV identicos; otra semilla, distinto.
9. Decisiones suyas: cifra de comision por lado; merge policy y proveedor (Tools > Options > Market data); EMA en 24 h o RTH; `StopBufferTicks`; `EntryEndTime` 13:30 o 14:30; si acepta el umbral 500 y excluir los 4 dias de marzo 2020; plano de medios dias a 12:00 (spec) o 12:15 en los de 13:15.

## 5. Criterios de aceptacion
CA1 OK hoy; CA2 OK; CA3 pendiente; CA4 OK en la regla, falta en NT; CA5 pendiente; CA6 pendiente; CA7 OK en codigo; CA8 OK; CA9 y CA10 no aplican todavia (reporte 220); CA11 pendiente. Sin IPS aplicable (spec 9). Sin claves en el codigo.

---

# Ronda 2 (2026-12-14, ultima permitida): APROBADO
Joel corrigio `EmaCrossBacktest.cs` y `LEEME.md` (comentario 18 de la tarea 218). La spec R10c ya dice plano a una hora del cierre real: 12:00 si cierra 13:00 (51 dias) y 12:15 si cierra 13:15 (15 dias); por eso mi propuesta de 13:00 para todos queda retirada.

| Punto | Comprobacion mia | Estado |
|---|---|---|
| Bug #1: constante `DefaultEarlyCloseDays` | Extraje el literal del .cs (L33-38): 66 entradas, 1.121 caracteres, identico a `early-close-days.csv` (fecha=cierre real); 51 a 13:00 y 15 a 13:15; el valor por defecto de la propiedad es esa constante (L140) y el analizador acepta `HH:mm` | OK |
| Plano 2026-11-26 y 2026-11-27 | Lista dice 13:00 y 13:15: plano 12:00 y 12:15 (L343-345, cierre - 60) | OK |
| Bug #2: `MaxGapMinutes`=4 (L396-449) | Con posicion: hueco > 4 min o cambio de dia NY sale por `DATA_GAP`; hueco corto solo marca `SHORT_GAP` y sigue. El cruce de medianoche no cuenta como cambio de dia (la barra que abre 00:00 tiene la fecha de la anterior que cerro 00:00). Sin posicion no cambia nada. R10: el plano (L445-449) sigue evaluandose antes del cruce y solo se salta cuando hay hueco largo, donde ya no hay precio de sesion. R11: la reversa (L451-457) intacta; solo se omite la barra que sigue a un hueco largo | OK |
| Regresion de lo aprobado | Re-ejecute `vera_sim.py` con la R10c nueva: simulador de la spec y port del codigo identicos en las 4 combinaciones (EMA 9: 589 y 760 operaciones; EMA 20: 380 y 485); swing 0 diferencias en 17.571 barras; truncado identico en los 3 cortes; control negativo distinto. R4-R15, CA7, CA8 sin cambios en el codigo | OK |
| Bug #3: copia congelada | `export/MNQ_12-26_hasta-2026-12-11.csv`: SHA-256 recalculado `646f9df7...2256f9` igual al `.sha256`; 2.670.682 filas de datos; ultima barra 2026-12-11 17:00 | OK |
| 1.662 contra 1.674 dias | **Joel tiene razon, el error era mio**: lei la columna equivocada de `roll-sesiones-solape.csv`, asi que no aparte los dias de roll delgado. Corregido da 1.662 dias con 72,40 / 82,62 / 87,81 % | OK, bug #3 punto 1 retirado |
| Sugerido 4 (`ProcessFills` en la ultima barra) | No bloquea: el rango de prueba termina el viernes a las 17:00, con todo plano desde las 15:00 (12:00 o 12:15 en medios dias), asi que no hay ejecucion pendiente en la ultima barra. Anotado como deuda tecnica menor | No bloqueante |

Referencias actualizadas: `vera_referencia_5min_EMA9_entrada1330.csv` y `..._EMA20_...` se regeneraron con la R10c nueva (el 2026-11-27 el plano ahora es 12:15). Los patrones de la seccion 3 siguen valiendo salvo ese dia (EMA 9 noviembre: 189 operaciones; el ejemplo de medio dia del 2026-11-27 sale a las 12:15, no a las 12:00; el 2026-11-26 sigue a las 12:00). Pasos de la seccion 4: en el paso 5 el 2026-11-27 debe salir `EARLY_CLOSE` a las 12:15.

Bugs #1 y #2 corregidos; #3 queda como redaccion ya corregida por Joel.

**Pendiente de DAVID en NinjaTrader (no es falla del codigo):** compilacion (F5), fill del stop en la barra de entrada (`ENTRY_BAR_STOP_NOT_FILLED` debe dar 0; 8 % de las operaciones lo necesitan), CA3 (10 operaciones por timeframe a mano), CA5 (hora con el PC en otra zona, medios dias), CA6 (hueco sobre el stop), CA11 (CSV contra Strategy Analyzer) y las decisiones de la seccion 4 paso 9. Huecos medidos solo en 1 min.
