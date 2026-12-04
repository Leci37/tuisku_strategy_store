# Edgefolio · User flow (export 2026-10-06)

> **In this shop.** This is the design's flow as it came (export of 2026-10-06). The shop follows it with the
> differences listed in `docs/handoff/2026-10-06/CAMBIOS.md`:
> - the real addresses (`/s/<id>`, `/thanks`, `/mine`);
> - the core's bar, language, account and footer;
> - PayPal and links whose downloads are really counted;
> - «¿Compraste sin cuenta?»;
> - every paid preview cut;
> - its own welcome tour, once per browser.
>
> The next export is compared with this file. It was translated to English on 2026-12-04 (the owner's decision;
> CLAUDE.md, rule 9). Its merge base, `docs/design/handoff/FLUJO_USUARIO.md`, stays in Spanish as delivered. So
> when an export changes this note, `tools/design_update.py` marks each changed passage as a conflict, and the
> design's new text is translated. How the shop works today: `docs/FLUJO_USUARIO.md`.

- **Tool:** `edgefolio`. **Repository:** `Leci37/tuisku_Web_selling`, branch `_ztool_dev`, on the core `zlecitool-core` 0.23.0.
- **Files:** `prototype/Storefront v7.dc.html` (screens 1–3 and 5–9) and `prototype/Strategy Tree.dc.html` (screen 4, embedded in the strategy page).

**Starting point.** The shop on `_ztool_dev` follows the v7 design exported on 6 Oct 2026, plus the trust row under «Pagar». Each screen's mark compares the design with that:
- **same:** as in the shop;
- **changed: …:** what is listed changes;
- **new:** a new screen;
- **removed:** it goes.

What the shop has and the design does not show stays; it is not a removal. For example, «¿Compraste sin cuenta?» in Mis estrategias.

**Tags:**
- **[Simulado]:** the prototype imitates it; the shop does it on the server.
- **[Regla]:** a rule to keep.
- **📱:** differs on a phone (390 px) from the desktop (1366 px).

Quoted texts are the Spanish ones (`texts.json`).

---

## Common to all screens

**Top bar.** The core draws it, with the word «Edgefolio». The shop's chips go in its two slots:

| Element | Click → result |
|---|---|
| **Lite \| Pro** | Switches mode, saves it in `tuisku-sf-mode` and goes to the shop from any screen |
| **Mis estrategias** | Opens screen 8 |
| **? Ver tutorial** | Opens the welcome tour at step 1 (screen 1) |
| **TradingView** («● Conectado» / «Conectar TradingView») | Toggles the state. [Simulado] It only changes the label. |
| **Currency** (EUR, INR, CNY, SAR or USD) | Toggles between the local currency and USD. In English it changes nothing. Not saved. |
| **Language** | Opens the menu of the 8 languages. Picking one switches the interface at once and saves it; Arabic runs right to left. A click outside or **Esc** closes the menu. |

- **Page:** 1320 px wide, with full-width bands under the bar (the ticker strip, Lite's header and Pro's cart strip).
- **Footer:** the core's (Privacidad · Cookies · Condiciones de uso · Aviso legal · Contacto).
- **No ads and no cookie notice.**
- **Prices:**
  - PayPal, in USD, no credits.
  - The server works out the prices, and no discount code reaches the page.
  - Each strategy costs 79 US$; in a local currency it shows as an approximation («≈ 73 €»).
  - [Simulado] The code `DEMO20` comes already typed in the prototype.
- **Addresses:**

  | Screen | Address |
  |---|---|
  | Shop | `/` |
  | Strategy page | `/s/<id>` |
  | Cómo decide | `/s/<id>/tree` |
  | Thanks | `/thanks` |
  | Mis estrategias | `/mine` |

  - In the prototype, the strategy page uses `#s=<id>` and `#s=<id>/tree`; Thanks and Mis estrategias have no address of their own.
  - Back, Forward and reload keep the strategy page and its tab. An id that does not exist leads to the shop.
- **On arrival:**
  - The saved mode, language and Pro view are read.
  - If the address is a strategy page, that strategy page opens.
  - Otherwise the shop opens and, on the first visit, the welcome tour too.
- **States on arrival:**
  - **Loading:** while the texts arrive, the labels are blank for a moment (no loading screen is designed).
  - **Error:** not designed.
  - **Done:** the destination screen.

---

