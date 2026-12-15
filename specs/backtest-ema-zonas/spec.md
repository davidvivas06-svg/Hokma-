# Spec: Backtest del patron de zona + EMA en MNQ (Etapa 2): 1, 2 o 5 minutos, EMA 9 o EMA 20

**Fecha:** 2026-12-14 | **Estado:** Listo para Joel (ajuste de DAVID 2026-12-14: las zonas las saca Hokma con codigo; DAVID no entrega listas) | **Autor:** Diego
**Proyecto Hokma:** 3 (Ema-9) | **Plataforma:** Python propio (justificacion en `plan.md`, seccion 1) | **Etapa anterior:** `specs/backtest-ema/spec.md`

> Esta spec dice QUE se prueba y POR QUE. El COMO esta en `plan.md`. Lo de la seccion 3 lo decidio DAVID y no se reabre. Todo lo que no vino de DAVID va marcado [SUPUESTO] y DAVID puede cambiarlo antes de que se corra nada. Nada de lo que sigue esta probado.

## 1. Problema

DAVID opera a mano cada manana el mismo patron en MNQ: espera que el precio llegue a una zona que el dibuja; el precio muestra agotamiento; acumula dentro de la zona; cruza la EMA; la retestea; y toma la direccion esperada. Hoy no sabe con datos:

1. Si conviene esperar la entrada del patron en 1, 2 o 5 minutos.
2. Si la EMA del patron debe ser la 9 (Polanco) o la 20 (Yose).
3. Cuantas perdidas seguidas son normales y con que frecuencia el patron llega a completarse. Los dias en que no se completa son parte de la estadistica, no se descartan.

La etapa 1 (EMA sola, sin zonas) mide el cruce como senal. No contesta esto porque no tiene zonas, ni agotamiento, ni acumulacion, ni retesteo. Esta etapa agrega solo lo que falta: la zona y la maquina de estados del patron. La comparacion se hace sobre los MISMOS eventos de zona en los tres timeframes.

**Las zonas las saca el codigo, no DAVID** (ajuste del 2026-12-14). Soportes y resistencias salen de reglas objetivas y fijas de antemano, de seis fuentes que se listan y se miden por separado: maximo y minimo del dia previo, de la semana previa y de la sesion nocturna; swings confirmados de 60 min y de 4 h; y zonas de acumulacion con salida de volumen fuerte (el cuadro de zonas que a DAVID le gusta). **La zona es una aproximacion** a lo que DAVID dibuja con criterio: el resultado describe "el patron en estas zonas por regla", no su metodo manual. **El patron en 1, 2 y 5 min se mide sobre los MISMOS eventos de zona** (una sola tabla de eventos para los tres timeframes). La lista real de DAVID (fuente A) queda como validacion opcional posterior con pocas zonas.

Por que ahora: DAVID quiere una respuesta clara para decidir en que grafico esperar su entrada. Que no debe romperse: nada operativo; no hay dinero real ni cuentas. Falla = un resultado que parezca decir algo y no lo diga (sobreajuste, muestra chica, zonas que no son las suyas).

## 2. Inventario (que existe y que se reutiliza)

| Lugar | Que hay | Decision |
|---|---|---|
| `specs/backtest-ema/spec.md` y `plan.md` | Etapa 1: reglas de EMA, stop por swing fuerza 3, sesion, medios dias, costos, CSV de trades, tasa base aleatoria | Se reutilizan sus reglas R4 a R11b, R13 a R15 sin cambio. Esta spec solo agrega zonas y patron |
| `projects/ema-9/codigo/EmaCrossBacktest.cs` y `LEEME.md` | NinjaScript aprobado por Vera (ronda 2), no corrido en NT8 | NO se toca. No sirve para zonas (ver `plan.md` 1). Queda como referencia de reglas |
| `projects/ema-9/codigo/vera_sim.py` | Simulador independiente de la regla de la etapa 1 en Python (swing por fuerza bruta, truncado, medios dias). Dio 8.182 operaciones en 1 min que coinciden con la logica del codigo | Base del backtester nuevo (cargador, EMA, swing, sesion). Su resultado es la prueba de regresion (CA4) |
| `projects/ema-9/codigo/mnq_carga.py` y `mnq_*.py` | Cargador y auditoria de datos (tarea 215) | Se reutiliza el cargador; no se reescribe |
| `projects/ema-9/resultados/backtest-ema/`: `data-range.csv`, `split.json`, `early-close-days.csv`, `sesiones-excluidas.csv`, `roll-fechas.csv`, `volumen-por-hora.md`, `hallazgos-datos-mnq.md` | Rango, split 70/30 (oos_start 2024-11-25; IS 1.212 sesiones, OOS 519; inicio utilizable 2020-03-02), 66 medios dias, rolls, huecos, perfil de volumen | Se usan tal cual. No se crean otros calendarios ni otro split |
| `export/MNQ_12-26_hasta-2026-12-11.csv` | Serie 1 min con `ny_time_close;open;high;low;close;volume`. HAY volumen | Fuente unica. Copia congelada hasta 2026-12-11. 2 y 5 min se arman desde esta serie (como la etapa 1) |
| `Estrategia Polanco/Estrategia Polanco.md` secciones 3, 4, 5, 10 a 16 | Reglas y choques de los mentores | Contexto. Los choques que tocan esta spec estan en la seccion 4 |
| `projects/estrategia-ema9-ruptura-fallida-mnq/reglas.md` C1 a C6 | Borrador de zonas por pivotes de 60 min con tolerancia en puntos fijos, acumulacion de 3 velas en 15 min, sesgo por EMA semanal | Se reutiliza SOLO la idea de acumulacion = N velas consecutivas con rango acotado (C3) y la regla de que el sesgo no se mezcla con la zona. NO se reutilizan: zonas por pivote de 60 min (no usan volumen), tolerancia en puntos fijos (no escala entre 2020 y 2026), sesgo semanal (no es el patron de DAVID) |
| `Cursos nuevos/Macro/zonas_demanda.py` y `zonas_barrido.py` (+ `resultados-*.md`) | Zonas de demanda (base 3-8 barras con rango en ATR y vela de impulso) y barrido-recuperacion en velas DIARIAS y SEMANALES de NQ, sin volumen, sin costos. Resultados con n de 10 a 82 y sin ventaja clara | Se reutiliza la forma de la definicion (base de N barras acotada en ATR + salida con desplazamiento en ATR) para la fuente de acumulacion. Se cambia a barras de 30 min, se agrega volumen y toques. Sus resultados NO se citan como evidencia: otro marco, otra muestra, sin costos |
| `projects/ema-9/resultados/backtest-ema/` barras de 1 min con `volume` y `roll-fechas.csv` | Con ellas se calculan maximos y minimos de dia, semana y noche, swings de 60 min y 4 h, y el volumen normal | Se arman todas las fuentes de zona desde la misma serie; no se importa ninguna otra |
| Memoria de DAVID: `cuadro-de-zonas-marcar-compra-o-venta`, `nasdaq-manipula-las-zonas`, `sin-primeros-10-minutos-yose`, `reglas-david-backtest-y-reportes` | Formato fijo del cuadro de zonas, nota fija del barrido, EMA 9 contra 20, stop por estructura, toques | Se aplican en el reporte (R30, R31). La entrada de los 10 minutos de Yose NO se usa ni se menciona |
| Tareas del proyecto 3 | 215 a 220 hechas o abiertas de la etapa 1; 219 (corridas), 220 (reporte) y 221 (validacion) siguen en `todo` | No se tocan. Esta etapa tiene tareas propias. Las corridas de la etapa 1 pueden seguir su camino |

