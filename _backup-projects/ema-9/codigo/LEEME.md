# EmaCrossBacktest (backtest EMA 9 contra EMA 20, MNQ)

Estado: escrita a mano (modos EmaCross y RandomEntry), NO compilada ni ejecutada. Nadie ha visto todavia que compile en NinjaTrader. Vera la revisa antes de usarla.

## Instalar y compilar

1. Copia `EmaCrossBacktest.cs` a `C:\Users\DAVID VIVAS\Documents\NinjaTrader 8\bin\Custom\Strategies\`.
2. En NinjaTrader: Nuevo > NinjaScript Editor, abre la estrategia y pulsa **F5** (compilar). Si da error, copia el texto del error tal cual y pasaselo a Joel.
3. Si el editor pide el bloque "NinjaScript generated code", lo agrega solo al compilar. No lo borres.

## Correr en el Strategy Analyzer

- Instrumento: MNQ continuo (el mismo de los datos auditados). Tipo de barra: Minuto, valor 1, 2 o 5 (una corrida por timeframe).
- Rango de fechas: el de `data-range.csv` para ese timeframe (tarea 215).
- **Slippage del Analyzer = 0 y sin plantilla de comision.** La estrategia aplica slippage y comision en un solo lugar (al calcular `net_usd`); si tambien los pones en el Analyzer se cuentan dos veces.
- Parametros: lo unico distinto entre las dos versiones es `Periodo EMA` (9 o 20). Todo lo demas igual.
- `Inicio OOS` (fecha NY de la primera sesion fuera de muestra): se lee de `split.json` (ruta en el parametro). Si el campo `Inicio OOS yyyy-MM-dd` tiene fecha, esa manda. Formato que espera el lector de `split.json`: `{"1": {"oos_start": "yyyy-MM-dd"}, "2": {...}, "5": {...}}`. Si no encuentra la fecha, el segmento sale `SIN_SPLIT`.
- Comision: dejala en blanco hasta que DAVID de la cifra. En blanco, `commission_usd` va vacia y `commission_included` dice `NO`: el `net_usd` es neto de slippage, sin comision.
- Horario (spec decision 5): entradas solo si la barra de entrada abre desde `SessionStartNY` (09:30 NY) y antes de `EntryEndTime` (defecto 13:30; variante 14:30, se cambia el parametro, no el codigo). Todo plano a `ForceFlatTime` (defecto 15:00 NY): primera barra cuya apertura sea >= esa hora, a mercado. Una posicion abierta antes de `EntryEndTime` sigue hasta su stop, el cruce contrario o el plano. Un cruce contrario despues de `EntryEndTime` cierra la posicion pero NO abre la contraria. Se exige `SessionStartNY < EntryEndTime <= ForceFlatTime`; si no, la estrategia se desactiva e imprime el motivo. No hay salida a las 15:55.
- Medios dias: en un dia listado, el plano es `cierre - Medio dia: plano X min antes del cierre` (defecto 60) y el fin de entradas es el menor entre `EntryEndTime` y ese plano; la salida lleva `EARLY_CLOSE`. **La lista ya viene cargada por defecto** (constante `DefaultEarlyCloseDays` en el .cs, valor inicial del parametro `Medios dias`): 66 fechas de 2019-05-27 a 2026-11-27 con su hora REAL de cierre NY, tomadas de `early-close-days.csv` (tarea 215): 51 cierran 13:00 (plano 12:00) y 15 cierran 13:15 (plano 12:15). No hay que pegar nada. Formato del parametro: `yyyy-MM-dd=HH:mm;...` (hora NY real de cierre, no la del plano). Para agregar un medio dia nuevo (p. ej. 2026-12-24) se anade `;2026-12-24=13:15` al final del parametro; dejar el campo vacio = sin medios dias. Si un medio dia no esta en la lista, la posicion sigue abierta hasta el hueco de datos de la tarde y se cierra con `DATA_GAP` y la marca `HELD_ACROSS_GAP`; ese precio de salida no sirve. Esos casos delatan las fechas que faltan.
- Hueco de datos (`Hueco max. tolerado (min sin barra)`, `MaxGapMinutes`, defecto 4): minutos sin barra entre el cierre de una barra y la apertura de la siguiente. Con la posicion abierta, si el hueco supera `MaxGapMinutes` o cruza de dia NY, la posicion se cierra con motivo `DATA_GAP` y `HELD_ACROSS_GAP`. Un hueco de 1 a `MaxGapMinutes` minutos NO corta la posicion: se anota `SHORT_GAP` en `flags` y todo sigue igual. Defecto 4 porque la auditoria (tarea 215) llama hueco real a 5 o mas minutos sin vela; en el rango de prueba, en 9:31-15:00 NY y 1 min, hay 43 huecos: 25 de 1 min, 4 de 2, 1 de 3, 2 de 4 (32 toleran) y 11 de 8 min o mas (hasta 68 min), que siguen cerrando la posicion (`joel_ronda2.py`). Con barras de 2 o 5 min una barra faltante ya son 2 o 5 minutos: con 5 min cualquier barra faltante supera el umbral.

## Archivos que escribe

Carpeta (parametro): `C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\`

- `trades_EmaCross_{periodo}_{tf}.csv`, ejemplo `trades_EmaCross_9_1.csv`.
- `skipped_EmaCross_{periodo}_{tf}.csv`.

Se escriben al terminar la corrida y sobrescriben el anterior (parametro `Sobrescribir CSV existente`). Horas en Nueva York y son la hora de APERTURA de la barra; el tooltip del grafico de NT8 muestra el cierre (suma el timeframe). Los precios de entrada y salida son los del motor, sin slippage. Columnas extra al final de R14: `contracts`, `commission_included`, `flags`.

Motivos de salida: `STOP`, `OPPOSITE_CROSS`, `SESSION_END`, `EARLY_CLOSE`, y los de alarma `DATA_GAP` (antes `GAP_UNLISTED_EARLY_CLOSE`), `UNKNOWN_EXIT`, `OPEN_AT_END`. Flags: `ENTRY_GAP_BEYOND_STOP`, `ENTRY_BAR_STOP_NOT_FILLED`, `HELD_ACROSS_GAP`, `SHORT_GAP` (informativo, no cambia el resultado), `UNEXPECTED_ENTRY`. Cualquier fila con flag la revisa Vera antes de que Hugo la use.

Al final de cada corrida la ventana de salida de NinjaScript imprime contadores (operaciones, omitidas, cruces fuera de ventana, anomalias).

## Requisito a codigo (archivo `EmaCrossBacktest.cs`)

| Req | Donde |
|---|---|
| R4 EMA estandar sobre cierre | `OnStateChange` DataLoaded `EMA(EmaPeriod)`; `OnBarUpdate` (bloque de estado de lado) |
| R5 OnBarClose, estado, igualdad no cambia | `SetDefaults`; bloque de estado de lado |
| R6 calentamiento 200 | `OnBarUpdate`, `CurrentBar < WarmupBars` |
| R7 entradas desde 9:30 NY hasta `EntryEndTime` (13:30, variante 14:30), conversion de zona | `ToNY`, `OpenNY`, `EntryEndFor`, `nextInWindow` en `OnBarUpdate`; cruce contrario fuera de ventana: `TryEnter` devuelve false y solo cierra |
| R8 swing fuerza 3 estricto, k+3, ubicado en k | `UpdateSwings` |
| R8 stop valido, NO_VALID_STOP | `BuildStop`, `TryEnter` |
| R8 stop fijo al llenarse | `SetStopLoss` en `TryEnter` (enfoque administrado) |
| R9 distancia del stop | `WriteTrade` |
| R10 salidas stop / cruce / plano a `ForceFlatTime` (15:00 NY; medio dia 12:00) / EARLY_CLOSE | `OnBarUpdate` (`flatT`), `FlatTimeFor`, `ExitCurrent`, `ProcessFills` |
| R11 reversa | `TryEnter(..., reversal: true)` |
| R11b hueco y pesimismo | `ProcessFills` (flags de hueco y de barra de entrada) |
| R13 costos en un solo lugar, parametros | `WriteTrade`; propiedades al final |
| R14 columnas | encabezado en `Init`, fila en `WriteTrade` |
| R15 skipped | `LogSkipped` |
| R12 RandomEntry: semilla, 50/50, misma ventana y stop, salida por stop o plano a `ForceFlatTime` | `OnBarUpdate` (rama `else if (nextInWindow)`), `rng` en `Init`, `useEma` desactiva el cruce |

## Modo RandomEntry (tasa base, R12)

- Parametros: `Modo` = RandomEntry, `Semilla`, `Prob. de entrada por barra`. Esta ultima no tiene valor por defecto: con 0 la estrategia se desactiva y lo imprime. Se calibra por timeframe con el numero medio de operaciones de EMA 9 y EMA 20 (lo decide quien corra, no esta fijado aqui). `Periodo EMA` se ignora.
- Un sorteo por barra elegible (misma ventana de entradas: 9:30 NY hasta `EntryEndTime`, plano, pasadas 200 barras): entra si sale menor que la probabilidad; la direccion es 50/50. Misma regla de stop (incluye `NO_VALID_STOP` en skipped). Salida solo por stop o plano a `ForceFlatTime`. Misma semilla y mismos datos dan el mismo CSV.
- Archivos: uno por semilla, `trades_Random_{tf}_seed{n}.csv` y `skipped_Random_{tf}_seed{n}.csv` (decision de Joel: el optimizador corre iteraciones en paralelo y un archivo compartido se corromperia). Columnas `mode`=RandomEntry, `seed` lleno, `ema_period` vacio.
- Las 200 semillas se iteran con el optimizador del Analyzer sobre el parametro `Semilla` de 1 a 200, con todo lo demas fijo. Nunca se optimiza el periodo de la EMA.
- Limite conocido: la salida difiere de la de la EMA, asi que la comparacion es aproximada.

## Que revisar a mano (todo [SUPUESTO] sobre NT8, sin comprobar)

1. Fill del stop en la barra de entrada: si NT8 no lo llena en esa barra, la fila lleva `ENTRY_BAR_STOP_NOT_FILLED`. Si aparece una sola vez, el resultado seria optimista y la tarea se bloquea (plan, seccion 5).
2. Hueco: si la barra de entrada abre mas alla del stop, NT8 puede rechazar la orden stop; se espera que cierre la posicion y la fila lleva `ENTRY_GAP_BEYOND_STOP`. El precio de salida seria el de la apertura siguiente, no el de la entrada.
3. Reversa: `EnterShort`/`EnterLong` con posicion contraria abierta se espera que cierre y abra en la misma apertura (administrado). El codigo separa el cierre y la apertura aunque lleguen en una sola ejecucion.
4. La hora de barra de NT8 es el cierre de la barra y esta en la zona de la plataforma (`NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo`, si esa propiedad no existe da error al compilar; el parametro `Zona de la plataforma` permite fijarla a mano).
5. En historico con OnBarClose, las ejecuciones de la barra b llegan antes del `OnBarUpdate` de b.
6. MAE/MFE se calculan con maximo y minimo de las barras; en la barra de un stop solo cuenta el lado adverso (pesimista).
7. La zona se busca como `America/New_York` y, si no existe en Windows, `Eastern Standard Time`.
8. Segmento IS/OOS: se asigna por la fecha NY de la barra de entrada.

## Pruebas que quedan escritas para Vera

- Truncado: correr con fin en un dia D y con fin posterior; las operaciones hasta D deben ser identicas.
- Hora: un dia de invierno, uno de verano y los dos dias de cambio de hora, con el PC en una zona distinta de Nueva York: la primera barra elegible abre 09:30 NY.
- RandomEntry: misma semilla dos veces da CSV identicos; semillas distintas dan CSV distintos; el 50/50 de direccion en una corrida larga.
- Un medio dia de la lista por defecto: 2026-11-26 (cierre 13:00) sale `EARLY_CLOSE` en la apertura de las 12:00 NY y no hay entradas desde las 12:00; 2026-11-27 (cierre 13:15) igual pero a las 12:15 NY (no a las 12:00). Cualquier fila `DATA_GAP` en un dia de cierre anticipado delata una fecha que falta en la lista.
- Ventana: ninguna entrada abre antes de 09:30 ni en o despues de `EntryEndTime`; ninguna posicion pasa de las 15:00 NY (`SESSION_END`). Correr con 13:30 y con 14:30.
- Reversa fuera de ventana: un cruce contrario con la posicion abierta, con la barra siguiente abriendo en o despues de `EntryEndTime`, produce `OPPOSITE_CROSS` y ninguna operacion nueva.
- Entrada en la ultima barra de la ventana (abre justo antes de `EntryEndTime`) y la de las 13:30 exacta: la primera entra, la segunda no.
- Un hueco: un caso con `ENTRY_GAP_BEYOND_STOP` o un stop en una barra que abre pasado el nivel: el relleno debe ser la apertura.
- Barra de entrada: buscar filas con `ENTRY_BAR_STOP_NOT_FILLED`; deben ser cero.
- CA11: numero de operaciones y resultado bruto en puntos del CSV contra el Strategy Analyzer.
- Busqueda en el fuente de cifras de costo fijas: solo los valores por defecto de `TickSizeParam` (0.25) y `PointValueUSD` (2) y `SlippageTicks` (1), todos parametros editables.

## Cambios de la ronda 2 (revision de Vera, tarea 218, 2026-12-14)

1. **Bug 1, bloqueante, `EarlyCloseDays`:** el parametro `Medios dias` ya trae por defecto la cadena `yyyy-MM-dd=HH:mm;...` con los 66 dias y su hora REAL de cierre (51 a 13:00, 15 a 13:15); el plano sale a las 12:00 o a las 12:15 (cierre - 60 min, spec R10c). Se eligio dejarla como constante del .cs y no leer un archivo: es lo mas simple y no depende de rutas ni de permisos de lectura en NinjaScript. Son 1.121 caracteres, entra en el parametro. La propuesta de Vera (`vera_EarlyCloseDays_param_propuesta.txt`) ponia 13:00 en las 66; aqui los 15 de 13:15 llevan 13:15. Misma lista de fechas. Generada con `joel_ronda2.py` desde `early-close-days.csv`; copia de la cadena en `resultados/backtest-ema/joel_EarlyCloseDays_param.txt`. Se corrigio la frase "la lista empieza vacia".
2. **Bug 2, regla de hueco:** ver "Hueco de datos" arriba. Antes cualquier minuto sin vela cerraba la posicion (`GAP_UNLISTED_EARLY_CLOSE`); ahora solo si supera `MaxGapMinutes` (4) o cruza de dia NY (`DATA_GAP`). Con la lista de medios dias completa ese motivo ya no tiene que hacer de red de seguridad para medios dias.
3. **Bug 3, datos:** `export/MNQ_12-26_hasta-2026-12-11.csv` (copia congelada del export hasta la barra del 2026-12-11 17:00 inclusive, 2.670.682 filas de datos, igual a la cifra publicada). SHA-256 `646f9df7919141860a3659fda2e1d3c0b30f02b2ca8da73c2af177713b2256f9`, anotado en `export/MNQ_12-26_hasta-2026-12-11.sha256`. `export/MNQ_12-26.csv` sigue creciendo (el indicador sigue activo en el grafico de DAVID): no usarlo para reproducir cifras. Cifras de redaccion: el perfil publicado tiene 1.662 dias; los 1.674 de Vera son 1.662 mas 12 dias de roll con contrato delgado que ella no aparto (recontado, detalle en `volumen-por-hora.md`). "Siempre 09:31" se cambio por lo medido: el pico del volumen medio cae en 09:31 en los 16 grupos ano x regimen; dia a dia no siempre.
4. Para CA5 y CA6 (Vera): con la lista cargada, el 2026-11-26 debe salir `EARLY_CLOSE` a las 12:00 NY y el 2026-11-27 a las 12:15 NY; ninguna fila `DATA_GAP` en esos dias.

Verificado con codigo (Python, no con NinjaTrader): la constante del .cs es identica caracter por caracter a la generada desde el CSV (1.121 caracteres, 66 entradas; 51 con plano 12:00, 15 con plano 12:15; 57 en el rango de prueba); el port literal de la regla de hueco da: 1 min -> no corta, marca `SHORT_GAP` (2020-03-09 09:33->09:35); 4 min -> igual; 13 y 68 min -> `DATA_GAP`; cambio de dia -> `DATA_GAP`; el port de `FlatTimeFor` da plano 12:00 el 2026-11-26 y 12:15 el 2026-11-27.

NO probado: compilacion en NinjaTrader 8 (no se compilo; revision a mano de sintaxis: constante `const string` concatenada, propiedad `MaxGapMinutes` con `[Range]`), comportamiento de la propiedad nueva en el cuadro de parametros, el mismo corte en 2 y 5 min (solo se midieron huecos en 1 min), CA5 y CA6 completos, cualquier corrida del Analyzer.
