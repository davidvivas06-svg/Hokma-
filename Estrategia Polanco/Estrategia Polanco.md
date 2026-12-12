# Estrategia Polanco (NQ)

Método de DAVID VIVAS para el Nasdaq (NQ). Viene de sus mentores. El primero es Jeffrey Polanco FX (video "Así Hago SCALPING en NASDAQ", fuente guardada en Hokma: source_id 3). Vienen videos de otros dos mentores. Si alguno contradice una regla de este texto, se avisa a DAVID y no se mezcla en silencio.

Todo en hora de California (PT). Todo en puntos, no en ticks. Son escenarios, no garantías. Este texto no da tamaño de posición ni órdenes: DAVID decide.

## 1. Lo único que se usa: EMA de 9 periodos

- Media móvil exponencial de 9 periodos. Nueve, no 8 ni 10.
- Marcos de tiempo: 4h, 1h, 30m, 15m, 5m y 2m. Pesan más 30m, 15m, 2m, 1h y 4h. El de 5m pesa menos.
- Mientras mayor es el marco, mejor.
- El marco mayor (15m, 30m, 1h) busca la entrada y confirma la ruptura. El marco menor (5m, 2m) afina la entrada y el stop.
- El de 2m da muchas rupturas falsas. Una ruptura en 2m solo vale si 15m o 30m la respaldan.
- Confirmación: el precio está del lado correcto de la EMA 9 en 15m, 30m, 1h y 4h. Entre más marcos coincidan, mejor.

## 2. Estructura: impulso, retroceso, impulso

El mercado da un primer impulso, retrocede y da un segundo impulso. Se opera el retroceso del primer impulso. Hay que decir en qué impulso estamos y en qué marco.

Un segundo impulso fuerte que llega a una zona y reacciona es la confirmación más grande.

## 3. Zonas de oferta y demanda (la clave)

Con zona, la entrada es más efectiva y se puede dejar correr más. Sin zona el método también funciona, pero pesa menos.

- Zona de acumulación: rango donde el precio estuvo quieto y salió con fuerza. Cuando el precio vuelve, suele rebotar.
- Cuentan solo zonas no tocadas o con un toque.
- Zonas de demanda para compras y de oferta para ventas, en 4h, 1h y 30m.
- También son zonas: máximo y mínimo de Asia, máximo y mínimo de Londres y los del día anterior.

## 4. Base de la sesión (antes de las 6:30 am PT)

1. Máximo, mínimo y cierre de Asia (desde las 3:00 pm PT del día anterior hasta la medianoche) y de Londres (medianoche a 6:30 am), y dónde está el precio ahora.
2. Si hubo gap de apertura y hacia dónde.
3. Si Londres rompió el máximo o el mínimo de Asia y si volvió o se sostuvo.
4. Sesgo macro (4h y 1D). Solo compras con sesgo alcista y solo ventas con sesgo bajista.
5. Noticias de hoy y horas en que no se opera: desde 10 minutos antes hasta 15 a 30 minutos después de una noticia de alto impacto.

## 5. La entrada

Primero el precio acumula o retrocede cerca de la EMA 9 en 30m o 15m, idealmente dentro de una zona.

**Compra**
- Una vela de 30m o 15m cierra por encima de la EMA 9 después de acumular.
- Mientras los cuerpos de las velas siguen sobre la EMA 9, la idea vive.
- Para afinar, en 5m o 2m se espera el retroceso a la EMA 9: una vela la atraviesa, otra vuelve a tocarla y sigue en la dirección del rebote. Una vela alcista de continuación es la confirmación.

**Venta** (más conservadora)
- No se vende solo porque el precio rompió la EMA 9.
- Se espera que retestee la EMA 9 desde abajo y muestre una vela bajista.
- Si llega a una zona de oferta en segundo impulso, rompe la EMA 9 y no hace un nuevo máximo, es la señal.

**Patrón más frecuente en zona:** el precio llega a la zona, rompe, cae, vuelve a subir, vuelve a caer sin hacer un nuevo mínimo y rompe la EMA 9. Ahí se toma la entrada con el stop detrás de la zona.

**Paciencia:** se espera la zona y el cambio dentro de la zona. Sin confirmación: "no hay entrada limpia, espera".

**Caso especial de rebote:** si NY cayó fuerte el día anterior y el precio llega a una zona de demanda con rechazo, entrada corta de pocos puntos para rebote. Es una excepción.

## 6. Las dos operativas

La Intraday es la operación principal. De ese mismo movimiento y esa misma entrada sale la Super scalper.

### Intraday
- Objetivo de 70 a 100 puntos.
- No se propone si el riesgo/beneficio es menor a 1 a 1.
- **Stop (en puntos):**
  - Se mide en el gráfico de 5 minutos. La señal sale de 15m o 30m y el stop se coloca en 5m.
  - Compra: 3 puntos por debajo del mínimo más bajo de las 6 velas de 5m anteriores a la vela de entrada (30 minutos de precio).
  - Venta: 3 puntos por encima del máximo más alto de esas 6 velas.
  - Si ese extremo es una mecha larga: a la mitad entre la punta de la mecha y el cuerpo de esa vela, más 3 puntos.
  - Si hay zona y su borde lejano queda más lejos, el stop va detrás de la zona.
  - Mínimo 25 puntos. Máximo 70 puntos: si la estructura pide más, no hay operación y se espera otro retesteo.
  - Se dice siempre cuántos puntos es el stop y cuántas velas de 5m atrás quedó el extremo.
  - Estas 6 velas y los 3 puntos son una regla de partida. No se han probado con datos históricos.

### Super scalper
- Stop fijo de 25 puntos y objetivo fijo de 25 puntos (1 a 1).
- Misma entrada que la Intraday.
- El apalancamiento y la gestión los lleva DAVID.

## 7. Manejo y salida

- Cuando el precio se mantiene del lado correcto de la EMA 9, el stop pasa a break even. Después puede seguir el último retroceso menor en 5m.
- Regla del mentor: una vez en break even, no se quita aunque el precio se devuelva.
- Los retrocesos sirven para defender la posición.
- Salida en el marco mayor (30m, 1h o 4h): cuando una vela cierra del lado contrario de la EMA 9, o el precio intenta otro máximo (o mínimo) y no lo logra.
- Si en 15m cerró del otro lado pero en 30m sigue del lado correcto, es solo un retroceso.

## 8. Qué se entrega por cada operación

- Compra o venta y la zona de entrada con precios exactos, y qué zona es.
- Stop, objetivo 1, objetivo 2 e invalidación (qué precio cancela la idea).
- Cuántos puntos se arriesgan y cuántos se pueden ganar. Se muestra la cuenta: entrada menos stop, objetivo menos entrada.
- Marcos que coinciden e impulso en que estamos.
- Tipo: Intraday o Super scalper.

## 9. Lo que el mentor hace y este texto no propone

- Sumar micros a la posición (de 5 a 30). Es decisión de tamaño y la toma DAVID.

## 10. Mentor 2: Erixon (Leadertrading), notas del live del 1 de octubre de 2025

Fuente guardada en Hokma: source_id 4 (guardada como texto con notas y tiempos, porque source_ingest pide un link http). Live de 2 h 54 min. La transcripción cubre unos 87 min y después repite el inicio. De 62:10 a 80:46 habla de Netflix y venta de puts, que no es NQ y no cuenta. Se vieron 2 frames de 41, así que lo que depende de lo que muestra el gráfico no está confirmado.

Estas reglas son un complemento. No reemplazan las secciones 1 a 9. Donde chocan, manda lo que DAVID decida (ver "Choques" abajo).

**Cómo marca las zonas**
- Cuándo: el mismo día o el día anterior. Cada zona tiene una razón: cómo llegó el precio y cómo disparó.
- Cuerpo o mecha: en 4h marca el cuerpo de la vela (apertura y cierre). De 1h hacia abajo marca las mechas.
- Nivel fuerte: la apertura de una vela alcista es el punto que defienden los participantes.
- Zona recuperada: si una zona que costó romper se recupera con cuerpo después de testearla, se crea un nivel interno.

