# Curso de Gregory (Dow Jones / US30): aportes para la visión macro de NQ

Fuente: 6 videos (17 h, grabados en 2024, en español) y la presentación "Semana completa US30" (120 diapositivas, solo texto). Transcripciones con hora en esta carpeta: `clase-1.txt` a `clase-6.txt` y `presentacion-semana-completa-us30.txt`. Audio automático con errores; los gráficos no se ven. Es un curso del Dow Jones. Se guarda aparte de `Estrategia Polanco.md` y no entra al reporte diario.

Actualización 12-dic-2026: se añadió la clase 7, una masterclass en vivo de Discord del 26-nov-2026 (`clase-7-discord.txt`, 2 h, "El rebote trampa"). Sus aportes están en la sección "Clase 7" al final. Esa clase sí nombra XLP y un cíclico (ver abajo).

## Respuesta a la pregunta de DAVID
**En las clases 1 a 6 y la presentación, XLY y XLP no aparecen.** La clase 7 sí usa la rotación defensivo contra cíclico, con XLP como defensivo (detalle en la sección "Clase 7").
(Texto original de las clases 1 a 6:)
**XLY y XLP no aparecen en ninguna parte del curso** (ni en los 6 videos ni en la presentación). Tampoco otros ETFs sectoriales (XLK, XLF), consumo discrecional o básico, curva de tasas ni petróleo como indicador. Su "indicador de consumo" es el sentimiento del consumidor (Michigan y Conference Board). Los XLY y XLP del reporte diario vienen de otra fuente.

## Lo que sí aporta a la capa B (quién manda y hacia dónde va el dinero)

1. **Las cuatro fases de la inflación y la Fed** (clases 1 y 2): cambia cómo se lee cada dato.
   - Fase 1: la inflación empieza a subir poco a poco, bueno es bueno.
   - Fases 2 y 3: la inflación sube fuerte y la Fed sube tasas 0,50 a 0,75; bueno es malo (empleo, PMI, PIB o confianza buenos pesan en contra porque la Fed quiere enfriar).
   - Fase 4: la inflación baja y la curva se achata, las tasas en pausa; vuelve bueno es bueno y el mercado mira el crecimiento más que el IPC. Es la más difícil de leer.
   - Se identifica mirando la curva de inflación (subiendo suave, subiendo fuerte, o bajando y plana). No da umbrales. La dirección importa más que el nivel.
2. **Qué datos vigilar:** PCE, IPC, PIB, confianza del consumidor, empleo (NFP, ADP, peticiones de desempleo, salarios) y la conferencia de Powell. La reacción depende de cuánto se aleja el dato del anterior y de la previsión. Powell pesa más que el dato aislado. El empleo es el último en caer en una recesión. Recesión = dos trimestres seguidos de PIB negativo (se confirma tarde); señales adelantadas: despidos, caída de la confianza y del consumo.
3. **Tablero intermercado** (clases 3, 5 y 6): DAX (GER40), Russell, dólar (DXY), bonos, oro, VIX, Nasdaq y S&P. Dice que el DAX y el Russell muchas veces se mueven antes que el Dow, que "demora y espera a todos". Ejemplo de compra: bonos, VIX y oro cayendo, DAX y Russell subiendo, más un IPC menor al esperado. No da umbrales numéricos.
4. **Rendimiento del bono a 10 años** (clase 6, con duda de audio): si el rendimiento sube con fuerza, las acciones caen porque el dinero huye a renta fija. Un día citó 4,51 % y dijo que si supera de nuevo 4,68 % "sería un problema". Es de 2024: el nivel se revisa con el dato de hoy.
5. **Señal de venta con tres condiciones juntas** (clase 3): miedo (VIX) subiendo, consumidor deteriorándose y tasas más fuertes.
6. **Fear & Greed de CNN**: solo sirve en los extremos. Miedo extremo (0 a 24) no es para vender; codicia extrema (75 a 100) no es para comprar. Matiz nuevo: si el mercado sube fuerte y el índice sigue en miedo, o la subida no es real o apenas empieza una subida más grande. Octubre de 2022 marcó 3, con el Dow en 28.500.
7. **VIX:** no agarrar el pico; entrar cuando empieza a subir o a caer. El VIX abre su vela de 1 hora 10 minutos después que el índice. Los gaps del VIX tienden a rellenarse. Dice que es inverso al Dow "casi 90 %", no siempre.
8. **Dólar (DXY):** inverso a los índices, más en crisis y con tasas subiendo. Reacciona a cuándo recortará la Fed. La correlación de "68 %" que cita la sacó de una IA: no se usa.
9. **Liquidez de la Fed:** inyectar dinero ayuda al inicio; con la inflación sin bajar puede acabar en estanflación.
10. **Amplitud del mercado (Value Line Geometric Index):** mide la salud de la bolsa porque promedia muchas acciones por igual. Mientras se mantenga en la zona baja de 2022, lo probable es corrección. Sin número. Es el único indicador de amplitud del curso.
11. **Crédito del consumidor:** alerta de que las tarjetas no se pagan; hay que vigilar el sistema financiero. Sin dato.
12. **Estacionalidad del Dow:** noviembre a abril rinde más que mayo a octubre; sube en noviembre y diciembre y en marzo y abril, baja en abril y mayo. Es del Dow: no sabemos si vale para NQ.