## 1 · Lite (the default)

**changed:**
- a «Novedades» label on the cards of strategies published in the last 30 days;
- a new pack takes out of the cart the packs that share a strategy with it;
- the «Comparar» pill goes above the floating cart;
- Esc closes the pack picker and Compare.

**Screen:** `/`, in `Storefront v7.dc.html`, the Lite block.

### First visit: welcome tour (core, 3 steps)

| Step | Title | Text |
|---|---|---|
| 1 of 3 | Elige un mercado | In Lite: «Busca una empresa o una cripto, o usa las pestañas…». In Pro: «Acota las 2.834 estrategias…». |
| 2 of 3 | Lee la curva | `tour2Text` |
| 3 of 3 | Compra y cárgala en TradingView | `tour3Text` |

- **Continuar**, **Atrás** and **Empezar** (on step 3).
- **×** or **Esc** close it.
- **→ / ←** change step (the other way round in Arabic).
- A click on the picture moves on; swiping more than 40 px changes step.
- Closing it saves `edgefolio-tour-v1`, and it does not come up on its own again.

### What they see and do

| Area | What happens |
|---|---|
| **Ticker strip** | The paid strategies by net profit %, for example «AAPL · 1C00 +85,80 %». It scrolls sideways and cannot be clicked. |
| **Search** «Busca una empresa, cripto o indicador» | Filters as you type, by name, ticker, indicator or key. It is the same search as Pro's. |
| **Tabs** | **Destacadas** (by net profit %), **Tasa de acierto** (by win rate), **Acciones**, **Cripto**, **Gratis** (price 0) and **Novedades · 3** (last 30 days). They combine with the search. |
| **«Riesgo de sobreajuste» notice** | Always visible; it does not close |

**Bundles:**
- **Top 5 por beneficio:** 249 US$ (was 395 US$; «Ahorra un 37 %»).
- **Inicio en cripto:** 119 US$ (was 158 US$; «Ahorra un 25 %»).
- **Pareja Amazon:** 119 US$ (was 158 US$).
- **Añadir pack** puts it in the cart and the button turns into «✓ En el carrito»:
  - its strategies that were in the cart on their own leave the cart;
  - so do the packs that share a strategy with it.
- Another click on «✓ En el carrito» removes the pack.

**Arma tu pack** (5 for 249 US$):
- 5 slots and the text «Elige N más · 5 por 249 US$». The **Añadir pack** button is grey until there are 5.
- A click on a slot, or on the button while incomplete, opens the **picker**:
  - the 7 paid strategies with a checkbox, and the «N / 5» counter;
  - a sixth tick is ignored;
  - any change takes the pack out of the cart;
  - **Hecho** or **Esc** close it.
- With 5, the button puts the pack in the cart («En el carrito»), with the same rules as the bundles.

**Cards** (columns at least 270 px wide):

| Element | Click → result |
|---|---|
| Ticker, with the «Novedades» label if it is new, or the curve with «⚠ Backtest» | Opens the strategy page (screen 3) |
| «+85,80 % ?», «Tasa de acierto …?», «… operaciones ?» | A bubble with the explanation; only one open at a time |
| **Grade** A–D | On hover: «Muestra: N operaciones cerradas…». [Regla] A ≥ 300, B ≥ 100, C ≥ 30 trades. |
| «Desde su publicación +9,4 %» | Green, or red if negative. [Simulado] |
| ♡ | Favourite, yes or no (screen 8) |
| Comparar | Into or out of Compare, up to 3 (screen 2) |
| **Ficha técnica** / **Cómo decide** | Screens 3 and 4 |
| **Comprar** | Goes into the cart → «✓ En el carrito». Another click removes it; if it is in a pack, removes the pack. |
| **Descargar** (free) | Opens screen 6 |

Below: «Mostrando N de 2.834» and **Ver más** [Simulado].

**Floating cart** (screen 5):
- Stays stuck at the bottom while there is something in the cart.
- If there are strategies in Compare, the **Comparar · N** pill goes just above it.

**States:**
- **Empty:** «Ninguna estrategia coincide».
- **Loading / error:** not designed.
- **Done:** cards and counter.

---

## 2 · Pro

**changed:**
- in the Tarjetas view, the indicator's name opens its page on TradingView;
- Esc closes the filter dropdowns;
- the «Tabla» label uses the `viewTableTab` key (same text).

