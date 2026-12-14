# split.json: calculo y fechas

```json
{"1": {"oos_start": "2024-11-25"}, "2": {"oos_start": "2024-11-25"}, "5": {"oos_start": "2024-11-25"}}
```
Escrito una vez; no se mueve. Codigo: `projects/ema-9/codigo/mnq_parte3.py` y `mnq_parte4.py` (sensibilidad). Serie: `export/MNQ_12-26.csv`. Sesion de trading = sesion con velas entre 9:30 y 16:00 NY.

## Por que el rango empieza el 2020-03-02 (criterio medido)
- [MEDIDO] En RTH (9:30 a 16:00) hay vela casi todos los minutos desde 2019 (cobertura 97 a 100 % por mes). Lo que cambia es la liquidez: la mediana de volumen por vela de 1 min en RTH es de 142 a 462 contratos entre 2019-05 y 2020-02 y de 608 contratos o mas en todos los meses desde 2020-03 (maximo mensual de velas planas desde 2020-03: 0,36 %; de velas con volumen <= 5: 1,41 %). Tabla: `volumen-mensual.csv`.
- Criterio: primer mes tal que ese mes y todos los siguientes tienen mediana de volumen por vela RTH >= 500 contratos. Resultado: 2020-03. Con el p10 de la vela >= 150 contratos tambien sale 2020-03.
- [SUPUESTO] El umbral de 500 lo elegi yo; no hay una regla de mercado. Sensibilidad (mismo criterio, otro umbral): 100 sale 2019-05; 200 y 300 salen 2020-01; 400 sale 2020-02; 500 y 600 salen 2020-03; 700 y 800 salen 2020-07; 1000 sale 2021-07. DAVID puede pedir otro umbral antes del primer backtest; el efecto en el split esta abajo.
- Ademas, las primeras velas de mayo de 2019 (volumen 1, apertura = maximo = minimo = cierre) estan en horario nocturno del lanzamiento del MNQ; quedan fuera.
- Rango de prueba: de 2020-03-01 18:01 (apertura de la sesion del 2020-03-02) a 2026-12-11 17:00 (ultima sesion completa).

## Calculo
1. Sesiones candidatas: las sesiones del rango con velas en RTH. Se descartan las que no tienen RTH (7), la truncada (2023-04-05, ultima vela 14:03) y las que tienen 5 o mas minutos seguidos sin vela en RTH (12 en el rango). Los 4 dias laborables sin ninguna vela (2025-12-26/29/30/31) no existen para el test. Lista y motivos: `sesiones-excluidas.csv`. Los medios dias SI cuentan como sesiones (la salida a las 12:00 la maneja R10).
2. Calentamiento (R6): 200 barras desde la primera barra del rango. Una sesion cuenta solo si su 9:30 es posterior al cierre de la barra 200. TF1: 2020-03-01 21:20; TF2: 2020-03-02 00:40; TF5: 2020-03-02 10:40, por eso con 5 min la primera sesion valida es el 2020-03-03.
3. n sesiones: TF1 1.731; TF2 1.731; TF5 1.730.
4. IS = redondeo(0,7 x n): TF1 1.212, TF2 1.212, TF5 1.211. OOS = el resto: 519, 519, 519.
5. `oos_start` = fecha de la primera sesion OOS = **2024-11-25** en los tres timeframes. IS: 2020-03-02 (TF5: 03-03) a 2024-11-22. OOS: 2024-11-25 a 2026-12-11.
- Barras 2 y 5 min: se agrupan desde 1 min por hora de cierre alineada al reloj de NY (cierre al multiplo de N minutos). La sesion abre a las 18:00 y las 9:30 son multiplo de 2 y 5, por lo que coincide con la construccion de NinjaTrader [SUPUESTO: NT8 alinea a la apertura de la sesion; no se comparo con un grafico de NT].

## Sensibilidad del split (`split-sensibilidad.csv`)
| Escenario | Sesiones TF1 | oos_start TF1/TF2 | oos_start TF5 |
|---|---|---|---|
| PRINCIPAL (inicio 2020-03-02) | 1.731 | 2024-11-25 | 2024-11-25 |
| sin excluir los dias con hueco RTH | 1.743 | 2024-11-22 | 2024-11-22 |
| excluyendo tambien sesiones de roll con contrato delgado (13 en el rango) | 1.719 | 2024-11-27 | 2024-11-28 |
| inicio 2019-05-06 (toda la serie) | 1.941 | 2024-08-28 | 2024-08-28 |
| inicio 2020-01-02 | 1.773 | 2024-11-06 | 2024-11-06 |
| inicio 2020-07-01 | 1.650 | 2024-12-30 | 2024-12-30 |
| inicio 2021-07-01 | 1.394 | 2025-04-21 | 2025-04-21 |

Efecto: tomar toda la serie (con la liquidez baja de 2019) adelanta el OOS unos 3 meses; la decision sobre los 4 dias de marzo de 2020 y los roll delgados mueve el OOS 1 a 3 sesiones.

## Avisos
- Los dias 2020-03-09, 12, 16 y 18 se apartan por el hueco de 13 a 14 minutos en RTH. Coinciden con fechas de paradas de mercado de la crisis de marzo de 2020 (de memoria, no verificado en los datos): son mercado real, no necesariamente datos faltantes. Se apartan por prudencia; quita 4 de los dias mas volatiles de IS. Si DAVID prefiere incluirlos, el oos_start pasaria a 2024-11-22 (fila "sin excluir los dias con hueco": mezcla estos 4 con otros 8).
- Las sesiones de roll con contrato delgado (13 en el rango, la mayoria hasta 2022-09) NO se excluyen del test: son datos reales pero en un contrato de baja liquidez. Lista: `roll-sesiones-solape.csv` (columna `contrato_delgado`).
