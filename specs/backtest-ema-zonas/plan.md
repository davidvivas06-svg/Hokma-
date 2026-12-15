# Plan: Backtest del patron de zona + EMA en MNQ (Etapa 2)

**Fecha:** 2026-12-14 | **Autor:** Diego | **Spec:** `specs/backtest-ema-zonas/spec.md` | **Proyecto Hokma:** 3

## 1. Plataforma y enfoque (ADR-lite: Python propio, no NinjaScript)

**Decision:** el detector de zonas, la maquina de estados del patron y el backtester se escriben en **Python** (pandas/numpy) sobre la serie de 1 min de NinjaTrader ya exportada. El NinjaScript de la etapa 1 (`EmaCrossBacktest.cs`) no se amplia.

| Opcion | A favor | En contra |
|---|---|---|
| Ampliar NinjaScript y correr en Strategy Analyzer | Mismo motor que usara DAVID en vivo; ya hay codigo aprobado por Vera | El Strategy Analyzer no ve zonas externas: habria que calcular seis fuentes de zona, toques, volumen normal por franja y vida de zona dentro de NinjaScript con 3 series de barras; sin NT8 en este entorno no se puede compilar ni probar (el codigo de la etapa 1 sigue sin compilar); iterar una definicion de zona exige recompilar; el bootstrap por dias, la tasa base por evento y el embudo no existen en NT8 |
| **Python propio (elegida)** | Los mismos eventos de zona alimentan los 6 combos (una tabla `eventos_zona.csv`); se calculan toques, volumen normal relativo, swings de 60 min y 4 h y semana previa con pandas; bootstrap, 200 semillas y embudo en el mismo codigo; se puede probar aqui; ya existe `vera_sim.py` validado contra el codigo de la etapa 1 (8.182 operaciones en 1 min) | No es el motor de NT8: puede haber diferencias de relleno. Mitigacion: prueba de regresion con la etapa 1 (CA4) y gestion en 1 min para quitar el sesgo del orden dentro de la barra (R21) |
| Datos externos de zonas (lista de DAVID) | Es su metodo real | DAVID no entrega listas (2026-12-14); pocos dias; sesgo de memoria. Queda como validacion opcional posterior |

**Reversibilidad:** total. Son archivos nuevos y codigo nuevo; no hay cambio de plataforma de operacion ni de datos del fondo. No requiere aprobacion del dueno; se deja una `decision_propose` informativa por si DAVID quiere vetar la plataforma.

**Limite que se declara en el reporte:** el backtester es Python; si algun dia se lleva el patron a NinjaTrader en vivo, hay que reescribirlo y re-validar contra estos CSV.

## 2. Componentes (todos en `projects/ema-9/codigo/zonas/`, Python)

| Componente | Responsabilidad | Reutiliza |
|---|---|---|
| `cargador` | Lee la copia congelada hasta 2026-12-11, arma 2 y 5 min con cierre alineado al NY (y 30, 60 y 240 min para zonas), calendario de sesiones, excluidos, medios dias, rolls, split | `mnq_carga.py`, `vera_sim.py` (`load`, `early_days`), `split.json`, CSV de la etapa 1 |
| `indicadores` | EMA estandar sobre cierre, ATR, swing fuerza 3 estricto con confirmacion `k+3`, volumen normal por franja con 20 sesiones previas | `vera_sim.py` (`ema_series`, `swings_spec`) |
| `zonas_nivel` | Fuentes PD, PW, ON, S60, S4H: niveles, franja de +/- 5 puntos, nacimiento, vida | nuevo |
| `zonas_acum` | Fuente ACUM: base, salida con volumen, franja, rota, dedupe | forma de `zonas_demanda.py` |
| `toques_eventos` | Lado por llegada, contador de toques, eventos, estado rota/recuperada, union sin duplicados | nuevo |
| `patron` | Maquina de estados por (T, N) con embudo | nuevo |
| `motor` | Entrada, stop por swing, salida (P o V2), costos, CSV de trades y skipped, gestion en 1 min, modo `gestion_en_TF` para regresion | `vera_sim.run` (logica de salida de la etapa 1) |
| `baseline` | Tasa base B1 (direccion de la zona, momento al azar) y B2 (direccion al azar), 200 semillas | nuevo (la R12 de la etapa 1 era en NT8) |
| `metricas` | Las metricas de R25, rachas esperables (R26), bootstrap por dias (R28), tablas por fuente (R25a) | nuevo (Hugo) |