**Screen:** `/` in Pro mode, in `Storefront v7.dc.html`, the Pro block.

- **Cart strip and discount ladder:** see screen 5.
- **Filter panel:** on the left; 📱 above the list.
  - The «N · estrategias mostradas» counter and **Restablecer filtros**.
  - **Solo GRATIS.**
  - **16 range sliders**, each with its histogram:
    - Beneficio neto ($) and Precio ($) always open;
    - the other 14, folded: Beneficio neto (%), Operaciones cerradas, Tasa de acierto (%), Factor de beneficio, Entrenamiento (meses), Pérdida máxima ($), Pérdida máxima (%), Beneficio medio ($), Beneficio medio (%), Velas medias por operación, Actividad por vela, Número de velas, Precisión f1 (%), Profundidad del árbol;
    - the handles drag, and a click on the track moves the nearest one;
    - a handle at the end means «sin límite» (no limit);
    - the min and max boxes apply on Enter or on leaving them;
    - hovering a histogram bar shows «N estrategias».
  - **5 dropdowns** (Símbolo, Temporalidad, Indicadores, Mercado, Fecha de publicación):
    - a search, **Seleccionar todo** / **Quitar todo**, and checkboxes with their count;
    - with nothing ticked, the list is empty;
    - a click outside or **Esc** close the dropdown.
  - [Regla] Filters combine with AND; inside a dropdown, the options combine with OR.
- **Above the list:**
  - **Ordenar** (Beneficio neto, Tasa de acierto, Precio, Operaciones cerradas), always highest first.
  - The search.
  - **Filas / Tarjetas / Tabla**, which is saved.
  - A **chip** per active filter with its ×, and **Borrar filtros**.
- **Filas:**
  - the ticker links to TradingView;
  - the Ficha técnica and Cómo decide buttons;
  - the curve and 4 figures;
  - Añadir al carrito or Descargar.
- **Tarjetas:**
  - the two curves and 6 figures;
  - «CLAVE · indicador» opens the indicator's page on TradingView.
- **Tabla:**
  - click a numeric header to sort;
  - click a row to unfold it (one at a time);
  - Comparar and cart in the row;
  - 📱 it scrolls sideways.
  - «Filas por página» and the page buttons are [Simulado].
