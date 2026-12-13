# Plan: Backtest EMA 9 contra EMA 20 en NQ (Etapa 1)

**Fecha:** 2026-12-13 | **Autor:** Diego | **Spec:** `specs/backtest-ema/spec.md` | **Proyecto Hokma:** 3

## 1. Plataforma y enfoque

- NinjaTrader 8, estrategia NinjaScript (C#), corridas en Strategy Analyzer sobre barras de 1, 2 y 5 minutos de MNQ continuo (cambio de NQ a MNQ confirmado por DAVID el 2026-12-13; ver spec seccion 3). Sin replay de ticks. La historia de 1 minuto ya esta en el PC de DAVID desde 2019-05; 2 y 5 minutos las construye NinjaTrader.
- Una sola estrategia, `EmaCrossBacktest`, con dos modos: `EmaCross` (parametro `EmaPeriod` 9 o 20) y `RandomEntry` (tasa base). Comparten el mismo codigo de sesion, swing, stop, costos y CSV, para que la unica diferencia entre EMA 9 y EMA 20 sea el periodo.
- La estrategia escribe un CSV por corrida. Las metricas las calcula Hugo desde los CSV (no desde la pantalla del Strategy Analyzer), y Vera cruza numero de operaciones y resultado bruto contra el Strategy Analyzer (CA11).
- Un solo recorrido por corrida sobre todo el rango real: el segmento IS/OOS se etiqueta por fecha leyendo `split.json`. No se reinicia ningun estado en el corte.

## 2. Componentes

| Componente | Responsabilidad | Notas |
|---|---|---|
| Auditoria de datos (tarea 215) | Rango real, huecos, rolls, proveedor y merge policy por timeframe; escribe `data-range.csv` y `split.json` | Corre antes que todo. Necesita NinjaTrader abierto con proveedor conectado |
| Reloj de sesion | Convierte la hora de la barra a America/New_York y decide ventana 9:30-15:55, fin de sesion y medios dias | No asumir zona del PC. Probar con PC en zona distinta |
| EMA y estado de cruce | EMA estandar NT8 sobre cierre; estado encima/debajo; cruce | Igualdad no cambia el estado |
| Detector de swing | Fuerza 3, empate no es swing, confirmado en `k+3`, ubicado en `k` | Mantiene el ultimo swing low y el ultimo swing high confirmados |
| Gestor de orden | Entrada a mercado en la apertura siguiente; stop fijo al llenarse; salida por cruce contrario con reversa; salida de sesion | La orden stop debe quedar viva desde el primer momento tras el llenado |
| Costos | `SlippageTicks`, `CommissionPerSideUSD` | Un solo punto de aplicacion; sin cifras en el codigo |
| Registrador | `trades_*.csv`, `skipped_*.csv` | Columnas de R14 y R15 |
| Modo RandomEntry | Semilla, probabilidad por barra, misma regla de stop | 200 semillas por timeframe con el optimizador de NT8 (solo iterar semillas) |

## 3. Datos: lo que se crea

Carpeta nueva `C:\Users\DAVID VIVAS\Hokma\projects\ema-9\resultados\backtest-ema\` (el proyecto 3 estaba vacio; ver inventario en la spec, seccion 2). Contiene:

- `data-range.csv`: una fila por timeframe.
- `split.json`: fechas IS/OOS por timeframe, fijadas antes de correr.
- `trades_EmaCross_{9|20}_{1|2|5}.csv`, `trades_Random_{1|2|5}_seed{n}.csv` (o un CSV por timeframe con columna de semilla, a decidir por Joel y documentar), `skipped_*.csv`.
- `metricas.csv` y `reporte-ema9-vs-ema20.md` (Hugo).

No se reutiliza ni se modifica ningun dato existente. No se crean tablas en la base de Hokma. No hace falta ADR: todo es reversible (archivos nuevos, sin cambios de plataforma ni de datos del fondo).

## 4. Matriz de corridas

| Corrida | EMA | Timeframes | Cuenta |
|---|---|---|---|
| Principal | 9 y 20 | 1, 2, 5 min | 6 |
| Baseline | ninguna (aleatorio) | 1, 2, 5 min | 3 x 200 semillas |

Cada corrida sale partida en IS y OOS: 12 combinaciones de reporte con datos. Los rangos reales pueden diferir por timeframe.

## 5. Riesgos y como se controlan

| Riesgo | Control |
|---|---|
| Mirada al futuro en el swing | Confirmacion en `k+3`; prueba de truncado (CA4) |
| Hora equivocada por zona del PC o cambio de hora | Conversion explicita a Nueva York; prueba de invierno, verano y dias de cambio (CA5) |
| Orden dentro de la barra desconocido | Convencion pesimista; Joel documenta lo que hace NT8 con un stop enviado al llenarse; Vera lo verifica (CA6). Si NT8 no la cumple, Joel bloquea y se decide con DAVID: no se acepta un resultado optimista |
| Roll del contrato continuo | Registrar el merge policy real; la salida de las 15:55 evita cruzar rolls; fechas de roll en `data-range.csv` |
| Datos de menos de 100 operaciones | Rotulo "muestra insuficiente"; no se rellena con otra fuente |
| Doble conteo de costos | Un solo punto de aplicacion; cruce con el Strategy Analyzer (CA11) |
| Sesgo de elegir el corte despues de ver resultados | `split.json` fijo antes de correr y Vera lo comprueba por fecha de archivo (CA1) |
| Muchas omitidas por stop invalido | Se cuentan y se reportan; no se cambia la regla en la etapa 1 |
| NinjaTrader requiere PC de DAVID | La tarea 215 se bloquea con `needs_input` si Joel no tiene acceso a la interfaz |

## 6. Tareas (maquina, no personas-dia)

Estimacion de agente asumiendo que Joel reutiliza el fondo y no hay NinjaScript previo (no existe ninguno).

| ID | Tarea | Agente | Revisa | Depende de | Estimacion |
|---|---|---|---|---|---|
| 215 | Auditoria de datos y split 70/30 | Joel | Vera (en 218) | ninguna | 40-60 min + 0.5-2 h de descarga |
| 216 | Estrategia `EmaCrossBacktest` (modo EmaCross, stop, sesion, costos, CSV) | Joel | Vera (en 218) | ninguna [P con 215] | 150-210 min |
| 217 | Modo `RandomEntry` | Joel | Vera (en 218) | 216 | 45-60 min |
| 218 | Revision de Vera contra la spec | Vera | n/a | 215, 216, 217 | 90-120 min |
| 219 | Corridas: 6 principales + baseline | Joel | Vera (cruce CA11) | 218 | 30-45 min + 1-3 h de computo de NT8 |
| 220 | Metricas y reporte | Hugo (cuando este activo) | Diego (en 221) | 219 | 60-90 min |
| 221 | Validacion de entrega contra la spec | Diego | n/a | 220 | 20-30 min |

Total: aproximadamente 7 a 11 horas de maquina, de las cuales 1.5 a 5 horas son espera de NinjaTrader. Las estimaciones de espera dependen del proveedor y del hardware de DAVID; son orden de magnitud, no medida.

Orden: 215 y 216 en paralelo; 217 tras 216; 218 tras las tres; 219 tras 218; 220 tras 219; 221 tras 220.

Nota de proceso: el sistema de tareas no permite fijar `requires_review` al crear la tarea; la revision esta modelada como la tarea 218 (Vera). Joel no cierra 219 sin que 218 este aprobada.

## 7. Bloqueos conocidos antes de empezar

- 215 necesita el proveedor de datos conectado en NinjaTrader (pendiente 2 de DAVID).
- Las corridas netas de comision esperan la cifra de DAVID (pendiente 1); sin ella el reporte sale con bruto y neto de slippage, rotulado.
- Hugo no esta activo hoy: 220 espera su activacion. Si DAVID prefiere no esperar, Diego puede reasignar 220 a otro agente previa autorizacion de Hokma.

## 8. Etapas siguientes (no ahora)

Etapa 2: zonas de oferta y demanda con 0 a 2 toques. Etapa 3: scalper de rango 100 con Smooth Trend 12-12. Ambas necesitan su propia spec y no se mezclan con los resultados de la etapa 1.
