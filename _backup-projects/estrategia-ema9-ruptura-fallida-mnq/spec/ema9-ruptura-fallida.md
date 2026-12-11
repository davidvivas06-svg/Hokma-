# Spec (BORRADOR): Estrategia EMA 9 - Ruptura fallida en MNQ

**Fecha:** 2026-11-19 (actualizado tras las respuestas de DAVID) | **Estado:** Borrador, NO apto para Joel hasta que DAVID apruebe `reglas.md` | **Proyecto:** 2
**Autor:** Diego

> Las reglas exactas estan en `reglas.md` (carpeta del proyecto). Esa es la fuente de verdad de
> parametros; este spec la resume. Los proxies de sesgo y zona son HIPOTESIS DE CODIFICACION,
> no reglas de DAVID. No hay IPS: el tope de 250 USD, 2 contratos y 2 operaciones por dia son
> preferencias de DAVID, candidatas para el IPS.

## 1. Objetivo

Determinar con un backtest honesto si el patron "ruptura fallida con EMA 9" en MNQ a 5 minutos
tiene ventaja estadistica, y en caso positivo dejarlo listo para simulador. [VERIFIED] segun
las tareas 1 a 5 del proyecto. Es validacion de una idea, no una estrategia aprobada.

Referencia unica disponible: video `attachments/2026-11-10-intraday-vertical.mp4` (MNQ 12-26,
5 min, corto en 27,879 con objetivo 27,711.50). [RISK] El archivo no esta en la carpeta del
proyecto (carpeta vacia salvo .gitkeep); no se ha podido revisar.

## 2. Descripcion de la estrategia (segun DAVID; detalle en `reglas.md`)

La definicion anterior de "ruptura fallida" queda reemplazada: DAVID describio otra cosa.

1. Ventana de entradas 09:20-11:00 (hora de Nueva York, supuesto a confirmar).
2. Se valida el sesgo semanal y diario y solo se opera a favor del mayor (proxy objetivo en
   `reglas.md` C1, hipotesis de codificacion).
3. Setup A: precio en zona de oferta/demanda (proxy C2), acumulacion (C3) y cierre de vela de
   15 min a traves de la EMA 9.
4. Setup B: salida de rango, pullback a la EMA 9 y rechazo, entrada en continuacion.
5. Largo y corto. Stop por debajo (encima) de la vela de impulso, riesgo maximo 250 USD.
   Sin objetivo fijo: break-even a 1R y trailing por escalones de R. Maximo 2 operaciones por dia,
   maximo 2 contratos, todo cerrado antes del cierre.

## 3. Parametros a definir

| Parametro | Valor | Estado |
|---|---|---|
| Instrumento | MNQ (micro Nasdaq 100) | Dado por el titulo del proyecto |
| Timeframe | 5 min | Dado por la tarea 2 |
| Periodo EMA | 9, sobre cierre (supuesto) | Ver `reglas.md` F |
| Ventana de entradas | 09:20-11:00 ET (zona horaria supuesta) | Decidido (D1); zona en pregunta abierta 1 |
| Definicion de ruptura | Vela cerrada | Decidido (D2) |
| Disparador de entrada | Setup A y Setup B | Decidido (D4, D5); proxies en `reglas.md` C |
| Stop | Vela de impulso, riesgo max 250 USD | Decidido (D7); conflicto 250 USD vs 2 contratos en pregunta abierta 5 |
| Objetivo | Ninguno (el ejemplo del video no es regla) | Decidido (D8) |
| Gestion | BE a 1R, trailing por escalones de R | Decidido (D8) |
| Cierre forzado | 15:55 ET provisional | Pregunta abierta 2 |
| Tamano de posicion | Max 2 contratos MNQ, sin promediar en v1 | Decidido (D9, Hokma) |
| Comisiones y slippage | [A DEFINIR] por contrato y lado | Lo fija Joel/Hugo con DAVID (tarea 3) |
| Max operaciones por dia | 2 | Decidido (D9); alcance en pregunta abierta 4 |
| Datos | 1-2 anios, 5 min, contrato continuo, zona horaria explicita | Tarea 2 |

## 4. Criterios de aceptacion

Aplican cuando las reglas esten confirmadas (tarea 1 cerrada).

- [ ] CA1: existe `reglas.md` con cada parametro de la seccion 3 resuelto, sin ningun [A DEFINIR].
- [ ] CA2: cada regla es verificable sobre una vela de 5 min (entrada, stop, objetivo, salida por horario).
- [ ] CA3: los datos cubren el periodo pedido, con informe de huecos y cambios de contrato, y zona horaria documentada.
- [ ] CA4: el backtest incluye comisiones y slippage declarados, y no usa informacion futura (la EMA y el rango se calculan solo con velas cerradas).
- [ ] CA5: datos separados en entrenamiento y prueba; el reporte muestra ambos por separado.
- [ ] CA6: el reporte entrega todas las metricas de la seccion 5, y cada operacion es trazable en un CSV (fecha, entrada, stop, salida, motivo de salida, resultado).
- [ ] CA7: al menos una operacion del backtest se compara a mano con el ejemplo del video (27,879 a 27,711.50) si el video esta disponible.
- [ ] CA8: la decision "hay ventaja o no" la toma DAVID VIVAS con el reporte; ningun paso a simulador sin su aprobacion explicita.

## 5. Metricas para Hugo (cuando se active)

Hugo aun no esta activo. Periodo: entrenamiento y prueba por separado, mas total. Fuente: CSV de operaciones del backtest (tarea 3). Todas netas de comisiones y slippage, salvo la bruta indicada.

