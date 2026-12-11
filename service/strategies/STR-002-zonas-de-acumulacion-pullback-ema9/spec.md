# STR-002 Zonas de Acumulacion + Pullback EMA9

- Code: STR-002
- Name: Zonas de Acumulacion + Pullback EMA9
- Bank id: 2
- Created by: strategy-creator (strategy in pandas, flow of Hokma 1.3.0)
- Folder: service/strategies/STR-002-zonas-de-acumulacion-pullback-ema9

# Zonas de Acumulacion + Pullback EMA9 (NQ)

## Que opera
Futuros NQ (Nasdaq 100 E-mini). Marco base del run: 2 min (recomendado) o 5 min; el marco lo elige cada run. Linea DT (intradia/scalper).

## Idea del dueno
Opera zonas con la tendencia macro a favor. Una zona donde se acumulo mucho y luego exploto fuerte suele rebotar cuando el precio vuelve, porque quien acumulo defiende el precio. Entrada en el pullback a la EMA 9 tras el rechazo en la zona, con confirmacion en marcos superiores. Foco en la apertura de Asia.

## Zona
- Base: las `base_n` velas que terminan IMP_N=3 velas antes de la vela actual, con rango (max high - min low) <= `base_atr_mult` x ATR(14).
- Salida impulsiva: el cierre actual queda >= `disp_atr_mult` x ATR por encima del maximo de la base (zona de DEMANDA) o por debajo del minimo (zona de OFERTA).
- La zona es el rango de la base [min, max]. Se guarda la ultima zona de cada lado.
- Una zona muere si una vela cierra al otro lado (bajo el minimo en demanda, sobre el maximo en oferta).
- Solo zonas con a lo sumo `max_touches` toques previos (0 = virgen, 1 = un toque). Un toque es la entrada del precio en la zona.

## Tendencia macro (filtro de sesgo)
Lado de cada marco = ultima vela CERRADA del marco frente a su EMA 9.
- `bias_mode` 0: solo 1h. 1: 1h y 4h. 2: 1h y diario (sesion Globex).
- Largos solo con sesgo alcista, cortos solo con sesgo bajista.

## Disparo (pullback a la EMA 9 del marco base)
Tras tocar la zona, dentro de SETUP_BARS=15 velas:
1. Una vela atraviesa la EMA 9 en la direccion del rebote (largo: cierra sobre la EMA viniendo de abajo).
2. Otra vela posterior toca la EMA 9 (largo: minimo <= EMA) y cierra del lado del rebote con cuerpo a favor (largo: cierre > EMA y cierre > apertura). Esa vela es la senal; la orden va a la apertura de la siguiente.
Una sola entrada por toque.

## Confirmacion multi marco
- Siempre: la ultima vela cerrada de 5 min del lado de su EMA 9 (rechazo en 2 y 5 min).
- `n_confirm` 0 a 3: exige los primeros n marcos en orden 15m, 30m, 1h del lado de su EMA 9.

## Sesion (hora de California, PT)
- Ventana: desde `win_start_pt` (15 = apertura Globex/Asia, 18:00 NY) durante `win_len_h` horas.
- `allow_ny` = 1 agrega 6:30 a 8:30 PT (apertura de Nueva York).
- No entra de 13:45 a 15:00 PT.
- Gap opcional: `gap_min_pts` > 0 exige que la apertura de la sesion Globex abra con gap >= ese numero de puntos a favor (gap alcista para largos, bajista para cortos). 0 = sin filtro.

## Salida (lo que dijo el dueno)
- Stop: `stop_pts` puntos desde el cierre de la vela de senal (por defecto 25), precio fijo puesto en la vela de entrada.
- Objetivo: `target_pts` puntos (por defecto 50; el dueno pide minimo 2:1, scalper 50 a 100, intradia 70 a 100). En Asia el rango es menor: ambos son parametros.
- Salida por tiempo: se cierra cualquier posicion a las 13:45 PT (antes del corte diario de Globex).
- No hay trailing ni breakeven (el motor no los hace en estrategias pandas).
- Contratos: el dueno no definio tamano y no hay IPS; los backtests usan 1 contrato solo para medir. No es una recomendacion de tamano.

## Parametros (12, para el optimizador)
base_n, base_atr_mult, disp_atr_mult, max_touches, bias_mode, n_confirm, win_start_pt, win_len_h, allow_ny, gap_min_pts, stop_pts, target_pts.
Constantes: ATR 14, impulso en 3 velas, EMA 9, 15 velas para el patron, confirmacion 5m siempre activa.
Los valores por defecto se aflojaron (base 2 ATR, salida 1.5 ATR, n_confirm 1, sesgo solo 1h, ventana 6 h) para que la estrategia decida; la version estricta del dueno es n_confirm 3 y bias_mode 1 o 2.

## Lo que NO debe hacer
- Mirar el futuro: marcos superiores solo con velas cerradas; nada de shift negativo ni estadisticas de toda la columna.
- Operar contra el sesgo macro.
- Operar zonas rotas o gastadas (mas toques que max_touches).
- Decidir tamano o dinero real; Hokma no decide trades.

## Limites conocidos
- La "zona" es una aproximacion con precio y ATR; no usa perfil de volumen (no esta listo en Hokma).
- El rechazo en 2 min y 5 min se mide con el marco base y la ultima vela cerrada de 5 min; si el run es de 5 min, el marco de 2 min no existe.
- Los datos de NQ vienen de Yahoo: 1 min cubre pocos dias.


## Versions

| Version | File | sha256 | Author | Reviewer | Verdict | Date |
|---|---|---|---|---|---|---|
| v1 | versions/v1/strategy.py | 7fec565aa2c69ecbc717a49e2c9dbc0014b02a75a8728c5772ac429eef938a78 | strategy-creator | hokma-checks | checks passed: ready for backtest and optimizer | 2026-12-08 |
