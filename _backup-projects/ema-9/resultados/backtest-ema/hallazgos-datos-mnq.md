# Hallazgos de la auditoria de datos MNQ (tarea 215)

Serie principal: `export/MNQ_12-26.csv` (2.670.726 velas de 1 min, 2019-05-05 18:04 a 2026-12-13 18:44). Se usa hasta la ultima sesion completa, 2026-12-11. La sesion 2026-12-14 tiene 44 velas (domingo por la tarde) y se descarta.

## 1. Los 31 archivos son versiones solapadas del mismo historial [MEDIDO]
- Se comparo cada archivo con el siguiente (30 pares). Antes del roll hay velas identicas en las 4 columnas de precio mas el volumen, desplazadas por una constante: 0 desajustes en al menos 36.403 velas comunes por par, 0 velas que existan en uno solo. Despues del roll el archivo viejo guarda el contrato que vence (4 a 8 dias) y el nuevo el contrato siguiente.
- Por eso `MNQ_12-26.csv` contiene toda la historia de los demas, ajustada a su nivel; los otros 30 solo aportan los ultimos dias de cada contrato vencido, que no se usan.
- Nivel de precio: el ajuste es aditivo y constante por tramo (efecto observado compatible con "back adjusted"; la merge policy configurada NO se ve en los CSV). La suma de los 30 saltos de roll es 3.685,5 puntos y coincide exacto con la diferencia de la primera vela de 2019-05-05 entre `MNQ_12-26` (11.434,25) y `MNQ_06-19` (7.748,75). El nivel de precio de 2019 en la serie principal esta inflado en esos puntos; los saltos de roll van de -18,5 a +299,75 puntos. Afecta al nivel, no a las diferencias en puntos dentro de un tramo (stops, resultado en puntos). Detalle: `roll-fechas.csv`.

## 2. Rolls [MEDIDO]
- 30 rolls inferidos como el primer minuto en que los dos archivos dejan de coincidir; siempre es la apertura de una sesion (18:01). Hasta la sesion 2022-09-08, 8 dias calendario antes del vencimiento; desde 2022-12-12, 4 dias antes (6 en 2026-06-12). Fechas en `data-range.csv` y `roll-fechas.csv`.
- Hasta 2022-09 el contrato nuevo tenia al hacerse el roll una fraccion del volumen del viejo (2 % a 16 % el primer dia). 16 sesiones tienen menos de la mitad (13 en el rango utilizable). Desde 2022-12 el roll cae cuando ya estan parejos. Detalle: `roll-sesiones-solape.csv`.

## 3. Huecos reales [MEDIDO]
- 2025-12-26, 2025-12-29, 2025-12-30, 2025-12-31: dias laborables sin ninguna vela. El 2025-12-24 termina a las 09:16 y la siguiente vela es 2026-01-01 18:01. Es un hueco continuo de la base; no se rellena. (El inventario de archivos .ncd tampoco tiene esos dias.)
- Otras sesiones incompletas: 2020-10-23 (termina 05:49; del 19 al 22 de octubre faltan 05:49 a 06:49 cada dia), 2025-10-31 (termina 09:08), 2023-04-05 (termina 14:03 y reanuda 20:01), mas 3 sesiones con cierre a 09:15 o 09:30 (2021-04-02, 2023-04-07, 2026-04-03 y 2025-01-09: cierres de manana; la causa es de memoria, no verificada).
- 2 huecos largos de noche: 2022-11-06 19:00 a 2022-11-07 05:34 y 2025-11-27 21:45 a 2025-11-28 08:31; no se sabe si es mercado o datos.
- Dentro de RTH: 15 sesiones con 5 o mas minutos sin vela (12 en el rango), incluidas 2026-06-11 (33 min), 2026-06-25 (20 min), 2026-07-17 (68 min).
- Todo en `auditoria-sesiones.csv`, `huecos-intradia.csv`, `sesiones-sin-barras.csv`, `sesiones-excluidas.csv`.

## 4. Liquidez de 2019 [MEDIDO]
Mayo de 2019 a febrero de 2020: mediana de 142 a 462 contratos por vela de 1 min en RTH, contra 608 o mas desde marzo de 2020 y 2.400 a 4.800 en 2026. Hay vela cada minuto en RTH. Las velas con volumen 1 y apertura = cierre estan en el horario nocturno de los primeros dias. Propuesta: rango utilizable desde 2020-03-02 (ver `split-explicacion.md`).

## 5. Zona horaria [MEDIDO]
La hora de la columna es la de cierre de la vela en Nueva York. El pico del volumen medio entre 9:00 y 10:00 cae en la vela 09:31 en los 16 grupos ano x regimen (EST y EDT, 2019 a 2026); en dias sueltos puede caer en otro minuto (en 5 de los 15 lunes tras cambio de hora la vela 09:32 supera a la 09:31) y 09:31 supera a 09:30 en los 15; sin velas entre 17:01 y 18:00; cambios de hora sin desplazamiento (`prueba-zona-horaria.csv`, `prueba-cambio-de-hora.csv`).

## 6. Medios dias
66 sesiones con ultima vela 13:00 (51) o 13:15 (15) NY, 2019 a 2026 (57 en el rango de prueba). Lista C# lista para pegar: `early-close-days-lista.cs.txt`; detalle: `early-close-days.csv`. Las de 13:15 son 3-jul, 24-dic y el dia despues de Thanksgiving; la spec dice cierre a las 13:00 y plano a las 12:00 (vale para ambas). Aviso para el codigo: en estos dias la hora final de entradas (13:30 o 14:30) cae despues del cierre; hay que cortar entradas antes de la hora de plano.

## 7. Pendiente de DAVID
- Merge policy: se ve en Tools > Options > Market data. No se afirma.
- Proveedor por tramo (Rithmic o Tradovate): no se puede ver en los CSV.
- Confirmar el umbral de liquidez (500 contratos por vela) que fija el inicio 2020-03-02 y si quiere incluir o no los 4 dias de marzo de 2020.
- Que 2 y 5 min son construidos por mi desde 1 min; no se comparo con el grafico de NT.
