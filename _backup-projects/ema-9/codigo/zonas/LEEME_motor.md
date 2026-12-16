# Motor de operaciones (etapa 2, tarea 226)

Archivo: `motor.py`; pruebas: `pruebas_motor.py`. No toca la base, las zonas ni el patron (tarea 229).

## Uso
    python -I pruebas_motor.py            # todas (~6 min); con palabras filtra: ca4 ca6 ca16 baseline v2 costos

    from zonas.base import Base
    from zonas import motor as mo
    B = Base(); M = mo.Mercado.desde_base(B)
    r = mo.run(senales, modo="patron", salida="P", costos=None, mercado=M, eventos=ev)   # r.trades, r.skipped, r.resumen
    mo.escribir_csv(r, carpeta, corrida="P", ema=9, tf=5)        # trades_P_9_5.csv y skipped_P_9_5.csv (separador ;)
    b = mo.baseline(ev, M, 5, 9, "B1", p_completado={"IS": .., "OOS": ..})   # 200 semillas; B2 igual con direccion al azar
    mo.resumen_baseline(b, real={"IS": (exp_evento_R, exp_operacion_R), ...})

`run(senales, modo, salida, costos, *, mercado, gestion, entry_end, eventos, tf, ema)`:
- `senales`: event_id, tf, ema, direction, source, segment, confirm_bar_time (APERTURA de la barra TF de confirmacion). Las columnas extra (zona_id, fuentes, hora_agotamiento...) pasan al CSV. Con `eventos` (eventos_zona*.csv) se unen las de zona por event_id; con borde_bajo/borde_alto se llena `stop_vs_zona`.
- `modo`: `patron` o `EMA_sola` (regresion: saca los cruces de la EMA; gestion en TF por defecto).
- `salida`: `P` (stop, cruce contrario en cierre TF con salida en la apertura siguiente, plano) o `V2` (BE a 1R, stop a entrada+(k-1)R, sin EMA, plano).
- `gestion`: `1min` (R21, defecto del patron) o `TF` (convencion de la etapa 1, solo para regresion).
- `entry_end`: **clave del JSON** (`ENTRY_END`, hoy 13:00; `ENTRY_END_V1`, 14:30). Ninguna hora esta escrita en motor.py (hay prueba). Una hora "HH:MM" solo la usa la regresion CA4.
- Costos: `Costos.desde_parametros(P)` y `aplicar_costos` son el unico punto donde se usan slippage, comision, tick y valor del punto (prueba por AST).

## Cambio ENTRY_END 13:30 -> 13:00 (aviso de Hokma, 2026-12-15)
El motor lee `ENTRY_END` del JSON (SHA256 aba739c7...). La regresion CA4 pasa `"13:30"` explicito porque asi se generaron las 8.182 operaciones y las referencias de 5 min; las pruebas de corridas nuevas (CA6, CA8, baseline) usan la clave. `salidas.py` (tarea 225) NO es mio y todavia dice 13:30 en sus textos y usa `hasta_1330`: los conteos de la compuerta hay que recalcularlos con 13:00.

## [SUPUESTO] tomados (no estan en la spec)
1. Salida por cruce contrario = cruce de estado (encima -> debajo) en el cierre de una barra TF desde la barra de entrada (igual que la etapa 1). En el baseline, una entrada aleatoria con el estado ya contrario no sale hasta el siguiente cruce.
2. Stop con entrada que abre ya mas alla del stop: se opera y se rellena en la apertura (`ENTRY_GAP_BEYOND_STOP`, como la etapa 1). Distancia 0 -> `R_resultado` vacio y bandera `STOP_DIST_CERO`.
3. V2: el stop de un minuto es el vigente al inicio de ese minuto; los maximos del minuto solo mueven el stop del siguiente (convencion pesimista).
4. Baseline: ventana = barras TF cuya apertura va de la hora de llegada (cierre del minuto) hasta min(llegada + EV_TTL_MIN, fin de entradas, plano). `p_completado` lo da quien llama; sugerido = senales / eventos del segmento. Semilla de cada corrida = SeedSequence([BOOT_SEED, n.o de semilla, tf, ema, 1|2]). Evento sin barras o con stop invalido = evento sin operacion (0 R).
5. CSV con separador `;`. `solapa` = intervalo [entrada, salida] con otra operacion de la misma combinacion; salir y entrar en la misma apertura no solapa. `una_posicion_a_la_vez` usa hora_llegada (o la entrada si no hay) y es descriptiva.
6. `trading_date` = fecha de la entrada; `segment` viene de la tabla de senales.

## Sin probar
- Nada se corrio con la tabla real de senales del patron (tarea 229): solo con senales sinteticas, con las de la EMA sola y con eventos reales del conjunto de decision para el baseline.
- La regla DATA_GAP de NinjaTrader no esta en el motor (ver diferencia CA4 en el reporte de la tarea).
- 2 y 5 min contra NinjaTrader (heredado); costos con comision real (vacia).
- Revision de Vera.
