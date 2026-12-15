# Revision de Vera: zonas y eventos (tarea 228, revisa tareas 224 y 225 de Joel)

Fecha: 2026-12-14 | Spec: `specs/backtest-ema-zonas/spec.md` | Alcance: zonas y eventos, sin patron ni operaciones.

## Veredicto: APROBADO (zonas y eventos), con 4 cambios menores que no bloquean y supuestos que DAVID debe confirmar

Las zonas y los eventos de Joel se reproducen exactos con codigo mio: 35.003 zonas (las seis fuentes, 0 de diferencia), 14.364 eventos hasta las 14:30 (0 de diferencia), 12.743 hasta las 13:30, y la cifra de 4.759 eventos de llegada 1 y 2 en IS del conjunto de decision. No hay mirada al futuro en 6 cortes de truncado, y los controles negativos si la detectan. Lo que sigue abierto son decisiones de interpretacion (seccion 4), no errores de codigo.

Limite de esta revision: reconstrui con la misma lectura de la spec que Joel (la lei despues de leer su codigo). Esto prueba que el codigo hace lo que dice y que no mira al futuro; no prueba que la lectura sea la que DAVID quiere. Eso esta en la seccion 4.

## 1. Tabla: comprobacion a hallazgo

| # | Comprobacion | Como | Hallazgo |
|---|---|---|---|
| 1 | CA2 truncado en 3 o mas cortes (roll, medio dia, normal) | Mi pipeline recortado y recalculado desde cero en 6 cortes: roll 2021-06-10 10:00 y 2024-09-16 14:00; medio dia 2022-11-25 (13:00) y 2025-07-03 (13:15) a las 10:00; normal 2021-08-18 14:00 y 2026-03-10 10:00. Comparo zonas, rotas conocidas, razon ACUM, eventos (14 a 13.000 por corte) y anclas de decision con llegada <= corte | **OK**: 0 diferencias en los 6 cortes (zonas 6.446 a 31.152 comparadas) |
| 1b | Control negativo | Tres versiones con trampa: (a) S60 y S4H nacen en k en vez de k+3; (b) ON actualizada hasta las 13:30; (c) volumen normal con las 20 sesiones futuras | **OK**: (a) cambia 2 zonas en 3 de 6 cortes (en los otros 3 el corte no cae junto a un swing); (b) cambia 4 y 4 zonas en 2 de 6 cortes; (c) cambia 2 a 10 zonas en los 6 cortes. La prueba si detecta mirada al futuro. Joel no tenia control para ACUM ni ON; yo si |
| 1c | Nacimiento de cada fuente | PD, PW, ON a las 9:30 (5 de cada una: `nace` = 09:30 del dia D; 0 filas con otra hora en las 14.944 zonas de esas fuentes); swing en cierre de la ultima vela de la barra k+3 (10 casos a mano); ACUM al cierre de la ultima barra de salida (5 casos a mano) | **OK** |
| 2 | CA13 niveles a mano (datos crudos, ventana por texto) | 5 niveles de PD, 5 de PW, 5 de ON: maximo o minimo en el CSV crudo, dia previo utilizable, hora 9:30 | **OK**: 15 de 15 |
| 2b | CA13 swings S60 y S4H | 5 de cada una: barra con fuerza 3 estricto comprobada contra 3 barras a cada lado en el crudo, nivel, hora de k+3 | **OK**: 10 de 10 |
| 2c | CA13 ACUM | 5 zonas (2020 a 2026): franja, n de barras, ATR(14) Wilder, razon de volumen con mediana de 20 sesiones previas hecha a mano, lado, desplazamiento >= 1 ATR, rango <= 2 ATR | **OK**: 5 de 5, todos los valores coinciden |
| 2d | Conjunto completo por fuente | Mi generador contra `zonas_B.csv`, por clave (fuente, lado, franja, nace) | **OK**: PD 6.764, PW 1.304, ON 6.876, S60 14.846, S4H 4.274, ACUM 939; 0 solo-Joel, 0 solo-mias |
| 2e | Lado y zona rota | Lado por llegada: coherente (COMPRAS = llegada desde arriba, VENTAS desde abajo; en el cuadro, un swing low encima del precio sale VENTAS, correcto segun spec). Rota: 0 de 14.364 eventos ocurren despues de la rota ni durante la espera; la maquina de estados minuto a minuto (10 zonas, 2 con recuperacion) da los mismos toques | **OK** |
| 3 | Toques de 10 zonas | Maquina de estados minuto a minuto en Python puro (otro algoritmo) con rota y recuperacion | **OK**: 10 de 10 iguales (PD, ON, PW, 2 S60, 3 S4H, ACUM, 2 con recuperacion) |
| 3b | Definicion de toque | `TOQUE_VARIANTE = rango`: minuto cuyo rango intersecta la franja, cierre anterior fuera por el lado de aproximacion, 30 min fuera antes. Es el literal de R11 y R12 | **OK** con la spec |
| 3c | Evento = llegada real | Los 14.364 eventos contra el crudo: rango del minuto intersecta la franja (0 fallos), cierre previo fuera por el lado correcto (0 fallos), posterior al nacimiento (0) | **OK** |
| 3d | Ventana, dias excluidos, roll, split | 0 eventos fuera de 9:31 a 14:30; bandera `hasta_1330` coincide en los 14.364; 0 en dias no utilizables ni en las primeras 25 sesiones; 0 despues de un roll posterior al nacimiento (R5); medios dias terminan en el plano; IS = fecha < 2024-11-25 en todas las filas (ultimo IS 2024-11-22, primer OOS 2024-11-25) | **OK** |
| 3e | Tercer toque aparte | `conteos_zonas_eventos.csv` separa llegada 1, 2, 3 y 4+; el resumen las muestra separadas | **OK** |
| 4 | Conteos | 72 celdas (6 fuentes x 13:30 y 14:30 x IS/OOS x llegada 1, 2, 3) de `conteos_zonas_eventos.csv`; 6 celdas del conjunto de decision; cifra 4.759 | **OK**: 72 de 72 y 6 de 6; 4.759 reproducida. Ejemplos: PD 13:30 IS ll.1 = 1.000; S60 OOS ll.2 = 335; ACUM IS ll.1 = 213; S4H IS ll.3 = 105; PW OOS ll.1 = 88; decision IS ll.1 = 3.669, ll.2 = 1.090 |
| 4b | IS y OOS | Por fecha de la llegada, no por la del nacimiento de la zona. El corte no reinicia estados (spec R4) | **OK** |
| 5 | ACUM contra spec | Base 3 a 8 barras con rango <= 2 ATR (ATR hasta la barra anterior a la base), salida de 1 o 2 barras con cierre fuera y >= 1 ATR, razon de volumen >= 1.5, franja = min y max de la base con mechas, nace al cierre de la ultima barra de salida, vida 10, dedupe del 50 % | **OK** con la spec; hay tres lecturas de Joel que mueven conteos (seccion 4) |
| 5b | Volumen normal sin futuro (CA10) | Funcion de Joel con el volumen de todas las sesiones posteriores a 2024-03-15 multiplicado por 1.000: cambian 0 de 57.495 barras de sesiones anteriores. Control negativo con ventana corrida: cambian 57.490. 5 valores a mano (mediana de 20 sesiones previas, misma franja): 5 de 5 | **OK** |
| 6 | Cuadro 2026-12-11 | Recalculo propio: 27 de 27 filas vivas del CSV coinciden (franja, lado, toques, distancia). 3 filas contra el crudo: ON max noche 26.199 (franja 26.194 a 26.204), PD min RTH 12-10 25.970, S4H swing low 26.325; ACUM revisada a mano en 2c | **OK** en datos. Formato: columnas zona, operacion, donde se acumulo, salida con volumen, toques, distancia (mas fuente, que pide R31), arriba a abajo, nota del Nasdaq y linea de cual pesa mas: **OK**. **Defecto menor**: el .md omite 21 de 27 zonas (a mas de 300 pts) sin decirlo (bug #4, severidad baja) |
| 7 | CA14 barras de 2 y 5 min | 10 barras de cada una (incluye cierre 17:00 y primera de las 18:02 y 18:05) agregadas a mano desde el crudo contra el codigo de Joel | **OK** contra el crudo de 1 min; **no verificable** contra NinjaTrader |
| 8 | R9b union sin duplicados | 8.775 anclas, 7.799 hasta 13:30; mi agrupacion da las mismas 8.775 anclas | **OK**, con el desempate de abajo |
| 9 | CA1 hash del JSON | `parametros_zonas_patron.json` esta `BORRADOR_SIN_CONGELAR` sin hash | **Pendiente de T3**; no es un error de Joel |

## 2. Cambios exigidos a Joel (ninguno bloquea T5)

1. **Cuadro .md (bug #4):** agregar una linea que diga cuantas zonas vivas se omiten por estar a mas de 300 puntos y donde estan (el CSV), o mostrarlas. Hoy DAVID ve 6 de 27 sin saberlo.
2. **Desempate determinista:** cuando dos eventos de la misma fuente llegan en el mismo minuto, el ancla del conjunto de decision depende del orden de `zona_id` (T, fuente, zona_id). Con otro orden razonable la cifra pasa de 4.759 a 4.763 (9 eventos cambian de llegada 1 o 2 a 3 o 4). Dejar la regla escrita en LEEME y spec.
3. **Eventos a las 13:30 en punto:** hay 33 eventos con cierre de minuto igual a 13:30. R12 dice "entre", pero R16.7 pide entrada < EntryEnd, asi que esos no pueden operar. Decidir si cuentan (hoy cuentan) y rotularlo en el resumen.
4. **Estado de zona (R7):** `zonas_B.csv` trae `estado_final` (rota, vencida, vigente) y `recuperada_n`, no los cuatro estados `fresca`, `rota`, `recuperada`, `vencida` que enumera R7. Basta documentar la equivalencia.

Para T5 (no es de esta revision): R13 pide rota y recuperada en el timeframe del patron; esta etapa solo las mide en barras de 30 min (Joel lo declara). Falta implementarlo y probarlo cuando se construya el patron.

## 3. Lo que NO puedo verificar

- Barras de 2 y 5 min (y 30, 60 y 240) contra el grafico de NinjaTrader. Solo contra la agregacion del CSV de 1 min.
- ATR(14) Wilder contra el ATR de NT8. Mi ATR sale igual que el de Joel por la formula del manual, pero ninguno se comparo con NT8.
- Efecto del roll en el ATR: el verdadero rango de la barra del roll incluye el salto de contrato y puede inflar el ATR unas 14 barras (Joel lo declara, sin medir). No lo medi.
- Politica de empalme de contratos: R5 descarta zonas en el roll por prudencia; no se sabe si el ajuste es aditivo.
- Que las zonas por regla se parezcan a las que DAVID dibuja (no hay lista A).
- Truncado: calendario de rolls y lista de sesiones excluidas se leen completos tambien en las corridas recortadas (mismo limite que declara Joel). Ademas, que una sesion sea "utilizable" se decide con el dia completo.
- Que el calendario excluido (`sesiones-excluidas.csv`, roll delgado) sea correcto: es heredado de la etapa 1.

## 4. Supuestos de Joel que cambian los conteos y que DAVID debe confirmar

Medidos por mi corriendo la alternativa. El umbral de 300 de R10 se pasa con cualquiera de ellos.

| Supuesto | Valor de Joel | Alternativa | Efecto medido |
|---|---|---|---|
| **Armada**: una zona solo puede romperse despues de que el precio cierre alguna vez del lado de aproximacion | Si | Rota literal de la spec desde el nacimiento (un nivel de COMPRAS con el precio ya debajo nace rota) | Eventos hasta 13:30: **12.743 contra 10.074 (-21 %)**; decision IS llegada 1 y 2: **4.759 contra 3.912 (-18 %)**. S60 5.555 a 3.790; S4H 1.766 a 1.192; ACUM no cambia. El mayor de los supuestos |
| Toque | `rango` (literal R11) | `cierre` (mecha sola no cuenta) | Decision IS ll.1 y 2: 4.759 contra 4.466 (dato de Joel; reproduce el literal) |
| Clasificacion del evento fundido | Por la llegada del ancla (literal R9b) | Por la menor llegada del grupo | 157 anclas IS de llegada 3 o mas tienen un evento fundido de llegada 1 o 2; IS ll.1 y 2 pasaria de 4.759 a 4.916 |
| Solape de dedupe (ACUM y R9b) | Interseccion / franja mas angosta | Contra la union, la mas ancha o la nueva | Zonas ACUM: 939 (angosta), 951 (nueva), 967 (ancha), 995 (union) |
| Fusion en el conjunto de decision | Tambien eventos de la misma fuente | Solo entre dos o mas fuentes (letra de R9b) | 42 anclas IS de ll.1 y 2 |
| Salida ACUM | Todas las barras de salida cierran fuera y la ultima a >= 1 ATR; razon = suma de volumenes / suma de normales; se prueba solo la base mas larga | Cada barra de salida a >= 1 ATR | No medido |
| PW | Solo sesiones utilizables de la semana previa | Semana completa | 6 de 652 niveles PW cambian |
| Vida | Cuenta la sesion de nacimiento (PD y ON = solo su dia) | No cuenta | No medido |
| Franja 5 pts, vidas 1/5/1/10/20, ACUM 30 min, 2.0 ATR, 1.0 ATR, 1.5x, 20 sesiones, minimo 10 observaciones, ATR 14 | Los de la spec | | Marcados [SUPUESTO] en la spec; no los toque |

## 5. Codigo y archivos mios (para reproducir)

`projects/ema-9/codigo/`: `vera_zonas_main.py` (reconstruccion independiente), `vera_zonas_trunc.py` (CA2 y controles), `vera_zonas_checks.py` (niveles y ACUM a mano), `vera_zonas_checks2.py` (toques, eventos, conteos, supuestos), `vera_zonas_checks4.py` (cuadro), `vera_zonas_checks5.py` (CA14 y CA10), `vera_zonas_checks6.py` y `vera_zonas_checks7.py` (decision y armada), mas `vera_zonas_log_*.txt`. No toque el codigo de Joel. Todo se corrio con `python -I` y la serie congelada en solo lectura.