**Datos nuevos que crea esta spec** (nada de lo anterior los cubre): `parametros_zonas_patron.json`, `zonas_B.csv`, `eventos_zona.csv`, `zonas_david.csv` (solo si DAVID la entrega, opcional), `trades_*`, `skipped_*`, `embudo_*.csv`, `cobertura_A_vs_B.csv`, `metricas.csv`, reporte. Carpeta nueva: `projects/ema-9/resultados/backtest-ema-zonas/`. No se crean tablas en la base de Hokma. No se modifica ningun archivo de la etapa 1.

## 3. Decisiones de DAVID (cerradas, no reabrir)

1. Instrumento **MNQ** siempre. Datos solo de NinjaTrader, sin Yahoo. 1 punto = 2 USD, tick 0.25.
2. Entradas desde **9:30 NY** hasta `EntryEndTime` (**13:30** base, variante **14:30**). Todo plano a las **15:00 NY**. Medios dias: plano una hora antes del cierre real (12:00 si cierra 13:00; 12:15 si cierra 13:15, lista en `early-close-days.csv`). [Nota: la revision de Vera de la etapa 1 propuso 12:00 para los 15 dias de 13:15; aqui manda la regla de DAVID, una hora antes del cierre real.]
3. **Stop por estructura**: ultimo swing confirmado, fuerza 3 (definicion exacta R8 de la etapa 1). Se compara contra los 25 a 70 puntos de Polanco; no es filtro.
4. **Zonas por toques**: cero toques es lo mejor, maximo 2; el tercer toque solo se mide aparte.
5. **Costos como parametros**: slippage 1 tick por lado por defecto; comision en blanco hasta que DAVID la de (se aplica despues, 1 contrato). Sin comision las columnas quedan vacias y el reporte lo rotula.
6. **Nada se optimiza.** Parametros fijados y congelados antes de ver resultados.
7. **Split 70/30 por fecha** de la etapa 1 (`split.json`, oos_start 2024-11-25, serie utilizable desde 2020-03-02). Se reporta IS y OOS por separado.
8. **Muestra minima 100 operaciones**; menos = "muestra insuficiente".
9. Nunca "probado", "demostrado" ni promesa de rendimiento: "en esta muestra, con estos costos".
10. Los dias en que el patron no se da son parte de la estadistica (R24).

## 4. Choques de mentores que afectan a esta spec

Fuente: `Estrategia Polanco.md`, seccion 15 (tabla) y listas de choques de las secciones 10 a 14. Los que no aparecen aqui no afectan esta etapa.

| # | Choque | Como lo resuelve esta spec |
|---|---|---|
| 1 | Indicador: EMA 9 (Polanco), EMA 20 (Yose, y Erixon para el patron fino en 2m/5m), sin indicador (Erixon en zonas) | Es la pregunta de DAVID: se prueban las dos. "Sin indicador" queda fuera: DAVID ya fijo que el patron pasa por la EMA |
| 3 | Que es una zona: rango de acumulacion con salida fuerte (Polanco, DAVID) contra cuerpo/mecha (Erixon) | [SUPUESTO] No se elige: cada definicion es una fuente medida por separado. Acumulacion con salida de volumen (DAVID, Polanco) = fuente ACUM; niveles y swings = fuentes PD, PW, ON, S60, S4H. Zonas por cuerpo (Erixon) fuera de alcance |
| 4 | Marco de las zonas: 4h/1h/30m (Polanco), 1h minimo (Erixon), 120/240 (Yose) | Swings en 60 min y 4 h (fuentes S60, S4H: coinciden Polanco y Erixon). Acumulacion detectada en barras de **30 min** (Polanco); variante V3: 60 min. 120 y 240 fuera. Maximo y minimo del dia previo, semana previa y noche: Polanco (seccion 3) |
| 5 | Rompimiento: cierre con cuerpo en el marco de la zona (Erixon) contra EMA 9 en 15/30m (Polanco) | La zona se da por rota con un cierre de barra de 30 min mas alla del borde lejano (criterio Erixon, mismo marco de la zona). El cruce de EMA es el del timeframe del patron |
| 6 | Toques: 0 o 1 (Polanco), 2 (Erixon), 2.o y 3.o (Yose) | Decidido por DAVID (3.4). Se reporta por numero de llegada 1, 2 y 3 por separado, nunca mezclado (R14) |
| 7 | Stop 25-70 contra estructura sin tope | Decidido por DAVID (3.3): estructura, sin tope, reparto <25 / 25-70 / >70 en el reporte |
| 8 | Break even: EMA 9 (Polanco) contra multiplos (Erixon, Yose) | Salida base = la de la etapa 1. Gestion por multiplos de R como variante declarada V2, corrida aparte (R20) |
| 11 | Contratendencia: Polanco solo a favor del sesgo; Yose permite contra | Esta etapa NO filtra por sesgo (DAVID no lo pidio). Se registra una columna descriptiva `sesgo_diario` (R15). No se prueba como filtro |
| 2 de Yose | Confirmacion: Yose entra sin esperar el cierre; Polanco y Erixon esperan cierre | Todo se evalua con barras cerradas (como R5 de la etapa 1). "Sin esperar cierre" queda fuera |
| 3 de Yose | Polanco: 2m solo vale si 15/30m la respaldan | Es justo lo que se mide (1, 2, 5 min). El respaldo de 15/30m NO se agrega |

**No se aplican en esta etapa** (afectan a la estrategia real, no al patron probado): ventana de noticias de Polanco (choque 10), filtro de recorrido de 300 puntos (12), filtro de vela semanal (15), contratendencia con posicion pequena, sumar o promediar (14). Si DAVID los quiere, son etapas siguientes.

## 5. Fuera de alcance

- NinjaScript, simulador, cuentas reales, otros instrumentos (NQ, ES), Yahoo o datos sinteticos.
- Optimizar cualquier parametro (EMA, swing, umbrales de zona, ventanas). Variantes: solo las declaradas en R6.
- Take profit fijo, trailing por EMA, sumar contratos, promediar, mas de 1 contrato, perdida diaria maxima, maximo de operaciones por dia.
- Sesgo semanal/diario como filtro, COT (va en otro reporte), noticias, estacionalidad.
- Zonas de 120/240, zonas por cuerpo (Erixon), maximos y minimos de Asia y Londres por separado (la fuente ON usa la sesion nocturna completa), extensiones 38/61/100 del dia anterior (Yose), niveles redondos (Fabricio).
- Que DAVID entregue o corrija zonas en esta etapa. Su lista (fuente A) es validacion opcional posterior.
- La entrada de los primeros 10 minutos de Yose.
- Entrada sin esperar el cierre de la vela (Yose).
- Replay de ticks. Reglas de entrada distintas de la definida en R19.

## 6. Parametros fijados (congelar en `parametros_zonas_patron.json` antes de correr el patron)

