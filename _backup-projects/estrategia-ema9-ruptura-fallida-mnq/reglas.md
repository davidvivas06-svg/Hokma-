# Reglas: Estrategia EMA 9 en MNQ (version 1 de backtest)

**Fecha:** 2026-11-19 | **Estado:** BORRADOR para aprobacion de DAVID VIVAS | **Proyecto:** 2 | **Autor:** Diego

Como leer este documento:
- Seccion A: lo que dijo DAVID VIVAS. Son sus reglas.
- Seccion B: supuestos de Diego. Hay que confirmarlos.
- Seccion C: proxies de codificacion v1. HIPOTESIS DE CODIFICACION, no son reglas de DAVID. Existen porque el sesgo y la zona son discrecionales y un backtest necesita algo objetivo. DAVID debe aprobarlos o cambiarlos.
- Seccion D: fuera de la v1.
- Seccion E: inconsistencia de riesgo y resolucion propuesta.
- Seccion F: tabla de parametros para Joel.
- Seccion G: candidatas para el IPS (no hay IPS).

Nota de nombre: lo que describe DAVID (ruptura de la EMA 9 en 15 min a favor de tendencia, y pullback a la EMA 9 tras salir de rango) no es una "ruptura fallida" en el sentido del borrador anterior. El proyecto conserva el nombre, pero las reglas validas son las de abajo.

---

## A. Reglas dichas por DAVID VIVAS

- **A1.** Ventana de operacion: de 09:20 a 11:00.
- **A2.** Una ruptura cuenta solo con vela cerrada (no por mecha).
- **A3.** Antes de operar se valida el sesgo semanal y el diario. Se toma siempre el sesgo mayor y solo se busca patron de entrada a favor de esa tendencia.
- **A4.** Setup A: el precio llega a una zona de oferta y demanda, espera a que el precio se acumule, y se busca en grafico de 15 minutos el rompimiento de la EMA 9.
- **A5.** Setup B: el precio sale del rango, luego retestea la EMA 9 como pullback y es rechazado; se entra en continuacion del movimiento.
- **A6.** Se opera en largo y en corto.
- **A7.** Riesgo maximo por operacion: 250 USD.
- **A8.** Stop tipico de 50 a 70 puntos de Nasdaq. Va por debajo de la EMA o, mejor aun, por debajo de la ultima vela que genero el impulso. En corto es simetrico (por encima).
- **A9.** Siempre debe haber un stop protegido en la operacion.
- **A10.** Sin objetivo fijo: se busca el mejor movimiento. A 1R el stop pasa a break-even. A 2R el stop pasa a 1R. Sigue asi (trailing por escalones de R).
- **A11.** Maximo 2 operaciones por dia.
- **A12.** Todo cerrado antes del cierre del mercado.
- **A13.** Tamano: maximo 2 contratos MNQ al empezar. Promediar queda para despues (ver D).

## B. Supuestos de Diego (a confirmar)

- **B1.** La hora es de Nueva York (ET, con cambio de horario de verano). DAVID no lo dijo. Pregunta abierta 1.
- **B2.** La ventana 09:20-11:00 es ventana de ENTRADAS. Una posicion abierta dentro de ella sigue gestionandose hasta su stop o hasta el cierre forzado. Pregunta abierta 1.
- **B3.** "Antes del cierre del mercado" = cierre forzado a las 15:55 ET (provisional). El valor exacto es pregunta abierta 2.
- **B4.** Una sola posicion abierta a la vez. Las "2 operaciones por dia" son 2 entradas en total por dia, entre ambos setups y ambas direcciones. Pregunta abierta 4.
- **B5.** Las senales se detectan en grafico de 15 min (A4) con velas cerradas. Setup B tambien se evalua en 15 min por consistencia (DAVID solo menciono 15 min para el setup A). La ejecucion y la gestion del stop se simulan sobre velas de 5 min. Aprobar este documento confirma este supuesto.
- **B6.** La EMA 9 se calcula sobre el precio de cierre.
- **B7.** Entrada a mercado en la apertura de la vela de 5 min siguiente a la vela que confirma la senal (sin informacion futura).
- **B8.** Dentro de una vela de 5 min, si se tocan el stop y un escalon de R, se asume que el stop se toco primero (convencion pesimista). El stop nuevo rige desde la vela siguiente.
- **B9.** El escalon de trailing se activa cuando el precio toca k R (maximo en largo, minimo en corto), con k entero. R = distancia entrada a stop inicial, en puntos.
- **B10.** Como no hay objetivo fijo, no hay orden de objetivo: se sale solo por stop (inicial, break-even o escalonado) o por cierre forzado.
- **B11.** Si hay mas de una senal valida en la misma vela, se toma la de setup A.
- **B12.** Comisiones y slippage: no hay valores dichos por DAVID. Joel y Hugo los fijan en la tarea 3 con datos del broker de DAVID. No se usan numeros inventados aqui.
- **B13.** Los datos deben incluir la sesion nocturna y historia previa suficiente para la EMA 9 de 15 min a las 09:20 y para el sesgo diario y semanal (ver C1 y C2). Esto afecta a la tarea 2.
- **B14.** La referencia del video sigue sin estar en la carpeta del proyecto. No se ha comparado.