## Técnico, solo de consulta (no entra al reporte)
- **Antes de la apertura:** los 30 minutos previos a las 9:30 de Nueva York suelen hacer lo contrario de lo que hará la apertura. Londres arma un precio caro y lo liquida justo antes. Sin cifra exacta.
- **Mechas y gaps de 1 hora:** se llenan al 50 % o completas. En el Dow miden entre 0,32 % y 0,42 %.
- **Perfil de volumen** para ver dónde hubo más negociación. Sin regla.
- **Riesgo en swing:** 1 o 2 % total, repartido en dos entradas, sin martingala.

## Qué se puede medir con datos de Hokma
- Correlación de NQ con el VIX, el DXY, el rendimiento del bono a 10 años y el DAX, para ver si lo que dice Gregory se cumple en nuestros datos.
- Estacionalidad de NQ (noviembre a abril contra mayo a octubre).
- Si el DAX y el Russell anticipan a NQ en velas de 1 hora.
- Con `economic_calendar`: el resultado contra consenso del IPC, el PCE, el empleo, las peticiones, el PIB y la confianza del consumidor.
No se puede medir gratis ni es fiable: Fear & Greed de CNN y el Value Line.

## Lo que no se usa
- Casi todos los números son de 2024 (tasas 5,5 %, inflación 3 a 3,7 %, Dow cerca de 40.000). Sirven para entender cómo piensa, no como umbrales de hoy.
- Todo es del Dow: la estacionalidad, los niveles y las mechas deben probarse en NQ antes de usarse.
- Se deja fuera: historia del Dow, burbujas, cisne negro, Wyckoff, brókeres y fondeo, psicología, ventas del curso y anécdotas.

## Clase 7 (masterclass del 26-nov-2026): solo lo nuevo
Fuente: `clase-7-discord.txt`. Es de Gregory, con datos suyos que no verifiqué. Audio automático con errores ("XLI" casi seguro es XLY, "XLS" es XLV, "0,6 puntos básicos" son 0,6 puntos porcentuales).

1. **Rotación defensivo contra cíclico.** Dice que el dinero huye a lo seguro cuando entra en salud (XLV) y consumo básico (XLP) y sale de cíclicos y tecnología. Ese día el Dow subió y el Nasdaq bajó 1,48 % (el Dow pesa más defensivo y "value"; la tecnología es "growth" y sufre con tasas altas). Sin umbral. Medible: razón XLY/XLP y XLV contra NQ.
2. **Bono de 2 años contra tasa de la Fed.** El bono a 2 años se adelanta a la Fed. Con el 2 años en 4,6 % y la Fed en 4,0 %, el bono está 0,6 puntos por encima: "aún tiene para subir", no hay recorte a la vista. Cuanto más se aleja el 2 años por encima de la tasa, más subidas espera el mercado. El 10 años solo sirve para hipotecas. Medible: spread 2 años menos tasa Fed con `data_macro`.
3. **El mercado cambia a qué noticia es sensible.** Hay épocas en que una noticia mueve fuerte y otras en que no. Hay que reconocer cuál pesa ahora. En ciclo de subida de tasas "bueno es malo": el 24-nov la confianza del consumidor (Conference Board) subió a 103,3 (antes menos de 100; la regla suya es sobre 100 es bueno, y Michigan sobre 50) y el S&P cayó 0,50 % y el Nasdaq 1,48 %. Medible: reacción de NQ a cada dato contra sorpresa, en ventanas móviles.
4. **Reacción al dato duro (PCE subyacente 3,3 % contra 3,2 % esperado, 25-nov):** el precio cae con fuerza, sube con fuerza y llena la mecha; el piso del día estaba marcado antes de la apertura en el put wall (7.000 en el S&P). Dice que se ganó cerca de 300 a 350 puntos en NQ. Encaja con la nota fija "el Nasdaq manipula las zonas".
5. **Tablero de seis luces, la mayoría manda.** Para decidir hay que ver que casi todo rime antes de "apretar el gatillo":
   - Precio e índice contra sus medias de 50, 100 y 200 días, y si el líder sigue en tendencia (rojo: debajo de las tres).
   - Amplitud con peso igual (ese día 370 acciones subiendo y 128 bajando: verde, a confirmar).
   - Defensivo (el dinero huye a lo seguro).
   - Bonos y curva (10 años de 5,15 % a 4,86 % mientras la Fed sube: señal de estrés, aún no rojo).
   - Macro (ISM 55,5 con inflación 3,3 %: ámbar, la inflación no deja a la Fed recortar).
   - Apalancamiento (deuda de margen: 1,5 billones en junio, solo 3,6 % bajo el récord: rojo hasta que se desarme).
   - Gatillo aparte: SOX (semiconductores) por debajo de 10.500. Si recupera 10.500, vuelve la tendencia alcista.
   Ese día: tres rojas, dos ámbar, una verde, más el gatillo del SOX activado. La parte medible con Hokma es precio contra medias, amplitud si hay datos, defensivo, curva y SOX.
