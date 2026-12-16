# zonas: base compartida del backtest de zonas + EMA (etapa 2, tarea 224)

Cargador, remuestreo, calendario e indicadores que usan las tareas 225 en adelante. No hay zonas, patron ni operaciones aqui.

## Como correrlo
Desde `projects\ema-9\codigo\zonas`, con el entorno de Yose (`Estrategia Polanco\Clases Yose\_tools\venv\Scripts\python.exe`, tiene pandas y numpy; no tiene pytest):

    python -I pruebas_base.py            # las 23 pruebas, ~16 s
    python -I pruebas_base.py swing ema  # solo las que lleven esas palabras

Uso desde otro script (con `-I` hay que agregar la carpeta `codigo` al path):

    import sys; sys.path.insert(0, r"...\projects\ema-9\codigo")
    from zonas.base import Base
    B = Base()                 # lee parametros, comprueba SHA-256, carga 1 min y arma el calendario (~3 s)
    b5 = B.barras(5)           # 1, 2, 5, 30, 60, 240
    B.cal.sesiones             # tabla de sesiones: utilizable, segmento IS/OOS, plano, entry_end, medio_dia ...

## Que hay
| Archivo | Que hace |
|---|---|
| `parametros.py` | lee `resultados\backtest-ema-zonas\parametros_zonas_patron.json` (borrador, sin congelar) |
| `cargador.py` | `cargar_1min` (comprueba SHA-256, filas, ultima barra, orden), `remuestrear(df, tf)` |
| `calendario.py` | `Calendario`: sesiones utilizables, excluidas, roll delgado, medios dias, plano, split, rolls |
| `indicadores.py` | `ema`, `estado_ema`, `cruces`, `atr`, `swings`, `volumen_normal` (+ controles negativos) |
| `base.py` | `Base`: atajo que carga todo |
| `pruebas_base.py` | pruebas (CA10, CA14 y las de abajo) |

Tiempo en el paquete: minutos enteros desde 1970 en reloj de pared de Nueva York (`am`), hora de CIERRE de vela. Sesion = 18:01 a 17:00; su fecha es la del dia en que termina. Cada barra remuestreada trae `apertura`, `cierre`, `cierre_nominal`, `t_known` (cierre de su ultima vela de 1 min), `n1` (velas de 1 min que tiene), `sesion`, `parcial_fin`.

## Medido (corrido, ver pruebas)
- Serie: SHA-256 igual al de la etapa 1; 2.670.682 filas; ultima barra 2026-12-11 17:00.
- Barras: 1.338.016 de 2 min y 535.659 de 5 min (igual que `data-range.csv`); 10 barras de cada una coinciden con la agregacion a mano leida del CSV crudo; el tramo 2026-09-14 a 2026-12-11 coincide barra por barra con `vera_sim.load`.
- EMA 9 y 20 identicas a `vera_sim.ema_series` en ese tramo (2 y 5 min).
- Swing fuerza 3 identico, barra por barra, a `vera_sim.swings_spec` y a su port de `UpdateSwings`; el truncado no cambia nada; el control negativo (swing sin esperar k+3) SI cambia.
- Calendario: 1.731 sesiones candidatas (igual que split.json) y 1.719 utilizables tras sacar los 12 dias de roll delgado; los 39 excluidos y los 13 de roll delgado del rango quedan fuera; medios dias con plano 12:00 y 12:15.
- Volumen normal: coincide con el calculo a mano en 5 barras; un dato futuro (x1000) o el truncado no cambian el de dias pasados; el control negativo SI cambia.