| Metrica | Definicion |
|---|---|
| Numero de operaciones | Total y por mes; minimo orientativo [A DEFINIR] para que la muestra cuente |
| Win rate | Ganadoras / total |
| Factor de beneficio | Ganancia bruta / perdida bruta |
| Expectativa por operacion | Media de P&L neto en USD y en R (necesita definicion de R = distancia al stop) |
| Ganancia y perdida media | Por operacion ganadora y perdedora; ratio |
| P&L neto total | USD y puntos |
| Drawdown maximo | USD y %, sobre curva de capital; duracion del drawdown |
| Racha perdedora maxima | Operaciones seguidas perdedoras y su perdida acumulada |
| Racha ganadora maxima | Idem |
| Tiempo medio en posicion | Velas de 5 min |
| Distribucion por hora y dia de semana | Operaciones y P&L |
| Sensibilidad a costes | P&L con slippage x0, x1, x2 |
| Estabilidad entrenamiento vs prueba | Diferencia de expectativa y factor de beneficio entre tramos |
| Resultado bruto vs neto | Para ver cuanto se come el coste |

## 6. Fuera de alcance

- Operar con dinero real.
- Optimizacion extensa de parametros (la tarea 4 solo prueba variantes acotadas).
- Otros instrumentos o timeframes.
- NinjaScript, salvo que el backtest sea positivo y DAVID lo apruebe (tarea 5, opcional).
- Reglas de riesgo del fondo: no hay IPS.

## 7. Decisiones tomadas

Respondidas por DAVID VIVAS (2026-11-19), detalle exacto en `reglas.md` seccion A:

- D1. (Ex pregunta 1) Ventana 09:20-11:00. Zona horaria no dicha: supuesto Nueva York.
- D2. (Ex pregunta 2) Ruptura con vela cerrada.
- D3. Sesgo: valida semanal y diario, opera solo a favor del sesgo mayor. Discrecional; v1 usa proxy (hipotesis de codificacion, pendiente de aprobacion).
- D4. (Ex pregunta 3) Setup A: zona de oferta/demanda, acumulacion y rompimiento de EMA 9 en 15 min.
- D5. (Ex pregunta 3) Setup B: salida de rango, pullback a EMA 9 con rechazo, continuacion.
- D6. (Ex pregunta 8) Largo y corto.
- D7. (Ex pregunta 4) Stop: riesgo max 250 USD, tipicamente 50-70 puntos, bajo la EMA o mejor bajo la vela de impulso (simetrico en corto), siempre protegido.
- D8. (Ex preguntas 5 y 6) Sin objetivo fijo; BE a 1R, stop a 1R al llegar a 2R, y asi sucesivamente.
- D9. (Ex preguntas 7 y 8) Max 2 operaciones por dia, todo cerrado antes del cierre, max 2 contratos.

Decisiones de Hokma (no cambiar): v1 sin promediar y con 2 contratos fijos; sesgo y zona se codifican con proxies objetivos marcados como hipotesis de DAVID por aprobar.

## 8. Preguntas abiertas para DAVID VIVAS (5)

1. Zona horaria y ventana: confirmas que 09:20-11:00 es hora de Nueva York y que es ventana de ENTRADAS (una operacion abierta a las 11:00 sigue hasta su stop o el cierre)?
2. Hora exacta de cierre forzado: 15:55 ET (provisional, antes del cierre de renta variable 16:00) u otra hora?
3. Proxies: apruebas (si/no, o cambio) el proxy de sesgo (`reglas.md` C1: EMA + estructura de swings, semanal manda, diario no puede ser opuesto) y el de zona (C2: maximo/minimo previo y swings de 60 min, franja de 10 puntos)?
4. Las 2 operaciones por dia son 2 entradas en total entre los dos setups y ambas direcciones, con una sola posicion abierta a la vez, y pueden usarse ambos setups el mismo dia?
5. Conflicto de riesgo (`reglas.md` E): con 2 contratos, 250 USD equivalen a 62.5 puntos (tu rango llega a 280 USD con 70). Eliges (a) 1 contrato si el stop esta entre 62.5 y 125 puntos [recomendado], (b) descartar senales con stop mayor a 62.5, o (c) aceptar hasta 280 USD?

## 9. Falta: IPS

No existe proyecto IPS. Sin el no hay perdida diaria maxima ni drawdown tolerable. Diego no los
inventa. Candidatas para el IPS, que son preferencias de DAVID y no reglas del IPS: 250 USD de
riesgo por operacion, maximo 2 contratos, maximo 2 operaciones por dia. Antes de pasar a
simulador (tarea 5) DAVID debe crear el IPS o confirmar limites explicitos.

## 10. Estimaciones (tiempo maquina)

| Tarea | Estimacion | Nota |
|---|---|---|
| 1 Reglas exactas | 15-20 min de agente + respuestas de DAVID | `reglas.md` escrito; falta la aprobacion de DAVID y las 5 preguntas abiertas |
| 2 Datos MNQ 5 min | 30-60 min | Depende de la fuente; si es export manual de NinjaTrader, espera a DAVID |
| 3 Codigo y backtest | 60-90 min | Con CSV de operaciones, costes y split train/test |
| 4 Revision y ajuste | 30-45 min | Con metricas de Hugo (seccion 5) |
| 5 Simulador / NinjaScript | Simulador: diario 20 min; NinjaScript: 90-120 min | Opcional, requiere aprobacion de DAVID e IPS |
