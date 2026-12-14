# Volumen de MNQ por hora y por tramo de 30 min (sesion 9:30 a 16:00, hora de Nueva York)

Todo calculado con codigo (`projects/ema-9/codigo/mnq_parte4.py`) sobre `export/MNQ_12-26.csv`. Tablas completas: `volumen-por-hora.csv` (por tramo, por ano y total), `volumen-por-hora-resumen.csv` (acumulados y hora del 80 %), `volumen-por-hora-dias.csv` (dias usados y apartados por ano).

## Que significa la hora del CSV (no desplazar los tramos una vela)
- La columna `ny_time_close` es la hora de CIERRE de la vela, en hora de Nueva York. La vela marcada 09:31 cubre 09:30:00 a 09:31:00; la marcada 16:00 cubre 15:59 a 16:00.
- Por eso el tramo 09:30-10:00 son las velas con hora 09:31 a 10:00 (30 velas), y el tramo 15:30-16:00 son las velas 15:31 a 16:00. La vela "09:30" es el ultimo minuto antes de la apertura y NO entra.
- [MEDIDO] Comprobacion: en los 8 anos, en invierno (EST) y verano (EDT), el minuto con mas volumen MEDIO entre 9:00 y 10:00 es el 09:31 en los 16 grupos ano x regimen (no se afirma que lo sea cada dia; en 5 de los 15 lunes tras cambio de hora la vela 09:32 supera a la 09:31) (volumen medio 1.500 a 16.800 contratos segun el ano, contra 240 a 3.500 en la vela 09:30). Si el reloj estuviera corrido una hora, el pico saldria en 08:31 o 10:31. Tabla: `prueba-zona-horaria.csv`.
- [MEDIDO] Cambios de hora (15 casos, marzo y noviembre de 2019 a 2026): cero velas entre 17:01 y 18:00 en toda la serie; la primera vela del domingo es 18:01 y el lunes siguiente la vela 09:31 supera a la 09:30 en los 15 casos (sin salto de una hora; el maximo exacto del lunes cae en 09:31 en 10 de 15 y en 09:32 en los otros 5). Tabla: `prueba-cambio-de-hora.csv`. Los cambios caen en el cierre del fin de semana, por eso no hay hora ambigua.

## Dias usados
- Perfil principal, rango utilizable (desde 2020-03-02 a 2026-12-11): **1.662 dias**. Las cifras por ano usan los dias de cada ano (2019: 161, 2020: 240, 2021: 246, 2022: 247, 2023: 247, 2024: 247, 2025: 242, 2026: 233).
- Se apartan: dias de cierre anticipado (66), sin RTH o truncados (8), dias con 5 o mas minutos seguidos sin vela en RTH (15, entre ellos 2020-03-09/12/16/18 y 2026-06-11/06-25/07-17), y sesiones de roll con contrato delgado (el contrato nuevo tenia menos de la mitad del volumen del viejo: 16 marcadas en toda la serie, 12 de ellas sin otro motivo de exclusion). Detalle por ano en `volumen-por-hora-dias.csv`.
- Un minuto sin vela dentro de un dia aceptado cuenta como volumen 0 (no hubo operaciones).
- La cifra de la fila "util" sale de los mismos 1.662 dias en todos los tramos.
- Nota de la revision de Vera (tarea 218): ella conto 1.674 dias porque no aparto los 12 dias de roll con contrato delgado sin otro motivo (2020-06-11, 2020-09-10, 2020-09-11, 2020-12-10, 2021-03-11, 2021-06-10, 2021-09-09, 2021-12-09, 2022-03-10, 2022-06-09, 2022-09-08, 2026-06-12; recontados por Joel desde `roll-sesiones-solape.csv`, `sesiones-excluidas.csv` y `early-close-days.csv`). 1.674 - 12 = 1.662: la cifra correcta del perfil publicado es 1.662. Con 1.674 los porcentajes acumulados salen 72,40 / 82,61 / 87,81 (la diferencia de 0,01 en 14:30 es por esos 12 dias).