## C. Proxies de codificacion v1 (HIPOTESIS DE CODIFICACION, no son reglas de DAVID)

Los valores numericos son puntos de partida, no optimizar en la v1. DAVID debe aprobar cada proxy.

### C1. Sesgo semanal y diario (reemplaza la lectura discrecional de A3)
- **C1.1** Estructura: un swing high (low) es un pivote de N velas a cada lado, N = 2 en semanal y 3 en diario, confirmado solo cuando las N velas posteriores han cerrado.
- **C1.2** Sesgo de una escala (semanal o diario) = ALCISTA si el cierre de la ultima vela completa esta por encima de su EMA de referencia (semanal EMA 10, diaria EMA 20) Y el ultimo swing high y el ultimo swing low confirmados son mas altos que los anteriores. BAJISTA es lo simetrico. En cualquier otro caso, NEUTRO.
- **C1.3** Sesgo mayor = el semanal. Direccion permitida = la del sesgo semanal, siempre que el diario no sea el opuesto. Si el semanal es NEUTRO, o el diario es opuesto al semanal, ese dia no se opera.
- **C1.4** El sesgo del dia se fija con la ultima vela diaria y semanal completas (sin usar la vela en curso).

### C2. Zona de oferta y demanda (reemplaza la lectura discrecional de A4)
- **C2.1** Niveles candidatos: maximo y minimo del dia previo, y swing highs y lows de velas de 60 min (pivote de 3 velas a cada lado, confirmado) de los ultimos 5 dias.
- **C2.2** Zona de demanda (para largos) = franja de ZONA_TOL puntos alrededor de un swing low o del minimo previo. Zona de oferta (para cortos) = lo mismo alrededor de un swing high o del maximo previo.
- **C2.3** Solo cuentan las zonas a favor del sesgo: demanda si el sesgo es alcista, oferta si es bajista.

### C3. Acumulacion (A4)
- **C3.1** Acumulacion = al menos ACUM_MIN_VELAS velas de 15 min cerradas consecutivas que tocan la franja de la zona y cuyo rango conjunto (maximo menos minimo) es menor o igual a ACUM_MAX_RANGO puntos.
- **C3.2** El rango de la acumulacion (su maximo y su minimo) es el "rango" que usa el setup B.

### C4. Setup A (A4, A2, A3)
- **C4.1** Largo: hay acumulacion valida en una zona de demanda (C2, C3), y una vela de 15 min cierra por encima de la EMA 9 habiendo cerrado la vela anterior por debajo o sobre ella. Corto: simetrico.
- **C4.2** El cierre de esa vela es la senal; la entrada es B7. La vela del cruce es la vela de impulso para el stop (C6).

