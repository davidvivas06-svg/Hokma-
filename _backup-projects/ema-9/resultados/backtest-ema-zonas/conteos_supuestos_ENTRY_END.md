# Conteos con ENTRY_END = 13:00 (tarea 229, re-congelado de DAVID)

Solo conteos de eventos (sin patron, sin operaciones). JSON congelado SHA-256 `aba739c71b29caf7c6aefe5976676bf33affd6c6b065d341f9e1824d1062e924`. Los conteos anteriores (4.759 / 3.912 / 4.466 / 4.916) eran con 13:30.

## Compuerta R10 (eventos de llegada 1 y 2 en IS)

| Medida | Valor | Umbral | Resultado |
|---|---|---|---|
| Conjunto de decision, IS, llegadas 1 y 2 (codigo de la tarea 225, `eventos_zona_decision.csv`) | **4471** | 300 | pasa |
| Idem, recalculado con el codigo independiente de Vera | 4471 | | coincide |

Por fuente (tablas por fuente, no se suman; umbral 100):

| Fuente | codigo 225 | codigo de Vera | Marca |
|---|---|---|---|
| PD | 1133 | 1133 | ok |
| PW | 222 | 222 | ok |
| ON | 1661 | 1661 | ok |
| S60 | 3030 | 3030 | ok |
| S4H | 1014 | 1014 | ok |
| ACUM | 309 | 309 | ok |

Eventos totales de la ventana base (todas las fuentes, IS+OOS, todas las llegadas): 11895 (codigo 225) y 11895 (Vera).

## Los cuatro supuestos pendientes de DAVID (decision IS, llegadas 1 y 2, ventana 13:00)

| Supuesto | Defecto (congelado) | Conteo defecto | Alternativa | Conteo alternativa | Efecto |
|---|---|---|---|---|---|
| ZONA_ARMADA | si | 4471 | no (rota literal desde el nacimiento) | 3709 | -17 %; eventos totales de la ventana 11895 contra 9512 |
| TOQUE_VARIANTE | rango | 4471 | cierre | 4188 | -6 % |
| ACUM_SOLAPE_DENOMINADOR | franja_mas_angosta | 939 zonas ACUM; decision 4471 | nueva / mas_ancha / union | zonas 951 / 967 / 995; decision 4474 / 4475 / 4477 | solo ACUM y su dedup |
| CLASIF_EVENTO_FUNDIDO | llegada_del_ancla | 4471 | menor_llegada_del_grupo | 4621 | +150 eventos |

Notas: las alternativas las calcula el codigo de Vera (no estan conmutadas en el codigo de produccion; produccion usa solo el defecto, y `patron.py` se niega a correr si el JSON pide otro). ZONA_ARMADA, CLASIF_EVENTO_FUNDIDO, ACUM_SOLAPE_DENOMINADOR y TOQUE_VARIANTE se leen del JSON y se comprueban contra los valores con que se construyo `eventos_zona.csv`.
Las cifras de ACUM_SOLAPE (zonas) coinciden con las anteriores porque no dependen de la hora de entradas.