## [SUPUESTO] que tome para poder codificar (todos cambiables en el JSON, salvo donde se dice)
1. El JSON borrador vive en `resultados\backtest-ema-zonas\` (lugar que fijan spec y plan), no en `codigo\zonas`. Estado `BORRADOR_SIN_CONGELAR`; fecha y SHA-256 de congelado vacios (los pone T3).
2. ATR: la spec dice "verdadero rango" sin suavizado. Uso el de NinjaTrader 8 (Wilder; media acumulada en las primeras 14 barras). Existe `metodo="sma"`; no se comparo con un grafico de NT8.
3. Volumen normal: si la franja tiene menos de `VOLNORM_MIN_OBS` = 10 sesiones previas con dato (por ejemplo las franjas de la tarde tras medios dias), queda NaN. El 10 es mio. El volumen de una barra con huecos de 1 min se usa tal cual.
4. Barra de 4 h de 14:00 a 18:00: solo tiene datos hasta las 17:00 (3 h). Queda marcada `parcial_fin` y cerrada a las 17:00. Su sesion es la de su ultima vela.
5. Excluir los 12 dias de roll delgado cambia los conteos del split, no sus fechas: IS 1.201 y OOS 518 sesiones (split.json: 1.212 y 519). `oos_start` sigue 2024-11-25; se lee de `split.json` y se compara con el JSON.
6. EMA y swing corren sobre toda la serie desde 2019-05 (la etapa 1 arrancaba en 2020-03); el residuo de arranque se disipa (diferencia < 1e-9 pasadas 1.000 barras, medida).
7. `BOOT_SEED` = 20261214 es arbitrario (la spec pide "semilla fija" sin numero).
8. Zona rota por roll (R5): `primer_roll_posterior(dia)` es estrictamente posterior a la sesion de nacimiento; el roll ocurre en la apertura de esa sesion.

## Sin probar
- 2 y 5 min no se compararon con un grafico de NinjaTrader (pendiente heredado de la etapa 1).
- ATR contra NT8; `volumen_normal` con barras de 60 min (variante V3: la franja pasa a 60 min, no probado).
- Las fuentes de zona, eventos y patron: no existen todavia (tareas 225 en adelante).
- Revision de Vera: pendiente (T4/T7 del plan revisan lo que se construya sobre esta base).

---
# Tarea 225 (E2-2): seis fuentes de zona, toques, eventos y cuadro

Sin patron, sin operaciones, sin rendimiento. Reutiliza la base de arriba sin duplicarla.

## Como correrlo
    python -I generar_salidas.py        # ~30 s: zonas_B.csv, eventos_zona*.csv, conteos, zonas_B_resumen.md, cuadro_zonas_<fecha>.md/.csv
    python -I pruebas_zonas.py          # 22 pruebas (~2 min con truncado y control negativo); escribe prueba_truncado.md
    python -I verificacion_a_mano.py    # recalcula 30 zonas (5 por fuente) del CSV crudo con otro codigo; escribe verificacion_zonas.md

| Archivo | Que hace |
|---|---|
| `fuentes.py` | PD, PW, ON (nacen 9:30), S60, S4H (nacen en k+3), ACUM (base 3-8 barras, salida con volumen) |
| `toques.py` | vida, rota/recuperada, llegadas con contador (dos variantes de toque), solape |
| `construir.py` | arma zonas y eventos; conjunto de decision R9b; `recortar` para el truncado |
| `salidas.py` | CSV, resumen de la compuerta, cuadro de zonas |
| `pruebas_zonas.py`, `verificacion_a_mano.py` | pruebas |

Parametros nuevos en el JSON (grupo `zonas_tarea225`): `TOQUE_VARIANTE` (rango | cierre), `TOQUE_VARIANTE_ALT`, `SESGO_EMA_N`, `CUADRO_*`. El JSON sigue como BORRADOR_SIN_CONGELAR.

## [SUPUESTO] que tome (todos documentados; los de la spec siguen en el JSON)
1. **Toque** (pendiente de DAVID): `rango` = literal R11 (el rango del minuto intersecta la franja, cierre anterior fuera por el lado de aproximacion); `cierre` = el minuto cierra dentro de la franja. Ambas con 30 min fuera entre toques. Se entrega la corrida con `rango` y los conteos comparativos con `cierre`.
2. **Un nivel = dos zonas** (COMPRAS desde arriba, VENTAS desde abajo), cada una con contador, rota y recuperacion propios. Los conteos "zonas" cuentan instancias; `niveles_unicos` cuenta niveles.
3. **Armada**: una zona solo puede romperse despues de que el precio cierre alguna vez del lado de aproximacion (si no, un nivel de COMPRAS con el precio ya debajo nacia rota y nunca podia volver a ser resistencia).
4. **Rota y recuperada en la tarea 225** se miden en barras de 30 min (ZN_BROKEN_TF_MIN para niveles, ZB_TF_MIN para ACUM) con ZB_RECOVER_MIN: durante la espera no hay llegadas; si no vuelve a la franja en 30 min muere. La version R13 en el timeframe del patron queda para la tarea del patron.
5. **ACUM**: por cada barra e (primera de salida) se toma la base MAS LARGA (3 a 8) que cumple el rango y solo esa se compara con la salida (no se prueban bases mas cortas). Salida de 1 o 2 barras, todas cierran fuera de la base en el mismo sentido, la ultima a >= 1.0 ATR del borde; razon de volumen = suma de volumenes / suma de normales. Bases y salida deben ser barras consecutivas (el corte diario de 1 h cuenta como consecutivo, el fin de semana no).
6. **Solape** (dedup ACUM y R9b) = interseccion / franja mas angosta. En el conjunto de decision se funden eventos aunque sean de la misma fuente; se compara con la franja de la primera llegada del grupo, ventana de 30 min desde esa primera.
7. **PW**: semana = lunes a viernes por fecha de sesion; usa solo sesiones utilizables; un nivel de PD/PW cuyo origen cruza un roll (roll en (primera sesion origen, sesion de nacimiento]) se descarta (el ajuste de roll no esta confirmado); idem un swing con un roll dentro de sus 7 barras. Se cuentan en el resumen.
8. Zona nacida en sesion no utilizable: se descarta (se cuenta). Vida = edad en sesiones utilizables < vida (PD y ON: solo su dia; PW: la semana).
9. `sesgo_diario`: cierre de la sesion regular anterior (16:00) contra EMA 20 diaria de esos cierres. `nace_antes_0930` = nacida a las 9:30 o antes. `vol30_ratio_prev` = razon de volumen de la ultima barra de 30 min cerrada al momento de la llegada (no la que contiene la llegada).
10. Eventos hasta las 14:30 se guardan con `hasta_1330` = 0/1; los conteos de la compuerta usan 13:30.
11. ATR de las barras de 30 min no excluye el salto del roll (el verdadero rango de la barra del roll incluye el hueco): puede inflar el ATR unas 14 barras tras cada roll. Sin corregir, sin medir su efecto.

## Medido (corrido)
- 22 pruebas de zonas y 23 de la base verdes; verificacion a mano: 150 de 150 comprobaciones (30 zonas) contra el CSV crudo.
- Truncado en 4 cortes (roll, medio dia, dos normales): 0 diferencias en zonas, rotas, eventos y decision; el control negativo (swings que nacen en k) SI cambia en 3 de 4 cortes.

## Sin probar
- Revision de Vera. Tasa de falsos positivos de ACUM contra zonas dibujadas por DAVID (sin lista A). 2 y 5 min contra NinjaTrader (heredado). El efecto del roll en ATR. Variante V3 (ACUM en 60 min): el codigo acepta `tf_acum=60` pero no se corrio.
- Control negativo solo cubre swings (S60, S4H); no hay uno para ACUM ni ON (ON se fija a las 9:30 y la prueba de truncado la cubre).

---
# Tarea 229 (E2-5): modulo de patron (maquina de estados 1/2/5 min x EMA 9/20, embudo)

Sin simulacion de operaciones ni stops (eso es de `motor.py`, tarea 226). Dice si cada evento llega a entrada, cuando y en que estado termina.

## Como correrlo
    python -I generar_patron.py [V1]     # ~35 s: senales_patron.csv, senales_patron_decision.csv, embudo_patron.csv, senales_patron_meta.json (+ _V1)
    python -I pruebas_patron.py          # 25 pruebas (unitarias sinteticas + CA3, CA7, CA8 sobre los archivos reales, con control negativo)
    python -I verificacion_patron.py     # recalcula 30 eventos (10 por timeframe) desde el CSV crudo con otro codigo; escribe traza_patron_verificacion_a_mano.md
    python -I conteos_supuestos.py       # conteos de la compuerta R10 y de los 4 supuestos de DAVID con la ventana del JSON; escribe conteos_supuestos_ENTRY_END.md

| Archivo | Que hace |
|---|---|
| `patron.py` | `cargar_parametros` (JSON congelado + SHA-256), `SerieTF`, `correr_evento` (la maquina), `correr_tabla`, `embudo`, `verificar_ca3/ca7/ca8` |
| `generar_patron.py`, `pruebas_patron.py`, `verificacion_patron.py`, `conteos_supuestos.py` | salidas y pruebas |

Salida `senales_patron.csv` (una fila por evento x tf x ema sobre `eventos_zona.csv`, ventana P = llegadas hasta ENTRY_END del JSON): `event_id, tf, ema, direction, source, segment, confirm_bar_time, final_state` (acordado con Hokma; `confirm_bar_time` = apertura de la barra TF de confirmacion, solo en filas ENTRADA) y ademas `conjunto, zona_id, lado_zona, n_llegada, hora_llegada, recuperada, etapa_max, fin_ventana, hora_agotamiento, hora_fin_acumulacion, hora_cruce, hora_retesteo, hora_confirmacion, entry_time, stop_swing_px`. `entry_time` = apertura de la barra TF siguiente a C. `senales_patron_decision.csv`: lo mismo sobre el conjunto de decision R9b (event_id = el del ancla; `source` = lista de fuentes; franja de la fuente de mayor prioridad). `senales_patron_V1.csv` y `_decision_V1.csv`: ventana 14:30. Archivos `_V1` y de P no se mezclan. **El motor debe usar solo `n_llegada` 1 y 2 (principal) y 3 (aparte); 4 o mas = solo conteo (R14)**; el patron tambien los corre para que el embudo cuadre.

## Cambios en archivos de la tarea 225 / 224 (por el re-congelado del JSON: ENTRY_END 13:00)
- `parametros.py`: `cargar` ya no falla con las claves `_nota` internas del JSON congelado ni con un nombre repetido de igual valor (antes lanzaba `parametro sin 'valor'`).
- `salidas.py`: las etiquetas de ventana salen de `ENTRY_END` y `ENTRY_END_V1` del JSON. La columna `hasta_1330` conserva su nombre historico (significa "hasta ENTRY_END base"; el calculo ya venia del calendario, que lee el JSON). Renombrarla rompe `motor.py`.
- `pruebas_base.py`: espera `ENTRY_END == 13:00`, estado `CONGELADO_*`, y compara con el valor del JSON.

## [SUPUESTO] que tome (la spec no cierra; todos sin parametros nuevos)
1. **TTL contra SIN_***: la ventana de un evento es min(llegada + EV_TTL_MIN, EntryEnd). Si la ventana se acaba por el reloj de 180 min -> `TTL`; si por EntryEnd/plano -> `SIN_<etapa en que estaba>`. Por eso las llegadas de la manana temprana terminan casi siempre en TTL y no en SIN_*. La etapa mas lejana alcanzada queda en `etapa_max` (0 llegada ... 6 entrada), asi que el embudo acumulado (`pasa_*`) no depende de esta eleccion. Alternativa: SIN_<etapa> tambien cuando vence el reloj (TTL quedaria vacio); se recalcula desde `etapa_max` y `fin_ventana`. Diego decide.
2. "Tras el agotamiento / tras la acumulacion / tras el cruce" = barras estrictamente posteriores; cada barra hace como maximo una transicion. El retesteo no puede ser la barra del cruce.
3. Tras recuperar una rota la barra de recuperacion no cuenta como primera barra de acumulacion; reanudar en ACUMULACION da el agotamiento por cumplido (`etapa_max` >= 1).
4. Un evento que termina dentro de ROTA_ESPERA por fin de ventana = `ROTA`. La rota se comprueba en cualquier etapa, tambien antes del agotamiento.
5. Agotamiento (b): la ultima barra falla si (c - l) <= 20 % de su rango (largo; espejo con h - c); una barra sin rango falla.
6. ATR(30m) = ATR Wilder NT8 (ZB_ATR_N) de la ultima barra de 30 min ya cerrada al cierre de la barra TF. Barras TF con huecos (`n1` < T) se usan tal cual.
7. Stop valido = hay swing confirmado (fuerza 3, k+3) y esta del lado protector del cierre de la barra C (R8 etapa 1). Solo se comprueba validez; `stop_swing_px` es informativo.
8. FUERA_DE_VENTANA: la entrada (apertura de la barra siguiente a C = cierre de C) cae en o despues de EntryEnd.
9. El patron se niega a correr si `ZONA_ARMADA`, `CLASIF_EVENTO_FUNDIDO`, `ACUM_SOLAPE_DENOMINADOR` o `TOQUE_VARIANTE` del JSON difieren de los valores con que se construyo `eventos_zona.csv` (esos cuatro solo estan implementados en su valor por defecto; no estan conmutados en el codigo de zonas).

## Sin probar
- Revision de Vera. Salidas (stop, cruce contrario, plano) de los eventos con ENTRADA: son del motor, no de aqui.
- La verificacion a mano usa la misma lectura de la spec que el codigo: prueba la implementacion, no la interpretacion (supuestos de arriba).
- 2 y 5 min contra NinjaTrader (heredado). Control negativo de "mirar al futuro" solo sobre la maquina (barras sinteticas), no sobre la construccion de zonas (eso es la prueba de truncado de la tarea 225, repetida con 13:00).
- Prueba de truncado a nivel de senales con datos reales (CA2): no hecha para el patron.