Valores marcados [SUPUESTO] son propuestas de Diego fijadas ANTES de ver resultados. Ningun valor se cambia despues de la primera corrida del patron (R2). La unica revision permitida: ver R10 (compuerta de factibilidad, solo por conteo de zonas, no por resultados).

**Zonas: franja y fuentes de nivel (PD, PW, ON, S60, S4H)**
| Parametro | Valor | Nota |
|---|---|---|
| `ZN_BAND_PTS` | 5 | Franja de un nivel = nivel +/- 5 puntos (10 de ancho). [SUPUESTO] Parametro en puntos, como pidio DAVID; no se optimiza. Riesgo de escala 2020 a 2026: se reporta el embudo por ano |
| `PD` | Maximo y minimo de la sesion regular (9:30 a 16:00 NY) de la sesion utilizable anterior | Vigente solo el dia D. Dos niveles por dia |
| `PW` | Maximo y minimo de las sesiones regulares de la semana calendario anterior (lunes a viernes) | Vigente las sesiones de la semana en curso |
| `ON` | Maximo y minimo de la sesion nocturna: de las 18:01 NY del dia anterior (domingo 18:01 si es lunes) a las 9:30 NY del dia D | Se fija a las 9:30 y no se actualiza (sin mirada al futuro). Vigente el dia D |
| `S60` | Swing high y swing low confirmados de barras de 60 min, fuerza 3, estricto, confirmado al cierre de la barra `k+3` | Barras de 60 min alineadas al reloj NY. Vida 10 sesiones |
| `S4H` | Idem con barras de 4 h, alineadas a la apertura de sesion de las 18:00 NY (18:00, 22:00, 02:00, 06:00, 10:00, 14:00) | [SUPUESTO] alineacion. Vida 20 sesiones |
| Lado del nivel | Soporte (`COMPRAS`) si el precio llega desde arriba; resistencia (`VENTAS`) si llega desde abajo | El mismo nivel puede ser las dos cosas segun de donde llega |
| Rota | Cierre de una barra de 30 min mas alla del borde lejano de la franja | Igual que ACUM |

**Zonas: fuente ACUM (acumulacion con salida de volumen fuerte)**
| Parametro | Valor | Nota |
|---|---|---|
| `ZB_TF_MIN` | 30 (variante V3: 60) | [SUPUESTO] choque 4 |
| `ZB_ATR_N` | 14 | ATR de verdadero rango en barras de `ZB_TF_MIN`, hasta la barra anterior a la base |
| `ZB_BASE_MIN` / `ZB_BASE_MAX` | 3 / 8 barras | Mismo rango de `zonas_demanda.py` |
| `ZB_BASE_RANGE_ATR` | 2.0 | Rango de la base (maximo - minimo) <= 2.0 ATR. [SUPUESTO] |
| `ZB_EXIT_BARS_MAX` | 2 | La salida se mide en la barra siguiente a la base o en las dos siguientes |
| `ZB_EXIT_DISP_ATR` | 1.0 | Cierre de la salida a >= 1.0 ATR del borde de la base. [SUPUESTO] |
| `ZB_EXIT_VOL_RATIO` | 1.5 | Volumen de las barras de salida / volumen normal de esas mismas barras >= 1.5. [SUPUESTO] DAVID dijo "por encima de su promedio"; 1.5 es "fuerte" |
| `ZB_VOL_NORMAL` | Mediana del volumen de la misma barra horaria (misma franja de 30 min del reloj NY) en las 20 sesiones utilizables previas | Corrige el cambio de nivel de volumen 2020 a 2026 (media por sesion 445.000 en 2020, 1.701.000 en 2026) y la hora del dia |
| `ZB_MAX_AGE_SES` | 10 sesiones | [SUPUESTO] Vida maxima de una zona ACUM |
| `ZB_TOUCH_GAP_MIN` | 30 | Un toque nuevo exige haber estado >= 30 min fuera de la franja |
| `ZB_DEDUP_OVERLAP` | 50 % | Dentro de ACUM: zona nueva del mismo lado con >= 50 % de solape con una activa: se descarta la nueva. Entre fuentes NO se deduplica en las corridas por fuente (R9b) |
| `ZB_RECOVER_MIN` | 30 | Rota y recuperada: cierre de barra TF del patron de vuelta dentro de la franja en <= 30 min (R13) |
| `SKIP_FIRST_SES` | 25 | No hay eventos en las primeras 25 sesiones utilizables (volumen normal de 20 sesiones + ATR) |

**Patron (en timeframe T = 1, 2 o 5 min, EMA N = 9 o 20)**
| Parametro | Valor | Nota |
|---|---|---|
| `EV_TTL_MIN` | 180 | Un evento vive como maximo 180 min desde la llegada, o hasta `EntryEndTime` o el plano, lo que ocurra primero. [SUPUESTO] En minutos, no en barras, para que los timeframes compartan la misma ventana |
| `AG_RECENT_BARS` / `AG_PRIOR_BARS` / `AG_RATIO` | 3 / 6 / 0.8 | Agotamiento (R16). [SUPUESTO] |
| `AG_EXTREME_PCT` | 20 % | La ultima barra de las 3 no cierra en el 20 % extremo del lado de aproximacion |
| `ACC_MIN_MIN` | 15 min (= ceil(15/T) barras: 15, 8 y 3) | Acumulacion (R17). [SUPUESTO] |
| `ACC_RANGE_ATR` | 0.75 | Rango conjunto de la acumulacion <= 0.75 ATR(30m). [SUPUESTO] |
| `CONF_BARS_MAX` | 3 | Barras TF para confirmar tras el retesteo (R19) |
| `EMA_WARMUP_BARS` | 200 | Igual que etapa 1 |
| `SLIPPAGE_TICKS` | 1 por lado | Parametro |
| `COMMISSION_PER_SIDE_USD` | vacio | DAVID la da despues |
| `ENTRY_END` | 13:30 (V1: 14:30) | |
| `FLAT_TIME` | 15:00 (medios dias: cierre real - 60 min) | |
| `BOOT_RESAMPLES` | 10.000 con semilla fija; 200 semillas para la tasa base | |

**Variantes declaradas de antemano** (cada una es una corrida aparte con su propia tabla; ninguna se usa para elegir): V1 `ENTRY_END` = 14:30. V2 salida por multiplos de R (R20). V3 zonas ACUM en 60 min. La corrida **P** (base) es la unica que contesta las preguntas de DAVID. Si una variante invierte la conclusion de P, el reporte dice "conclusion fragil".

## 7. Requisitos (MUST = obligatorio)

