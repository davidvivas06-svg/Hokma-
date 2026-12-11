---
source: varias (cada afirmacion lleva su URL); busqueda web del 2026-11-30
date: 2026-11-30
topic: datos y metodologia de backtest, MNQ intradia
confidence: medio (ver nivel por afirmacion)
---

# Datos y metodologia para el backtest de la estrategia EMA 9 en MNQ

Autor: Iris. Fecha de la investigacion: 2026-11-30. Proyecto: estrategia-ema9-ruptura-fallida-mnq.
Reglas de referencia: `reglas.md` (version 1, borrador del 2026-11-19). Lo que se necesita de los datos segun esas reglas: 5 min (ejecucion) y 15 min (senal), sesion nocturna incluida (B13), diario y semanal para el sesgo (EMA semanal 10, EMA diaria 20, pivotes), 60 min para zonas, y suficiente historia para varios regimenes de mercado.

Niveles de confianza: ALTA = pagina oficial del proveedor o de CME leida en esta sesion. MEDIA = fuente secundaria o pagina oficial sin fecha. BAJA = foro, resumen de buscador o memoria sin verificar. Lo que no pude verificar lo marco como NO VERIFICADO.

---

## 1. Fuentes de datos de 5 min con historia larga

### Hecho clave: MNQ solo existe desde mayo de 2019
FirstRate Data dice que su serie continua de MNQ empieza el 5-may-2019 y el primer contrato individual es MNQZ19 (https://firstratedata.com/i/futures/MNQ). Confianza ALTA para esa fecha. Consecuencia: como maximo hay unos 7 anos de MNQ real (2019-2026). Para mas historia hay que usar NQ (mismo indice Nasdaq-100; el precio de MNQ y el de NQ siguen el mismo indice, solo cambia el tamano del contrato). Eso es una sustitucion razonable para senales y puntos, pero la liquidez y el spread de MNQ en 2019-2020 no eran los de hoy (afirmacion mia, NO VERIFICADA con fuente; Hugo debe tratarla como hipotesis).

### Tabla de opciones (ordenada por mi recomendacion)

| # | Fuente | Cobertura | Costo aprox. | Formato | Sesion nocturna | Roll | Confianza |
|---|---|---|---|---|---|---|---|
| 1 | FirstRate Data (futuros intradia) | NQ desde ene-2008 (https://firstratedata.com/ai/datasets/futures-intraday); MNQ continuo desde 5-may-2019 (https://firstratedata.com/i/futures/MNQ). Barras 1m, 5m, 30m, 1h, 1D | Las paginas no muestran el precio del dataset de MNQ (solo "actualizaciones gratis un mes, luego 99.95 USD al ano"). Hay que verlo en el carrito. Precio NO VERIFICADO | CSV zip. Hora US Eastern, timestamp = inicio de barra (https://firstratedata.com/ai/datasets/futures-intraday). Barras sin volumen se omiten (huecos = sin operaciones) | No lo dicen de forma explicita; las barras de muestra de 1m empiezan a las 00:00 ET, lo que sugiere que si. Verificar con la muestra gratis antes de comprar | 3 series continuas: sin ajustar, ajustada por diferencia absoluta y ajustada por ratio. Encadena el contrato de frente. Regla exacta de cuando rueda: NO VERIFICADA | Alta para cobertura y formato; media para el resto |
| 2 | Databento (GLBX.MDP3, datos oficiales de CME) | Cobertura completa de futuros CME desde junio de 2010 (https://databento.com/docs/examples/futures/futures-introduction/continuous-contract-symbology). MNQ arranca en 2019 por el producto | Usuarios nuevos: 125 USD de credito gratis, vence a los 6 meses. Plan CME Standard 199 USD/mes; si no, pago por GB (https://databento.com/docs/faqs/usage-pricing-and-data-credits). La tarifa por GB de OHLCV de CME no la pude confirmar. 5 anos de barras de 1 min de un solo producto son poco volumen, pero NO VERIFIQUE el costo | API Python/DBN, CSV. Marcas de tiempo UTC (a convertir a ET) | Si: es el feed completo de CME (Globex) | Simbologia continua `MNQ.v.0` (por volumen), `.c.0` (calendario), `.n.0` (interes abierto). Los precios continuos son los originales, SIN ajustar (https://databento.com/docs/examples/futures/futures-introduction/special-conventions-for-futures-on-databento). El simbolo `MNQ.v.0` es por analogia con `NQ.v.0`; no vi un ejemplo con MNQ. Confirmarlo | Alta (roll y precios sin ajustar); media (costo para este caso) |
| 3 | Barchart (descarga historica) | Intradia de unos 10 anos hasta 1 minuto; tope de 20,000 registros por descarga (https://www.barchart.com/futures/quotes/NQ*0/price-history/download) | Requiere cuenta; el nivel de pago necesario NO VERIFICADO | CSV | NO VERIFICADO | Un hilo de foro de 2013 dice que hay contratos continuos ajustados (https://forum.ninjatrader.com/forum/ninjatrader-7/platform-technical-support/13451-question-re-back-adjusted-continuous-contracts?p=210375). Muy viejo, tratar como BAJA | Baja a media |
| 4 | PortaraCQG (Norgate-like, datos para NinjaTrader) | NQ continuo de 1 min desde 1999-06-21; se puede obtener sin ajustar, ajustado hacia atras, hacia adelante, por ratio (https://portaracqg.com/futures/day/enq) | NO VERIFICADO (pagina de producto sin precio visible en mi busqueda) | Formatos para plataformas | NO VERIFICADO | 4 tipos de ajuste, lo mas flexible de la lista | Media |
| 5 | Exportar desde NinjaTrader 8 (si DAVID ya lo usa) | Depende del proveedor conectado (abajo) | Ya pagado | Exportar historico (File, Export; no pude verificar los pasos exactos) | Depende de la plantilla de sesion del grafico | Ver abajo | Media-baja |
| 6 | Yahoo Finance (`NQ=F`, gratis) | Ver abajo: 5 min solo unos 60 dias | 0 | Via yfinance o las herramientas de Hokma | Si (se ve en las velas de abajo) | Serie de Yahoo "NQ=F", metodologia de roll no documentada | Alta para el limite, baja para el roll |

### Vias gratis y sus limites reales

**Yahoo Finance (`NQ=F`).** Los limites son empiricos, no oficiales (yfinance no es un servicio oficial de Yahoo y no hay limite de tasa publicado):
- Datos intradia de 5 min: solo los ultimos 60 dias; en la practica algunos proyectos miden 58 dias (https://github.com/ranaroussi/yfinance/issues/2451, https://ericpien.github.io/yfinance/reference/api/yfinance.download.html). Una peticion mas larga devuelve error "must be within the last 60 days". Confianza MEDIA-ALTA.
- Cada peticion de 5 min: unos 8 dias como maximo por llamada (resumen de buscador sobre un proyecto comunitario, BAJA-MEDIA); hay que pedir por trozos.
- 1 hora: hasta unos 730 dias (https://github-redirect.dependabot.com/ranaroussi/yfinance/wiki/Ticker). Diario y semanal: mucha historia (no medido aqui).
- Conclusion: Yahoo NO sirve para un backtest de 5 anos en 5 min. Sirve para (a) diario y semanal del sesgo, (b) 60 dias recientes para validar que el codigo lee bien, (c) comparar contra otra fuente.
- Prueba hecha en esta sesion: `market_candles("NQ=F", "5m", 300)` respondio con fuente Yahoo Finance, calidad "real", y devolvio 300 barras de 5 min con sesion nocturna incluida (hay barras a toda hora) y un hueco en la pausa de mantenimiento. La ultima barra traia volumen 0 y O=H=L=C (barra incompleta o sin operaciones): no incluir la ultima barra sin comprobarla. Esto confirma el formato, no la profundidad: ese tope de 300 barras no me deja medir el limite de historia.
- No pude probar `data_bars` de Hokma porque no tengo esa herramienta en esta sesion. Recomiendo que quien la tenga pida `NQ=F` en 5m con fecha de inicio de hace 2 anos y mire la primera fecha devuelta. Si empieza hace unos 60 dias, es el limite de Yahoo.

**NinjaTrader 8 (si DAVID ya lo usa).** Todo esto viene de respuestas de personal de NinjaTrader en el foro oficial (confianza MEDIA, no es documentacion formal; no confirme cual es la conexion de DAVID):
- Con Kinetick hay datos historicos de futuros continuos (https://forum.ninjatrader.com/forum/ninjatrader-8/platform-technical-support-aa/1047475-nt-8-continuous-contract-data). Para ticks, 180 dias. Para barras de minuto la profundidad NO LA VERIFIQUE.
- Con CQG/Continuum los contratos continuos no estan disponibles en NT8; la salida que recomienda el personal es poner Merge Policy en "Merge Back Adjusted" (Tools, Options, Market data) y recargar (https://forum.ninjatrader.com/forum/ninjatrader-8/platform-technical-support-aa/103145-ninjatrader-brokerage-cqg-not-supporting-contracts-on-nt8). El mismo foro habla de unos 365 dias de ticks con CQG (https://forum.ninjatrader.com/forum/ninjatrader-8/platform-technical-support-aa/1188275-exporting-front-month-tick-data).
- Rithmic: tampoco sirve continuo desde el servidor (mismo hilo).
- No encontre la descripcion de "Export Historical Data" ni si exporta la serie ajustada; probarlo con un dia conocido y comparar.
- Riesgo practico: lo que NinjaTrader tiene en cache es lo que DAVID ha descargado; la profundidad real la dice el grafico (cargar 5 min con "Days to load" alto).

### Recomendacion de fuentes (resumen)
1. Para empezar sin gastar: Yahoo `NQ=F` (60 dias de 5 min) + diario/semanal de Yahoo, mas los 125 USD de credito gratis de Databento si quieren un primer volcado oficial. Es una prueba de tuberia, no un backtest que valga como evidencia.
2. Para un resultado confiable: FirstRate Data (barata, 5 min listos, ajustadas y sin ajustar) o Databento (oficial, sin ajustar, UTC, con control del roll). Para 5 anos o mas de 5 min en NQ, cualquiera de las dos sirve. Detalle en seccion 4.

---

## 2. Costos reales de MNQ

### Especificaciones (confianza ALTA para tick y valor; ya estaban en reglas.md)
- Tick = 0.25 puntos = 0.50 USD. Valor por punto = 2 USD. 1 punto = 4 ticks.
- No pude leer la pagina de CME de MNQ (timeout), asi que estos valores salen de las secundarias que mostro el buscador (https://www.quantvps.com/blog/mnq-tick-value, NexusFi) y de reglas.md. Coinciden entre si.

### Comisiones por contrato y lado, NinjaTrader/Tradovate
Pagina oficial de NinjaTrader (https://ninjatrader.com/pricing/, sin fecha visible, copyright 2026; Tradovate publica los mismos niveles en https://tradovate.com/pricing). Confianza ALTA para la comision, MEDIA para el resto porque la pagina no da fecha.

| Plan | Cuota de plataforma | Comision micro por lado | Round turn solo comision |
|---|---|---|---|
| Free | 0 | 0.39 USD | 0.78 USD |
| Monthly | 99 USD al mes | 0.29 USD | 0.58 USD |
| Lifetime | 1,499 USD pago unico | 0.09 USD | 0.18 USD |

Aparte, "exchange, clearing y NFA" se cobran encima. NinjaTrader lista para MNQ: exchange 0.35, NFA 0.01, clearing 0.19 USD por lado (https://ninjatrader.com/eu/en-fr/margin-details/?symbol=MNQ, sin fecha, MEDIA). QuantVPS cita una tabla de Tradovate del 14-ago-2026 con 0.36 de exchange+NFA y 0.19 de clearing por lado, o sea 0.55 (https://www.quantvps.com/blog/tradovate-review, MEDIA, tercero). Los dos concuerdan en 0.55 USD por lado.

Todo incluido por lado y por round turn (mi suma de las fuentes anteriores):
- Free: 0.39 + 0.55 = 0.94 por lado, 1.88 por round turn por contrato.
- Monthly: 0.84 por lado, 1.68 por round turn.
- Lifetime: 0.64 por lado, 1.28 por round turn.

Otros brokers/propfirms de referencia para MNQ (BAJA, son terceros): TopstepX 1.34 USD round turn, Tradeify 1.82 USD round turn (https://intercom.help/topstep-llc/en/articles/8284213, https://intercom.help/tradeify/en/articles/10468315-trading-commission-fees). Los numeros de Motley Fool (0.35 Free, 0.25 Monthly) son viejos; no usarlos. Las tarifas de CME cambian sin aviso (los cronogramas de CME en https://www.cmegroup.com/company/files/cme-fee-schedule-2026-10-01.pdf lo dicen) y no pude ver la linea de MNQ ahi.

Decision que corresponde a DAVID: reglas.md B12 dice que se usan los datos del broker de DAVID. Mi sugerencia por defecto para el primer backtest es 1.88 USD por round turn por contrato (plan Free, el mas caro), porque da un resultado conservador. Si DAVID tiene Lifetime, 1.28.

### Slippage razonable (confianza BAJA: no encontre estudio empirico de MNQ)
- La unica referencia concreta fue un post de NexusFi sobre micros: minimo 1 tick de slippage, recomienda 2 ticks por operacion por contrato en backtest (https://nexusfi.com/a/risk-management/slippage-futures-trading, BAJA, opinion de un usuario). Otro resumen: en mercado volatil 1-2 ticks en entrada o salida (QuantVPS, BAJA). En mercados muy rapidos hay casos de decenas de ticks en stops (hilo de foro, anecdotico).
- Mi propuesta (juicio mio, no probado): entradas a mercado en la apertura de la vela de 5 min tras la senal, entre 09:20 y 11:00 ET: 1 tick por lado como base (0.50 USD por contrato por lado) y 2 ticks en la prueba de estres. Las salidas por stop deben tener 2 ticks como base, porque un stop es una orden que se activa y llena a mercado; en los minutos de 09:30 y de datos economicos puede ser peor. Cierre forzado a 15:55: 1 tick.
- Orden de magnitud: con 2 contratos, 1 tick por lado y 1.88 por round turn, el costo por operacion es 2 x (2 x 0.50) + 2 x 1.88 = 5.76 USD, unos 2.3 por ciento de los 250 USD de riesgo. Con stops de 50 a 70 puntos el costo friccional es pequeno; no sera lo que decida el resultado. Lo que si importa es el sesgo de mirada al futuro y la cantidad de operaciones (seccion 3).
- Lo mejor es calibrar con las ejecuciones reales de DAVID en paper o en cuenta real (la tarea 5 de reglas.md).

---

## 3. Trampas de un backtest de futuros intradia (10 puntos)

1. **Roll sin ajustar, efecto en la EMA y en los niveles.** Las series sin ajustar (Databento las entrega asi, FirstRate ofrece esa version) tienen un salto en cada vencimiento trimestral (mar, jun, sep, dic) igual al diferencial entre contratos. Una EMA 9 de 15 min calculada a traves del salto se contamina durante varias velas y puede generar rupturas falsas o parar un stop de 50-70 puntos. Los niveles de oferta/demanda (maximo y minimo previos, pivotes de 60 min de 5 dias, reglas C2) tambien se distorsionan si cruzan un roll. Mitigacion: nunca calcular indicadores a traves de un roll sin ajustar; o bien usar serie ajustada, o bien omitir las senales de los dias cercanos al roll. (Fechas de roll y diferencial: ver punto 2.)

2. **Ajustada por diferencia (absoluta) frente a por ratio.** La ajustada por diferencia conserva los puntos exactos de cada movimiento (stop de 50 puntos sigue siendo 50, R en puntos intacto, el P&L en USD no cambia) pero desplaza el nivel absoluto: los precios de 2019 ya no son los que se negociaron, y sus niveles no se pueden comparar con nada externo. La de ratio conserva el porcentaje pero deforma los puntos: 50 puntos "de hoy" no son 50 puntos en la serie vieja. Esta estrategia depende de puntos (stop, R, topes de 62.5 y 125 puntos, ACUM_MAX_RANGO de 40, ZONA_TOL de 10). Mi recomendacion tecnica: ajustada por diferencia para senales; P&L siempre en puntos de la serie ajustada (una operacion intradia no cruza un roll porque cierra a las 15:55, asi que su P&L en puntos es el real). Esto es un criterio de ingenieria mio, no una cita; la comparacion de metodos de ajuste la describen las propias paginas de FirstRate y PortaraCQG.

3. **Cuando ruedo.** NQ/MNQ vencen en mar/jun/sep/dic. El volumen suele pasar al siguiente contrato unos 8 dias antes del vencimiento (de memoria, NO VERIFICADO en esta sesion). Si la serie rueda por calendario y el mercado por volumen, el backtest opera un contrato menos liquido unos dias. Definir un unico criterio (volumen o interes abierto, como `v` o `n` de Databento) y usar el mismo en todo el historial. Confirmar con la propia fuente que criterio usa.

4. **Horario de verano y zona horaria.** Todo debe estar en America/New_York con zona horaria real, no un desfase fijo. Databento entrega UTC: la apertura de las 09:30 ET es 14:30 UTC en invierno y 13:30 UTC en verano. FirstRate entrega ET y la marca es el inicio de la barra (https://firstratedata.com/ai/datasets/futures-intraday). Hay semanas de marzo y de octubre/noviembre en que EE.UU. y Europa cambian en fechas distintas: si algun dato o la hoja de calculo de DAVID esta en hora de Madrid o de Colombia, el desfase de una hora en esas semanas rompe la ventana 09:20-11:00. Probar con una barra conocida (por ejemplo 09:30 ET con volumen alto) en un dia de invierno y uno de verano. Ojo con el dia del cambio: ese dia tiene 23 o 25 horas.

5. **Festivos y cierres anticipados.** En dias de cierre anticipado (por ejemplo Thanksgiving 2026: parada a las 13:00 ET con reapertura 18:00 ET; viernes siguiente: cierre a las 13:15 ET; Nochebuena 24-dic-2026: cierre 13:15 ET) no existe la barra de las 15:55 y el cierre forzado no se puede ejecutar. Fuentes: https://www.cmegroup.com/tools-information/holiday-calendar/files/2026/2026-thanksgiving-clearing-advisory.pdf y https://crosstrade.io/blog/cme-trading-hours-2026 (confianza MEDIA; hay una discrepancia de pocos minutos entre terceros sobre el cierre del viernes; confirmar en https://www.cmegroup.com/trading-hours.html). Regla del backtest: si no hay barra a HORA_CIERRE, cerrar en la ultima barra disponible, y registrar el dia. Los festivos con mercado cerrado no deben aparecer; si aparecen barras sueltas con poco volumen, descartarlas. El corte de dia (de 17:00 a 18:00 ET hay pausa de mantenimiento de Globex, de memoria, ALTA-MEDIA, confirmar en trading-hours) debe usarse para definir la sesion diaria y la semanal.

6. **Mirada al futuro al combinar escalas.** (a) El sesgo del dia D usa solo la vela diaria y la semanal completas anteriores (C1.4); un remuestreo con pandas que etiqueta por el final del periodo o que cuenta la barra en curso lo viola sin avisar. (b) Una vela de 15 min estampada 09:30 solo se conoce a las 09:45; la senal se toma a las 09:45 y la entrada es en la apertura de la barra de 5 min de las 09:45 (B7). Con datos que marcan el inicio de la barra, unir 5 y 15 min exige desplazar una barra. (c) Los pivotes se confirman N velas despues (C1.1, C2.1): marcar el pivote en la barra donde ocurrio, no donde se confirma, es la fuente mas comun de resultados irreales. (d) El maximo y minimo "previos" deben ser de la sesion anterior completa, con el mismo corte que use la serie diaria. (e) Los sesgos diario y semanal se calculan con la sesion de Globex (18:00 a 17:00 ET) o con la sesion regular (09:30 a 16:00): elegir una y usarla igual en todo. Prueba que detecta casi todo esto: truncar el historico en un dia D, recalcular y comprobar que el sesgo y las senales hasta D no cambian.

7. **Convencion dentro de la vela y ejecucion.** B8 ya fija "el stop se toco primero". Es la decision pesimista y correcta; mantenerla. La entrada en la apertura de la barra siguiente puede ser un hueco respecto a la senal: usar el precio real de apertura mas slippage, no el cierre de la senal. Los stops que se llenan por encima del nivel (huecos) deben llenarse al peor precio (apertura de la barra), no al nivel del stop.

8. **Tamano de muestra.** No encontre una cifra normativa unica. Hechos utiles: el error estandar de la expectativa es sigma/raiz(n); con n pequeno el intervalo de confianza de la R media incluye casi siempre cero. Regla practica ampliamente repetida (BAJA, folklore del gremio): menos de 30 operaciones no dice nada, y se prefiere 100 o mas por cada conjunto de parametros evaluado. Como la estrategia filtra por sesgo semanal y diario, por zona y por acumulacion, el numero real de operaciones puede ser mucho menor al maximo de 2 por dia. No lo se: lo mide el propio backtest. Entregar siempre el numero de operaciones junto al resultado, el intervalo de confianza de la expectativa en R, y no concluir nada con menos de 100 operaciones en total (criterio mio). Si hay pocas, la solucion correcta es mas historia (usar NQ desde 2008), no aflojar las reglas.

9. **Walk-forward y sobreajuste.** Parametros de reglas.md marcados PROXY (ZONA_TOL, ACUM_MAX_RANGO, B_MAX_VELAS, etc.) no se optimizan en la v1 (D3). Cuando se optimicen: ventanas deslizantes, entrenar en una parte y probar en la siguiente sin ver la prueba, repetir; el resultado valido es la concatenacion de los tramos de prueba (metodo descrito por Robert Pardo en "The Evaluation and Optimization of Trading Strategies", Wiley, 2008; de memoria, NO VERIFICADO en esta sesion). Para cuantificar el sobreajuste con muchas variantes: Bailey, Borwein, Lopez de Prado y Zhu, "The Probability of Backtest Overfitting", SSRN 2326253 (publicado en 2013, revisado en 2015; Journal of Computational Finance, DOI 10.21314/JCF.2016.322) https://papers.ssrn.com/abstract=2326253; el metodo CSCV tiene paquete en R `pbo`. Confianza ALTA para la referencia, no lei el texto completo. Reservar un tramo final sin tocar (el mas reciente, hoy en dia 2025-2026) y mirarlo una sola vez. Cada variante que se pruebe cuenta como una prueba; llevar la cuenta.

10. **Monte Carlo.** Sirve para el riesgo, no para demostrar ventaja. Dos usos: (a) remuestrear el orden de las operaciones (con o sin reemplazo) para ver la distribucion del drawdown maximo y de la racha perdedora: con riesgo de 250 USD por operacion, esa distribucion dice cuanto capital hace falta y cual es la perdida diaria maxima, que reglas.md G reconoce que falta. (b) Perturbar costos, slippage (1 y 2 ticks) y la tasa de entradas omitidas. Limite: remuestrear operaciones asume que son independientes, y las de un mismo dia o una misma tendencia no lo son; remuestrear por bloques (dias) es mas honesto. Si la ventaja desaparece con 2 ticks de slippage, no era una ventaja.

---

## 4. Veredicto

**Para empezar sin gastar:** Yahoo `NQ=F` (via `market_candles` / `data_bars`) para validar la tuberia: horas ET, ventana, cierre a las 15:55, lectura del sesgo diario y semanal (esas escalas si tienen anos de historia) y casos de borde. Con el credito gratis de 125 USD de Databento se puede bajar un tramo oficial pequeno para comparar contra Yahoo. No sacar conclusiones de rentabilidad con 60 dias de 5 min: son pocas semanas y en un solo regimen.

**Para un resultado confiable:** descargar NQ (no MNQ) de 5 min desde 2008, o MNQ desde mayo de 2019 si DAVID prefiere el contrato real, con sesion nocturna, y usar la ajustada por diferencia para senales, validada contra la sin ajustar. Mi primera opcion es FirstRate Data por costo y porque ya trae las tres variantes en CSV con hora ET; mi segunda es Databento por ser el feed oficial de CME y por control del roll (pero llega UTC y sin ajustar; el ajuste hay que hacerlo uno mismo). Antes de pagar: bajar la muestra gratis de FirstRate y comprobar tres cosas: (1) que hay barras nocturnas, (2) hora ET con cambio de horario correcto, (3) el salto en un roll conocido en las series sin ajustar y ajustada. Verificar tambien el precio, que en las paginas que lei no aparece.

**Pendiente de DAVID (decisiones):** (a) su plan de comisiones y su broker (para B12), (b) si usa NinjaTrader y con que proveedor de datos, (c) si acepta NQ como sustituto para historia de 2008 a 2019, (d) si el sesgo se calcula con la sesion de Globex o con la sesion regular.

## Fuentes consultadas (todas el 2026-11-30)
- https://firstratedata.com/i/futures/MNQ y https://firstratedata.com/ai/datasets/futures-intraday
- https://databento.com/docs/examples/futures/futures-introduction/special-conventions-for-futures-on-databento y .../continuous-contract-symbology
- https://databento.com/docs/faqs/usage-pricing-and-data-credits
- https://ninjatrader.com/pricing/ y https://tradovate.com/pricing
- https://www.quantvps.com/blog/tradovate-review
- https://github.com/ranaroussi/yfinance/issues/2451 y https://ericpien.github.io/yfinance/reference/api/yfinance.download.html
- https://forum.ninjatrader.com/forum/ninjatrader-8/platform-technical-support-aa/103145-ninjatrader-brokerage-cqg-not-supporting-contracts-on-nt8
- https://portaracqg.com/futures/day/enq
- https://www.barchart.com/futures/quotes/NQ*0/price-history/download
- https://crosstrade.io/blog/cme-trading-hours-2026
- https://papers.ssrn.com/abstract=2326253
- Herramienta `market_candles` (fuente Yahoo Finance, NQ=F, 5m, 2026-11-30).