**Rompimiento**
- Debe cerrar con cuerpo y sostenerse en la misma temporalidad donde se marcó la zona. Zona de 4h: rompe y sostiene en 4h. Zona de 15m: no busca el rompimiento en 2m, porque puede ser falso.

**Entrada**
- Tras el cierre de 4h por encima de la zona, no espera la vela siguiente. Baja a 1h o 15m y busca el test de la zona.
- En 5m y 15m cuentan las mechas.
- Stop un poco debajo del mínimo del test.
- La entrada de confirmación en 2m busca más de 2 a 1.

**Stop y relación**
- El stop sale de la zona, a la mitad de ella o según el riesgo que quiera asumir.
- Sumar a la posición: solo si el stop baja, para no arriesgar más de lo planeado. Es decisión de tamaño y la toma DAVID.

**Estilos separados (no se mezclan)**
- Swing: mensual, semanal y diario, con entrada en 4h.
- Intradía.
- Scalping.

**Choques con las secciones 1 a 9 (sin resolver, DAVID decide)**
1. Indicadores: Erixon dice "olvídense de indicadores, el precio habla" (54:30). Polanco usa la EMA 9. Falta saber qué regla prevalece.
2. Definición de zona: Erixon la define por el cuerpo (4h) o la mecha (1h para abajo). DAVID la define como rango de acumulación con salida fuerte. No son lo mismo.
3. Rompimiento: Erixon exige cierre con cuerpo en el mismo marco de la zona. Polanco confirma con la EMA 9 en 15m, 30m y 1h.

Mientras DAVID no resuelva los choques, los agentes dan el reporte con las reglas de Polanco y añaden, aparte y marcado como "Erixon", lo que este mentor haría. No mezclan.

## 11. Mentor 2 (ampliación): Erixon, live "Más allá del Trading" (Leader Trading, 1 h 18 min)