**Datos, calendario y congelado**
- R1. MUST usarse como fuente unica la copia congelada `export/MNQ_12-26_hasta-2026-12-11.csv` (hora de CIERRE de vela en NY). 2 y 5 min se arman desde 1 min con cierre alineado al reloj NY (igual que la etapa 1). El reporte avisa que 2 y 5 min los construye el codigo, no NinjaTrader.
- R2. MUST existir `parametros_zonas_patron.json` con todos los valores de la seccion 6, con fecha y hash SHA256, escrito ANTES del primer `trades_*.csv` del patron. Se publica el hash en el reporte. Cambiar un valor despues invalida las corridas hechas (se rehacen todas y se registra por que).
- R3. MUST usarse el calendario de la etapa 1 sin modificarlo: `sesiones-excluidas.csv`, los 12 dias de roll con contrato delgado (`roll-sesiones-solape.csv`), huecos intradia y `early-close-days.csv`. Un dia excluido no genera eventos y no entra en el volumen normal. Las 25 primeras sesiones utilizables no generan eventos (`SKIP_FIRST_SES`).
- R4. MUST el IS/OOS salir de `split.json` por fecha de LLEGADA del evento (oos_start 2024-11-25). Una operacion pertenece al segmento de su evento. No se reinicia ningun estado en el corte.
- R5. MUST una zona descartarse en la primera fecha de roll posterior a su nacimiento (`roll-fechas.csv`). [SUPUESTO conservador: la merge policy no esta confirmada; el ajuste parece aditivo y constante por tramo pero no se afirma.] Se cuenta cuantas zonas se pierden por esto.
- R6. MUST correrse: P (base, EMA 9 y 20 x 1, 2 y 5 min = 6 combinaciones); V1; V2; V3. Cada una con IS y OOS. P se corre (i) sobre el **conjunto de decision** = union de las 6 fuentes sin duplicados (R9b) y (ii) **por fuente**, una corrida por cada fuente (PD, PW, ON, S60, S4H, ACUM) para medir cual aporta mas. V1 y V2 corren sobre el conjunto de decision; V3 solo cambia ACUM. Solo el conjunto de decision contesta las preguntas de DAVID; las corridas por fuente son descriptivas. La validacion con zonas de DAVID (A) es opcional y posterior (R8).

**Zonas**
- R7. MUST una zona tener: id, lado (`COMPRAS` = demanda, `VENTAS` = oferta), borde bajo, borde alto, fuente (`PD`, `PW`, `ON`, `S60`, `S4H`, `ACUM`, o `A` si algun dia llega la lista de DAVID), hora de nacimiento (para niveles: la hora en que el nivel queda conocido) (NY), edad en sesiones, volumen de salida contra volumen normal (razon), donde se acumulo (hora de inicio y fin de la base, numero de barras) y estado (`fresca`, `rota`, `recuperada`, `vencida`). Solo se usa informacion conocida al cierre de la barra de nacimiento.
- R8. MUST las zonas principales (**fuente B**) salir de **seis fuentes por regla numerica**, fijas de antemano, aplicadas a toda la historia utilizable, sin ninguna entrega de DAVID: `PD` (maximo y minimo del dia previo), `PW` (semana previa), `ON` (sesion nocturna), `S60` (swings confirmados de 60 min), `S4H` (swings confirmados de 4 h) y `ACUM` (acumulacion con salida de volumen fuerte). Definiciones en la seccion 6 y R9. Cada fuente se lista y se mide **por separado** (R6, R25) para ver cual aporta mas. La **fuente A** (lista real de DAVID, `zonas_david.csv` con `fecha;nivel_bajo;nivel_alto;lado;hora_dibujo;dibujada_antes_de_ver_el_dia`) es **validacion opcional posterior** con pocas zonas; DAVID no la entrega en esta etapa y ninguna tarea la espera. Si algun dia llega, se compara con R32 sin tocar B.
- R9. MUST las fuentes de nivel (`PD`, `PW`, `ON`, `S60`, `S4H`) construirse con las definiciones de la seccion 6: franja = nivel +/- `ZN_BAND_PTS`; un nivel nace cuando queda conocido (PD, PW y ON a las 9:30 del dia D; un swing al cierre de la barra `k+3`); un nivel vence segun su vida; el lado lo da el lado de llegada (R11); la zona se da por rota con el mismo criterio de cierre de 30 min. Los swings usan solo barras cerradas y NO se actualizan hacia atras. Un nivel de PD, PW y ON que cae dentro de los 5 puntos de otro de la misma fuente se funde en uno.
- R9a. MUST la fuente `ACUM` ser, en este orden y solo con barras de `ZB_TF_MIN` cerradas (es la regla de zona de acumulacion con salida de volumen; produce el cuadro de zonas de R31):
  1. **Base (acumulacion)**: de `ZB_BASE_MIN` a `ZB_BASE_MAX` barras consecutivas cuyo rango conjunto sea <= `ZB_BASE_RANGE_ATR` x ATR. Se toma la base mas larga que cumpla y termine justo antes de la salida.
  2. **Salida con volumen**: en las `ZB_EXIT_BARS_MAX` barras siguientes, una o dos barras cierran fuera de la base a >= `ZB_EXIT_DISP_ATR` x ATR del borde, y el volumen de las barras de salida dividido entre el volumen normal de esas mismas franjas (`ZB_VOL_NORMAL`) es >= `ZB_EXIT_VOL_RATIO`. Salida hacia arriba = zona `COMPRAS`; hacia abajo = `VENTAS`.
  3. **Franja** = [minimo, maximo] de la base (con mechas, definicion de DAVID). Nace al cierre de la ultima barra de salida.
  4. **Deduplicacion** y **vida**: `ZB_DEDUP_OVERLAP` y `ZB_MAX_AGE_SES`.
  5. **Rota**: una barra de `ZB_TF_MIN` cierra mas alla del borde lejano. Una zona rota deja de generar eventos, salvo la recuperacion de R13.
- R10. MUST existir una **compuerta de factibilidad** antes de construir el patron: Joel entrega primero `zonas_B_resumen.md` con conteos (zonas por fuente, ano y lado; llegadas por numero; eventos IS y OOS, por fuente y del conjunto de decision) SIN ningun resultado de operaciones. Si los eventos de llegada 1 y 2 del conjunto de decision en IS son menos de 300, Diego y DAVID deciden antes de seguir. Una fuente con menos de 100 eventos principales en IS se marca "fuente de muestra insuficiente" y se mide igual. Unica revision permitida de los umbrales de zona (franja, ACUM): una vez, solo mirando conteos, registrada con fecha en `parametros_zonas_patron.json`. Ver los resultados de operaciones antes de congelar esta prohibido. [300 es un piso de planificacion: la tasa de completado del patron se desconoce hasta correrlo.]
- R11. MUST una **llegada** ser el primer minuto de 1 min cuyo rango [minimo, maximo] intersecta la franja, viniendo desde fuera por el lado de aproximacion (demanda: desde arriba, cierre anterior > borde alto; oferta: desde abajo), con la zona viva y nacida antes de esa barra. Cada llegada incrementa el contador de toques de la zona (con `ZB_TOUCH_GAP_MIN`). `n_llegada` = 1, 2, 3, 4 o mas.
- R12. MUST un **evento de zona** = una llegada cuyo cierre de minuto cae entre 9:30 NY y `EntryEnd` (y antes del plano). Llegadas fuera de esa ventana cuentan como toque pero no crean evento. Los eventos se calculan UNA vez sobre la serie de 1 min y son la misma tabla `eventos_zona.csv` para los 3 timeframes y las 2 EMA (esa es la base de la comparacion 1, 2 y 5 min). Una zona pasa de un evento al siguiente solo tras salir `ZB_TOUCH_GAP_MIN`.
- R9b. MUST `eventos_zona.csv` tener una fila por evento y fuente (`fuente` = PD, PW, ON, S60, S4H o ACUM) y una vista de **conjunto de decision**: si dos o mas fuentes dan un evento del mismo lado con llegadas a <= 30 min y franjas solapadas >= 50 %, se conserva UN evento (el de la primera llegada; franja de la fuente de mayor prioridad ACUM, S4H, S60, PW, PD, ON, [SUPUESTO]) con la lista `fuentes`. Las corridas por fuente usan los eventos de esa fuente con su propia franja, sin deduplicar entre fuentes (un mismo movimiento puede contar en varias tablas; el reporte lo avisa y no suma las tablas por fuente). El numero de eventos por timeframe es el mismo en ambos casos.
- R13. MUST el barrido y recuperacion registrarse (nota fija de DAVID, el Nasdaq rompe la zona, la recupera y ahi da el movimiento): si dentro de un evento una barra TF cierra mas alla del borde lejano, el evento pasa a `ROTA_ESPERA`; si en <= `ZB_RECOVER_MIN` otra barra TF cierra de vuelta dentro de la franja, el evento reanuda desde ACUMULACION con la cuenta en cero y la bandera `recuperada=1`; si no, termina `ROTA`. La bandera permite reportar aparte, no es filtro.
- R14. MUST el reporte separar por `n_llegada`: llegadas 1 y 2 = conjunto principal ("cero toques, maximo 2", lectura propuesta, ver pendiente 3); llegada 3 = "tercer toque", medido aparte y con alerta; 4 o mas = solo conteo, sin operaciones. Nunca se suman llegadas 1, 2 y 3 en una cifra sin que tambien salgan separadas.
- R15. MUST cada evento y cada operacion llevar `fuente` (y `fuentes` en el conjunto de decision) y columnas descriptivas (no filtros): `nace_antes_0930` (zona nacida antes de las 9:30 de ese dia), `edad_zona_ses`, `sesgo_diario` (cierre de la sesion anterior encima o debajo de la EMA 20 diaria; `a_favor` = el lado del evento coincide), `hora_llegada`.

