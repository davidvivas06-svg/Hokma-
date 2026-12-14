# Spec: Backtest EMA 9 contra EMA 20 en NQ (Etapa 1, EMA pura)

**Fecha:** 2026-12-13 | **Estado:** Listo para Joel (con los pendientes de DAVID de la seccion 11) | **Autor:** Diego
**Proyecto Hokma:** 3 (Ema-9) | **Plataforma:** NinjaTrader 8, NinjaScript (C#), Strategy Analyzer

> Esta spec dice QUE se prueba y POR QUE. El COMO esta en `plan.md`. Las decisiones 1 a 10 de la seccion 3 ya las tomo DAVID: no se reabren. Todo lo que no vino de DAVID va marcado [SUPUESTO] y DAVID puede cambiarlo.

## 1. Problema

DAVID quiere decidir con datos cual EMA es mejor como base de entrada en NQ: la EMA 9 (Polanco) o la EMA 20 (Yose). Hoy no hay ninguna comparacion medida: los mentores usan reglas distintas y chocan en el resto (ver `Estrategia Polanco/Estrategia Polanco.md`, seccion de choques). Esta etapa aisla UNA variable, el periodo de la EMA, sin zonas ni scalper.

Por que ahora: DAVID pidio el backtest el 2026-12-11 (memoria `reglas-david-backtest-y-reportes`). Si no se hace, la eleccion de EMA sigue siendo opinion de mentor.

Que NO debe romperse: nada operativo. Esto no toca dinero real ni cuentas.

## 2. Que existe ya (inventario antes de crear nada)

| Lugar | Que hay | Decision |
|---|---|---|
| Carpeta `specs/`, `decisions/`, `journal/` del directorio de trabajo | No existian. El journal vive en la base de Hokma, no en archivos | Se crea `specs/backtest-ema/` |
| Codigo NinjaScript | No hay ninguno en el directorio de trabajo | Joel lo escribe desde cero |
| `Estrategia Polanco/Estrategia Polanco.md` | Reglas de mentores (EMA 9 de Polanco, EMA 20 de Yose, stops 25-70 de Polanco) | Solo se toma el contexto. Sus reglas de zona, setups y gestion quedan FUERA de la etapa 1 |
| Proyecto 2 `estrategia-ema9-ruptura-fallida-mnq` (`reglas.md`, `spec/`, `research/datos-y-metodologia.md`) | Otra estrategia (MNQ, 15 min, zonas, 2 contratos, Python). Sus tareas 1 a 5 siguen sin hacer | NO se reutilizan sus reglas ni se tocan sus tareas. SI se reutilizan estas ideas ya validadas: hora de Nueva York, entrada en la apertura de la barra siguiente, convencion pesimista dentro de la barra (el stop se toca primero), pivote confirmado solo tras N barras, costos no inventados, y las trampas de Iris (roll, cambio de hora, medios dias, mirada al futuro, muestra minima) |
| Proyecto 3 `ema-9` | Vacio (solo carpetas) | Se usa como proyecto de las tareas. Salidas en `projects/ema-9/resultados/backtest-ema/` |
| Memoria: motor de backtest de Hokma | Solo tiene 5 min de Yahoo, 61 sesiones | No sirve: DAVID pidio solo datos reales de NinjaTrader y los 3 timeframes. No se usa Yahoo |
| Datos nuevos que crea esta spec | `data-range.csv`, `split.json`, `trades_*.csv`, `skipped_*.csv`, reporte | Nada de lo anterior los cubre; se guardan en una carpeta nueva |

## 3. Decisiones de DAVID (cerradas)

1. **Misma regla para las dos versiones.** Solo cambia el periodo de la EMA (9 contra 20). Mismos datos, mismas fechas, mismos costos.
2. **Entrada.** Largo cuando una barra cierra por encima de la EMA despues de haber cerrado por debajo. Corto es el espejo. Entrada en la apertura de la barra siguiente.
3. **Stop por estructura.** Ultimo swing low confirmado (largo) o swing high confirmado (corto), fuerza 3 barras a cada lado. Sin stop fijo en puntos. Se registra la distancia del stop de cada operacion para compararla con los 25-70 puntos de Polanco.
4. **Salida.** Stop tocado o cruce contrario de la EMA, lo que ocurra primero. Sin take profit en la etapa 1.
5. **Sesion (actualizada por DAVID el 2026-12-13).** Solo se opera desde la apertura de Nueva York (9:30 NY) hasta un maximo de 4 o 5 horas despues: DAVID no esta frente al mercado todo el dia. Todas las posiciones deben quedar cerradas 1 hora antes del cierre de las 16:00 NY, es decir **planos a las 15:00 NY**. Hora final de ENTRADAS = parametro `EntryEndTime`, con base provisional **13:30 NY (4 h)** y variante **14:30 NY (5 h)**; la eleccion final se apoya en el perfil de volumen por hora de la tarea 215 (DAVID pidio ver las horas con mas volumen). [SUPUESTO sobre el reparto] una entrada abierta antes de `EntryEndTime` sigue gestionandose hasta su stop, el cruce contrario o las 15:00. Esto sustituye al "plano a las 15:55" original.
6. **Tamano.** 1 contrato MNQ, contrato continuo, sin optimizar (EMA fija en 9 y 20). Fechas: primer 70 % en muestra (in-sample, IS), ultimo 30 % fuera de muestra (OOS), reportados por separado.
7. **Costos.** Comision y slippage son parametros de la estrategia, nunca constantes en el codigo. Slippage por defecto 1 tick por lado. La comision la da DAVID: queda en blanco, no se inventa.
8. **Metricas** por version, por timeframe, IS y OOS: operaciones, win rate, ganancia media, perdida media, factor de beneficio, resultado neto, drawdown maximo, distancia media del stop. Mas la tasa base de entradas aleatorias con la misma regla de stop. Ningun resultado se declara probado ni se promete rendimiento.
9. **Limite de datos.** Los ticks historicos de NinjaTrader llegan a cerca de 1 ano; las barras de minuto llegan hasta donde el proveedor de datos permita. El primer paso registra el rango real por timeframe antes de cualquier prueba, y la prueba usa solo ese rango real.
10. **IPS.** Ver seccion 9.

Timeframes: 1, 2 y 5 minutos. Instrumento: **MNQ** (cambio confirmado por DAVID el 2026-12-13: "es siempre MNQ", es donde opera). Sustituye a "NQ (no MNQ)" en toda esta spec y en `plan.md`: donde se lea NQ, se entiende MNQ. TickSize 0.25, 1 punto = 2 USD.

## 4. Fuera de alcance (etapa 1)

- Zonas de oferta y demanda (0 a 2 toques), scalper rango 100 con Smooth Trend 12-12: etapas posteriores.
- Reglas de mentores que chocan (Erixon sin indicadores, sesgo diario/semanal, setups A y B, segundo golpe, Win 10).
- Take profit, break even, trailing, promediar, mas de 1 contrato.
- Limite de operaciones por dia y perdida diaria maxima (no hay regla de DAVID para esta etapa; se registra cuantas operaciones hay por dia).
- Optimizacion de parametros: ninguna. La optimizacion de NinjaTrader solo se usa para iterar semillas del baseline aleatorio (seccion 5, R12), nunca sobre el periodo de la EMA ni el swing.
- Simulador, cuentas reales, NQ y otros instrumentos, datos de Yahoo o sinteticos.
- Replay de ticks (solo ~1 ano de ticks; el test se hace con barras de minuto).

## 5. Requisitos (MUST = obligatorio)

**Datos y rango**
- R1. MUST existir `data-range.csv` ANTES de cualquier backtest, con por timeframe (1, 2, 5): primera y ultima barra, numero de barras, numero de sesiones, sesiones faltantes o incompletas, fechas de roll, proveedor de datos y merge policy configurada. Si un timeframe no tiene datos, se escribe "sin datos" y no se prueba. No se rellena ni se estima nada.
- R2. MUST el test usar solo el rango registrado en R1, por timeframe. Los rangos pueden diferir entre timeframes; el reporte los muestra lado a lado y avisa que no son el mismo periodo.
- R3. MUST fijarse `split.json` antes de correr: por timeframe, la fecha que deja el primer 70 % de las sesiones de trading en IS y el ultimo 30 % en OOS (despues de descontar el calentamiento, R6). Una vez escrito no se mueve. El split se hace por sesiones, no por numero de operaciones.

**Senal y entrada**
- R4. MUST la EMA ser la EMA estandar de NinjaTrader 8 sobre el cierre (alfa = 2 / (periodo + 1)), calculada sobre todas las barras del grafico. [SUPUESTO] El grafico usa la plantilla de horas completas (ETH, 24 h), igual que el grafico que DAVID ve, y la estrategia solo opera dentro de la ventana de R7. Alternativa: EMA solo con barras RTH.
- R5. MUST la senal evaluarse solo con barras cerradas (Calculate = OnBarClose). Estado de lado: "encima" si cierre > EMA, "debajo" si cierre < EMA; un cierre exactamente igual a la EMA no cambia el estado. Cruce alcista = el estado pasa de debajo a encima. Cruce bajista = espejo. Entrada con orden de mercado ejecutada en la apertura de la barra siguiente.
- R6. MUST haber un calentamiento: no se genera ninguna senal en las primeras 200 barras del rango, igual para EMA 9 y EMA 20 (mismas fechas de arranque).
- R7. MUST aceptarse una entrada solo si la barra de entrada abre a las 09:30 de Nueva York o despues y antes de `EntryEndTime` (base 13:30 NY, variante 14:30; ver decision 5). Un cruce fuera de la ventana no se opera ni se guarda para despues. Las horas se evaluan en America/New_York, convertidas desde la zona horaria de la plataforma (no se asume que el PC este en hora de Nueva York).

**Stop por estructura (definicion exacta)**
- R8. MUST usarse esta definicion, con TickSize de MNQ = 0.25:
  - Fuerza = 3. Una barra `k` es **swing low** si `Low[k]` es estrictamente menor que los 3 minimos anteriores (`k-1, k-2, k-3`) y estrictamente menor que los 3 minimos posteriores (`k+1, k+2, k+3`). **Swing high** es el espejo con maximos. Un empate NO es swing.
  - Un swing en la barra `k` queda **confirmado** al cierre de la barra `k+3`. Antes de eso no existe para la estrategia. El swing se ubica en la barra `k`, no en la `k+3`.
  - En el cierre de la barra de senal `t`, el stop es el **ultimo swing confirmado** (el de mayor `k` con `k+3 <= t`): largo usa swing low, corto usa swing high.
  - Precio del stop = nivel del swing menos `StopBufferTicks` x 0.25 en largo (mas en corto). [SUPUESTO] `StopBufferTicks` = 0 por defecto, es parametro.
  - **Stop valido** solo si queda del lado protector del cierre de la barra de senal (largo: stop menor que el cierre; corto: stop mayor). Si no hay swing todavia o no es valido, NO se opera: se anota en `skipped_*.csv` con motivo `NO_VALID_STOP` y la barra.
  - El stop se calcula una vez en la senal, se envia como orden stop al ejecutarse la entrada y no se mueve nunca.
  - No hay tope ni minimo de distancia en la etapa 1. Se registra la distancia en puntos y la edad del swing en barras.
- R9. MUST la distancia del stop de cada operacion registrarse como `|precio de entrada real - precio del stop|` en puntos.

**Salida**
- R10. MUST salirse por el primero de: (a) stop tocado; (b) cruce contrario de la EMA cerrado en la barra `t`, con salida a mercado en la apertura de `t+1`; (c) fin de sesion: salida a mercado en la apertura de la primera barra cuya hora de apertura sea >= 15:00 NY (`ForceFlatTime`, una hora antes del cierre de las 16:00; parametro). Con barras de 1, 2 y 5 min las 15:00 caen justo en una apertura de barra, sin desviacion. En dias de cierre anticipado la hora de plano es una hora antes del cierre real de ese dia: 12:00 NY si cierra a las 13:00 (51 dias del historial) y 12:15 NY si cierra a las 13:15 (15 dias), segun la regla de DAVID de una hora antes del cierre. Se registra el dia con `EARLY_CLOSE`. La lista de esos dias, con su hora de cierre real, la entrega la tarea 215 desde los datos (`early-close-days.csv`, 66 dias) y se pasa a la estrategia en el parametro `EarlyCloseDays`.
- R11. MUST un cruce contrario con posicion abierta cerrar la posicion y abrir la posicion contraria en la misma apertura, si el stop de la nueva es valido (R8). Si no es valido, solo se cierra y se anota el salto. Tras un stop, no se reabre hasta el siguiente cruce.
- R11b. MUST la convencion dentro de una barra ser pesimista: si una barra toca el stop y tambien cualquier otra condicion, se asume que el stop se toco primero. Si la barra abre mas alla del stop (hueco), el relleno es en la apertura, no en el nivel del stop. [SUPUESTO] El motor de NinjaTrader lo hace asi; Vera lo comprueba con un caso real.

**Tasa base aleatoria**
- R12. MUST existir un modo `RandomEntry` en la misma estrategia: con una semilla fija, entra con direccion al azar (50/50) en una barra elegible al azar (misma ventana R7, una posicion a la vez, mismo calentamiento), con la MISMA regla de stop de R8 y salida por stop o fin de sesion (sin salida por cruce de EMA: la aleatoria no tiene EMA). La probabilidad de entrada por barra se calibra por timeframe con el numero medio de operaciones de las dos versiones EMA. Se corren 200 semillas por timeframe. Se reporta mediana y percentiles 5 y 95 del factor de beneficio y de la expectativa por operacion (por operacion, no neto, porque el numero de operaciones no es igual) para IS y OOS. Limite conocido: la salida difiere de la de la EMA, asi que la comparacion es aproximada y se rotula asi.

**Costos y registro**
- R13. MUST `SlippageTicks` (defecto 1 por lado) y `CommissionPerSideUSD` ser parametros editables. `CommissionPerSideUSD` sale en blanco: sin cifra de DAVID, las columnas con comision van vacias y el reporte muestra resultado bruto y neto de slippage, rotulado "sin comision". No se aplica ninguna cifra de comision no entregada por DAVID, ni de tablas publicas. El slippage y la comision se aplican en un solo lugar (sin doble conteo entre la estrategia y el Strategy Analyzer).
- R14. MUST cada operacion quedar en un CSV por corrida (`trades_{modo}_{ema}_{tf}.csv`) con: id, modo, periodo EMA, timeframe, semilla, direccion, hora de senal, hora de entrada, precio de entrada, precio del stop, hora y edad en barras del swing, distancia del stop en puntos, hora y precio de salida, motivo de salida (`STOP`, `OPPOSITE_CROSS`, `SESSION_END`, `EARLY_CLOSE`), resultado bruto en puntos, slippage, comision (vacia si no hay), neto en USD, MAE y MFE en puntos, fecha de trading, segmento (IS/OOS). Horas en Nueva York. MNQ: 1 punto = 2 USD, 1 tick (0.25) = 0.50 USD (valores de contrato, parametros de la estrategia, no constantes en el codigo).
- R15. MUST las senales descartadas quedar en `skipped_*.csv` (hora, direccion, motivo).

**Metricas y reporte**
- R16. MUST el reporte entregar, por version (9, 20) x timeframe (1, 2, 5) x segmento (IS, OOS): operaciones, win rate, ganancia media, perdida media, factor de beneficio, resultado neto (en puntos y USD), drawdown maximo sobre la curva de operaciones cerradas (cada segmento empieza en 0), distancia media del stop. Ademas: mediana de la distancia del stop y su reparto en `<25`, `25-70`, `>70` puntos (comparacion con Polanco), operaciones omitidas por `NO_VALID_STOP` y su porcentaje, y operaciones por dia.
- R17. MUST toda cifra ir acompanada de su numero de operaciones. Con menos de 100 operaciones en un segmento se rotula "muestra insuficiente". El reporte no usa las palabras "probado", "demostrado" ni promete rendimiento: usa "en esta muestra, con estos costos".
- R18. SHOULD el reporte dar un intervalo de confianza (bootstrap por dias) de la diferencia de expectativa por operacion entre EMA 9 y EMA 20. Si el intervalo incluye cero, el reporte dice que la muestra no distingue las dos.

## 6. Historias de usuario

**P1: Registrar el rango real de datos.**
Dado NinjaTrader conectado a su proveedor, cuando se corre la auditoria para 1, 2 y 5 min, entonces existe `data-range.csv` con el rango real, huecos y rolls por timeframe, y `split.json` con las fechas fijadas. Si no hay datos, dice "sin datos" y no se corre nada.

**P1: Correr las dos EMA con reglas identicas.**
Dado el rango real y el split, cuando se corre la estrategia con EMA 9 y con EMA 20 en un timeframe, entonces ambas usan las mismas fechas, el mismo calentamiento y los mismos costos, y generan su CSV de operaciones; el unico campo de configuracion distinto es el periodo.

**P1: Stop por estructura sin mirar al futuro.**
Dado un cruce en la barra `t`, cuando se calcula el stop, entonces usa solo swings confirmados hasta `t` (`k+3 <= t`). Prueba: truncar los datos en un dia D, recalcular, y las operaciones hasta D no cambian.

**P1: Resultados separados IS y OOS.**
Dado el CSV, cuando Hugo calcula, entonces cada metrica sale por separado para IS y OOS, con su numero de operaciones.

**P2: Comparar contra la tasa base aleatoria.**
Dado el modo aleatorio y 200 semillas, cuando se compara, entonces el reporte muestra donde cae cada EMA frente a la distribucion aleatoria, con el aviso de salida distinta.

**P2: Comparar el stop con Polanco.**
Dado `StopDistancePts`, cuando se reporta, entonces se ve que parte de las operaciones tiene stop menor a 25, entre 25 y 70, o mayor a 70 puntos.

**P3: Diferencia con intervalo de confianza.** Ver R18.

## 7. Criterios de aceptacion (los que usa Vera)

- [ ] CA1: `data-range.csv` y `split.json` existen y estan fechados antes del primer CSV de operaciones.
- [ ] CA2: la unica diferencia de configuracion entre las corridas de EMA 9 y EMA 20 es el periodo (revision de parametros guardados).
- [ ] CA3: Vera reproduce a mano en el grafico al menos 10 operaciones por timeframe (incluye largo y corto, una por stop, una por cruce contrario, una por fin de sesion) y coinciden en hora, precio de entrada y stop.
- [ ] CA4: prueba de truncado superada (R8 y P1).
- [ ] CA5: prueba de hora: un dia de invierno y uno de verano, incluidos los dias de cambio de hora, muestran la apertura 09:30 NY en la barra correcta aunque el PC este en otra zona. Un medio dia (cierre anticipado) sale con `EARLY_CLOSE`.
- [ ] CA6: prueba de hueco: una operacion con stop rellenado en la apertura de una barra con hueco, no en el nivel.
- [ ] CA7: sin comision de DAVID, ninguna columna de comision tiene numero y el reporte lo rotula.
- [ ] CA8: ninguna cifra de costo esta fija en el codigo (busqueda en el fuente).
- [ ] CA9: el reporte tiene todas las metricas de R16 para las 12 combinaciones con datos, el rotulo de R17 y el baseline de R12.
- [ ] CA10: no hay informacion de ninguna fuente distinta de NinjaTrader en los resultados.
- [ ] CA11: el CSV de una corrida y el Strategy Analyzer coinciden en numero de operaciones y resultado bruto (tolerancia: 0 operaciones de diferencia).

## 8. Supuestos y riesgos

| Marca | Detalle |
|---|---|
| [SUPUESTO] | Entradas de 9:30 NY hasta `EntryEndTime` (13:30 base, 14:30 variante); plano a las 15:00 NY (decision 5, actualizada) |
| [SUPUESTO] | EMA calculada en grafico 24 h; operar solo en la ventana |
| [SUPUESTO] | `StopBufferTicks` = 0 |
| [SUPUESTO] | Contrato continuo con "Merge back adjusted" si el proveedor lo permite: conserva las diferencias en puntos (el stop y el P&L en puntos son reales) pero cambia el nivel absoluto. Se registra lo realmente configurado |
| [SUPUESTO] | Con barras de minuto no se conoce el orden dentro de la barra: se aplica la convencion pesimista (R11b) |
| [RISK] | EMA 9 en 1 min cruza muchisimas veces: muchos cruces seguidos, costos dominantes. Es resultado, no error |
| [RISK] | El ultimo swing confirmado puede quedar del lado equivocado en reversiones rapidas, lo que omite operaciones (R8). Si las omitidas superan el 30 %, Hugo lo marca y DAVID decide la regla en la etapa 2 |
| [RISK] | Un swing viejo da stops enormes. No se limita en la etapa 1; se reporta la distribucion |
| [RISK] | Rango de datos distinto por timeframe: no comparar timeframes como si fueran el mismo periodo |
| [RISK] | Seis combinaciones y dos segmentos: con una sola diferencia de EMA no se declara ganador si la muestra no distingue (R18) |

## 9. IPS

El proyecto IPS no existe (`ips_read` responde que no hay proyecto de tipo ips). Por tanto no hay ninguna regla del IPS que aplique a un backtest, y esta prueba no usa dinero real ni cuentas. Los limites de la estrategia del proyecto 2 (250 USD por operacion, 2 contratos, 2 operaciones por dia) son preferencias de DAVID para otra estrategia, no reglas del IPS, y no se aplican aqui. Antes de pasar a simulador o dinero real (fuera de esta etapa) hace falta un IPS con perdida diaria y drawdown maximos.

## 10. Estimaciones (tiempo de maquina)

Ver `plan.md`, tabla de tareas. Total aproximado: 7 a 11 horas de maquina, de las cuales 1 a 3 horas son espera de NinjaTrader (descarga de datos y corridas).

## 11. Pendientes que solo DAVID puede responder

Actualizacion 2026-12-13: DAVID confirmo MNQ y que su proveedor de datos es Rithmic y Tradovate. Inventario verificado en el PC (solo lectura de nombres de archivo, `Documents\NinjaTrader 8\db\minute`): hay velas de 1 minuto de MNQ por contrato trimestral desde 2019-05-05 hasta 2026-12-11 (`MNQ 06-19` a `MNQ 12-26`). Las de 2 y 5 minutos las construye NinjaTrader desde las de 1 minuto, asi que el rango es el mismo en los tres timeframes. NO verificado: huecos dentro de cada contrato, de que proveedor vino cada tramo, ni el merge policy. Eso es la tarea 215, que ya no necesita descargar historia: audita lo que hay. Los archivos NQ estan incompletos (por ejemplo `NQ 06-24` solo tiene 13 dias): no se usan.

1. Cifra de comision por lado y por contrato MNQ (todo incluido o no). PENDIENTE.
2. ~~Proveedor de datos~~ Respondido: Rithmic y Tradovate. Falta que la tarea 215 registre que proveedor sirvio cada tramo.
3. ~~Horario~~ Respondido el 2026-12-13: entradas desde 9:30 NY con maximo 4 a 5 horas, plano a las 15:00 NY. Falta que DAVID confirme la hora final de entradas (13:30 o 14:30) cuando vea el perfil de volumen de la tarea 215.
4. EMA en grafico 24 h (propuesto) o solo con barras de horario regular.
5. Confirmar `StopBufferTicks` = 0 (stop justo en el nivel del swing) o un tick mas alla.
6. Confirmar contrato continuo con "Merge back adjusted".
