# STR-001 EMA9 MNQ intradía

- Code: STR-001
- Name: EMA9 MNQ intradía
- Bank id: 1
- Created by: strategy-creator (strategy in pandas, flow of Hokma 1.3.0)
- Folder: service/strategies/STR-001-ema9-mnq-intrad-a

# EMA9 MNQ intradía (v1, ruptura fallida / EMA 9)

Fuente: proyecto 2, carpeta estrategia-ema9-ruptura-fallida-mnq (reglas.md y spec/ema9-ruptura-fallida.md), según el resumen de reglas v1 de DAVID VIVAS. Horas en America/New_York.

## Qué opera
- MNQ (Micro E-mini Nasdaq-100), 2 USD por punto, tick de 0.25.
- El backtest corre sobre **velas de 5 min** (ejecución y gestión). Dentro de la estrategia se arman las velas de 15 min (señal), de 60 min (zonas), diarias (sesión Globex, `session_id`) y semanales. Solo se usan velas completas.
- No usa velas de rango.

## Sesgo (proxy) — parámetro `bias_filter = 1` (regla v1)
- Semanal: semana de trading de lunes a viernes (fecha de trading = hora NY + 6 h). ALCISTA si el cierre de la última semana completa está sobre su EMA 10 **y** el último swing high y el último swing low confirmados (pivote de 2 velas por lado) son más altos que los anteriores. BAJISTA es el caso simétrico. Si no se cumple ninguno, NEUTRO.
- Diario: igual, con la sesión Globex como día, EMA 20 y pivote de 3. Solo usa sesiones completas, nunca la sesión en curso.
- Dirección permitida = la del semanal, siempre que el diario no sea el opuesto. Si el semanal es NEUTRO, no se opera.
- `bias_filter = 0` apaga el sesgo y evalúa las dos direcciones. Existe **solo** porque la prueba fija de 10 sesiones no puede calcular el sesgo semanal. **No es la v1. Todo backtest de v1 debe pasar `params = {"bias_filter": 1}`.**

## Zonas (proxy)
- Demanda (para largos): mínimo de la sesión Globex anterior y swing lows de velas de 60 min (pivote 3, confirmados al cerrar la vela de 60 min número 3 posterior) de la sesión actual y las 4 anteriores (5 sesiones).
- Oferta (para cortos): máximo de la sesión anterior y swing highs de 60 min con la misma regla.
- Franja: nivel ± `zone_width`/2 (10 puntos de ancho total).
- Interpretación para revisar: "día previo" = sesión Globex previa, no solo la RTH. Demanda = niveles de mínimos y oferta = niveles de máximos.

## Acumulación
- Al menos `acc_bars` (3) velas de 15 min cerradas y consecutivas, que terminan en la vela anterior a la señal y tocan la franja de un mismo nivel (máximo ≥ borde inferior y mínimo ≤ borde superior), con rango conjunto (máximo de máximos − mínimo de mínimos) ≤ `acc_range` (40 puntos). Si hay varias, vale la secuencia más larga que cumple. Ese rango es el "rango" del setup B.

## Entradas
- Setup A: hay acumulación válida en una zona a favor del sesgo y la vela de 15 min cierra por encima de la EMA 9 (largo) con el cierre anterior ≤ EMA 9. Para cortos, cierre por debajo con el anterior ≥ EMA 9. Esa vela es la señal y la vela de impulso.
- Setup B: con acumulación válida, una vela de 15 min cierra fuera del rango a favor del sesgo (largo: cierre > máximo del rango). Después, una vela de 15 min toca la EMA 9 con su mínimo (largo) y cierra sobre la EMA con cuerpo alcista (cierre > apertura). Esa es la señal y la vela de impulso. El setup caduca si pasan más de `b_expiry` (8) velas desde la ruptura o si una vela cierra otra vez dentro del rango (largo: cierre ≤ máximo del rango). Para cortos es simétrico.
- Si A y B se dan en la misma vela, vale A.
- Ventana: la señal (cierre de la vela de 15 min = hora de entrada) debe caer entre 09:20 y 11:00, ambos incluidos. En la práctica son los cierres de 09:30 a 11:00.
- Entrada a mercado en la apertura de la vela de 5 min siguiente al cierre de la vela de 15 min.
- Una posición a la vez. Máximo 2 entradas por día (fecha NY).

## Salida (stop, objetivo, contratos)
- **Stop inicial**: mínimo de la vela de impulso − 0.25 (largo) o máximo + 0.25 (corto). Va en la columna `stop` en la vela de la señal, como orden de stop del motor. Si queda a distancia ≤ 0 del cierre de la señal o del lado equivocado, la señal se descarta. Si mide más de `max_stop` (125 puntos), también se descarta.
- **Gestión por escalones de R** (R = apertura de entrada − stop inicial): al tocar +1R el stop pasa a break-even. Al tocar +kR con k ≥ 2, el stop pasa a entrada + (k−1)R. En corto es simétrico. Si en una vela de 5 min se tocan el stop y un escalón, se asume que el stop va primero. El stop nuevo rige desde la vela siguiente.
- **Limitación del motor**: el motor de pandas solo fija el stop en la vela de la entrada (no hay trailing ni break-even). El stop inicial lo ejecuta el motor al precio del stop. El stop movido (BE y escalones) se emula dentro de `generate_signals`: cuando una vela de 5 min toca el stop movido, se emite `exit_long`/`exit_short` y se sale **a la apertura de la vela siguiente, no al precio del stop**. Esto es una aproximación declarada y puede dar un precio de salida mejor o peor que el real.
- **Sin objetivo fijo.**
- **Cierre forzado**: señal de salida al cierre de la vela de 15:50, que se ejecuta en la apertura de la vela de 15:55. Por seguridad, si la posición sigue abierta en otra sesión, sale en la primera vela.
- **Contratos**: la regla v1 pide 2 contratos si el stop mide hasta 62.5 puntos (250 USD) y 1 contrato si mide más de 62.5 y hasta 125. **El motor solo tiene el sizer `fixed_contracts`**, así que el tamaño variable no se puede expresar. El backtest corre con 1 contrato fijo (resultado por contrato) y descarta los stops de más de 125. El tamaño 2/1 queda pendiente de un sizer por riesgo.

## Parámetros (valores iniciales de la v1; NO se optimizan)
bias_filter = 1 (en v1), ema_n = 9, acc_bars = 3, acc_range = 40, zone_width = 10, b_expiry = 8, max_stop = 125. Fijos en el código: 0.25 de colchón en el stop, 2 entradas por día, ventana 09:20–11:00 y cierre 15:55.

## Costos del backtest
Tabla de comisiones del broker que ofrezca la herramienta (schwab) y slippage de 1 tick por lado.

## Lo que no debe hacer
- Promediar, usar más de 2 contratos, abrir más de una posición a la vez o más de 2 entradas por día.
- Usar la vela en curso de 15 min, 60 min, del día o de la semana. Mirar el futuro.
- Optimizar los parámetros en la v1.
- Correr la v1 con `bias_filter = 0`.
- Operar dinero real: esto es solo investigación y backtest.


## Versions

| Version | File | sha256 | Author | Reviewer | Verdict | Date |
|---|---|---|---|---|---|---|
| v1 | versions/v1/strategy.py | 289f8f7bfe34b772b47d87f29aaa3987b8f5a695241d8435be20c61b2a4b55b0 | strategy-creator | hokma-checks | checks passed: ready for backtest and optimizer; Ben before paper | 2026-11-30 |