**Patron (maquina de estados)**
- R16. MUST el patron, en cada (timeframe T, EMA N), correr como maquina de estados por evento sobre barras TF cerradas, con la EMA estandar sobre el cierre y estado encima/debajo exactamente como R4 y R5 de la etapa 1, calentamiento de 200 barras. Para una zona `COMPRAS` (la de `VENTAS` es el espejo exacto):
  1. **LLEGADA**: el evento nace (R12). La maquina arranca en la primera barra TF cuyo cierre es >= la hora de la llegada.
  2. **AGOTAMIENTO**: en el cierre de cada barra TF desde la llegada, se cumple si (a) el promedio del rango de las ultimas `AG_RECENT_BARS` barras <= `AG_RATIO` x el promedio del rango de las `AG_PRIOR_BARS` barras anteriores a esas, y (b) la ultima barra no cierra en el `AG_EXTREME_PCT` inferior de su rango. [SUPUESTO] Proxy medible de "el precio empieza a mostrar agotamiento": el impulso de aproximacion se apaga. Si no se cumple antes de terminar el evento, termina `SIN_AGOTAMIENTO`.
  3. **ACUMULACION**: tras el agotamiento, `ceil(ACC_MIN_MIN/T)` barras TF consecutivas con cierre dentro de la franja y con rango conjunto (maximo - minimo) <= `ACC_RANGE_ATR` x ATR(30m). Las mechas pueden salir de la franja; los cierres no. Si no se logra, `SIN_ACUMULACION`.
  4. **CRUCE**: tras completar la acumulacion, una barra TF cierra por encima de la EMA N habiendo estado el estado "debajo" (cruce alcista, R5 de la etapa 1). Si al terminar la acumulacion el estado ya es "encima", se espera a que baje y cruce de nuevo. Si no ocurre, `SIN_CRUCE`.
  5. **RETESTEO**: tras el cruce, la primera barra R con minimo <= EMA N y cierre > EMA N (la toca o atraviesa con mecha y rechaza). Si antes una barra cierra debajo de la EMA, la maquina vuelve a CRUCE. Si no ocurre, `SIN_RETESTEO`.
  6. **CONFIRMACION**: dentro de las `CONF_BARS_MAX` barras siguientes a R, la primera barra C que cierra por encima del maximo de R. Si antes una barra cierra debajo de la EMA, vuelve a CRUCE. Si no, `SIN_CONFIRMACION`.
  7. **ENTRADA**: orden de mercado en la apertura de la barra TF siguiente a C (la apertura del minuto de 1 min que corresponde), siempre que sea < `EntryEnd` y antes del plano. Fuera de ventana: `FUERA_DE_VENTANA`. [SUPUESTO] Es "vela de retesteo que rechaza y sigue" (Polanco 5: "una vela la atraviesa, otra vuelve a tocarla y sigue en la direccion del rebote, una vela de continuacion es la confirmacion"). Pendiente 2 de DAVID.
- R17. MUST el evento terminar con exactamente UN estado final: `ENTRADA`, `SIN_AGOTAMIENTO`, `SIN_ACUMULACION`, `SIN_CRUCE`, `SIN_RETESTEO`, `SIN_CONFIRMACION`, `ROTA`, `TTL` (venció `EV_TTL_MIN`), `FUERA_DE_VENTANA`, `NO_VALID_STOP`. La suma de estados finales de cada combinacion = numero de eventos (CA7). Es el **embudo**: cuantos eventos pasan cada paso, por combinacion y segmento.
- R18. MUST haber como maximo UNA operacion por evento, por timeframe y por EMA. Tras el stop del evento no se reabre. Los eventos de un mismo dia son independientes: pueden solaparse operaciones de eventos distintos; se cuentan los solapes y se reporta tambien la version "una posicion a la vez" (se omiten los eventos que llegan con posicion abierta) como descriptiva.
- R19. MUST el stop ser el de R8 de la etapa 1 sobre barras TF: ultimo swing low (largo) o swing high (corto) confirmado, fuerza 3, estricto, confirmado en `k+3`, calculado en el cierre de la barra C, sin mover. Stop invalido o inexistente = `NO_VALID_STOP` anotado en `skipped_*.csv`. `StopBufferTicks` = 0. Se registra distancia, edad del swing y si el stop queda dentro o fuera de la franja de la zona. Sin tope ni minimo de distancia.

