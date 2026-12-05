---
lang: es
---

# Texto de la voz · Edgefolio, vídeo de producto (161,3 s)

29-11-2026. Vídeo de producto entre técnico y comercial: primero el problema (la primera frase), luego
lo que hace la tienda según la guía de usuario (`docs/FLUJO_USUARIO.md`) y lo que aporta cada cosa, y al
final lo que te llevas, que dice lo mismo que el titular que se ve. **Nada de rentabilidades ni consejos de
inversión**: la voz habla de lo que la herramienta deja hacer (buscar, comparar, ver cómo decide, comprar,
instalar) y recuerda el aviso de riesgo; las cifras de la pantalla son backtests del catálogo de la tienda.

Grabado de `tuisku_strategy_store` `_ztool_dev` **060be4ac** (núcleo 0.35.0) en `http://127.0.0.1:5206`,
con datos nuevos, la cuenta de prueba `usuario@pruebas.test` ya dentro, el PayPal de prueba
(`PAYPAL_MODE=fake`: «Pagar» va directo a Gracias) y la IA falsa del núcleo. Chromium sin ventana,
1366 × 768. Vídeo mudo: `video/edgefolio_060be4ac_producto_escritorio.mp4`.

Cada escena dura lo que su frase (palabras ÷ 2,9 s + un respiro) o lo que tarda lo que se hace en ella,
lo que sea más. Los segundos son los del vídeo mudo; la voz va a 1,1 (Gabriel Blanco, `eleven_v4`). En
cada escena se comprobó con Playwright que lo que nombra la voz estaba a la vista (`video/edgefolio_producto.tiempos.json`,
`checks`): todo estaba.