### C5. Setup B (A5, A2, A3)
- **C5.1** Salida de rango: una vela de 15 min cierra fuera del rango de acumulacion (C3.2) en la direccion del sesgo.
- **C5.2** Pullback: despues, una vela de 15 min toca la EMA 9 con su minimo (largo) o su maximo (corto).
- **C5.3** Rechazo: esa misma vela cierra del lado favorable de la EMA 9 (largo: por encima; corto: por debajo) y con cuerpo en la direccion del sesgo. Esa vela es la senal y la vela de impulso para el stop (C6).
- **C5.4** El patron caduca si pasan mas de B_MAX_VELAS velas de 15 min entre la salida del rango y el rechazo, o si una vela de 15 min cierra de nuevo dentro del rango.

### C6. Stop inicial (A8, A9)
- **C6.1** Largo: stop = minimo de la vela de impulso menos STOP_BUFFER. Corto: maximo de la vela de impulso mas STOP_BUFFER. Esta es la opcion "mejor aun" de DAVID.
- **C6.2** El stop se envia junto con la entrada. Una entrada sin stop no existe (A9).
- **C6.3** Si el stop resultante queda del lado equivocado o a distancia cero, se descarta la senal.

### C7. Gestion por escalones (A10, B9)
- **C7.1** R = |entrada - stop inicial| en puntos.
- **C7.2** Al tocar +1R: stop = entrada (break-even). Al tocar +kR con k >= 2: stop = entrada + (k-1)R en largo (menos en corto).
- **C7.3** Cierre forzado a HORA_CIERRE al precio de apertura de esa vela de 5 min. Todo se cierra ahi (A12).

### C8. Tamano y filtro de riesgo (A7, A13, ver seccion E)
- **C8.1** Riesgo en USD = distancia al stop en puntos x 2 USD por punto x numero de contratos.
- **C8.2** Contratos = 2 si el riesgo con 2 contratos es <= 250 USD (stop <= 62.5 puntos). Si no, 1 contrato si el riesgo con 1 contrato es <= 250 USD (stop <= 125 puntos). Si no, se descarta la senal.
- **C8.3** El riesgo del tope excluye comisiones y slippage; el P&L del backtest si los incluye.

## D. Fuera de la v1

- **D1.** Promediar (anadir contratos). DAVID lo menciono para despues.
- **D2.** Mas de 2 contratos.
- **D3.** Optimizacion de parametros (las variantes acotadas son tarea 4).
- **D4.** Lectura discrecional del sesgo y de las zonas (sustituida por los proxies C).
- **D5.** Otros instrumentos, otros timeframes, dinero real.
- **D6.** NinjaScript y simulador (tarea 5, requiere aprobacion de DAVID y limites de riesgo).

## E. Inconsistencia: tope de 250 USD frente a stop de 50 a 70 puntos

Cuentas verificadas con MNQ = 2 USD por punto:

| Contratos | USD por punto | Stop 50 pts | Stop 62.5 pts | Stop 70 pts | Stop maximo a 250 USD |
|---|---|---|---|---|---|
| 2 | 4 | 200 USD | 250 USD | 280 USD | 62.5 puntos |
| 1 | 2 | 100 USD | 125 USD | 140 USD | 125 puntos |

Problema: con 2 contratos, el rango 62.5 a 70 puntos supera el tope de 250 USD (hasta 280 USD, 30 USD por encima). Las dos reglas de DAVID (2 contratos y 250 USD) chocan en esa franja.

Resolucion propuesta (C8.2): el tope de 250 USD manda. Si el stop mide hasta 62.5 puntos, 2 contratos; si mide mas de 62.5 y hasta 125, 1 contrato; si mide mas, no se opera. Alternativas que DAVID puede elegir: (b) descartar toda senal con stop mayor a 62.5 puntos; (c) aceptar hasta 280 USD. Diego recomienda la propuesta: respeta el tope y no pierde las senales de 62.5 a 70 puntos. Con 1 contrato un stop de 70 puntos arriesga 140 USD, no 250, y eso cambia el perfil del R medio frente a 2 contratos. Pregunta abierta 5.

## F. Tabla de parametros (para Joel)

Estado: DICHO = regla de DAVID; SUP = supuesto (B); PROXY = hipotesis de codificacion (C), valor inicial no optimizable en v1; PEND = pendiente de decision.