**Operacion y salida**
- R20. MUST la salida de P ser la de la etapa 1: (a) stop tocado; (b) cierre de barra TF contrario a la EMA N (cruce contrario), salida a mercado en la apertura siguiente; (c) plano a las 15:00 NY (o cierre real - 60 min en medios dias). **Variante V2** (corrida separada, no mezclar): sin salida por EMA; R = |entrada - stop inicial|; a +1R el stop pasa a la entrada; a +kR (k >= 2) el stop pasa a entrada + (k-1)R; plano a las 15:00. Es la regla de DAVID del proyecto 2 (reglas.md A10), no se optimiza.
- R21. MUST la gestion (toque del stop, escalones de R) simularse sobre barras de 1 min para los tres timeframes, con convencion pesimista dentro de cada minuto (si un minuto toca el stop y otra condicion, el stop primero; apertura con hueco mas alla del stop = relleno en la apertura). [SUPUESTO] Razon: con barras de 5 min la convencion pesimista castiga mas al timeframe largo y sesgaria la comparacion que DAVID quiere hacer. Las senales (agotamiento, cruce, retesteo, cruce contrario) se evaluan en barras TF cerradas. La entrada y las salidas por senal ocurren en la apertura del minuto que abre la barra TF siguiente. Para la prueba de regresion con la etapa 1 (CA4) el motor tiene un modo `gestion_en_TF` que replica la convencion de la etapa 1.
- R22. MUST costos como en la etapa 1 (R13): `SLIPPAGE_TICKS` y `COMMISSION_PER_SIDE_USD` parametros, aplicados en un solo lugar; sin comision, el reporte muestra resultado bruto y neto de slippage rotulado "sin comision". Ninguna cifra de costo fija en el codigo.
- R23. MUST cada operacion quedar en `trades_{P|V1|V2|V3|A}_{ema}_{tf}.csv` con las columnas de R14 de la etapa 1 mas: `event_id`, `zona_id`, `fuente`, `fuentes`, `lado_zona`, `n_llegada`, `recuperada`, `hora_llegada`, `hora_agotamiento`, `hora_fin_acumulacion`, `hora_cruce`, `hora_retesteo`, `hora_confirmacion`, `distancia_stop_pts`, `stop_vs_zona` (`DENTRO`/`FUERA`), `R_resultado` (resultado neto de slippage en puntos / distancia del stop), `solapa` (SI/NO), columnas descriptivas de R15 y segmento IS/OOS. Horas en Nueva York.

**Comparacion y estadistica**
- R24. MUST los eventos sin operacion ser parte de la estadistica: la expectativa se reporta (i) **por evento de zona** (evento sin operacion = 0 R; **esta es la medida primaria** de la pregunta 1/2/5 min y 9/20, porque un timeframe que filtra mas no debe verse mejor solo por hacer menos operaciones) y (ii) por operacion. Tambien, por dia: dias con al menos una operacion y la racha mas larga de dias habiles consecutivos sin operacion.
- R25. MUST el reporte tener, por combinacion (EMA 9/20 x 1/2/5 min) y segmento (IS, OOS), con su numero de operaciones al lado de cada cifra: eventos y operaciones; embudo (R17); % de eventos que completan el patron; % de aciertos; ganancia media y perdida media; expectativa por operacion en puntos y en R; expectativa por evento en R; factor de beneficio; drawdown maximo sobre la curva de operaciones cerradas ordenadas por hora de entrada (puntos y R, cada segmento empieza en 0); distancia media y mediana del stop y su reparto en `<25`, `25-70`, `>70` puntos; **racha maxima de perdidas** (operaciones seguidas, empirica); operaciones por dia; omitidas por `NO_VALID_STOP` y su porcentaje. Cada cifra con n. Menos de 100 operaciones en un segmento = "muestra insuficiente" (se muestra el numero, no se interpreta). Si el stop medio difiere entre timeframes, la comparacion se hace en R, nunca en puntos.
- R25a. MUST el reporte dar, por fuente de zona (PD, PW, ON, S60, S4H, ACUM) y para el timeframe y la EMA de mejor expectativa por evento en IS y tambien para las 6 combinaciones en tabla anexa: eventos, % que completan el patron, operaciones, expectativa por evento y por operacion en R, factor de beneficio y racha maxima de perdidas, cada una con su n, mas su IC 95 % (bootstrap por dias) contra la tasa base B1 de esa fuente. Sirve para ver cual fuente aporta mas; **no se elige una fuente ni se descartan otras** en esta etapa, y las tablas por fuente no se suman. Mismo rotulo "muestra insuficiente".
- R26. MUST el reporte dar la **racha de perdidas esperable**: ademas de la empirica, la distribucion (mediana y percentil 95) de la racha maxima de perdidas en bloques de 50, 100 y 250 operaciones, remuestreando DIAS completos con reposicion (10.000 remuestreos, semilla fija) de las operaciones de esa combinacion y segmento. Se rotula como estimacion de la muestra, no garantia.
- R27. MUST existir la **tasa base aleatoria** por combinacion y segmento, con 200 semillas: (B1) en cada evento, con probabilidad igual a la tasa de completado de esa combinacion, entrada en una barra TF al azar de la ventana del evento (desde la llegada hasta `min(EV_TTL, EntryEnd, plano)`), en la direccion de la zona, con la MISMA regla de stop (R19) y la MISMA salida (R20); (B2) igual pero con direccion al azar 50/50. Se reporta mediana y percentiles 5 y 95 de la expectativa por evento y por operacion en R, y donde cae el patron real. B1 contesta "el patron agrega algo sobre entrar en la zona en cualquier momento"; B2, "la zona da direccion". Limite: no son rendimientos de DAVID.
- R28. MUST intervalos de confianza 95 % por bootstrap por DIAS (10.000 remuestreos, semilla fija, remuestreo pareado: los mismos dias para las combinaciones comparadas) de las diferencias de expectativa por evento en R entre: 1 contra 2 min, 2 contra 5, 1 contra 5 (con la misma EMA) y EMA 9 contra EMA 20 (en cada timeframe). **Regla de decision escrita antes de correr:** un timeframe o una EMA se declara "mejor en esta muestra" solo si (a) el IC de la diferencia en IS excluye cero, (b) el signo de la diferencia en OOS es el mismo, y (c) ambas combinaciones tienen >= 100 operaciones en IS. Si no, el reporte dice "la muestra no distingue". Se muestran las 6 combinaciones con sus intervalos aunque la respuesta sea "no distingue": eso es resultado, no fallo. Seis combinaciones: no hay ajuste por comparaciones multiples; el reporte lo advierte.
- R29. MUST el reporte contestar con una tabla de decision de cuatro lineas: (1) mejor timeframe: 1, 2, 5 o "no distingue"; (2) mejor EMA: 9, 20 o "no distingue"; (3) racha maxima de perdidas observada y p95; (4) frecuencia de completado y operaciones por mes. Cada linea con su n, su IC y si se mantiene en las variantes.

**Reporte y zonas de DAVID**
- R30. MUST el reporte llevar la nota fija: "Recuerda: el Nasdaq suele manipular las zonas. A veces llega a la zona, la rompe como si fuera a seguir derecho, y luego vuelve a la zona, se monta en ella y ahi da el movimiento real." Y reportar aparte los eventos con `recuperada=1` frente a los demas, con su n.
- R31. MUST entregarse el **cuadro de zonas** en el formato fijo de DAVID, para la ultima sesion completa (2026-12-11), con las zonas de las seis fuentes marcadas en la columna fuente (donde se acumulo y volumen aplican a ACUM; en niveles dicen "nivel de dia/semana/noche/swing"), y para cada dia del periodo A si existe: tabla de arriba a abajo con columnas zona (franja), operacion (`VENTAS` u oferta / `COMPRAS` o demanda), donde se acumulo, salida con volumen contra volumen normal (razon), toques desde entonces, distancia al precio de las 9:30. Debajo, una lectura corta con el lado que pesa mas. Sirve para que DAVID compare con sus zonas a ojo.
- R32. (OPCIONAL, posterior; no bloquea nada) MUST, solo si algun dia DAVID entrega `zonas_david.csv`, entregarse `cobertura_A_vs_B.csv` y su lectura: (1) **cobertura**: % de zonas de DAVID para las que existe una zona B viva ese dia, del mismo lado, con solape de franja >= 50 % o con punto medio a <= 0.5 ATR(30m); (2) **pureza**: % de zonas B vivas esos dias que coinciden con alguna de DAVID (se espera baja: DAVID dibuja pocas); (3) el patron corrido con eventos A y con eventos B sobre los MISMOS dias, lado a lado, con n y embudo; **sin inferencia estadistica** (n chico). Umbral fijado antes: cobertura >= 60 % = "B aproxima las zonas de DAVID en este periodo"; menos = "la regla B no reproduce las zonas de DAVID; los resultados de B no describen su metodo manual". No se ajusta B para subir la cobertura en esta etapa (leakage: el periodo A cae dentro del OOS).
- R33. MUST el reporte decir el limite honesto: las zonas por regla (las seis fuentes) son una aproximacion numerica a zonas que DAVID dibuja con criterio, y mas zonas (como PD, PW y ON, que casi todo el mercado ve) no son necesariamente las suyas; el resultado no es el de su metodo manual hasta que A lo confirme, y A seria de pocos dias. Tambien dice que el patron en 1, 2 y 5 min se midio sobre los mismos eventos.
- R34. MUST el reporte no usar "probado", "demostrado" ni prometer rendimiento; usar "en esta muestra, con estos costos".

