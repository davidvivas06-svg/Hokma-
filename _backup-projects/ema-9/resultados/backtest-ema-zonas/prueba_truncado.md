# Prueba de truncado de zonas y eventos (tarea 225, CA2)

Se corta la serie de 1 min en el corte indicado (borde de las barras de 30, 60 y 240 min), se recalculan zonas, llegadas, eventos y conjunto de decision desde cero y se compara con la corrida completa **solo lo que ya era conocido en el corte** (zonas con nacimiento <= corte, eventos con llegada <= corte, rotas y recuperaciones <= corte, anclas de decision con llegada <= corte - 30 min). Distintas = cuantas filas difieren (0 = identico).

| Corte | Zonas distintas | Rotas distintas | Eventos distintos | Decision distinta | Zonas comparadas | Eventos comparados |
|---|---|---|---|---|---|---|
| dia de roll 2023-03-13 10:00 | 0 | 0 | 0 | 0 | 15681 | 6429 |
| medio dia 2023-06-19 10:00 | 0 | 0 | 0 | 0 | 17096 | 7022 |
| dia normal 2023-05-17 14:00 | 0 | 0 | 0 | 0 | 16635 | 6823 |
| dia normal 2025-02-11 10:00 | 0 | 0 | 0 | 0 | 25657 | 10808 |

**Control negativo**: version que mira 3 barras al futuro (los swings S60 y S4H nacen en la barra k, no en k+3). Debe dar diferencias; si diera 0 en todo, la prueba no detectaria nada.

| Corte | Zonas distintas | Rotas distintas | Eventos distintos | Decision distinta | Zonas comparadas | Eventos comparados |
|---|---|---|---|---|---|---|
| dia de roll 2023-03-13 10:00 | 4 | 0 | 0 | 0 | 15635 | 6540 |
| medio dia 2023-06-19 10:00 | 0 | 0 | 0 | 0 | 17050 | 7154 |
| dia normal 2023-05-17 14:00 | 6 | 0 | 6951 | 1 | 16595 | 6951 |
| dia normal 2025-02-11 10:00 | 4 | 0 | 0 | 0 | 25619 | 11034 |

Limite: el calendario de rolls (`roll-fechas.csv`) y la lista de sesiones excluidas se leen completos tambien en la corrida recortada (son un calendario conocido de antemano, no precios). Cortes en el borde de las barras de 4 h: un corte a mitad de una barra no se prueba.
