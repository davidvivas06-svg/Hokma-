# Curso de Gregory (Dow Jones / US30): aportes para la visión macro de NQ

Fuente: 6 videos (17 h, grabados en 2024, en español) y la presentación "Semana completa US30" (120 diapositivas, solo texto). Transcripciones con hora en esta carpeta: `clase-1.txt` a `clase-6.txt` y `presentacion-semana-completa-us30.txt`. Audio automático con errores; los gráficos no se ven. Es un curso del Dow Jones. Se guarda aparte de `Estrategia Polanco.md` y no entra al reporte diario.

## Respuesta a la pregunta de DAVID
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

## Valoración
Para la capa macro aporta poco que sea nuevo y medible. Lo más útil es el marco de las cuatro fases y el tablero intermercado. Ninguna regla del curso está probada. Nada de esto se añade al reporte diario sin que DAVID lo decida.
