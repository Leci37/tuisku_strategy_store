# Guía de uso de Edgefolio

**Edgefolio** es una tienda de estrategias para TradingView: cada una es un script de Pine Script con su
backtest. En la tienda puedes filtrarlas, ver su curva, ver cómo decide cada una y descargar el script.

- **Dónde:** [https://edgefolio.tuisku.ai](https://edgefolio.tuisku.ai)
- **Sin cuenta** puedes mirarlo todo, comprar y pedir las gratis. La cuenta sirve para tener tus compras
  juntas en **Mis estrategias** y guardar favoritas. Es la misma cuenta en todas las herramientas de tuisku.
- **Se paga con PayPal, en dólares (USD).** La tienda nunca ve tu tarjeta.
- **Ocho idiomas:** español, inglés, portugués, francés, alemán, chino, hindi y árabe.

> **Antes de comprar.** Las cifras de cada estrategia son backtests de TradingView sobre precios pasados.
> Una estrategia ajustada al pasado puede rendir peor con datos nuevos: los resultados pasados no garantizan
> los futuros. La propia tienda lo recuerda en el aviso «Riesgo de sobreajuste».

---

## 1. Mirar las estrategias

Arriba a la izquierda eliges cómo ver la tienda: **Lite** (tarjetas, para empezar) o **Pro** (filtros y
tabla). La tienda recuerda la elección.

La primera vez se abre un **recorrido de tres pasos** («Elige un mercado», «Lee la curva» y «Compra y cárgala
en TradingView»). Lo cierras con la ×, con **Esc** o con **Empezar**, y lo vuelves a ver con **? Ver tutorial**.

![El recorrido de bienvenida, paso 1 de 3](img/edgefolio_tour.png)

### Lite

![Lite al llegar: la cinta, el buscador, las pestañas, el aviso de sobreajuste, los packs y las primeras tarjetas](img/edgefolio_es_lite.png)

- **El buscador** encuentra por empresa, cripto, indicador o clave mientras escribes («eth» encuentra las
  cripto contra TetherUS).
- **Las pestañas:** Destacadas, Tasa de acierto, Acciones, Cripto y Gratis (y Novedades cuando hay
  estrategias de los últimos 30 días).
- **Cada tarjeta** enseña la curva del backtest y sus cifras. El **?** de cada cifra explica qué es.
  - La **nota A–D** dice cuánta prueba respalda el backtest, según sus operaciones cerradas: A desde 100, B
    desde 50, C desde 25 y D por debajo. Con pocas operaciones, más riesgo de sobreajuste.
  - Un clic en el ticker o en la curva abre su **ficha** (apartado 2).
  - **♡** la guarda en favoritas; **Comparar** la pone en la tabla comparativa (hasta 3).
  - **Comprar** la lleva al carrito; en una gratis, **Descargar** (apartado 5).
- **Ver más** trae las 24 siguientes.

### Pro

![Pro con el desplegable Símbolo abierto y la tasa de acierto desde el 60 %](img/edgefolio_es_pro_filters.png)

- **El panel de filtros:** «Solo GRATIS», 16 rangos (beneficio neto, precio, operaciones, tasa de acierto,
  factor de beneficio…) con su histograma, y 5 desplegables (símbolo, temporalidad, indicador, índice y fecha
  de publicación). Los rangos se mueven con las asas o escribiendo el mínimo y el máximo (Intro para aplicar).
- **Ordenar** por beneficio neto, tasa de acierto, precio u operaciones cerradas, de mayor a menor.
- **Tres vistas:** Filas, Tarjetas y Tabla. En la Tabla, un clic en una fila la despliega con sus gráficos, la
  explicación del indicador y los botones **Abrir en TradingView**, **Ficha técnica** y **Cómo decide**.
- Cada filtro activo sale como una etiqueta con su ×; **Borrar filtros** (o **Restablecer filtros**) los quita
  todos.

### Comparar

Marca hasta tres estrategias con **Comparar** (en las tarjetas de Lite o en la Tabla de Pro) y pulsa la
píldora **Comparar · N**. El mejor valor de cada fila sale en verde (en el precio, el más bajo).

![Tres estrategias comparadas, con el mejor valor de cada fila en verde](img/edgefolio_compare.png)

---

## 2. La ficha de una estrategia y «Cómo decide»

![La ficha de una estrategia: cabecera, compra, backtest, gráficos y resultados](img/edgefolio_strategy.png)

En la ficha (`/s/…`) tienes:

- el precio y **Añadir al carrito** (o **Descargar**, si es gratis);
- **Abrir en TradingView**, la página del símbolo;
- la **temporalidad** que hay que poner en TradingView («En TradingView, pon el gráfico en la temporalidad
  1D.»): la estrategia se entrenó en ese intervalo;
- el backtest con su nota, las **versiones**, los dos gráficos y los 14 resultados;
- **Sobre el indicador:** qué mide y un enlace a su página de TradingView;
- una **vista previa** del script (cortada) y los **formatos** que recibes: .pine (para TradingView), .md (las
  reglas en palabras), .py y .js (en beta).

La pestaña **Cómo decide** enseña su árbol de decisión paso a paso: cada caja hace una pregunta sobre un
indicador del gráfico; si la respuesta es Sí, el camino sube; si es No, baja; y acaba en una puntuación de −1 a
+1. Tarda unos segundos en cargar.

![Cómo decide en un móvil: los tres pasos que lo explican y el resultado del árbol](img/edgefolio_phone_tree.png)

---

## 3. Comprar

### El carrito

En Lite, el carrito flota abajo en cuanto añades algo; en Pro es la franja de encima de la lista. Guarda lo
que añades aunque cierres la página (en este navegador).

![La franja de Pro con un pack, dos estrategias y un código: la escalera de descuentos](img/edgefolio_es_strip.png)

- **Precio aproximado en tu moneda:** con un idioma de otra moneda, los precios salen redondeados y con «≈»
  («≈ 67 €»), y el carrito dice lo que pagas de verdad: «Pagas … US$ con PayPal». El botón de la moneda, en la
  barra, alterna entre tu moneda y USD.
- **Descuento por importe**, automático: más de 160 US$, un 15 %; más de 290, un 20 %; más de 500, un 25 %; más
  de 1.000, un 40 %; más de 2.500, un 70 %. En Pro, la escalera dice cuánto falta para el siguiente tramo.
- **Código de descuento:** escríbelo en «¿Tienes un código?» y pulsa **Aplicar** (o Intro). Se suma al
  descuento por importe, con un tope del 70 % en total.
- **Fila de confianza:** «PayPal: nunca vemos tu tarjeta», lo que valen los enlaces (7 días, 10 descargas),
  «Recibo por correo» y el correo de contacto.

### Los packs

- **Packs del catálogo** (por ejemplo «Top 5 por beneficio», «Inicio en cripto» o «Pareja Amazon»): varias
  estrategias por menos que sueltas; cada uno dice cuánto ahorras. **Añadir pack** lo lleva al carrito.
- **Arma tu pack:** elige 5 estrategias de pago cualesquiera por 249 US$. Abre el selector con un hueco o con
  **Añadir pack**, busca y marca las 5, y pulsa **Hecho**.

![Arma tu pack: el selector con cinco estrategias elegidas](img/edgefolio_pack.png)

### Pagar

1. Pulsa **Pagar**: la tienda crea el pedido en PayPal por el total que calcula el servidor y te lleva allí.
2. Aprueba el pago en PayPal.
3. PayPal te devuelve a la página de **Gracias** (apartado 4).

Si cancelas en PayPal, vuelves a la tienda con el carrito y el código como estaban.

Con la sesión abierta, lo que ya es tuyo dice **«Ya es tuya»** en vez del precio y no se vuelve a cobrar.

---

## 4. Después de pagar: Gracias y la instalación

![La página de gracias: el pedido y una fila por estrategia con sus descargas](img/edgefolio_thanks.png)

- **El pedido:** el total en USD y el número de pedido de PayPal. Recargar la página no cobra otra vez.
- **Una fila por estrategia** (también las de un pack) con **.pine** y **.zip**, su ficha y Cómo decide.
  **Descargar todo** baja un .zip con todas.
- **Los enlaces valen 7 días y 10 descargas.** Cuando caducan, pides otro en Mis estrategias (apartado 6).
- **El recibo** llega por correo: al de tu cuenta o, si compraste sin cuenta, al de PayPal.
- Sólo ve los enlaces el navegador que hizo el pedido o la cuenta que lo hizo. Si abres la página en otro
  sitio, verás «Tus enlaces están en Mis estrategias» y **Entrar para descargar**.

### El tutorial de instalación (5 pasos)

Se abre solo la primera vez, con tu primera estrategia; lo vuelves a abrir con **Ver el tutorial**.

![Justo después de pagar: el tutorial de instalación, paso 1 de 5](img/edgefolio_install.png)

1. **Descarga y copia el script:** pulsa .pine, abre el archivo con el Bloc de notas u otro editor, selecciona
   todo (Ctrl+A) y cópialo (Ctrl+C). En Mac, ⌘ en lugar de Ctrl.
2. **Entra en TradingView:** desde un ordenador, en tradingview.com, con tu cuenta (el plan gratuito basta).
3. **Abre el gráfico correcto:** busca el símbolo y elige el intervalo que dice el tutorial. La estrategia se
   entrenó con ese valor e intervalo: úsala sólo en ese gráfico.
4. **Pégalo en el Pine Editor:** ábrelo desde la barra lateral derecha, crea un script nuevo, selecciona todo
   el código de ejemplo, pega el tuyo encima (Ctrl+V) y pulsa «Save».
5. **Añádela al gráfico:** pulsa «Add to chart». Verás sus compras y ventas en el gráfico y sus resultados en
   «Strategy Tester». En el móvil la tienes en «Indicators» › «My scripts».

---

## 5. Las estrategias gratis

1. Pulsa **Descargar** en una estrategia gratis (pestaña **Gratis** en Lite, o «Solo GRATIS» en Pro).
2. Escribe tu correo y pulsa **Enviarme el enlace**. Si marcas la casilla de novedades, te llegará otro correo
   para confirmarlo (no te apuntamos sin esa confirmación).
3. Te llega «Tu estrategia gratis: …» con el enlace del .pine y del .zip (7 días, 10 descargas). El enlace
   nunca sale en la página: sólo por correo.

![El diálogo después de enviar: «Hecho. Mira tu correo: el enlace vale 7 días.»](img/edgefolio_es_free_sent.png)

Como mucho, 10 gratis al día con el mismo correo.

---

## 6. Tu cuenta y Mis estrategias

### Entrar

**Entrar** (arriba a la derecha) o **Mis estrategias** sin sesión llevan a la página de entrar:

![La página de entrar: contraseña, enlace por correo, llave de acceso y registro](img/edgefolio_es_login.png)

- con tu **correo y contraseña**;
- **Entrar con un enlace por correo:** te llega un enlace y un código de 8 cifras que valen 15 minutos y una
  sola vez;
- **Entrar con una llave de acceso**, si ya tienes una en la cuenta;
- **Regístrate aquí** para crear la cuenta.

Después de entrar vuelves a Mis estrategias. El menú de la cuenta (tu inicial y tu correo) trae **Mi cuenta**,
**Contacto** y **Salir**.

### Mis estrategias

![Mis estrategias: cada compra con su .pine y su .zip, su ficha y cómo decide, y las favoritas](img/edgefolio_mine.png)

- **Una fila por estrategia**, la más reciente arriba: cuándo la compraste (o la pediste gratis), cuántos días
  le quedan al enlace, **.pine** y **.zip**.
- **Pedir un enlace nuevo**, cuando el enlace caducó o gastaste sus descargas: otros 7 días y 10 descargas,
  con la versión de hoy del script.
- **Obtener la actualización**, si sale una versión nueva: es gratis hasta la fecha de caducidad de la
  estrategia (la «Expiry date» de la cabecera de su script).
- **Añádela a TradingView** abre el tutorial de instalación.

### ¿Compraste sin cuenta?

Lo comprado sin cuenta pasa a tu cuenta sólo cuando **demuestras** que el correo es tuyo; nunca por coincidir
con el de tu cuenta.

![Mis estrategias al abrir el enlace del correo: confirmar que el correo con el que se pagó es de la cuenta](img/edgefolio_mine_proof.png)

1. En **¿Compraste sin cuenta?**, escribe el correo con el que pagaste (el de PayPal o el que diste) y pulsa
   **Enviarme el enlace**.
2. Abre el correo «Confirma tu correo en Edgefolio» (el enlace vale 24 horas).
3. Pulsa **«Sí, … es mío»**: las compras y las gratis de ese correo salen en tu lista.

### Favoritas y alertas

Pulsa ♡ en cualquier estrategia. Sin cuenta se guardan en este navegador; al entrar, pasan a la cuenta. En Mis
estrategias eliges sus alertas por correo: **Versión nueva**, **Bajada de precio** y **En un pack**. Llegan una
vez al día, y sólo a un correo demostrado en la tienda.

---

## 7. En el móvil

![Lite en un móvil, con la barra de abajo](img/edgefolio_phone.png)

La tienda funciona igual en el móvil, con una barra abajo: **Tienda**, **Buscar** (va al buscador),
**Carrito** (con el número de estrategias) y **Mías** (Mis estrategias). Las tarjetas van en una columna y la
Tabla de Pro se desplaza de lado dentro de su caja. Para instalar una estrategia en TradingView hace falta un
ordenador (paso 2 del tutorial).

---

## 8. Idioma y moneda

- **El idioma** se cambia en el menú de la barra («ES Español») y cambia la página al momento, sin recargar.
  La primera vez se usa el de tu navegador. El árabe va de derecha a izquierda.
- **La moneda:** EUR en español, portugués, francés y alemán; INR en hindi; CNY en chino; SAR en árabe; USD en
  inglés. Es un precio aproximado: siempre se paga en USD.

---

## 9. Tus datos

En el menú de la cuenta › **Mi cuenta** › **Mis datos** puedes **descargar tus datos** y **borrar la
cuenta**. Al borrarla, los pedidos se guardan (los pide la ley fiscal) pero sin tu correo; lo demás de la
tienda (las gratis, las favoritas, las pruebas de correo) se borra. Lo cuentan las páginas de **Privacidad** y
**Cookies** del pie.

---

## 10. Si algo falla

- **Los avisos** de la tienda salen arriba, con «No se pudo hacer» y el motivo («Ese enlace ha caducado», «No
  hay conexión con la tienda»…). Se cierran con su ×.
- **Un enlace de descarga que ya no vale** te lleva a la tienda (o a Mis estrategias, con la sesión abierta)
  con el motivo: pide uno nuevo allí.
- **Contacto:** el enlace **Contacto** del pie (o del menú de la cuenta) abre un formulario. El correo de la
  tienda sale en la fila de confianza del carrito.