## 3. Datos: lo que se crea (inventario en la spec, seccion 2)

Carpeta nueva `projects/ema-9/resultados/backtest-ema-zonas/`:
- `parametros_zonas_patron.json` (valores de la spec, fecha, SHA256).
- `zonas_B.csv`, `eventos_zona.csv`, `zonas_B_resumen.md` (compuerta), `cuadro_zonas_YYYY-MM-DD.md` (formato de DAVID).
- `trades_{P|V1|V2|V3}_{ema}_{tf}.csv` y por fuente `trades_P_{fuente}_{ema}_{tf}.csv`, `skipped_*.csv`, `embudo_*.csv`, `baseline_*.csv`.
- `metricas.csv` y `reporte-zonas-patron.md` (Hugo).
- Opcional posterior: `zonas_david.csv`, `cobertura_A_vs_B.csv`.

No se modifica nada de la etapa 1 ni se crean tablas en la base de Hokma. Los CSV de 1 min se leen de solo lectura.

## 4. Matriz de corridas

| Corrida | Zonas | Salida | EntryEnd | Combinaciones |
|---|---|---|---|---|
| **P** (decide) | Conjunto de decision (union de 6 fuentes) | Etapa 1 | 13:30 | 6 (EMA 9/20 x 1/2/5) |
| P por fuente | PD, PW, ON, S60, S4H, ACUM por separado | Etapa 1 | 13:30 | 6 x 6 fuentes |
| V1 | Conjunto de decision | Etapa 1 | 14:30 | 6 |
| V2 | Conjunto de decision | Por multiplos de R | 13:30 | 6 |
| V3 | ACUM en 60 min (resto igual) | Etapa 1 | 13:30 | 6 |
| Baseline | B1 y B2 por combinacion | Igual a P | 13:30 | 200 semillas x 6 x 2 |
| A (opcional) | Lista de DAVID | Etapa 1 | 13:30 | 6, sin inferencia |

Cada una con IS y OOS por fecha de llegada. Las tablas por fuente no se suman. Solo P (conjunto de decision) contesta las preguntas.

## 5. Riesgos y controles

| Riesgo | Control |
|---|---|
| Mirada al futuro en zonas (ON, swings, volumen normal, ACUM) | Truncado en 3 cortes (CA2) con control negativo; ON se fija a las 9:30; swing confirmado en `k+3`; volumen normal con 20 sesiones previas (CA10) |
| Sobreajuste (14 parametros nuevos, 6 fuentes) | `parametros_zonas_patron.json` con hash antes de correr (CA1); ninguna variante elige; regla de decision de R28; fuentes descriptivas |
| Muestra chica en OOS y 5 min | Compuerta R10 con solo conteos; rotulo "muestra insuficiente"; no se aflojan filtros para llegar a 100 |
| Python distinto de NT8 | Regresion contra la etapa 1 (CA4); gestion en 1 min; declarado en el reporte |
| Sesgo del orden dentro de la barra contra 5 min | Gestion de stops en 1 min en los tres timeframes (R21, CA16) |
| Cambio de regimen de volumen y de nivel del indice | Volumen relativo por franja; embudo por ano; franja en puntos se reporta por ano |
| Roll | Zona descartada en el roll siguiente (R5); 12 sesiones de roll delgado excluidas |
| Zona por regla distinta de la de DAVID | Limite declarado (R33); la fuente A es validacion opcional |
| Tareas de la etapa 1 aun abiertas (219, 220, 221) | No se tocan; esta etapa no depende de ellas. El backtester nuevo usa `vera_sim.py` como regresion, no los CSV de 219 |