6. **El líder se rompe antes.** Dice que antes de cada techo se rompió el líder del ciclo: Nasdaq en marzo de 2000, bancos en julio de 2007 (3 meses antes), ARK en 2021 (2 meses antes) y los chips el 6-oct-2026 (4 meses antes de este tramo). Lo ligado: la deuda de margen también hizo techo antes del índice (4 meses en 2026, 2 en 2021, 3 en 2007). La caída no se confirma hasta que el margen se desarma.
7. **La buena noticia deja de empujar.** Ejemplo: Nvidia subió 31,5 % con el regreso de su CEO y luego perdió 5,9 % y 3,9 % en dos días. Su lectura: cuando la noticia buena ya no empuja, alguien vende en la fuerza.
8. **Base histórica de rebotes violentos** (según él, comprobable con datos de NQ): el lunes 23-nov fue el mejor día del S&P desde abril de 2025 (+4,73 %). De 9 rebotes así, 6 marcaron piso y 3 terminaron bajistas (2001, 2008, 2020). En ninguno de los 9 la Fed estaba subiendo tasas en los meses siguientes; 2026 sería el primero. Desde 1974 solo 6 de 27 correcciones llegaron a menos 20 %. Casi 48 % de los mejores días ocurren en mercados bajistas. Lectura: un rebote violento no dice la dirección, dice que el mercado está nervioso. Medible: rendimiento de NQ a 1, 5 y 20 días tras sus mejores días.
9. **Posicionamiento que obliga (opciones):** el "put wall" es el precio con más seguros contra caídas; los dealers recompran coberturas cerca de ese precio y frenan la caída. En gamma negativa, si se perfora con fuerza, las coberturas aceleran la caída. Se ve antes de que el precio llegue. Sin datos de opciones por strike en Hokma esto no se mide hoy.
10. **Alarma de crecimiento con el CLI del G7** (indicador adelantado de la OCDE, sale cerca del día 9 de cada mes): si el CLI del G7 se rompe a la baja con la inflación alta, es la señal de entrada a mercado bajista y estanflación. Dice que aún no se activa. Pendiente de ver si `data_macro` trae este dato.
11. **Riesgo:** en volatilidad alta, los stops chicos (3 puntos) mueren ("los que quieren ser snipers"). Va en la línea de la regla de DAVID del stop por estructura. Una de cada cuatro dólares operados en ETF apalancados es récord: los movimientos son más fuertes.
12. **Fechas que dijo importantes (ya pasadas o por venir):** 30-nov fin del rebalanceo de pensiones, 4-dic empleo, 9-dic reunión de la Fed y CLI, 18-dic vencimiento de opciones trimestral (el último del año, por venir).

No se usa de esta clase: los niveles del S&P (7.000, 7.300, 7.350, 7.474, 6.200) son del 26-nov y ya no valen, la historia de los años 80, la tokenización, el peso de la IA en el PIB (12,4 % de ganancias contra 7,3 % de promedio; sirve de contexto, no de regla), el manual de ventas del Discord y anécdotas.

## Valoración
La clase 7 es la más útil del curso: es de hoy, trae un tablero con estructura y varias reglas medibles (puntos 1, 2, 3, 5, 8). Ninguna está probada en NQ y Hokma ya probó otras reglas del curso sin ventaja sobre la base. Probarlas antes de añadir nada al reporte.

Valoración de las clases 1 a 6:
Para la capa macro aporta poco que sea nuevo y medible. Lo más útil es el marco de las cuatro fases y el tablero intermercado. Ninguna regla del curso está probada. Nada de esto se añade al reporte diario sin que DAVID lo decida.
