# Edgefolio · Screens

- **What it is:** what is on each screen of the shop, as programmed on `_ztool_dev`: read from the code on 12 Oct 2026, walked in a browser and corrected on 25 and 26 Oct 2026, with the 94-strategy catalogue and the owner's decisions of 26 Oct 2026; checked against the code again on 4 Dec 2026.
- **Repository:** `Leci37/tuisku_strategy_store`, branch `_ztool_dev`, core zlecitool-core 0.36.0 (since 2026-12-06).
- **Numbering:** screens 1–9 are the same in the three documents:
  - `PANTALLAS.md` (this one): what each screen holds;
  - `API_ENDPOINTS.md`: what each screen sends and receives;
  - `FLUJO_USUARIO.md`: what the user does, click by click, and each screen's states.
- `API_ENDPOINTS_referencia.md` is the full reference of the 22 server calls.
- UI texts are quoted in Spanish, as the screen and the screenshots show them.

## How many there are

- **9 numbered screens.**
- **5 addresses:** `/` (Lite and Pro), `/s/<id>` (strategy page), `/s/<id>/tree` («Cómo decide»), `/thanks` (Thanks) and `/mine` (My strategies).
- **5 dialogs:** the welcome tour (on screen 1, and from «Ver tutorial» on any screen), the pack picker (on 1), Compare (filled on 1 and 2; its pill stays on the other screens and opens it over them, until a reload), the free strategy (screen 6) and the install tutorial (on 7 and 8).
- **Common to all:** the top bar, the footer and the toasts.

| # | Screen | Where | Type | File in the repository | Design file |
|---|---|---|---|---|---|
| 1 | Lite | `/`, Lite mode (default) | page | `static/js/views/lite.js` | `Storefront v7.dc.html` |
| 2 | Pro | `/`, Pro mode | page | `static/js/views/pro.js` | `Storefront v7.dc.html` |
| 3 | Strategy page | `/s/<id>` | page | `static/js/views/detail.js` | `Storefront v7.dc.html` |
| 4 | «Cómo decide» | `/s/<id>/tree` | tab of the strategy page | `static/js/tree.js`, `static/js/views/tree/*.js` | `Strategy Tree.dc.html` |
| 5 | Cart and checkout | inside 1 and 2 | part of a page | `views/lite.js` (floating cart), `views/pro.js` (strip), `lib/vals_cart.js` | `Storefront v7.dc.html` |
| 6 | Free strategy by email | over 1, 2, 3 or 4 | dialog | `static/js/views/dialogs.js` | `Storefront v7.dc.html` |
| 7 | Thanks | `/thanks` | page | `static/js/views/thanks.js` | `Storefront v7.dc.html` |
| 8 | My strategies | `/mine`, signed in | page | `static/js/views/mine.js` | `Storefront v7.dc.html` |
| 9 | Phone (390 px) | all, below 640 px | adaptation | `static/js/views/phonebar.js` | `Storefront v7.dc.html` |

All use the same template, `templates/edgefolio/shop.html`, and the state in `static/js/app.js`.

---

## Common to all