- **Compare** (also from Lite's cards):
  - the **Comparar · N** pill opens «Comparar estrategias»;
  - one column per strategy, with ×;
  - in each row, the best value in green (for the price, the lowest);
  - removing the last one, × or **Esc** close it.

**States:**
- **Empty:** «Ninguna estrategia coincide».
- **Loading / error:** not designed (in the shop, `GET /api/strategies`).
- **Done:** the list.

---

## 3 · Strategy page (/s/<id>)

**changed:**
- «Actualización disponible» only shows to whoever has v1;
- the address follows the strategy page, and Back, Forward and reload work.

**Screen:** `Storefront v7.dc.html`, the strategy page block.

1. **Header:**
   - «Volver a la tienda»;
   - the blurred candle chart and «Nombre · TICKER»;
   - **Abrir en TradingView** and the «1Day», market and key labels;
   - the price, with **Añadir al carrito** or **Descargar** (if free);
   - «Abrir en otra pestaña» and ♡ Favoritas.
2. **Ficha técnica | Cómo decide tabs** (screen 4).
3. The «Mira cómo decide esta estrategia» card, which leads to screen 4.
4. «En TradingView, pon el gráfico en la temporalidad 1Day.»
5. The overfitting notice.
6. **Backtest frente a resultado real**, with the A–D grade and two bars. Below, «Cifras de ejemplo…» [Simulado].
7. **Versions:**
   - v2, «Reconstrucción…», with «Actualización disponible» only for whoever has v1;
   - v1 · 27 sep 2024.
8. The strategy's and the candles' **charts**.
9. The **14 backtest results**. A missing figure shows as «—».
10. **Sobre el indicador**, with «Ver el indicador en TradingView».
11. **Pine Script preview**, cut: lines 5–16 readable and 17–21 blurred, with «El resto del script se entrega tras la compra». [Regla] The full script never reaches the browser.
12. **Formats:** Pine Script (.pine), Markdown for AI (.md), Python (.py, BETA) and JavaScript (.js, BETA).

**A difference that stays:** in the shop, paid previews are cut and free ones whole. The design shows the free one cut too (NVDA 1S00). The shop's way stays.

**States:**
- **Loading:** the Pine Script editor is blank until the file arrives.
- **Error:** the editor stays blank, with no message (not designed).
- **Done:** the full strategy page.

📱 The cards go one under another and the editor scrolls sideways.

---

## 4 · Cómo decide (/s/<id>/tree)

**changed:**
- «Comprar para desbloquear» only adds to the cart, and on a free strategy opens screen 6;
- the address keeps `/tree`;
- the tree uses the page's fonts (no visible change).

**Screen:** `Strategy Tree.dc.html`, inside the strategy page.

| Control | What happens |
|---|---|
| **Árbol \| Bloques** | Two ways of drawing the same tree |
| **Visitante \| Propietario** | [Simulado] A demo switch; in the shop it depends on the purchase |
| Click on a question or on its **Sí / No** | The path runs to it |
| Result (Comprar / Vender / Esperar) | Hover → the rule in one sentence. Click → sets the values that reach that result. |
| Drag | Moves the tree |
| **Valores de los indicadores** | Coloured sliders (Compraría, Vendería, Esperaría), and the note «Umbrales ya optimizados» |
| **Ejemplo de compra / de venta** | Sets the values of the strongest result |
| **Ver todas las reglas en frases (N)** | Lists the rules; a click on one jumps to it |
| «Parte de pago» branches + **Comprar para desbloquear** | Adds the strategy to the cart → «Añadida al carrito». On a free one, opens screen 6. |
| **Volver a la ficha técnica** | Back to screen 3 |

**States:**
- **Loading:** «Cargando el árbol…».
- **Error:** «No se pudo cargar el árbol: …».
- **Done:** the tree.

📱 The sliders go above the tree.

---

## 5 · Cart and payment

**changed:**
- «Vaciar carrito» also removes the packs;
- the struck-through subtotal only shows when there is a discount;
- «Pagas X US$ con PayPal» in Pro too;
- in Lite, the code shows whether it is valid;
- each strategy is charged only once.

**Screen:** Lite's floating cart and Pro's strip, in `Storefront v7.dc.html`.

**Lite, floating cart:**
- «Carrito · N» and the «−35 %» label.
- **¿Tienes un código?** opens the «Código» box with **Aplicar**. Next to it shows «Código de descuento aplicado» or «Código no válido: sin descuento».
- The struck-through subtotal (only with a discount), the total and «Pagas 154,05 US$ con PayPal».
- **Pagar**.

**Pro, cart strip:**
- «Carrito · N» and **Vaciar carrito**.
- The ladder: «15 % de descuento por volumen + 20 % con el código» and «Añade 53,00 US$ más para llegar al 20 %». It has 5 marks: 160, 290, 500, 1,000 and 2,500 US$, giving 15, 20, 25, 40 and 70 %.
- The code box, the totals and **Pagar**.

**Trust row** (under «Pagar», in Lite and in Pro): «PayPal: nunca vemos tu tarjeta» · «Enlaces: 7 días, 10 descargas» · «Factura por correo» · sales@tuisku.eu.

**[Regla]:**
- **Tiers:** each tier counts when the subtotal goes over its amount (`api/settings.py`). The code adds its %, with a total cap of 70 %.
- **Prices:** the server works out every price, and codes are checked on the server.
- **Packs:** they take out the loose strategies and the other packs that share a strategy.

**Example:** the test cart (3 × 79 US$) adds up to 237 US$; with −35 % it comes to **154,05 US$**, or «≈ 142 €».

**Pagar:**
- With the cart empty, nothing happens.
- Otherwise PayPal and then screen 7. [Simulado] The prototype skips PayPal.

**States:**
- **Empty:** Lite does not show the cart; Pro shows «Carrito · 0».
- **Error:** an invalid code.
- **Loading / PayPal error:** not designed.
- **Done:** screen 7.

📱 The floating cart sits 76 px above the edge, over the bottom bar.

---

## 6 · Free strategy by email (dialog)

**changed:**
- an empty or invalid email shows its error;
- Enter sends and Esc closes;
- asking again for the same strategy renews its link.

**Screen:** a dialog of `Storefront v7.dc.html`. It opens with **Descargar** on a free strategy (screens 1–4).

1. Shows the strategy, «Consíguela gratis» and «Escribe tu correo y te enviamos el enlace de descarga.».
2. The **Correo** field: typing clears the error, and **Enter** sends.
3. The ☐ «Avísame también de estrategias nuevas (opcional)» checkbox, **unticked** at first. [Regla] GDPR.
4. **Enviarme el enlace:**
   - empty → «Escribe tu correo electrónico.»;
   - invalid → «Eso no parece un correo electrónico.» (in red, with a red border);
   - valid → «Hecho. Mira tu correo: el enlace vale 7 días.» and **Volver a la tienda**.
5. The strategy appears on screen 8, or its link starts again if it was already there.
6. **×** or **Esc** close the dialog.

**States:**
- **Empty:** the form.
- **Error:** the email.
- **Loading:** not designed.
- **Done:** the green message.

---

## 7 · Thanks (/thanks)

**same**

**Screen:** `Storefront v7.dc.html`, the Thanks block, with the install tutorial in a dialog.

**Thanks page:**
- «¡Gracias! El pago se ha completado.», with the total paid in USD and «Pagado con PayPal · Pedido EF-xxxxx».
- «Cada enlace vale 7 días y hasta 10 descargas…» and **Descargar todo** [Simulado].
- One row per strategy, with **.pine**, **.zip**, **Ficha técnica ↗** and **Cómo decide ↗** (in another tab).
- «Añádela a TradingView», with **Ver el tutorial** and 5 step checkboxes (📱 one under another).
- **Ir a Mis estrategias** and **Volver a la tienda**.

**Install tutorial** (5 steps):
1. Download and copy the script.
2. Go to TradingView.
3. Open the right chart, with the «Abrir AMZN en TradingView» link.
4. Paste it in the Pine Editor.
5. Add it to the chart.

- **Continuar**, **Atrás** and **Listo**.
- The dots can be clicked.
- **→ / ←**, **Esc** or **×**.
- A click on the picture moves on, and it can be swiped.
- It only comes up the first time (`edgefolio-install-v1`).

**States:**
- **Done.**
- Without an order, the prototype shows a sample one [Simulado].

---

## 8 · Mis estrategias (/mine)

**changed:**
- «Pedir un enlace nuevo» keeps the purchase date, the order and the version;
- each row also carries .zip, «Ficha técnica ↗» and «Cómo decide ↗».

**Screen:** `Storefront v7.dc.html`, the Mis estrategias block.

**Kept from the shop:** the **«¿Compraste sin cuenta?»** block, which asks to prove an email. It is not in the design, but it is not a removal.

**One row per purchase or download:**
- «Comprada el …» or «Descarga gratuita el …», and the order.
- The status: «Enlace válido N días más» or «El enlace caducó». [Regla] 7 days and 10 downloads from the last link.
- **Obtener la actualización · v2:** only on purchases made before v2. [Simulado]
- **.pine** and **.zip**, while the link is valid.
- **Pedir un enlace nuevo**, once it has expired.
- **Ficha técnica ↗** and **Cómo decide ↗**.

**Favoritas:**
- Each one opens its strategy page with a click, has three alerts (**Versión nueva**, **Bajada de precio**, **En un pack**), and the ♥ removes it.
- With no favourites: «Pulsa el corazón de una estrategia para seguirla.»

**At the bottom:** **Añádela a TradingView** (opens the tutorial) and **Volver a la tienda**.

**States:**
- **Empty (no purchases):** not designed.
- **No favourites:** with its message.
- **Loading / error:** not designed.
- **Done:** the rows.

---

## 9 · Phone (390 px) with the bottom bar

**changed:**
- the floating cart and the «Comparar» pill go above the bar;
- «Buscar» puts the cursor in the search;
- «Carrito» goes to the cart.

**Screen:** `Storefront v7.dc.html`, below 640 px wide.

| Bottom bar button | What happens |
|---|---|
| **Tienda** | The shop, at the top. Blue while you are on it. |
| **Buscar** | The shop, with the cursor in its search |
| **Carrito** (with a number) | The shop with the cart in view: in Pro it scrolls up to the strip; in Lite the floating cart is already on screen |
| **Mías** | Screen 8. Blue while you are on it. |

- The buttons are at least 44 px, and 64 px are left free under the footer.
- The floating cart and the «Comparar» pill sit 76 px from the edge.
- The header takes two lines and the cards go in one column.
- Pro's panel goes above the list, and the table scrolls sideways.
- Dialogs take the width minus 16 px on each side.