Fuente: `Erixon video2/erixon-mas-alla-del-trading.txt` (transcripción automática con horas, https://www.youtube.com/live/L61cJvLR-_o, bajado el 2026-12-11). Más del 80 % es macro (COT, opciones, deuda), niveles semanales y mentalidad. Los gráficos no se ven en el texto, así que lo que dice "aquí" no está confirmado. No cambia la sección 10.

**Reglas nuevas respecto a la sección 10**
- Tres puntos definidos antes de entrar: partida, llegada y cancelación. El de cancelación es una estructura: si el precio la rompe, se cancela. [00:46:24, 00:47:13]
- Proteger por estructura, no por dinero. Trailing y protección definidos antes de entrar. [00:47:03]
- Parciales cerca del objetivo (80 a 90 % de la proyección). Dejar devolver un trade ganador es ego. Sin porcentaje fijo (dudoso). [00:20:12]
- Si el punto de llegada ya se tocó, el trade se cancela. Un segundo toque baja la probabilidad. [01:07:56]
- Sumar solo a favor y con ganancias flotantes (intradías a favor de un swing). Nunca en contra. Sigue siendo decisión de DAVID. [00:54:13]
- Cambio de dirección: el análisis es semanal y la ruptura se busca en semanal, confirmada con el COT. Espera falsos rompimientos y barridos antes del movimiento real. [00:38 a 00:45]
- Zonas: marca el nivel que causó la ruptura de un mínimo o máximo anterior, y lo defiende. No marca niveles que no causaron nada. [00:59:50 a 01:07:08]
- No negociable: sin FOMO. No usa RSI, MACD ni indicadores. [01:05:35, 01:07:48]
- Casi no hace scalping ni intradía; el intradía lo usa para sumar al swing. [00:49:58]

**Choques nuevos con las secciones 1 a 9**
- Sin indicadores (EMA 9) y sin objetivos en puntos.
- Protección por estructura contra break even por EMA 9 (sección 7).
- Estilos: Erixon casi no opera los dos estilos que opera Polanco (Intraday y Super scalper).

## 12. Mentor 3: Yose (36 clases, unas 11 horas)

Fuente: `Clases Yose/clase-NN.txt` (transcripción automática con horas; las clases 5 y 33 no se transcribieron porque pesan exactamente lo mismo que la 4 y la 32). El audio tiene errores y tramos rotos (sobre todo clase 28), por eso hay reglas marcadas "dudoso". "120" y "240" son marcos de 120 y 240 minutos (2 h y 4 h). Los gráficos no se ven: ejemplos sin precios exactos no son evidencia de rendimiento. Nada de esto está probado.

**Contexto (clases 1 a 13): primero quién manda**
- Toda entrada tiene tres ejes: dirección (quién manda), localización (dónde estamos) y timing (cuándo). Con el contexto claro, la entrada pesa poco. [C1, C8, C10]
- Quién manda se lee en diario y semanal con la línea de tendencia (dos últimos giros, de cuerpo o de mecha, es una zona y no un precio). No se usa en marcos menores. [C2, C3, C10]
- Cambio de control: el diario rompe la línea, hay pullback y se forma el giro contrario. [C2, C3]
- Con quien manda a favor, las caídas son descuentos (compras) y las subidas son descuentos (ventas). Si el diario, la dirección o la localización no están claros, no opera. [C2, C11]
- Regla de los días: tras 3, 4 o 5 días seguidos en una dirección, el mercado tiende a cambiar. Con 3 días: no compra agresivo, toma parcial, no vende. No es obligatorio que se revierta. Un día fuerte cuenta como varios. [C7, C9, C11]
- Contra quien manda: solo con posición pequeña y prefiere evitarlo. [C7, C19, C20]
- Gaps: falta de liquidez, tiende a cerrarlos (regla suya, sin matiz). [C6]
- Noticias: no se opera la noticia, se opera la reacción. Los fundamentales no están por encima del contexto semanal y diario. [C13, C20]

**Indicadores y marcos**
- Línea de tendencia (diario, semanal) y un indicador de zonas de oferta y demanda (NinjaTrader, lo comparte por WhatsApp). EMA 20 como orientación (precio por encima o por debajo), con la EMA 200 de apoyo en los 5 parámetros. No usa EMA 9. Dice "no es la EMA, es dónde está el precio con respecto a la EMA". [C9, C19, C23, C25, C27]
- Marcos de entrada preferidos 240 y 120 (menor: 60 y 30; aún menor: 30 y 15). Más grande, más probabilidad y menos frecuencia. Zonas desde 15m hacia arriba; rechaza zonas de 5m y 2m. Una zona que aparece en dos marcos vale más. [C14, C17, C18]
- Tres gráficos: diario (contexto), 120 (zona y segundo golpe) y 2m (entrada de contratendencia y 5 parámetros). [C27]
- Indicador Prior Day / Current Day (solo NinjaTrader): extensiones 38, 61 y 100 del rango del día anterior ("caja del mercado"), niveles de soporte y resistencia. [C26]
- SP500 y Russell respetan las zonas mejor que el Nasdaq, que tiende a romperlas. Recomienda Russell para quien lleva poco tiempo. [C16, C17, C21, C28]

**Zonas y estructura**
- Primer golpe: lo crea el institucional. Segundo golpe: el precio vuelve por segunda vez a la zona (en el indicador cambia de verde oscuro a verde claro). Probabilidad según Yose: 2.º golpe 70 %, 3.º 50 %. Las zonas sin segundo golpe previo son las mejores. Mientras más golpea una zona, más la debilita. La zona rota deja de ser zona. [C14, C15, C19]
- El mínimo o máximo diario anterior funciona como zona. [C21]
- Ciclo: acumulación o rango, movimiento seductor (finta), tendencia (unos 3 impulsos, unas 2 h en promedio), distribución, reacumulación, redistribución. Un rango no se clasifica hasta que rompe. Un descanso real son más de 2 velas hacia atrás. [C22, C23, C24, C27]

**Las cuatro entradas**
1. **Segundo golpe (la principal)**, a favor de quien manda en el diario. Orden limit en el borde de la zona de 120 o 240, sin esperar confirmación. Stop al otro lado de la zona. Mínimo 2 a 1, con ejemplos de 5, 6 y hasta 12 a 1. Si no toca la zona, no hay entrada. Sin horario fijo: deja órdenes de noche y de fin de semana. Variante B (marcar la zona y bajar a 2m a esperar el giro): la presenta pero no le gusta. [C14, C15, C18]
2. **Contratendencia (2m, scalping)**: el precio viene de una tendencia clara, atraviesa la EMA 20 (velas que cierran al otro lado, no solo tocan), pullback a la EMA 20 y giro (vela contraria anulada por la siguiente). Entra al eliminar el cuerpo de la vela, sin esperar el cierre. Stop bajo el giro. Objetivo 2 a 1. No aplica en rango. Parte de una zona de acumulación o distribución. [C23, C24, C25, C28]
3. **Cinco parámetros (2m, a favor de la tendencia)**: (1) la fuerza de un lado elimina la del otro (el giro); (2) precio por encima de las EMA 20 y 200 (venta: por debajo); (3) entrada en la primera o segunda vela tras el giro; (4) primer o segundo impulso de la tendencia, del tercero en adelante no entra; (5) zona de acumulación cerca (venta: distribución). Probabilidad 50 a 55 %, la de menor probabilidad. La usa sobre todo para sumar. [C26, C27, C28]
4. **Los primeros 10 minutos ("Win 10", nombre dudoso)**: espera que pasen los primeros 10 minutos de la apertura, dibuja el rectángulo con su máximo y mínimo, compra si rompe arriba y vende si rompe abajo, stop al otro lado, objetivo 2 a 1. Mecánica, sin analizar el diario. Mejor en Russell, funciona en Nasdaq, no le gusta el SP500. Si falla, entra al revés. Cuenta aparte, empieza arriesgando 2.000 por operación para ganar 4.000. [C28, C29, C30]

**Salidas y gestión (clases 30 y 31, y 32 a 38)**
- Dos tipos: por target (de contexto, o 2 a 1) y por trailing. Parte a 2 a 1 y el resto a dejar correr; cuántos contratos en cada una es comodidad. [C27, C30, C31, C32]
- Break even al llegar a 2 a 1 (algunos lo hacen a 1 a 1), 1 tick sobre la entrada, y no se toca más. Subir el stop por miedo "es de cobarde". [C31, C34]
- Trailing: (1) EMA 20 en 2m, sale cuando una vela cierra al otro lado, topar no cuenta; (2) EMA 20 en 15m, aguanta retrocesos más profundos; (3) último pivote; (4) vela a vela, para scalping rápido. Se pueden combinar. [C30, C31]
- Con noticia: salida rápida, el mercado suele regresarse. [C32]
- Targets de contexto: precio importante del pasado, zona de sobrecompra o sobreventa, extensión del indicador, prior low. [C30, C32]
- Promediar contra tendencia, "para veteranos": solo después de dominar dejar correr. Más contratos al inicio que al sumar. El stop sube sobre la media y la operación no puede terminar negativa. En NinjaTrader a mano se quita la ATM. Es una decisión de tamaño de DAVID (sección 9), no se propone. [C32, C34]

**Riesgo y estadística**
- Riesgo de 1 a 5 % de la cuenta por trade. En fondeo el tamaño real es el drawdown, 5 % del drawdown (dudoso si por día o por operación). Micros en fondeo. Contratos = riesgo en dólares dividido entre el costo en dólares del stop por contrato. Máximo 3 operaciones por día y máximo 2 o 3 ganadoras o perdedoras. Límite diario obligatorio. [C15, C31, C32, C34, C37]
- Antes de real o fondeo: 30 a 50 operaciones en demo, mejor 100 en real, con 2 a 1 y más de 40 % de aciertos. Se puede fallar 40 a 50 % si el 2 a 1 compensa. Una sola ventaja estadística, sin mezclar indicadores ni métodos. [C14, C21, C32, C38]
- Si hay 5 a 7 stops en una semana con el segundo golpe, está contra el diario. [C15]
- "Yozada" (pasar un fondeo en un solo trade arriesgando el límite diario con 2 a 1): Yose mismo dice "no hagan esto". No se propone. [C34, C35]
- Psicología: sobreoperar es el peor error, 21 días de trabajo de riesgo, operar sin miedo con riesgo bajo y ventaja confiada. [C36, C37, C38]

**Horarios**
- No hay horario fijo para el segundo golpe: se ejecuta cuando llega a la zona. La de 120 la opera en las 2 h siguientes a la apertura de NY, o baja a 15m. Contratendencia: de 9:00 a 12:00 o 2 pm (hora NY, dudoso). Cuidado con los primeros 10 minutos del Nasdaq. Noticias a las 8:30 y apertura a las 9:30 (hora NY). Rotación: Asia, Europa, América. [C17, C18, C25]
- Yose no da sesgo macro, base de sesión (Asia, Londres, gap) ni ventana de no operar por noticia.

**Choques de Yose con las secciones 1 a 10 (sin resolver, DAVID decide)**
1. Indicador: Yose usa EMA 20 (y 200) y la línea de tendencia; Polanco usa solo EMA 9; Erixon no usa indicadores.
2. Confirmación: Yose entra al tocar la zona (segundo golpe) o al eliminar el cuerpo de la vela, sin esperar cierre; Polanco espera una vela de 15m o 30m que cierre sobre la EMA 9; Erixon exige cierre con cuerpo.
3. Marco de la entrada: Yose entra en 2m (contratendencia y 5 parámetros) y en zonas de 120 y 240; Polanco dice que 2m solo vale si 15m o 30m la respaldan.
4. Objetivo: Yose busca 2 a 1 mínimo con parcial y resto; Polanco busca 70 a 100 puntos en Intraday y 1 a 1 en Super scalper.
5. Break even: Yose a 2 a 1 (o 1 a 1); Polanco cuando el precio se mantiene del lado correcto de la EMA 9; Erixon protege por estructura.
6. Salida: Yose sale con EMA 20 en 2m o 15m; Polanco exige que cierre del lado contrario en 30m, 1h o 4h.
7. Stop: Yose lo pone al otro lado de la zona o bajo el giro, sin tope en puntos; Polanco tiene mínimo 25 y máximo 70 puntos.
8. Contra el sesgo: Yose permite operar contra el diario con posición pequeña y tiene la entrada de contratendencia; Polanco solo opera a favor del sesgo de 4h y 1D.
9. Noticias: Yose dice que no importan el bloqueo (opera la reacción); Polanco no opera desde 10 minutos antes hasta 15 a 30 minutos después de una noticia de alto impacto.
10. Compra y venta: Yose las trata igual; Polanco dice que la venta es más conservadora.
11. Zonas tocadas: Yose entra en el segundo y hasta el tercer toque; Polanco cuenta solo zonas no tocadas o con un toque. Marco de zonas: Yose 240 y 120, Polanco 4h, 1h y 30m.
12. Estilo: la regla de 10 minutos y el promediado son de otro horizonte (varios días, miles de dólares por contrato) que el del documento.

Mientras DAVID no resuelva los choques, los agentes dan el reporte con las reglas de Polanco y añaden, aparte y marcado como "Yose" o "Erixon", lo que ese mentor haría. No mezclan.

## 13. Yose 2.0 (segundo curso de Yose, 4 módulos, unas 13 horas)

Fuente: `Curso Yose 2/modulo-N.txt` (transcripción automática con horas). La carpeta `E:\COPIA ALIENWARE\Curso Yose 2.0` trae 13 archivos pero son solo 4 videos distintos; el resto son copias idénticas (mismo tamaño, duración y contenido al inicio y al final). Estado: los 4 módulos transcritos y extraídos. Es un método distinto del curso 1: no usa velas de tiempo ni EMA, usa gráfico de volumen, VWAP y área de valor. Audio con errores ("BWAP" es VWAP, "valeria" es área de valor, "POSI" es POC). Los gráficos no se ven: los ejemplos en dólares no son evidencia de rendimiento. Se presenta en las dos capas que pide DAVID.

**CAPA B: visión del mercado (quién manda y hacia dónde va el dinero)**
- Tesis: el institucional mueve el mercado y el trabajo es alinearse. Si no hay idea clara de lo que hace, no se entra. Contexto primero, entrada después. [M1]
- VWAP del día = precio justo ponderado por volumen. El institucional compra por debajo del VWAP y vende por encima. Compras repetidas bajo el VWAP indican sesgo alcista; ventas repetidas sobre él, bajista. [M1]
- Área de valor: desviación 1 arriba = VAH, desviación 1 abajo = VAL, centro = VWAP, más el POC (precio más negociado). Se reinicia cada día. [M1, M2]
- Tipo de día. Balance: el precio se mueve dentro del área de valor, es rotacional y de posicionamiento. Imbalance alcista: el mercado acepta moverse sobre el área; bajista: bajo ella. Aceptación = el precio sale, se queda y se pone lento fuera. Si sale y vuelve a entrar, nadie lo aceptó y vuelve a balance. El contexto puede cambiar durante el día. [M2]
- Regla dura: en imbalance no se va en contra (alcista: no se vende; bajista: no se compra). Dice que la violó y le costó caro. En balance no se sobreopera. [M1, M2]
- Día de rango = posicionamiento: comprar hoy no significa que suba hoy; el movimiento fuerte puede venir días después. Lo de hoy conecta con el día anterior; quien mira solo desde las 9:30 de NY no ve eso y no llega a 100 puntos. [M1]
- Acumulación: el institucional no entra de golpe porque su orden mueve el precio. Entra por partes y eso frena el precio en un área (de 1 a 3 horas, o un día). Giros repetidos en el mismo nivel significan que el algoritmo vende o compra ahí. [M1, M2]
- "Lo que no sucede es la información más importante": si en el VAH no gira, esa es la información; el contexto cambió. Rígido con las reglas, flexible con la expectativa. [M2]
- Reacción agresiva en el POC o VWAP decide si sigue la tendencia o inicia la contraria. El precio busca áreas de valor viejas y los VWAP de días anteriores. A más tiempo fuera del valor, menos recorrido. [M2]
- Noticias: son "cortina de humo"; se opera la reacción, no el dato. El movimiento brusco es retiro de órdenes (falta de liquidez), no venta agresiva. Dice que el 70 % del mercado es algorítmico. Aun así hay que estudiar tasas y empleo de fondo, y mirar Forex Factory para las horas. [M1, M2]
- Correlación macro: Nasdaq, S&P 500, Dow y Russell van juntos en diario y semanal. El diario del S&P filtra al Nasdaq (si el Nasdaq rompe y el S&P no, fue ruido). No se usa un mercado para operar otro dentro del día. [M1]
- Patrón de manipulación: primer movimiento en la dirección correcta, segundo falso, tercero real. El Nasdaq barre stops más fácil por su tick barato; el S&P y el Russell respetan mejor las zonas. [M1]
- Liquidez y absorción: un movimiento agresivo casi siempre es falta de liquidez. Velas de volumen del mismo color cada vez más pequeñas en un nivel = alguien absorbe. Límite: por los dark pools, el volumen solo no detecta al institucional; por eso lo suyo es contexto. [M1]
- No da COT, macro con nombre, ni sesgo semanal con reglas hasta donde se leyó. El diario y su combinación con el VWAP los promete en la clase siguiente (M2 03:07). Esta capa está más cerca del flujo del día que de la visión macro de Erixon.
- Orden de lectura que se deduce: (1) dónde cerró el precio respecto al VWAP en días anteriores; (2) marcar el área trabajada; (3) balance o imbalance hoy; (4) solo entonces buscar el giro en la zona.

**CAPA A: técnico y entradas**
- Gráfico: Heikin Ashi de volumen (no velas de tiempo). Tamaño de barra: 1000 con VXN bajo 20, 2000 con VXN sobre 20; de noche 150 a 500. Más pequeña = más giros falsos. Herramienta: indicador STI VWAP (unos 100 dólares, con el curso) o el Order Flow VWAP de NinjaTrader con licencia. Requiere NinjaTrader. [M1, M2]
- Giro = cambio de color de la barra de volumen, cuando una fuerza absorbe a la otra. El giro solo no es entrada: importa dónde aparece. [M1, M2]
- Entrada 1, imbalance alcista: el precio sale del VAH, lo retestea y gira al alza; entra al cambio de color, sin esperar el cierre. Stop detrás del giro. Objetivo 2 a 1, siguiente desviación o trailing. Break even solo desde 2 a 1. Imbalance bajista: igual al revés con el VAL. [M2]
- Entrada 2, balance: compra en el VAL con giro y objetivo en el VAH; venta en el VAH con giro y objetivo en el VAL. Sin break even (el mercado es choppy) y sin sumar contratos. Le gusta menos. [M2]
- Entrada 3, contratendencia en el valor: viene de una tendencia clara, entra al área de valor, retestea el VAL (o VAH) y gira; objetivo el POC o cruzar el lado opuesto. Dice que se parece a la contratendencia con EMA 20 del curso 1. [M2]
- Salidas: 2 a 1; siguiente desviación (la desviación 3 casi nunca se rompe, 1 de cada 50 días); extremo opuesto del área; trailing por pivotes desde 2 a 1; trailing con VAH o VAL en días imbalance. Dejar correr solo tras 100 operaciones con 2 a 1. [M1, M2]
- Si el contexto cambia, cierra y entra al otro lado sin casarse con el trade. [M2]
- Stop pequeño (entra antes de que cierre la vela de tiempo). El del Nasdaq es el doble que el del S&P. Sin tope en puntos. [M1, M2]
- Riesgo 1 a 5 % (2 % en un ejemplo). 2 a 3 operaciones por día; con poca experiencia, 2 y a casa. 5 a 7 solo tras hacer retiros. 80 a 100 operaciones antes de sumar una entrada nueva. Una entrada por cuenta demo. [M2]
- Horario: buenas entradas antes y en la apertura de NY; de noche las barras se pegotean (150 a 500). Entradas antes de la apertura también se ven. Mejor en petróleo, oro, Russell y S&P 500 que en Nasdaq; recomienda Russell para empezar. [M1, M2]
- Sumar contratos con cada giro y la "yozada" (fondeo en un solo trade) siguen siendo decisión de tamaño de DAVID; no se proponen.

**Módulo 3 (clase del 19 de dic, 3 h 11 min): capa B macro y de diario/semanal, la más cercana a Erixon**

Capa B:
- Primero qué hace el institucional. Si no está claro, no se opera. [M3 01:46]
- Dirección: la línea de tendencia semanal manda; el diario es línea intermedia. Se marca con los dos últimos giros, como área y no como precio. Cambio de control = el precio rompe la línea semanal y su zona y hace velas por debajo. Hasta que eso pase, los toros siguen al mando aunque el diario parezca bajista. La otra herramienta de dirección son las zonas de sobrecompra y sobreventa. [M3 01:41 a 02:01]
- Índices: el negocio institucional es comprar y sostener. En el mensual del Nasdaq las caídas duran 1 o 2 meses y son descuentos. Por eso casi siempre deja correr al alza (no dice que no se venda). [M3 00:48 a 00:55]
- Indicador NCAT: marca zonas de compra y venta institucional en diario, semanal y mensual, con los ticks de la zona a la derecha (más ticks = más dinero, interpretación suya, no se mide en dólares). Las zonas aparecen tras caídas. [M3 00:55 a 01:25]
- Fed: el institucional se anticipa a la Fed y no se opera contra ella ("never fight the Fed"). Los reportes son cortina de humo de una agenda de 3 a 6 meses. [M3 01:02 a 01:17]
- Quién compra caídas fuertes es el institucional, nunca el retail. Los institucionales no usan stop (órdenes muy grandes), compran escalonado en el tiempo. Una distribución puede durar semanas. [M3 01:22 a 01:35]
- Combinar semanal y diario: semanal y diario alcistas = compra más agresiva; semanal alcista con diario bajista = más cuidado. Semana de color como filtro: cuidado con comprar martes a jueves de una semana bajista. [M3 02:15 a 02:18]
- Regla de los días, ahora con matiz: 3, 4 o 5 días seguidos en una dirección y tiende a cambiar; un día fuerte cuenta como varios; dos velas de rango no cuentan como descuento. Dejar correr en el 1.º o 2.º día después del cambio; días 3 a 5 solo scalping; con 7 días "ya la fiesta pasó". [M3 02:26 a 02:37]
- Descuento contra caída real: es descuento si el semanal sigue a favor, hay 3 a 5 días de caída, el precio está cerca de la línea o zona y no se rompió la línea semanal. Es caída real si rompe la línea semanal y la zona. [M3 02:32]
- Mínimo del día anterior: si el Nasdaq cierra sin romperlo, es pro alcista; si lo rompe, cuidado. [M3 02:07]
- Hipótesis y confirmación: arma la hipótesis al cierre de NY, y a las 8 am NY mira la vela diaria; si está del lado del análisis, busca entrada; si no, "no hagas nada, espera". Ventana de revisión 6 pm a 8 am NY. [M3 02:10, 02:47]
- Días de posicionamiento: una vela diaria chica no es indecisión, es alguien posicionándose; tras dos días de rango vinieron 3 y 8 días alcistas. Sin mercado en rango: "alguien se está posicionando". [M3 03:00]
- Gap: si no cierra en 2 a 3 horas, lo cierra otro día. [M3 02:03]
- Falta: COT, opciones y fechas de ciclo no aparecen. Cómo combinar el diario con el VWAP casi no se explica. El orden de lectura que da: semana de color y línea semanal, línea y zonas del diario, cuántos días seguidos y si hay cambio, cercanía a zona o línea, confirmación con la vela diaria a las 8 am NY.

Capa A:
- Volumen 1000 en la clase; sube a 2000 o más si hay ruido (micro), "lo ves claro, te quedas; ves ruido, subes". Primero Heikin Ashi, luego volumen. [M3 00:04, 00:19]
- Entrada de balance: (1) balance o imbalance, (2) retesteo del VAL o VAH, (3) giro de color; si se dan, entra sin esperar nada más. Esperar el cierre cuesta: el stop pasó de 35 a 63 dólares por contrato. No hace falta pasar por el VWAP o el POC. [M3 00:22 a 00:28]
- Entrada formal en el VAH o VAL y entrada agresiva sin llegar a esos niveles (no precisa cuándo usar cada una). Dos contratos: uno a 2 a 1 y el otro hasta el extremo opuesto. Reentrada si salta el stop y repite pullback y giro. [M3 00:06, 00:15]
- Primero dominar imbalance; balance es "buenísima" pero con cuidado. [M3 00:38]
- Riesgo: 1 a 5 % de la cuenta por día en este módulo (no por operación; aclarar), en fondeo sobre el tamaño real. 2 o 3 trades positivos y apagar la computadora. Subir el riesgo en contextos muy buenos es decisión de DAVID. [M3 00:07, 00:31]
- La entrada es "lo de menos" con contexto claro: una vela que elimina la otra, el segundo golpe o romper una resistencia. Segundo golpe a una zona semanal de sobrecompra o sobreventa: 70 %; tercero: 50 %. Promete 10, 15 o 20 formas de entrar en clases siguientes. [M3 02:57 a 03:00]
- Horizonte de los objetivos: 100 a 1000 puntos y trades de varios días. Tamaño por combinación semanal y diario (1 contrato contra 3) es decisión de DAVID. [M3 02:05, 02:17]

**Módulo 4 (último, 3 h): segundo golpe en 120 con el indicador NCAT, gestión y psicología**

Respuesta a lo que Yose prometió: las "10, 15 o 20 formas de entrar" no las da. Dice tener unas 8 o 10 entradas tras 7 años: la A (mucha confianza) es el segundo golpe y comprar en imbalance alcista o vender en imbalance bajista; la B y la C no las nombra. No hay un trading plan formal, solo un checklist de 5 pasos.

Capa B:
- Orden de lectura (checklist): (1) quién manda en semanal y diario (línea de tendencia y zonas de sobrecompra y sobreventa); (2) dónde estamos, cuántos días lleva subiendo o bajando; (3) VWAP: balance o imbalance; (4) hipótesis y esperar que el precio la confirme, si no se da no entra; (5) riesgo 1 a 5 %. [M4 01:42]
- El diario es "el máster de los mercados" y el semanal da la dirección. No analizar el futuro en 2m, 5m o 4h (ruido). Pide seis meses mirando solo el diario para que la lectura sea intuitiva. [M4 00:06, 02:41]
- Filtro de la vela semanal: una zona de 120 dentro de una vela semanal roja falla más, salvo el viernes; cuidado con comprar en semana bajista. [M4 00:13, 00:19]
- Cuando mandan los toros, las zonas rojas se ignoran y tienden a reventarse; 5 stops seguidos significa que se va contra quien manda. Comprimir el gráfico dice quién controla (más zonas verdes que rojas). [M4 01:19 a 01:22]
- Cómo opera el institucional: trabaja una zona, sale el precio y le queda posición; al volver, compra el mismo banco u otro. Eso es el segundo golpe. Toda caída o subida grande empieza y termina en una zona de 120. Zona sin romper dura para siempre; rota, deja de existir. [M4 00:26, 00:44]
- Zona nueva del mismo día suele ser el máximo o mínimo del día. La zona creada ayer y retesteada hoy, tras 3 o 4 días en contra, es la "entrada bestial". [M4 00:43, 00:47]
- Caja del mercado: extensiones 38, 61 y 100 del rango del día anterior; solo 1 de cada 20 días el precio pasa la 100 y se queda fuera. Sirve de objetivo, no de entrada; también prior high y prior low (muy manipulados). [M4 01:22 a 01:31]
- Nasdaq rompe la zona por pocos ticks y gira (manipulación): puede reentrar de alta probabilidad si lo sacan. Estacionalidad sin estadística no vale. [M4 01:04, 01:06]
- Dice que el año que viene será alcista; sin base y con audio roto. No se usa.
- No hay COT, macro ni Fed en este módulo.

Capa A:
- NCAT solo en diario y 120 (y 240); no funciona sobre el gráfico de volumen (se usa uno u otro). Si NinjaTrader se congela, bajar los días cargados a unos 10 o poner Calculate en "On bar close". [M4 00:10, 00:46]
- Segundo golpe: (1) quién manda en diario y semanal, (2) localización por días (1-2-3-cambio) y vela semanal a favor, (3) el precio vuelve por segunda vez a una zona de 120 (cambia de color). Orden limit dentro de la zona, sin confirmación, sin esperar el cierre: esperar el cierre es un "parámetro 5" que cambia la ventaja estadística y no se agrega. Stop debajo de toda la zona (más amplio que el de la mayoría; ejemplos de 2.300 a 2.600 dólares en mini). Objetivo mínimo 2 a 1; ejemplos de 4 a 1, 10 a 1 y más dejando correr. Probabilidad: 70 % el segundo golpe, 50 % el tercero (menos contratos), el cuarto sin estadística. Aparecen 1 a 3 oportunidades por semana; días sin entrada "está bien". [M4 00:15 a 01:01, 01:55]
- Entrada con VWAP (scalping 2 a 1, stop pequeño) para los días sin segundo golpe: imbalance alcista o bajista, o el VAL en balance. [M4 00:21, 01:38]
- Salida: 50 y 50 (la mitad con trailing, la otra a 2 a 1 o 3 a 1). Trailing: el área que el precio respeta, el VWAP, vela a vela (el que más recomienda) o pivotes. [M4 01:39 a 01:42, 02:32]
- Promediar solo después de dominar el 2 a 1 (la mayoría de los últimos 50 trades con 2 a 1): más contratos abajo y menos al sumar. Es decisión de tamaño de DAVID, no se propone. [M4 01:48 a 01:52]
- Estadística: con 2 a 1 basta 40 % de aciertos; con 3 a 1, 50 %; con 5 a 1, 20 %. [M4 01:58 a 02:06]
- Límite diario: 2 negativos y se va; 2 o 3 positivos y se va; si el primero fue muy bueno, se va; si el primero fue negativo y el segundo positivo, puede intentar un tercero y se va pase lo que pase. Con 2 o 3 años de disciplina, hasta 5 a 7. [M4 02:29]
- Camino: demo con las entradas, luego prueba de fondeo (para probar emociones, con presupuesto, por ejemplo 500 dólares para 5 pruebas), luego real. 1 a 5 % de riesgo, a veces "hasta 1,5 %". Reto de la cuenta de 5 mil: 1 trade por día, stop 250, objetivo 500. [M4 02:07 a 02:11, 01:45]
- Psicología: tres pilares (ventaja estadística, control del riesgo, mentalidad probabilística); sobreoperar es el error principal; si un micro te hace sentir algo, estás sobreapalancado. [M4 02:11 a 02:22]
- Zona de 120: no usa zonas de 5, 10 o 15 minutos. Recomienda Russell y S&P para novatos (respetan mejor los niveles). Swing con CFD (no disponible en EE. UU.). [M4 01:12 a 01:16, 00:33]

**Choques de Yose 2.0 con lo anterior (sin resolver, DAVID decide)**
1. Herramienta: VWAP, área de valor y barras de volumen contra la EMA 9 de Polanco, la EMA 20 y la línea de tendencia del curso 1 y los niveles de Erixon. Nada de esto se calcula hoy con velas de tiempo.
2. Quién manda: el curso 1 lo lee en diario y semanal con la línea de tendencia; el curso 2, hasta ahora, lo lee por balance o imbalance y aceptación en el día.
3. Contra quien manda: el curso 1 permite contratendencia con posición pequeña; el curso 2 endurece la regla en días imbalance.
4. Break even: curso 1 a 2 a 1; curso 2 a 2 a 1 en imbalance y nunca en balance.
5. Noticias: curso 1 dice operar la reacción; en el curso 2 dice a veces esperar si hay fundamental. Polanco tiene ventana fija de no operar.
6. Cantidad de ejemplos: son en dólares y en barras de volumen, no en puntos; los stops y objetivos de Polanco (25 a 70 y 70 a 100 puntos) no se pueden comparar directo.

**Igual al curso 1 de Yose:** primero el contexto; el giro no es la entrada; entra sin esperar el cierre; 2 a 1; break even desde 2 a 1; trailing por pivotes; 1 a 5 % de riesgo; máximo 2 a 3 operaciones; una sola ventaja a la vez; Russell y S&P respetan mejor las zonas que el Nasdaq.

Resumen del curso 2: es un solo método con dos usos. Para días con zona de 120, el segundo golpe con NCAT (el mismo del curso 1, con el filtro de la vela semanal añadido). Para los demás días, entradas con VWAP, área de valor y barras de volumen según sea balance o imbalance. La capa B más fuerte está en el módulo 3 (línea semanal, descuento contra caída real, Fed, comprar y sostener). No hay COT, opciones ni fechas de ciclo. Las entradas nunca llegan a 10, 15 o 20. Ejemplos en dólares y sin precios: no hay evidencia de rendimiento.

Se pide a DAVID decidir (nuevo del módulo 4): el filtro de la vela semanal (una zona de 120 dentro de semana roja falla más) y el límite diario de trades. Ambos se pueden medir con datos.

## 14. Erixon, Mentoría Leader 2.0 (3 días, unas 7 horas, más clase de opciones)

Fuentes: `Curso Erixon/dia-1.txt`, `dia-2.txt`, `dia-3.txt` y `opciones-acciones.txt` (transcripciones automáticas, 2026-12-11). Reglas completas con hora en `Curso Erixon/reglas-dia-1.md`, `reglas-dia-2.md`, `reglas-dia-3.md` y `reglas-opciones-acciones.md`. Se transcribió el audio, no se vieron los gráficos: todo "aquí, este nivel" va como NO CONFIRMADA. Sin backtest. Todo aplica a NQ salvo donde se dice.

**Capa B: visión de mercado (quién manda, hacia dónde va el dinero)**
- Jerarquía: mensual = dirección, semanal = localización, diario = momentum, 4h = entrada. La mensual manda y se revisa al inicio de la semana. [D1 00:08 a 00:27; D2 00:08 a 00:11]
- Los movimientos de marcos distintos no van alineados: dentro de un mes bajista caben semanas y días alcistas (retrocesos con trailing). [D1 01:19, 01:35]
- Qué mueve el precio: inyección de capital, que se reconoce por lo que causa (rompe un máximo o mínimo anterior y lo defienden). Sin ruptura no hubo inyección real. [D1 00:21 a 00:24; D2 00:17 a 00:40]
- Liquidez para él es el capital que entra, no los stops. Barrer stops no es liquidez. Si el precio rompe con fuerza y sostiene, esa zona deja de servir para el lado contrario. [D1 00:47 a 00:53; D2 01:35]
- Cambio de tendencia mensual: no basta fallar un nuevo máximo; hace falta romper el mínimo desde donde nació el último movimiento. Línea de tendencia o canal roto no confirman cambio. [D1 00:33 a 00:47]
- COT (CFTC, sale los viernes, semana a semana): solo contexto, nunca para entrar. Mira si los grandes suman o restan. Si no cambian sus posiciones, no se opera un techo o piso. Combina lo que hacen ellos con lo que hace el precio en el nivel. Lo institucional se lee solo de diario hacia arriba. [D1 01:52 a 02:01; D2 00:12 a 00:14; D3 00:25 a 00:33]
- Estacionalidad de 10 años (indicador suyo, solo diario): apoyo para alinear, nunca para operar solo. Tres pilares: COT, niveles del precio y estacionalidad. [D3 01:16 a 01:30]
- Noticias: "no me importa lo que dice, mira lo que hacen". Día de reporte fuerte (Nvidia): no hace intradía, solo scalping. [D1 01:59; D2 01:49]
- Cierres semanales: si va largo y llega a una zona mensual o semanal con mes que apunta bajista, cierra todo ahí. [D1 01:02 a 01:05]
- Contexto y dirección valen más que la entrada. [D2 01:16]

**Capa A: técnico y entradas**
- Zonas: marca cuerpo (apertura y cierre) en mensual, semanal y diario; la mecha mensual no cuenta. Se refina con mechas. Marca solo el nivel que causó la ruptura. [D1 00:29 a 00:39; D2 00:25 a 00:27]
- Una mecha atraviesa una zona y no la cancela; el cuerpo sí. "Regla literal." [D2 00:45]
- Zona externa (marco mayor) manda sobre la interna. Una externa solo la cancela otra externa. [D2 00:17; D3 00:05, 01:46]
- Marco mínimo de zonas: 1h. En 15m solo se refina el stop; una zona de 15m sin respaldo de 1h está "en el aire". Entrada de intradía: zonas en 4h y 1h, entrada hasta 15m. Nada más abajo. [D2 00:47, 01:43; D3 00:39 a 00:45]
- Rompimiento: con cuerpo, y en la misma temporalidad donde se marcó la zona, más test del nivel. Una zona de 1h que se rompe en 5m puede ser falsa. [D2 00:35 a 00:40; D3 01:43]
- Dos tipos de zona: inyección (la que enseña) y rechazo (el precio rebota sin inyección; las mejores son de 4h). Se operan igual, con ruptura y test. [D3 01:40 a 01:50]
- Zona fresca: máximo dos tests; el primero es el mejor, el segundo se puede tomar, el tercero lo deja pasar (regla personal, no verdad absoluta). Zona agotada si ya hizo el recorrido esperado. [D3 01:05 a 01:11; D2 01:34]
- Zona rota cambia de papel (demanda pasa a oferta). [D2 01:07]
- Validar una zona de venta en 1h: la vela entra, barre stops y no termina arriba; la siguiente, en el test, es la entrada. Refinar en 15m con vela de giro invalidada por una que termina del otro lado. [D2 01:41 a 01:58]
- Swing: entra con orden limit en la zona, stop bajo el mínimo de la vela donde se inyectó el capital, sin tope en puntos. Zona externa de mensual y semanal. [D2 00:51 a 01:06]
- Salir "de zona en zona". En una zona poderosa de marco mayor protege o cierra, aunque vaya bien. [D2 00:46; D1 01:13]
- Objetivo primero: la estructura visible más cercana o el mínimo que rompió. Si el recorrido no compensa el stop, no entra. [D1 01:36; D2 01:16 a 01:19]
- Filtro de recorrido NQ: si el día ya recorrió unos 300 puntos, no toma intradía y pasa a scalping o espera. Promedio diario dicho: 300 a 450 puntos (cifras inconsistentes; punto de partida de los 300 no confirmado). Con 400 puntos sí entra si la zona está cerca. [D1 01:47 a 01:50; D2 01:20 a 01:23, 01:53]
- Gestión: scalping contra el día, 1 a 1. A favor del día y del swing, deja correr con trailing a 2 a 1 o 3 a 1. Intradía a favor: empieza a proteger tras 2 a 1. Scalping a favor: break even tras "1 y algo", 1 a 1 protegido cerca de 1,5. Dice que cada uno elige según su psicología. [D1 01:05; D3 01:01 a 01:03, 01:58]
- Scalping propio: indicador LT1/LT2 (clúster de EMAs, solo NinjaTrader, gráficos de rango 60 y 100), 25 puntos por 25 puntos (500 dólares con 1 NQ). Cancelación de LT1 si pasaron más de 150 puntos del cambio. Horario del scalping: desde 9:35 ET; hora final dicha como 12:30, 1:00 o 2:30 (no confirmada). Intradía y swing sin horario: por alerta de precio. [D2 01:59 a 02:25; D3 01:12 a 01:16]
- Entrada afinada en 2m, 5m o rango 60: el precio llega a la zona, no hace nuevo mínimo, rompe el máximo que lo frenó y la EMA 20. Se busca estructura de 1h para arriba, nunca en 5m o 15m solos. [D3 01:36 a 01:40]
- Combinar estilos: swing, intradía y scalping en cuentas separadas; las entradas de intradía a favor sirven para sumar al swing. Tamaño: decide DAVID. [D2 02:09; D3 00:50 a 01:04]
- Regla de sumar con stop menor o igual a la ganancia flotante: es de CFD. Él mismo dice que en futuros no funciona así, y no explica cómo. No se copia a NQ. [D3 00:53 a 00:58]
- Psicología y reglas duras: sin FOMO; no operar por operar; dejar pasar un trade no cuesta; no cambiar de lado por lo que hace otro; checklist escrito de entrada; "por uno o dos días que no funcione no cambies, saca la estadística"; hacer backtest. [D1 01:46; D2 01:21 a 01:25; D3 01:50 a 01:55]

**Clase de opciones y acciones:** es introductoria (cómo investigar una empresa). No aporta opciones, gamma, strikes ni niveles de NQ. Solo reglas de disciplina: no operar sin volatilidad, decidir con números y no por gusto, sin FOMO. Detalle en `reglas-opciones-acciones.md`.

**Cambios respecto a las secciones 10 y 11**
- La sección 11 decía que Erixon casi no hace intradía ni scalping. Este curso enseña ambos completos (intradía en 4h/1h/15m y scalping LT1/LT2), aunque su base sigue siendo el swing.
- La sección 10 decía "5m y 15m cuentan las mechas" y "confirmación en 2m". Aquí dice que no busca nada debajo de 15m para zonas; la entrada afinada en 2m o 5m sí la usa, con patrón y EMA 20.

**Dudas que el audio no resuelve**
- Lectura de la mensual: dice bajista y alcista a la vez en el día 2 (probable: macro alcista, impulso bajista actual, quiere compra en zona mensual). [D2 00:10 a 00:52]
- Qué grupo del COT crea la tendencia: dice comerciales y luego gestor de activos institucional. [D1 00:14, 01:55]
- Qué es "aprieto" al llegar a la siguiente zona (¿cierra o sube el stop?). [D2 00:47]
- Unidad del rango 60 y 100, parámetros del clúster y qué es "el 3Q". No replicable hoy.
- Tres cortes de audio en el día 2 (unos 4 minutos) y los gráficos que no se ven.

## 15. Tabla de choques entre los tres mentores (sin resolver, DAVID decide)

La recomendación sale de qué se puede probar con datos, no de quién tiene razón. Ninguna regla de ningún mentor tiene backtest.

| # | Tema | Polanco | Erixon | Yose | Recomendación de Hokma |
|---|---|---|---|---|---|
| 1 | Indicador de entrada | EMA 9 | Sin indicadores en zonas; EMA 20 para el patrón de entrada; LT1/LT2 propio en scalping | EMA 20 y línea de tendencia (curso 1); VWAP y área de valor con barras de volumen (curso 2) | Quedarse con la EMA 9 como base (única que ya se calcula con velas de tiempo) y probar en backtest EMA 9 contra EMA 20. VWAP y volumen requieren datos de volumen que hoy no están. |
| 2 | Qué marca el sesgo | 4h y 1D | Mensual manda, semanal localiza, diario momentum | Semanal con línea de tendencia; diario intermedio | Dos capas: sesgo de dirección en semanal y diario (los dos mentores coinciden en que manda el marco alto); 4h solo para la entrada. Hay que fijar a mano la regla cuando el mensual contradice al diario. |
| 3 | Qué es una zona | Rango de acumulación con salida fuerte | Cuerpo de vela y nivel que causó la ruptura; la mecha no cuenta | Zonas en 120 y 240 para el segundo golpe | Definir una sola regla escrita por cuerpo con salida fuerte, y probarla contra la de mecha. Se puede programar. |
| 4 | Marcos de las zonas | 4h, 1h, 30m | 1h mínimo; 15m solo refina | 120 y 240 | Mínimo 1h para zonas; 30m solo para entrada. Coinciden Polanco y Erixon salvo el 30m. |
| 5 | Rompimiento | Cierre sobre EMA 9 en 15m o 30m | Cuerpo, mismo marco, más test | Segundo golpe | Combinar: cierre con cuerpo en el marco de la zona y test. Probar con y sin EMA 9. |
| 6 | Zonas tocadas | Cero o un toque | Dos tests máximo | Segundo golpe es la entrada | Contar toques y probar 1, 2 y 3 en backtest; es el dato que más rápido se mide. |
| 7 | Stop | 25 a 70 puntos, 6 velas de 5m más 3 puntos | Bajo la estructura sin tope | En dólares con barras de volumen | Mantener el tope de 25 a 70 como regla de riesgo del IPS hasta probar otro. Una estructura que pide más de 70, no se opera (ya es regla de Polanco). Falta ver qué dice el IPS. |
| 8 | Break even | EMA 9 y no se quita | Por múltiplos (1 a 1, 2 a 1) | 2 a 1; nunca en balance | Probar por múltiplos contra EMA 9. Es de las más fáciles de medir. |
| 9 | Objetivos | 70 a 100 puntos; scalper 25 y 25 | Estructura visible; scalping 25 por 25 | 100 a 1000 puntos, varios días | Mantener 70 a 100 y 25 y 25 (Erixon también usa 25 por 25). El swing de varios días queda fuera hasta que DAVID lo pida. |
| 10 | Noticias | No operar de 10 min antes a 15 a 30 después | No dice ventana; día de Nvidia solo scalping | Operar la reacción o esperar | Mantener la ventana de Polanco: es la más prudente. |
| 11 | Contratendencia | Solo a favor del sesgo | Retrocesos contra la mensual con trailing y objetivo corto | Pequeña en curso 1; endurecido en imbalance | Solo a favor mientras no haya backtest. La contratendencia pide regla escrita aparte. |
| 12 | Filtro de recorrido | No tiene | 300 puntos del día y pasa a scalping | No tiene | Agregarlo como filtro probable, pero hay que fijar el punto de partida (cierre de Londres o apertura de NY). Medible con datos. |
| 13 | Horarios | Base antes de 6:30 am PT; sin límite fijo | Intradía y swing por precio; scalping desde 9:35 ET | Hipótesis al cierre de NY; revisión a las 8 am NY | Mantener la base de 6:30 am PT y agregar el límite de scalping después de que se confirme la hora final. |
| 15 | Filtro de la vela semanal (nuevo, Yose 2.0 módulos 3 y 4) | No tiene | Mensual manda, semanal localiza | Zona de 120 dentro de semana roja falla más, salvo viernes; cuidado con comprar martes a jueves de semana bajista | Probar en backtest como filtro opcional: ya hay datos de velas semanales. No se aplica hasta probarlo. |
| 14 | Sumar a la posición | Decide DAVID | Solo a favor; la regla del stop es de CFD | Tamaño según semanal y diario | Fuera de lo que se propone. Decide DAVID. |

## 16. Curso de Fabricio (bootcamp "MarketLogic", 5 videos, 15,8 horas): solo lo que aporta

Fuente: `Curso Fabricio/*.txt` (transcripción automática en español, con horas). Es un método de rangos con "descuento", enseñado casi todo en oro y forex. El video "Backtesting" no es de backtesting: es un webinar semanal. No hay un método de backtest en ningún video del curso. Los gráficos no se ven. Las horas las da en hora de Perú (igual a la del este de EE. UU. en invierno; California es 3 horas menos). Fabricio opera 3 trades al mes con riesgo de 5 a 10 % y swings de 800 a 1.200 puntos: eso no se adopta. Según el filtro de DAVID, aquí van solo los aportes nuevos y medibles; lo repetido de Polanco, Erixon y Yose y lo de forex u oro quedó fuera.

**Capa A: técnico y entradas**
1. **Descuento 0.5, 0.7 y 1.0 sobre el rango vigente.** El 0.7 es el descuento óptimo para entrar; el 0.5 es equilibrio. Un máximo o mínimo cuenta como bueno solo si después del impulso hay un retroceso de al menos 70 %; sin ese retroceso la ruptura de estructura es falsa y el precio vuelve a buscar el descuento. Ningún mentor mide la entrada como porcentaje del retroceso. Medible en velas de NQ. [D1]
2. **Qué swing ancla el rango:** el retroceso más profundo antes de romper, no los picos intermedios. [D1, D2]
3. **Gancho:** la última vela de oferta o demanda opuesta al impulso. Es el apoyo del nuevo rango; mientras no se rompa, la dirección sigue. No se opera por sí solo. Es una definición de zona distinta de las de los tres mentores (choque 3). Hay que escribir "última vela opuesta" con una regla exacta. [D1, D3]
4. **Zona original:** la zona donde nace la negociación que cambió el movimiento, no el pico. Mientras no se rompa (cotizar por encima y quedarse), no hay cambio de tendencia. Romper un máximo o mínimo dentro de una zona de oferta no cambia la estructura. [D3]
5. **Toques de zona (choque 6):** el día 2 dice dos tests como máximo (como Erixon); el día 3 dice que no hay límite mientras la zona no se rompa, y luego que a la cuarta lo probable es que rompa. Es un dato más para la prueba: contar toques 1, 2, 3 y 4 o más en NQ. [D2, D3]
6. **Filtro del pinbar:** la mecha debe medir al menos 1,5 veces el cuerpo. Programable. [D2]
7. **Patrones con efectividad declarada:** pinbar, tweezer, envolvente y harami "un poco más del 75 %"; los otros cuatro los descarta por ser 50 y 50. Es un dato suyo sin backtest. Zona de cada patrón: pinbar con cuerpo y mecha; tweezer con las dos velas; envolvente con la vela previa; harami solo el harami. Choca con Erixon (la mecha no cuenta, choque 3). [D2]
8. **Niveles redondos de 1.000 en 1.000 con subniveles en 200, 500 y 800** (en NQ, por ejemplo 19.000, 19.200, 19.500, 19.800, 20.000). Se trazan en diario o semanal. Regla del cierre: cierre diario sobre el nivel va al siguiente; cierre debajo baja al siguiente. Los niveles del ejemplo son de otra época de precio: se recalculan. Choca con el rompimiento de Polanco y Erixon (choque 5). [D3]
9. **Objetivo más cercano primero:** si hay un objetivo a 72 puntos y otro a 140, el mercado va primero al de 72. Los máximos y mínimos de Asia y los "malos" de Londres son los objetivos del día en NY. Ayuda a fijar el TP (choque 9). [D4]
10. **Ventanas de entrada en hora de California** (restando 3 horas a la hora de Perú): Nueva York 6:40 a 7:10, 7:40 a 8:10 y 9:40 a 10:00; Londres 0:30 a 2:00 (no opera después de las 3:00); Asia, un solo trade entre las 18:00 y las 20:30. Un máximo o mínimo "bueno" es el que se forma dentro de ventana; el "malo" se forma fuera y es un objetivo que el mercado toma tarde o temprano. Todo lo anterior a las 9:40 de Perú cuenta como malo. Hay una ventana de unas 3 horas que no se entiende y una variante de 13:10 dudosa. La ventana de 10:40 a 11:10 (7:40 a 8:10 en California) coincide con la que citó un alumno en el webinar. Choca con la base de Polanco antes de las 6:30 y con el límite de horarios (choque 13). [D4, webinar]

**Capa B: visión del mercado**
11. **Divergencia entre índices (Nasdaq contra Dow):** cuando un índice marca un extremo y el otro no, el sobreextendido corrige y se alinea. El extremo con esfuerzo del que se pasó queda como apoyo y se compra desde ahí con el 70 % del tramo siguiente. Un índice "con deuda" (retroceso al 70 % pendiente) vuelve a buscarla. Se mide con datos de NQ y YM. No está en la tabla de choques: sería un filtro opcional nuevo. [D2]
12. **Cuadro macro para swing (niveles de la época del curso, hay que revisarlos con los valores de hoy):** VIX 12, 15, 18, 20, 22 y 25; bono a 10 años 3.80, 4.20, 4.50, 4.80 y 5.00; put/call (números con duda de audio). Dice que el bono anticipa al dólar y este a los índices. Sin regla probada. [D3]
13. **Anatomía del mes y la semana** (todo con "60 a 70 %" dicho a ojo, sin tabla): la primera semana del mes crea el extremo del mes; el lunes crea un máximo o mínimo que el martes barre; el pico o valle de la semana cae miércoles o jueves; los extremos de lunes y viernes son imanes; si el domingo abre bajista, el mercado tiende a tomar esos mínimos en la semana. Sin números exactos en los bordes (se contradice entre martes y miércoles). Medible con velas diarias de NQ. Relacionado con el filtro de la vela semanal (choque 15) y con los días de Yose. [D1, D4]
14. **No vender el alto de Asia en plena Asia;** es objetivo, no invalidación. Los máximos y mínimos de Asia bien cerrados se repiten al día siguiente (visto en EURUSD, no en NQ). [D2]
15. **Gap:** no se opera para llenarlo; se opera la reacción. [D3]
16. **Ciclo:** en movimiento expansivo no se vende, en recesivo no se compra. Repite a Polanco y Erixon.

**Lo que pide una prueba con datos (Hokma lo puede hacer con velas de NQ, no depende de la palabra del instructor):** el descuento al 70 % como entrada (1); toques de zona 1, 2, 3 y 4 o más (5); mecha contra cuerpo y el filtro de 1,5 veces (6 y 7); niveles redondos y regla del cierre diario (8); objetivo más cercano primero (9); ventanas de entrada contra horas fuera de ventana (10); divergencia NQ contra YM (11); día de la semana y bloque del mes (13). Ninguno está probado.

**Fuera:** riesgo de 5 a 10 %, swings de 800 a 1.200 puntos, ventanas de ICT, el calendario mensual confuso, el rally navideño, ideas de acciones y todo lo de divisas, oro y petróleo.

## 17. Estado

- Agente: `Grupo NY` (`.claude/agents/grupo-ny.md`) lee este documento completo (secciones 1 a 15) y entrega las reglas de los tres mentores etiquetadas por mentor, con la capa B (visión del mercado) separada de la capa A (técnico y entradas). Conectado el 2026-12-11; aún no se ha corrido con las reglas nuevas.
- Rutina: id 8, 6:00 am PT, creada y apagada. DAVID la enciende.
- Estrategia en pandas (Creator): escrita y probada con la prueba técnica, no creada todavía. Faltan: objetivo, contratos y nombre. Su stop actual (6 velas de 5m, 1 punto de margen) no coincide con el de este texto (3 puntos).
- Mentores incorporados: Polanco (1 a 9), Erixon live (10 y 11), Yose curso 1 (12), Yose 2.0 módulos 1 y 2 (13) y Erixon Mentoría Leader 2.0 (14). Yose 2.0 módulos 1 a 4 completos (sección 13, ya incluida). Curso de Fabricio (sección 16, solo aportes). Los choques siguen sin resolver (sección 15).
- Nada de esto está aprobado ni probado en rendimiento.