![The top bar signed out, with the shop's two slots](img/edgefolio_es_bar.png)

**Top bar** (core):
- Edgefolio's logo (since 2026-12-06: the «e» with two candles in the blob, then the word «Edgefolio»; [MARCA.md](MARCA.md); the screenshot above is from before it) and, next to it, «Estrategias de TradingView» (all go to `/`); the language menu («ES Español»); the account and the colour line under the bar. Signed out, «Entrar»; signed in, the initial and the email, with its menu («Mi cuenta», «Créditos», «Historial de créditos», «Contacto» and «Salir»);
- **start slot** (shop): **Lite | Pro** and **Mis estrategias**;
- **slot before the language** (shop): **? Ver tutorial**, **TradingView** («Cómo instalarla en TradingView», the install tutorial; until 2026-12-22, «Conectar TradingView» or «TradingView ● Conectado») and the **currency**: the language's (EUR in es, pt, fr and de; INR in hi; CNY in zh; SAR in ar) or USD.

**Footer** (core): «Privacidad», «Cookies», «Condiciones de uso», «Aviso legal» and «Contacto»; on the right, the mark, «Edgefolio» and «Estrategias de TradingView».

**Toasts** (shop): the server's refusals («No se pudo hacer»); a download link that no longer works; an order or a strategy that doesn't exist. And, with their own title, the newsletter confirmation, its expired link or the unsubscribe, «Ya está confirmado» (screen 8) and «Carrito actualizado» (screen 5: the cart held something the account already owns). Each closes with its × («Cerrar»). With a dialog open, they go on top.

No ads and no cookie banner.

---

## 1 · Lite

Top to bottom:
1. **Ticker strip:** 12 paid strategies, each with its icon, ticker, key and net profit %. It doesn't move by itself: it slides sideways (finger, trackpad or keyboard), without a scrollbar.
2. **Header:** a blurred candle chart in the background, the title «Estrategias para TradingView», the subtitle and the search box («Busca una empresa, cripto o indicador»).
3. **Tabs:** «Destacadas», «Tasa de acierto», «Acciones», «Cripto», «Novedades · N» and «Gratis». «Novedades» shows only while some strategy was released in the last 30 days (`NEW_DAYS`): hidden since 12 Nov 2026, as all 94 were released on 13 Oct.
4. **The «Riesgo de sobreajuste» notice**, which ends by saying how many tested strategies the catalogue's were chosen among: «Estas 11 estrategias se eligieron entre 1531 probadas; sus cifras salen de datos que los modelos nunca vieron.» (without that sentence when unknown), and which filter they passed (`riskRule`, from `catalogue/listed.json`).
5. **Bundles** (once they arrive from the server):
   - one card per catalogue bundle (today «Top 5 por beneficio» and «Pareja Adobe»): an icon per ticker, «Ahorra un N %», name, «N estrategias · TICKERS», the crossed-out old price, the price and **Añadir pack** («✓ En el carrito» if already in the cart);
   - the build-your-pack card, «Arma tu pack»: «Ahorra un N %», 5 slots (icon or «+»), «Elige N más · 5 por ≈ 229 €» («5 por ≈ 229 €» with all 5; in USD, «5 por 249,00 US$»; the 5 is `PACK_SIZE`) and **Añadir pack** (grey until there are 5; «En el carrito» once in).
6. **Cards** (24 per page), each with:
   - icon, ticker and name, and the «Novedades» label if it's new;
   - net profit % with its «?»;
   - the profit curve with «⚠ Backtest»;
   - win rate and trades, each with its «?», and the timeframe and exchange («1Day · NASDAQ»);
   - the A–D grade (on hover, its explanation, which says from how many trades each letter starts) and, when some strategy has a figure, «Desde su publicación» (today none: not shown);
   - ♡ and **Comparar**;
   - **Ficha técnica** and **Cómo decide**;
   - the price (US$, «≈» in local currency, or «Gratis») and **Comprar** or **Descargar**; signed in, on a strategy the account owns, «Ya es tuya · Descargar» or «Ya es tuya · Mis estrategias» instead, in green and without the price.
7. «Mostrando N de M» and **Ver más**.
8. Fixed at the bottom: the **floating cart** (screen 5), if it has anything, and the **Comparar · N** pill, if there is something to compare: above the cart or, without it, bottom left.

**Welcome tour** (3 steps, the first time):
- «Paso N de 3», picture, title and text of each step: «Elige un mercado» (with six ticker logos from the catalogue), «Lee la curva» and «Compra y cárgala en TradingView»;
- the step dots, **Atrás**, **Continuar** / **Empezar** and **×** («Cerrar el tutorial»).

**Pack picker:**
- the title «Arma tu pack», the counter «N / 5» and a search box («Buscar»);
- on top, the chosen ones and, below, up to 40 paid strategies from the search; each row with a checkbox, icon, «TICKER · CLAVE», indicator and net profit %. Those already in a bundle in the cart show «✓ En el carrito» instead of the %;
- **Hecho** (no ×).

---

## 2 · Pro

Top to bottom:
1. **Cart strip with the discount ladder** (screen 5).
2. **Filter panel** (on the left; on a phone, above the list):
   - «94» and under it «estrategias mostradas» («1 estrategia mostrada» with one), and **Restablecer filtros**;
   - the **Solo GRATIS** switch;
   - **2 open ranges**, «Beneficio neto ($)» and «Precio ($)», each with its histogram, a two-handle slider and the min and max boxes;
   - **5 dropdowns:** «Símbolo», «Temporalidad», «Indicadores», «Mercado» and «Fecha de publicación». Each says «N seleccionados» («1 seleccionado»), the names of one or two, or «—» with none; inside, a search box, **Seleccionar todo** / **Quitar todo** and a checkbox per option with its count (in «Símbolo», also the icon);
   - **14 folded ranges** (one open at a time), with the same as the open ones: «Beneficio neto (%)», «Operaciones cerradas», «Tasa de acierto (%)», «Factor de beneficio», «Entrenamiento (meses)», «Pérdida máxima ($)», «Pérdida máxima (%)», «Beneficio medio ($)», «Beneficio medio (%)», «Velas medias por operación», «Actividad por vela», «Número de velas», «Precisión f1 (%)» and «Profundidad del árbol». The scale of each of the 16 bars comes from the catalogue.
3. **Above the list:**
   - the title «Estrategias», the four sort tabs, without a label («Beneficio neto», «Tasa de acierto», «Precio», «Operaciones cerradas»), and the search box;
   - **Filas / Tarjetas / Tabla**;
   - one tag per active filter with its × («Quitar …»), and **Borrar filtros**;
   - the overfitting notice, in blue, with the same sentence about the tested strategies as Lite's.
4. **The list**, in one of three views:
   - **Filas:** candle chart in the background; icon and name; ticker (link to TradingView), timeframe and market; «CLAVE · indicador»; **Ficha técnica** and **Cómo decide**; the curve and 4 figures (net profit, win rate, net profit %, trades); the price and **Añadir al carrito** or **Descargar** (signed in, on a strategy the account owns, «Ya es tuya · …», in green and without the price).
   - **Tarjetas:** name, TradingView icon and ticker (link to TradingView), timeframe, market and price (none if the account owns it); the two curves; 6 figures (the 4 of Filas, average profit and months trained); «CLAVE · indicador», which links to the indicator's page; **Ficha de la estrategia** (the same page as **Ficha técnica**) and the two buttons; cart or download, or «Ya es tuya · …».
   - **Tabla** (wider than the list: it scrolls sideways on desktop too):
     - columns «Símbolo» (icon, ticker, grade and name; the ticker is a button that opens the row), «Temporalidad», «Indicadores», «Backtest» (mini chart), «Beneficio neto», «Beneficio neto %», «Tasa de acierto», «Operaciones cerradas», «Beneficio medio», «Meses de entrenamiento», «Precio» and actions (Comparar, and cart or Descargar; if the account owns it, a green ✓, «Ya es tuya · …», and the price stays in its column);
     - an expanded row shows, in its visible part, the two curves, the indicator with its explanation (in the page's language), **Abrir en TradingView** (the symbol's page), **Ficha técnica** and **Cómo decide**;
     - at the bottom, «Filas por página 25» (fixed), «a–b de N» and the page buttons.
5. In Filas and Tarjetas, «a–b de N» and **Ver más**.

![The Table with its first row expanded](img/edgefolio_es_table_row.png)

**Compare dialog:**
- «Comparar estrategias» and «Hasta 3 estrategias», with its × («Cerrar»);
- one column per strategy, with its icon, «TICKER · CLAVE» and × («Quitar TICKER · CLAVE»);
- rows «Beneficio neto (%)», «Tasa de acierto (%)», «Operaciones cerradas», «Beneficio medio ($)», «Desde su publicación» (only when some catalogue strategy has a figure: today, not shown) and «Precio», with the best value of each row in green.

---

## 3 · Strategy page

1. **Header:**
   - **Volver a la tienda**;
   - blurred candle chart, icon and «Nombre · TICKER»;
   - **Abrir en TradingView** and the timeframe, market and key tags;
   - the price and **Añadir al carrito** or **Descargar**; signed in, on a strategy the account owns, «Ya es tuya · Descargar» or «Ya es tuya · Mis estrategias» (in green) instead, without the price;
   - **Abrir en otra pestaña** and ♡ Favoritas.
2. **Tabs:** «Ficha técnica» | «Cómo decide» (screen 4).
3. **«Ficha técnica»**, top to bottom:
   1. the «Mira cómo decide esta estrategia» card;
   2. the timeframe to set in TradingView, with its menu name («1D», «1h»);
   3. the overfitting notice;
   4. **Backtest** (while no strategy has a figure since release, as today): the A–D grade (on hover, its explanation with the cutoffs) and the «Beneficio neto %» bar, measured against the catalogue's best backtest. With figures, **Backtest frente a resultado real:** the grade and the «Backtest» and «Desde su publicación» bars, with «Medido hasta el …» or, on one without a figure, «—» and «Aún sin medir: …»;
   5. **Versiones**, from the current one down to 1 («Primera publicación»), with «Actualización disponible» for whoever has an older one, while the strategy hasn't expired;
   6. the **strategy chart** and the **candle chart**;
   7. the **14 backtest results:** «Beneficio neto ($)», «Beneficio neto (%)», «Operaciones cerradas», «Tasa de acierto (%)», «Factor de beneficio», «Pérdida máxima ($)», «Pérdida máxima (%)», «Beneficio medio ($)», «Beneficio medio (%)», «Velas medias por operación», «Fecha de publicación», «Entrenamiento (meses)», «Temporalidad» and «Mercado»;
   8. **Sobre el indicador:** «CLAVE · nombre», the description (in the page's language; the name, the description and the link come from `catalogue/indicators.csv`) and «Ver el indicador en TradingView»;
   9. the **Pine Script preview:** a dark editor with the file name and «Pine Script v5», some readable lines and others blurred, and the padlock «El resto del script se entrega tras la compra» («… te llega gratis por correo» on a free one);
   10. **Lo que compras** («Lo que recibes» on a free one): the 4 formats, Pine Script (.pine), Markdown para IA (.md), Python (.py, BETA) and JavaScript (.js, BETA), and the formats note.

![The cut preview and the four formats of a paid strategy](img/edgefolio_es_detail_preview.png)

---

## 4 · «Cómo decide»

1. **Controls:** «Árbol» | «Bloques» and «Visitante» | «Propietario». It starts in «Propietario» if the strategy is yours; if not, «Propietario» explains how to get it.
2. **How to read it:** three steps («Cada caja hace una pregunta sobre un indicador del gráfico.», «Si la respuesta es Sí, el camino sube; si es No, baja.» and, with the script's levels, «El camino termina en una acción (comprar, vender o esperar) con su fuerza, de −1 a +1.»; without them, «El camino termina en un resultado: su puntuación, de −1 a +1.») and, under them, the forest note, which says how many trees it has, from the script's header: «La estrategia tiene un solo árbol, este, así que su señal es el resultado de este árbol.» (66 of the 94) or «La estrategia combina N árboles como este, así que su señal no la decide un solo árbol.» (N is 3 or 5; without that header, «… muchos árboles …»).
3. **Tree result:**
   - with the levels (the owner; the visitor on a strategy of several trees, 28 of the 94, since 15 Nov 2026): Comprar, Vender or Esperar with its strength, the bar from «Venta −1» to «Compra +1», the conditions of the current path, and **Ejemplo de compra** and **Ejemplo de venta**;
   - without them (the visitor on a one-tree strategy, 66 of the 94): «Puntuación» and its value («Puntuación +1,00»), the bar from −1 to +1 in grey, the conditions of the current path, and **Puntuación más alta** and **Puntuación más baja**, in grey;
   - «Parte de pago», or «Script completo» on a free one, if the path ends in a locked branch.
4. **Indicator values:**
   - the note «Umbrales ya optimizados» and the legend (Compraría, Vendería, Esperaría, umbral comprobado; without levels, only «Umbral comprobado en el camino actual»);
   - one slider per indicator, coloured by what the strategy would do (without levels, no colours), with marks at the thresholds; **No | Sí** on the true-or-false ones; the «i» («¿Qué es …?»), with its explanation in the page's language;
   - «No se usan en la parte visible: …».
5. **The tree:**
   - «TICKER · patrón», «Árbol 1 del bosque» (one button per tree when the owner sees a forest of several), how many results are visible and how many branches are paid;
   - a line under the title explains the strategy's pattern, in the page's language, and under it the model's parameters;
   - the legend: Comprar, Vender, Esperar, Parte de pago and Camino actual; without levels, «Puntuación», Parte de pago and Camino actual, and under it, why: «Las puntuaciones con las que este script compra y cierra están en su script completo: aquí cada resultado enseña solo su puntuación.»;
   - question boxes («¿≤ valor?» or «¿Se cumple?») with their Sí and No branches, in columns «Paso 1…» and «Resultado»; each box names its value (every value the catalogue's trees use has a name, in the 8 languages);
   - result boxes (Comprar, Vender or Esperar with its strength; without levels, «Puntuación» and its value, in dark grey, with a gauge icon) and a bar, and a ring on the result reached;
   - for the visitor, grey «Parte de pago» branches («Script completo» on a free one) and, above the tree, the box with **Comprar para desbloquear** («Añadida al carrito» if already in the cart; **Conseguirla gratis** on a free one), which also shows in the window of each grey branch.
6. **Bloques:** the same tree in columns, each block with the condition that leads to it.
7. **Ver todas las reglas en frases (N)** / **Ocultar las reglas**: grouped into Comprar, Vender and Esperar; without levels, in one group, «Resultados», from the highest score to the lowest.
8. **The owner box**, depending on the strategy:
   - yours: in green, «Vista de propietario: este es el árbol completo…» with **Descargar .pine**;
   - yours, but its script doesn't arrive: the amber notice with **Descargar .pine**;
   - yours, viewed as a visitor: «Ya es tuya: …» and **Ver como propietario**, instead of **Comprar para desbloquear**;
   - not yours: how to get it, with **Entrar** (signed out) and **Comprar para desbloquear**;
   - free and not yours: «Script completo» and **Conseguirla gratis**, in the owner view too (with **Entrar** signed out); free and already yours, the same as a bought one.
9. **Volver a la ficha técnica**.

![«Cómo decide» in the Blocks view, as a visitor without levels: each result with its score](img/edgefolio_es_tree_blocks.png)

---

## 5 · Cart and checkout

**In Lite, the floating cart** (fixed at the bottom; only with something in it):
- «Carrito · N» (counting a bundle's strategies too) and the «−N %» label if there is a discount;
- **¿Tienes un código?**, which opens the «Código» box, **Aplicar** and the code message;
- the crossed-out subtotal (only with a discount), the total and, in local currency, the «≈» and «Pagas X US$ con PayPal»;
- **Pagar**, with the PayPal icon;
- the trust row.

**In Pro, the cart strip** (at the top):
- «Carrito · N» and **Vaciar carrito**;
- the ladder text («15 % de descuento por volumen + 20 % con el código»; without a tier, «Aún sin descuento por volumen») and the next tier («Añade X US$ más para llegar al Y %»; past the last, «Descuento máximo alcanzado»);
- the bar with 5 marks: 15 % / 160 US$, 20 % / 290 US$, 25 % / 500 US$, 40 % / 1000 US$ and 70 % / 2500 US$ (in Spanish, no thousands separator);
- the «Código» box, **Aplicar** and the message;
- the crossed-out subtotal (only with a discount), the total, «Pagas X US$ con PayPal» (only in local currency) and **Pagar**;
- the trust row.

![Pro's strip with a bundle, two strategies and a code](img/edgefolio_es_strip.png)

<sub>Screenshot of 2026-10-26: its trust row still says «Factura por correo».</sub>

**Trust row:** «PayPal: nunca vemos tu tarjeta», «Enlaces: 7 días, 10 descargas», «Recibo por correo» and sales@tuisku.ai.

After **Pagar** comes PayPal, outside the shop.

---

## 6 · Free strategy by email (dialog)

- **×** («Cerrar»);
- icon, «Nombre · TICKER» and «CLAVE · indicador»;
- «Consíguela gratis» and «Escribe tu correo y te enviamos el enlace de descarga.»;
- the **Correo** field, with the error under it;
- the checkbox «Avísame también de estrategias nuevas (opcional)», unticked;
- **Enviarme el enlace** and the Privacidad link;
- while it waits, «Enviarme el enlace» grey with a spinner;
- when done: «Hecho. Mira tu correo: el enlace vale 7 días.» (the days of `DOWNLOAD_DAYS`), **Ir a Mis estrategias** if it is already there (signed in, sent to the account's email) and **Volver a la tienda**.

---

## 7 · Thanks

1. ✓ «¡Gracias! El pago se ha completado.» and «Tus estrategias están listas para descargar.»
2. The total paid in USD, the PayPal logo and «Pagado con PayPal · Pedido <id>».
3. «Cada enlace vale 7 días y hasta 10 descargas. También están en Mis estrategias.» and **Descargar todo**.
4. One row per strategy: icon, «Nombre · TICKER» and «CLAVE · indicador · temporalidad», **.pine**, **.zip**, **Ficha técnica ↗** and **Cómo decide ↗**. If you aren't the buyer, instead: «Tus enlaces están en Mis estrategias» (`linksHiddenTitle`), `linksHiddenText` and **Entrar para descargar** (`signInToDownload`).
5. «Añádela a TradingView», **Ver el tutorial** and 5 checkboxes, one per step; only when the links are shown.
6. **Ir a Mis estrategias**, **Volver a la tienda** and «¿Problemas? sales@tuisku.ai».

**Install tutorial** (dialog, 5 steps, «Paso N de 5»):
1. Descarga y copia el script.
2. Entra en TradingView.
3. Abre el gráfico correcto, with the link «Abrir TICKER en TradingView».
4. Pégalo en el Pine Editor.
5. Añádela al gráfico.

Each step has its picture, title and text. Below, the dots (clickable), **Atrás**, **Continuar** / **Listo** and **×** («Cerrar el tutorial»).

---

## 8 · My strategies

- **Top:** the title, «Todo lo que has comprado o descargado, con su enlace.» (`mineSub`), «Has entrado como <correo>» and **Salir**.
- **¿Compraste sin cuenta?** (`proofTitle`, `proofText`). Shown only when the account's email isn't proven in the shop, or after a used or expired link; folded (its title opens it) unless a link or «Hecho» opened it:
  - after a used or expired link, the `errProofExpired` note on top;
  - the email field (the account's by default), with the error under it, «Enviarme el enlace» and the Privacidad link;
  - after sending, only `proofSent`;
  - on opening the email's link, instead: «Confirma tu correo» (`proofConfirmTitle`), the `proofConfirm` text, the button «Sí, <correo> es mío» (`proofAs`) and Privacidad.
- **One row per strategy**, even if bought twice or its link renewed; newest on top:
  - icon, «Nombre · TICKER» and «CLAVE · indicador · temporalidad»;
  - «Comprada el …» or «Descarga gratuita el …», from the first time, and the order if paid;
  - «Enlace válido N días más» or «El enlace caducó»;
  - **.pine** and **.zip**, or **Pedir un enlace nuevo**;
  - **Obtener la actualización · vN**, if there is a newer version and the strategy hasn't expired (on a free one, always);
  - **Ficha técnica ↗** and **Cómo decide ↗**.
- **Favoritas:** icon, «TICKER · CLAVE» (opens the strategy page), the alerts **Versión nueva**, **Bajada de precio** and **En un pack**, and ♥. Without favourites: «Pulsa el corazón de una estrategia para seguirla.»
- **Bottom:** **Añádela a TradingView** (only with something in the list) and **Volver a la tienda**.
- Signed out, the core's sign-in page (`/login?next=/mine`):

![The core's sign-in page](img/edgefolio_es_login.png)

---

## 9 · Phone (390 px)

**Bottom bar** (fixed, 61 px, with 44 px buttons): **Tienda**, **Buscar**, **Carrito** (with the number) and **Mías**. Tienda and Mías show in blue on their screen. It doesn't show on the core's pages (sign-in, «Mi cuenta», «Mis datos»).

**How the other screens change:**
- the core's bar takes four rows (165 px) and stays on top when scrolling;
- cards go in one column, and the strategy page's cards one under another;
- Pro's filter panel goes above the list, and the Table scrolls sideways inside its box;
- the floating cart and the Compare pill rise to 76 px from the edge (in Lite, with something in the cart, Compare goes inside the floating cart), and the toasts go above them;
- the «Cómo decide» sliders go above the tree;
- the 5 checkboxes of Thanks go one under another;
- dialogs take the width minus 16 px per side, and their backdrop covers the bottom bar.