| Segundos | Lo que se dice | Lo que se ve |
|---|---|---|
| 0,0 – 6,8 | Una estrategia de TradingView suele venderse como una caja negra; Edgefolio te la abre antes de pagar. | Lite: el titular «Estrategias para TradingView» y «Elige un mercado, mira la curva y descarga el Pine Script.» |
| 6,8 – 13,6 | Busca una empresa, una cripto o un indicador, o tira de las pestañas: Destacadas, Acciones, Cripto, Gratis. | Escribe «NVDA» en el buscador; debajo, las pestañas Destacadas, Tasa de acierto, Acciones, Cripto y Gratis |
| 13,6 – 21,4 | Sin esconder el riesgo: el aviso dice entre cuántas probadas se eligieron y que el pasado no garantiza el futuro. | El aviso «Riesgo de sobreajuste»: «Estas 94 estrategias se eligieron entre 1531 probadas…» |
| 21,4 – 28,9 | ¿Prefieres un lote? Hay packs, como Inicio en cripto o Pareja Amazon, y puedes armar el tuyo con cinco. | Los packs: «Top 5 por beneficio», «Inicio en cripto», «Pareja Amazon» y «Arma tu pack» |
| 28,9 – 36,4 | En ocho idiomas, del inglés al chino o al árabe, y con el precio aproximado en tu moneda. | Abre el menú del idioma: ocho idiomas (English, 中文, العربية…); los precios, «≈ … €» |
| 36,4 – 43,1 | Cada tarjeta enseña su backtest: la curva, la tasa de acierto y cuántas operaciones hizo. | Baja a las dos tarjetas de NVDA: la curva del backtest, la tasa de acierto y las operaciones |
| 43,1 – 50,9 | Una letra, de la A a la D, dice cuánta prueba hay detrás, y el corazón la guarda en favoritas. | La nota (la letra C) de la primera y su corazón, «Favoritas», que se marca |
| 50,9 – 62,6 | Compara hasta tres, una junto a otra: lo mejor de cada fila sale en verde, y cada una se quita con su aspa. | Marca «Comparar» en las dos y abre «Comparar estrategias»: el mejor valor de cada fila, en verde; las quita con su × |
| 62,6 – 73,0 | La ficha técnica lo reúne todo: su precio, la nota, los gráficos y catorce resultados del backtest, de la pérdida máxima a los meses de entrenamiento. | Pulsa «Ficha técnica»: el precio, «Añadir al carrito», la nota del backtest, los gráficos y los 14 resultados, de «Pérdida máxima» a «Entrenamiento (meses)» |
| 73,0 – 82,0 | Lee qué mide su indicador y las primeras líneas, y llévatelo en Pine Script, Markdown para IA, Python o JavaScript. | Más abajo, «Sobre el indicador», el principio del script y los formatos: Pine Script, Markdown para IA, Python y JavaScript |
| 82,0 – 88,6 | Y lo que casi nadie enseña: Cómo decide, su árbol de decisión, pregunta a pregunta. | Arriba, la pestaña «Cómo decide»: los tres pasos y el árbol de decisión |
| 88,6 – 95,2 | Mueve un valor y sigue el camino, caja a caja, hasta la puntuación que da. | Arrastra el primer deslizador de «Valores de los indicadores»: el camino del árbol cambia |
| 95,2 – 98,9 | ¿Te convence? Añádela al carrito y mira otras. | Arriba, pulsa «Añadir al carrito»: pasa a «En el carrito» |
| 98,9 – 106,3 | ¿Ya operas? En Pro acotas con filtros que traen su histograma: precio, símbolo, temporalidad, indicadores… | Pulsa «Pro»: el panel de filtros con sus histogramas (Precio, Símbolo, Temporalidad, Indicadores) y la franja del carrito |
| 106,3 – 116,7 | ¿Quieres probar antes? Con Solo gratis quedan diez, y te llegan por correo sin pagar nada. | Enciende «Solo GRATIS»: «10 estrategias mostradas»; lo apaga y, callada la voz, añade dos más al carrito |
| 116,7 – 126,2 | Cuantas más llevas, más descuento por volumen: con tres, ya es el quince por ciento, y ves el total en euros y en dólares. | Sube a la franja del carrito: «Carrito · 3», «15 % de descuento por volumen», el total en euros y «Pagas … US$ con PayPal» |
| 126,2 – 133,7 | Pulsa Pagar y paga con PayPal: la tienda nunca ve tu tarjeta, y el recibo te llega por correo. | La fila de confianza, «PayPal: nunca vemos tu tarjeta» y «Recibo por correo»; pulsa «Pagar» (el PayPal de prueba lleva directo a Gracias) |
| 133,7 – 138,8 | Listo: un tutorial te guía, paso a paso, para cargarla en TradingView. | Gracias: el tutorial «Cómo instalarla en TradingView», pasos 1 y 2 |
| 138,8 – 145,2 | Ahí tienes el script y un zip con los demás formatos; cada enlace vale siete días. | Cierra el tutorial: Gracias, con «.pine» y «.zip» de cada una y «Cada enlace vale 7 días y hasta 10 descargas» |
| 145,2 – 152,9 | Todo queda en Mis estrategias, con tus favoritas y sus avisos: versión nueva, bajada de precio o un pack. | Pulsa «Ir a Mis estrategias»: lo comprado y, abajo, la favorita con sus avisos «Versión nueva», «Bajada de precio» y «En un pack» |
| 152,9 – 161,3 | Edgefolio: elige un mercado, mira la curva y cómo decide, y descarga el Pine Script. | Pulsa «Lite»: otra vez la tienda, «Estrategias para TradingView · Elige un mercado, mira la curva y descarga el Pine Script.» |

Pronunciación (la aplica `voz_edgefolio.py` a la voz; los subtítulos van con la escritura normal):
IA = «inteligencia artificial», Pine Script = «páin script», Python = «páiton», JavaScript =
«yavascript», Markdown = «markdáun», «de la A a la D» = «de la a a la de».

Revisado con la lista de `pruebas/PAUTA_VIDEO.md` §4: cada frase en su escena y sobre lo que se ve; las
listas son las de la imagen (pestañas, packs, idiomas, filtros, formatos, avisos); ninguna palabra fuerte
se repite de una frase a la siguiente (P13 decía «sigue mirando» detrás de «sigue el camino»: ahora «mira
otras»); ninguna frase pasa de 2,9 palabras por segundo de su escena; la última casa con el titular final.
Los formatos (Pine Script, Markdown para IA, Python, JavaScript) son los que da la tienda, no una lista
abierta: no acaban en «o lo que pida el cliente».