## 6. Tareas (maquina, no personas-dia)

Estimacion de agente asumiendo que Joel reutiliza `vera_sim.py` y el cargador. Los ids de la base se anotan en la columna Tarea al crearlas.

| Tarea | Agente | Revisa | Depende de | Estimacion |
|---|---|---|---|---|
| T1 Base compartida: cargador 1/2/5/30/60/240, calendario, EMA, ATR, swing, volumen normal, `parametros_zonas_patron.json` en borrador | Joel | Vera (T6) | etapa 1 hecha | 90-120 min |
| T2 Zonas y eventos: seis fuentes, toques, llegadas, rota/recuperada, union, `zonas_B_resumen.md`, cuadro de zonas | Joel | Vera (T5) | T1 | 180-240 min |
| T3 Compuerta de factibilidad (solo conteos) y congelado de parametros | Diego | n/a | T2 | 20-30 min |
| T4 Revision de Vera de zonas y eventos (CA2 parcial, CA10, CA13, CA14) | Vera | n/a | T2 | 90-120 min |
| T5 Patron: maquina de estados 1/2/5 x EMA 9/20, embudo | Joel | Vera (T7) | T3, T4 | 180-240 min |
| T6 Motor de operaciones: stop por swing, salidas P y V2, costos, CSV, modo `gestion_en_TF`, regresion con etapa 1, baseline B1/B2 | Joel | Vera (T7) | T1 [P con T2] | 150-210 min |
| T7 Revision de Vera de patron y motor (CA2 a CA8, CA16) | Vera | n/a | T5, T6 | 150-210 min |
| T8 Corridas P, por fuente, V1, V2, V3 y baseline; entrega CSV | Joel | Vera (cruce de conteos) | T7 | 45-90 min |
| T9 Metricas, bootstrap, rachas y reporte | Hugo | Diego (T10) | T8 | 150-210 min |
| T10 Validacion de entrega contra la spec | Diego | n/a | T9 | 30-45 min |
| T11 (opcional, posterior) Validacion con zonas de DAVID (R32) | Joel | Vera | solo si DAVID entrega la lista y T8 hecha | 60-90 min |

Total sin T11: 1.095 a 1.515 minutos, es decir 18 a 25 horas de maquina. Camino critico T1, T2, T3, T5, T7, T8, T9, T10: 13 a 19 horas. T4 corre en paralelo con el inicio de T6; T6 corre en paralelo con T2. No hay espera de NinjaTrader.

Orden: T1; luego T2 y T6 en paralelo; T3 y T4 tras T2; T5 tras T3 y T4; T7 tras T5 y T6; T8; T9; T10.

Nota de proceso: el sistema de tareas no permite fijar `requires_review` al crear; la revision esta modelada con las tareas de Vera (T4, T7). Joel no cierra T8 sin T7 aprobada.

## 7. Bloqueos conocidos antes de empezar

- Ninguno depende de DAVID. Los pendientes de la spec seccion 13 (franja, entrada exacta, toques, agotamiento, comision y hora final, vida y marco) tienen un valor [SUPUESTO] y se corren con el. Si DAVID cambia uno antes de que T3 congele `parametros_zonas_patron.json`, se cambia gratis; despues invalida las corridas (R2).
- T3 es la unica compuerta humana: si los eventos principales del conjunto de decision en IS quedan bajo 300, Diego lo comunica a DAVID antes de seguir.
- Hugo debe estar activo para T9; si no, Diego pide a Hokma reasignar.

## 8. Etapas siguientes (no ahora)

Sesgo semanal/diario como filtro (choque 11), ventana de noticias, filtro de recorrido, entrada sin esperar el cierre (Yose), zonas por cuerpo (Erixon) y la lista real de DAVID como validacion. Cada una con su propia spec; no se mezclan con los resultados de esta.