## 8. Historias de usuario

**P1: Mismos eventos, tres timeframes.**
Dado `eventos_zona.csv` y `parametros_zonas_patron.json`, cuando se corre el patron con EMA 9 y 20 en 1, 2 y 5 min, entonces las 6 combinaciones usan el mismo `event_id`, cada combinacion tiene como maximo una operacion por evento, y el unico parametro distinto entre corridas es T y N.

**P1: Zonas sin mirar al futuro.**
Dado un dia D, cuando se truncan los datos en D y se recalculan zonas y eventos, entonces las zonas, los eventos y las operaciones hasta D no cambian (prueba de truncado).

**P1: Embudo y racha.**
Dado el resultado de una combinacion, cuando Hugo lo reporta, entonces ve cuantos eventos pasan agotamiento, acumulacion, cruce, retesteo y entrada; cuantas operaciones hay; la racha maxima de perdidas observada y la esperable (p95); y los dias sin operacion cuentan en la expectativa por evento.

**P1: Compuerta de factibilidad.**
Dado B aplicada a toda la historia, cuando Joel entrega los conteos de zonas y eventos, entonces Diego decide si hay muestra para seguir antes de construir el patron, sin haber visto ninguna operacion.

**P1: Seis fuentes de zona, medidas por separado.**
Dados PD, PW, ON, S60, S4H y ACUM, cuando se corre el patron, entonces el reporte da una tabla por fuente (eventos, embudo, expectativa por evento en R, racha) para ver cual aporta mas, y una sola tabla de decision sobre la union sin duplicados.

**P3 (opcional, posterior): Zonas de DAVID contra regla.**
Dado `zonas_david.csv` si DAVID lo entrega, cuando se corre la comparacion, entonces el reporte muestra cobertura y pureza de las zonas por regla y el patron sobre ambas, y dice si aproximan sus zonas.

**P2: Tasa base.**
Dado B1 y B2 con 200 semillas, cuando se comparan con el patron real, entonces se ve si el patron agrega algo sobre entrar al azar en la zona, y si la zona sola da direccion.

**P2: Variantes declaradas.**
Dadas V1, V2 y V3, cuando se reportan, entonces cada una sale en su tabla y el reporte dice si la conclusion de P se mantiene o es fragil.

**P3: Cuadro de zonas.** El cuadro del formato de DAVID (R31) para comparar a ojo.

## 9. Criterios de aceptacion (los usa Vera)

- [ ] CA1: `parametros_zonas_patron.json` existe, con hash y fecha anteriores al primer `trades_*.csv` del patron. Ningun valor de la seccion 6 cambio despues (comparar con el hash publicado). La revision de la compuerta R10, si hubo, esta registrada con fecha y motivo "solo conteo".
- [ ] CA2: prueba de truncado de zonas, eventos y operaciones en al menos 3 dias de corte (incluye un dia de roll y un dia de medio dia). Control negativo: una version que mira 3 barras al futuro en la salida de zona SI cambia el resultado.
- [ ] CA3: las 6 combinaciones de una misma corrida usan el mismo `eventos_zona.csv` (hash identico) y cada `event_id` aparece como maximo una vez por combinacion.
- [ ] CA4: regresion con la etapa 1: el motor en modo "EMA sola, `gestion_en_TF`" reproduce las 8.182 operaciones en 1 min de `vera_sim.py` (misma configuracion que dio esa cifra; Joel la toma del script y de `revision-vera.md`) y las referencias de 5 min (`vera_referencia_5min_EMA9_entrada1330.csv` y `_EMA20_`). Diferencia tolerada: 0 operaciones y 0 puntos en las operaciones comunes.
- [ ] CA5: Vera reproduce a mano 10 eventos por timeframe (largo y corto; al menos uno de cada final: `ENTRADA` con stop, `ENTRADA` con cruce contrario, `ENTRADA` con plano, `SIN_AGOTAMIENTO`, `ROTA`, `recuperada`, `TTL`) y coinciden en estados, horas, entrada, stop y salida.
- [ ] CA6: las pruebas de hora, medio dia y hueco de la etapa 1 (CA5 y CA6 de la etapa 1) se repiten sobre el motor nuevo: 9:30 NY correcto en invierno y verano y en los dias de cambio de hora; un medio dia sale con plano a cierre real - 60 min; un hueco abre mas alla del stop y el relleno es la apertura.
- [ ] CA7: el embudo cuadra: para cada combinacion y segmento, la suma de estados finales = numero de eventos.
- [ ] CA8: ninguna combinacion tiene dos operaciones del mismo evento; ninguna operacion abre antes de 9:30 ni a partir de `EntryEnd` ni despues del plano; ninguna zona opera despues de una fecha de roll posterior a su nacimiento (R5).
- [ ] CA9: ninguna cifra de costo fija en el codigo; sin comision las columnas quedan vacias y el reporte lo rotula.
- [ ] CA10: el volumen normal de cada barra usa solo las 20 sesiones previas utilizables (prueba de que un dato futuro no cambia la razon de un dia pasado).
- [ ] CA11: el reporte tiene todas las metricas de R25 para las 6 combinaciones x IS/OOS en P, la racha esperable (R26), la tasa base B1 y B2 (R27), los IC de R28, la tabla de decision (R29), la nota de R30, el cuadro de R31, el limite de R33 y ninguna palabra prohibida (R34).
- [ ] CA12: P, V1, V2, V3 y A salen en tablas separadas; ninguna cifra mezcla corridas.
- [ ] CA13: las seis fuentes existen en `zonas_B.csv` con su `fuente`; Vera reproduce a mano 5 niveles de cada fuente de nivel (PD, PW, ON, S60, S4H) y 5 zonas ACUM contra el grafico de 1 min (nivel, hora de nacimiento, lado); ON se fija a las 9:30 y no cambia despues. Si `zonas_david.csv` no existe, el reporte lo dice y no inventa cobertura; si existe, `cobertura_A_vs_B.csv` aplica R32.
- [ ] CA17: R25a esta completo: una tabla por fuente con su n, IC contra B1 y rotulo de muestra; ninguna tabla por fuente se suma a otra ni se presenta como la decision.
- [ ] CA14: 2 y 5 min estan armados desde 1 min con cierre alineado al NY; 10 barras de cada una coinciden a mano.
- [ ] CA15: ninguna fuente distinta de la serie de NinjaTrader aparece en los resultados.
- [ ] CA16: la gestion en 1 min (R21) esta activa en P y en las variantes; un caso donde un minuto de una barra de 5 min toca primero el stop y luego la senal sale correcto.