## Volumen por tramo de 30 min, rango utilizable (1.662 dias)
| Tramo | Contratos medios por dia | % de la sesion | % acumulado desde 9:30 |
|---|---|---|---|
| 09:30-10:00 | 165.502 | 16,73 | 16,73 |
| 10:00-10:30 | 128.377 | 12,98 | 29,71 |
| 10:30-11:00 | 102.587 | 10,37 | 40,08 |
| 11:00-11:30 | 83.616 | 8,45 | 48,53 |
| 11:30-12:00 | 70.246 | 7,10 | 55,63 |
| 12:00-12:30 | 60.234 | 6,09 | 61,72 |
| 12:30-13:00 | 53.271 | 5,39 | 67,11 |
| 13:00-13:30 | 52.379 | 5,29 | 72,40 |
| 13:30-14:00 | 48.408 | 4,89 | 77,30 |
| 14:00-14:30 | 52.624 | 5,32 | 82,62 |
| 14:30-15:00 | 51.371 | 5,19 | 87,81 |
| 15:00-15:30 | 53.034 | 5,36 | 93,17 |
| 15:30-16:00 | 67.568 | 6,83 | 100,00 |

Por hora (reloj): 09:30-10:00 16,7 % (media hora); 10-11 23,4 %; 11-12 15,6 %; 12-13 11,5 %; 13-14 10,2 %; 14-15 10,5 %; 15-16 12,2 %.

## Lectura para DAVID
- El volumen esta cargado al inicio: la primera hora y media (9:30 a 11:00) es el 40 % de la sesion; hasta las 11:30 ya va el 48,5 %.
- A partir de las 12:30 el volumen es casi plano, entre 4,9 % y 5,4 % por tramo de 30 min (unos 1.600 a 1.750 contratos por minuto), con el minimo en 13:30-14:00 (4,89 %). Despues sube en 15:30-16:00 (6,83 %).
- El 80 % del volumen del dia se acumula hacia las **14:15** (perfil agregado; mediana de los dias 14:10, rango entre cuartiles 13:55 a 14:27). Por ano la hora va de 14:02 (2026) a 14:34 (2020).
- Acumulado desde 9:30: hasta 13:30 = **72,4 %**; hasta 14:30 = **82,6 %**; hasta 15:00 = **87,8 %**. Queda 12,2 % entre 15:00 y 16:00, despues de que todo este plano.
- Entradas hasta 13:30 contra 14:30: la hora extra (13:30 a 14:30) aporta 10,2 puntos porcentuales de volumen (4,89 + 5,32). Los tramos 13:00-13:30 (5,29 %) y 14:00-14:30 (5,32 %), que son el ultimo tramo de cada ventana, tienen casi el mismo volumen por minuto (1.746 contra 1.754 contratos). Es decir: no hay una caida de liquidez que penalice entrar entre 13:30 y 14:30; de 12:30 a 15:30 los tramos se mantienen entre 4,9 % y 5,4 %. El volumen NO decide por si solo entre 13:30 y 14:30: la diferencia es 10 puntos de sesion adicionales, con liquidez plana. La decision depende del resultado del backtest y de lo que DAVID quiera dedicar (4 h contra 5 h).
- Estabilidad: la forma se repite cada ano. El acumulado hasta 13:30 va de 68,7 % (2020) a 75,1 % (2026) y hasta 14:30 de 79,3 % a 84,4 %. En 2026 el volumen esta mas concentrado en la manana.

## Limites
- [MEDIDO] Es el volumen del contrato continuo que NinjaTrader sirve en cada fecha, no el volumen total del mercado. En los 4 a 8 dias antes del roll el contrato que vence aun tiene la mayor parte del volumen y el nuevo aun no se ve en la serie; el nivel diario (no la forma) puede quedar subestimado en esas sesiones. No se puede medir cuanto, porque el contrato nuevo antes del roll no esta en los archivos.
- El nivel crece mucho con los anos (media por sesion: 142.000 en 2019, 445.000 en 2020, 1.008.000 en 2022, 1.701.000 en 2026). Por eso se reporta tambien el porcentaje, que es comparable entre anos.
- 2019 y 2020: los porcentajes salen de pocos contratos por minuto (mediana 142 a 462 contratos por vela de 1 min hasta febrero de 2020). Son fiables como forma, pero la serie queda fuera del rango utilizable propuesto.
- 2026 llega hasta el 2026-12-11.
