# Congelado de parametros de zonas (tarea 227, E2-3) - 2026-12-15

Solo conteos. No se miro ninguna operacion (no existen).

## Compuerta R10 (confirmada por Diego sumando las tablas de zonas_B_resumen.md)

Conjunto de decision, IS, ventana 13:30: llegada 1 = 3669, llegada 2 = 1090, suma **4759** (piso 300). Pasa. OOS 2056 (informativo). Pasar el piso no dice que el patron tenga muestra.

| Fuente | IS ll.1 + ll.2 | Menos de 100 |
|---|---|---|
| PD | 1196 | no |
| PW | 234 | no |
| ON | 1748 | no |
| S60 | 3247 | no |
| S4H | 1100 | no |
| ACUM | 324 | no |

Ninguna fuente marcada. Las tablas por fuente no se suman entre si (R9b).

## Revision de umbrales de zona
No usada. Registro con fecha 2026-12-15 en `_revision_compuerta_R10` del JSON.

## SUPUESTOS PENDIENTES DE DAVID (congelados con el valor por defecto)

| Supuesto | Defecto | Alternativa | Conteo defecto | Conteo alternativa |
|---|---|---|---|---|
| Armada de la zona | si | no | 4759 | 3912 (-18 %) |
| Toque | rango | cierre | 4759 | 4466 |
| Denominador del solape ACUM | mas angosta | nueva / mas ancha / union | 939 zonas | 951 / 967 / 995 |
| Evento fundido | llegada del ancla | menor llegada del grupo | 4759 | 4916 |

Todas pasan el piso de 300. Otros abiertos de Vera (no pedidos aqui): fusion tambien dentro de la misma fuente (42 anclas), 33 eventos a las 13:30 en punto, desempate del mismo minuto (4759 a 4763).

## Estado del SHA256
Diego no tiene herramienta de ejecucion y el hash no se calcula a mano. El JSON ya tiene el contenido final y NO debe editarse mas. Falta que Joel o Axel calcule SHA256 del JSON y lo guarde en `parametros_zonas_patron.json.sha256` (al lado), antes del primer trades_*.csv.