## 10. Supuestos y riesgos

| Marca | Detalle |
|---|---|
| [SUPUESTO] | Las seis fuentes y sus umbrales (seccion 6): franja de 5 puntos por lado, dia previo = sesion regular, semana previa = lunes a viernes regulares, noche = 18:01 a 9:30, 4 h alineada a las 18:00, vidas 1/5/1/10/20 sesiones, ACUM en 30 min. Cada uno fijado antes de ver resultados |
| [SUPUESTO] | Conjunto de decision = union sin duplicados; prioridad de franja ACUM, S4H, S60, PW, PD, ON |
| [RISK] | **Franja fija en puntos:** 10 puntos de ancho pesan distinto con el indice en 7.000 que en 25.000 y con el ATR de cada ano. Es parametro pedido por DAVID; se reporta el embudo por ano y no se ajusta |
| [RISK] | **Niveles que todos ven (PD, PW, ON):** son muchos mas eventos que ACUM y pueden dominar el conjunto de decision; por eso las tablas por fuente. Un resultado bueno en niveles no confirma las zonas de DAVID |
| [SUPUESTO] | Agotamiento como "el impulso de aproximacion se apaga" (R16.2). Es el paso menos objetivo del patron |
| [SUPUESTO] | Entrada = apertura tras barra de confirmacion que supera el maximo de la barra de retesteo (R16.6-7) |
| [SUPUESTO] | Medida primaria = expectativa por evento en R, con evento sin operacion = 0 (R24) |
| [SUPUESTO] | Llegadas 1 y 2 = conjunto principal; 3 = tercer toque aparte (R14) |
| [SUPUESTO] | Zonas B pueden nacer dentro del dia; la bandera `nace_antes_0930` permite ver el subconjunto "de la manana" sin filtrar |
| [SUPUESTO] | Gestion del stop en 1 min para los tres timeframes (R21) |
| [SUPUESTO] | Zona desechada en el roll siguiente (R5) |
| [RISK] | **Sobreajuste:** el patron tiene ~14 parametros nuevos. Control: todos fijos y congelados con hash (R2), ninguna variante elige, regla de decision escrita (R28). Un resultado "no distingue" es valido |
| [RISK] | **Muestra chica:** con llegada 0 a 2 toques, 30 % OOS y filtros encadenados (agotamiento, acumulacion, cruce, retesteo, confirmacion), el numero de operaciones por combinacion puede quedar bajo 100, sobre todo en OOS y en 5 min. Control: compuerta R10, rotulo "muestra insuficiente", embudo visible. No se afloja ningun filtro para llegar a 100 |
| [RISK] | **Regimen de volumen 2020 a 2026:** el volumen por minuto crecio ~12 veces. Control: volumen normal relativo por franja y por 20 sesiones previas; el reporte da el embudo por ano para ver si las zonas por volumen se desplazan |
| [RISK] | **Roll:** la merge policy no esta confirmada. Control: R5 y las 12 sesiones de roll delgado excluidas |
| [RISK] | **Las zonas por regla no son las zonas de DAVID.** Es una aproximacion numerica. Control: R33; validacion A opcional y posterior (R32), sin inferencia con pocos dias |
| [RISK] | **Muchas fuentes, muchas tablas:** 6 fuentes x 6 combinaciones. Control: la decision sale solo del conjunto de decision con R28; las fuentes son descriptivas |
| [RISK] | **Cruces de la EMA 9 en 1 min:** muy frecuentes; sin filtro el patron puede completarse por azar. Control: tasa base B1 y B2 |
| [RISK] | **Stops grandes:** en la etapa 1 el stop mediano por swing a 5 min fue 125 puntos (mas del doble del maximo de 70 de Polanco). Con swing fuerza 3 en 5 min el stop del patron puede ser enorme. Es resultado, se reporta en puntos y en R |
| [RISK] | **2 y 5 min construidos por el codigo**, no por NinjaTrader; no se comparo con el grafico (pendiente heredado de la etapa 1) |
| [RISK] | **Seis combinaciones y varios cortes:** sin ajuste por comparaciones multiples; por eso la regla de decision exige IS e IS+OOS en el mismo signo |
| [RISK] | **Eventos del mismo dia correlacionados** (varias zonas cerca en el mismo movimiento): por eso el bootstrap es por dias |

## 11. IPS

No existe proyecto IPS (`ips_read`: no hay proyecto de tipo ips). No hay reglas del IPS que apliquen a un backtest, y esta etapa no usa dinero real ni cuentas. Antes de pasar a simulador o dinero real hace falta un IPS con perdida diaria y drawdown maximos; la racha de perdidas de R26 es insumo para fijarlos, no un limite.

## 12. Estimaciones (tiempo de maquina)

Ver `plan.md`, seccion 6. Total aproximado: 18 a 25 horas de maquina en 10 tareas; camino critico 13 a 19 horas. Solo computo propio (Python); no hay espera de NinjaTrader. Ninguna tarea espera a DAVID: la fuente A es opcional y posterior.

## 13. Pendientes que solo DAVID puede responder

(Cerrado el 2026-12-14: DAVID no entrega listas de zonas; las saca el codigo. Su lista real queda como validacion opcional posterior.)

1. **Franja y niveles.** La franja de un nivel (maximo/minimo del dia previo, semana previa, noche, swings de 60 min y 4 h) es de 5 puntos por lado (10 de ancho). Es lo que usas, o miras otro ancho? Corre fija, no se optimiza.
2. **La entrada exacta.** Propongo: el precio cruza la EMA, una vela la retestea (la toca y cierra del lado bueno), la siguiente vela cierra por encima del maximo de esa (confirmacion) y entras en la apertura de la vela que sigue. Alternativa mas rapida: entrar en la apertura justo despues de la vela de retesteo que rechaza, sin confirmacion. Cual haces tu?
3. **"Maximo 2 toques".** Propongo operar la llegada 1 (zona nueva) y la llegada 2 (un toque previo) como conjunto principal y medir la llegada 3 aparte. Quieres decir eso, o aceptas hasta dos toques previos (llegadas 1, 2 y 3 como principal)? Los resultados salen separados por llegada de todas formas.
4. **El agotamiento.** Lo mido como: las ultimas 3 velas son mas chicas (80 % o menos) que las 6 anteriores y la ultima no cierra en su extremo. Se parece a lo que ves, o miras otra cosa (mecha larga, volumen que baja, una vela de rechazo)?
5. **Dos datos que siguen abiertos desde la etapa 1:** la comision por lado del contrato MNQ (todo incluido o no), y si la hora final de entradas es 13:30 o 14:30 (la base es 13:30; 14:30 corre como variante).
6. **Vida y marco de tus zonas.** Cuantos dias suele valer una zona tuya antes de que dejes de mirarla (propongo 10 sesiones) y en que grafico las marcas (propongo 30 minutos; 60 minutos corre como variante)?