| Nombre | Valor | Unidad | Estado | Ref |
|---|---|---|---|---|
| SIMBOLO | MNQ | - | DICHO | titulo |
| PUNTO_USD | 2 | USD por punto y contrato | Hecho del contrato | E |
| TZ | America/New_York | zona horaria | SUP | B1 |
| VENTANA_INICIO | 09:20 | hora ET, entradas | DICHO (hora ET SUP) | A1 |
| VENTANA_FIN | 11:00 | hora ET, entradas (la vela de entrada abre antes de esta hora) | DICHO (hora ET SUP) | A1 |
| HORA_CIERRE | 15:55 | hora ET, cierre forzado | PEND (provisional) | B3 |
| TF_SENAL | 15 | minutos | DICHO para A; SUP para B | A4, B5 |
| TF_EJECUCION | 5 | minutos | SUP | B5 |
| EMA_PERIODO | 9 | velas | DICHO | nombre |
| EMA_PRECIO | cierre | - | SUP | B6 |
| RUPTURA_CONFIRMACION | vela cerrada | - | DICHO | A2 |
| DIRECCION | largo y corto | - | DICHO | A6 |
| MAX_OPS_DIA | 2 | entradas | DICHO (alcance PEND) | A11, B4 |
| MAX_POSICIONES_SIMULTANEAS | 1 | posiciones | SUP | B4 |
| RIESGO_MAX_OP | 250 | USD | DICHO | A7 |
| CONTRATOS_MAX | 2 | contratos | DICHO | A13 |
| STOP_REF | min/max de vela de impulso | - | DICHO ("mejor aun") | A8 |
| STOP_BUFFER | 0.25 | puntos | PROXY | C6.1 |
| STOP_TIPICO_MIN / MAX | 50 / 70 | puntos | DICHO, solo informativo, no es filtro | A8 |
| STOP_MAX_2C | 62.5 | puntos | Calculo | E |
| STOP_MAX_1C | 125 | puntos | Calculo | E |
| REGLA_TOPE | reducir a 1 contrato, si no descartar | - | PEND | E, C8.2 |
| TRAILING_PASO | 1 | R | DICHO | A10 |
| BE_EN | 1 | R | DICHO | A10 |
| STOP_EN_K | entrada + (k-1)R, k>=2 | R | DICHO | A10 |
| OBJETIVO | ninguno | - | DICHO | A10 |
| CONVENCION_VELA | stop primero; stop nuevo rige desde vela siguiente | - | SUP | B8 |
| ENTRADA_EJEC | apertura de la vela 5 min siguiente a la senal | - | SUP | B7 |
| COMISION | por fijar | USD por contrato y lado | PEND (tarea 3) | B12 |
| SLIPPAGE | por fijar | ticks por lado | PEND (tarea 3) | B12 |
| SESGO_SEM_EMA | 10 | velas semanales | PROXY | C1.2 |
| SESGO_DIA_EMA | 20 | velas diarias | PROXY | C1.2 |
| PIVOTE_SEM / PIVOTE_DIA | 2 / 3 | velas a cada lado | PROXY | C1.1 |
| ZONA_PIVOTE_60M | 3 | velas a cada lado | PROXY | C2.1 |
| ZONA_HISTORIA | 5 | dias | PROXY | C2.1 |
| ZONA_TOL | 10 | puntos | PROXY | C2.2 |
| ACUM_MIN_VELAS | 3 | velas de 15 min | PROXY | C3.1 |
| ACUM_MAX_RANGO | 40 | puntos | PROXY | C3.1 |
| B_MAX_VELAS | 8 | velas de 15 min | PROXY | C5.4 |
| SPLIT_ENTRENAMIENTO_PRUEBA | por fijar en tarea 3 | % o fecha | PEND | spec CA5 |

## G. Candidatas para el IPS (no hay IPS)

No existe proyecto IPS. Estas tres son preferencias de DAVID, no reglas del IPS. Diego las recomienda como candidatas para que DAVID las formalice si quiere:
1. Riesgo maximo por operacion: 250 USD.
2. Maximo de contratos MNQ: 2 (al empezar).
3. Maximo de operaciones por dia: 2.

Faltan en cualquier caso: perdida diaria maxima y drawdown tolerable. Diego no los inventa.
