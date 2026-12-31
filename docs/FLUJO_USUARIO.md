# Edgefolio · User flow (the shop on `_ztool_dev`)

- **What it is:** how the shop works today, step by step. Read from the `_ztool_dev` code on 12 Oct 2026, walked in a browser (1366 px and 390 px) and corrected on 25 and 26 Oct 2026 with that walk's fixes and the owner's decisions of 26 Oct 2026; checked against the code and translated to English on 2026-12-04.
- **Sibling documents,** with the same screen numbering (1–9):
  - `docs/PANTALLAS.md`: what each screen contains;
  - `docs/API_ENDPOINTS.md`: what each screen sends and receives;
  - the admin's side (the core's panel): `docs/FLUJO_ADMINISTRADOR.md` (2026-11-25).
- **Server calls:** each step names its call. The number (API #7) is the one in `docs/API_ENDPOINTS_referencia.md` and `docs/API_ENDPOINTS.md`.
- **Repository:** `Leci37/tuisku_strategy_store` (formerly `tuisku_Web_selling`), branch `_ztool_dev`, core zlecitool-core 0.37.0 (since 2026-12-06). Its main road is walked by `tests/test_flow.py` (find a strategy, its backtest, a free one home) and `tests/test_walkthrough.py` (buying) on every run; compared with the screen again on 2026-12-24.
- **On sale:** since 2026-12-30, 11 of the catalogue's 94 (`catalogue/listed.json`: 8 on ADBE, 1 on META, 1 on PYPL and 1 on BTCUSDT; 9 paid, 2 free). The other 83 are not listed or sold; the page of one opens and says «No está a la venta», and whoever has it keeps it in Mis estrategias. What follows about the 94 is about the catalogue they were chosen from.
- **Catalogue:** the 2026-10 one, 94 strategies (84 paid, 10 free) on 36 tickers, all published on 13 Oct 2026: 88 on 1Day and 6 crypto on 1Hour. The 49 intraday stock strategies left on 26 Oct 2026 (`catalogue/release.json` says which and why).
- **From the core, since 0.23:** sign-in with an email link (0.26) and with a passkey (0.31), the account menu, the bottom bar's room measured by the core (0.28) and «Mis datos» (0.30).
- **Replaces** the repository's former `docs/FLUJO_USUARIO.md`, the design's flow (export of 6 Oct; now `docs/design/FLUJO_USUARIO.md`).
- **Differences from the design:** each screen lists them under "Differs from the design". They come from `docs/handoff/2026-10-06/CAMBIOS.md` or from the code.
- **Owner's decisions:** those of 26 Oct 2026 are done, and each screen tells its own. What is still open is said per screen; the full list is in «Las preguntas abiertas» of `CAMBIOS.md`.
- **Texts:** quoted texts are the page's, in Spanish. Shop-only texts sometimes come with their `i18n/ui.json` key.

**Tags:**
- **[Server]:** the server decides.
- **[Browser]:** kept in this browser (localStorage).
- **📱:** differs on a phone (390 px) from the desktop (1366 px).
- **Plural-aware:** a count takes the form its number asks for (see «Language» below).

---

## Common to all screens

**Files:**
- `templates/edgefolio/shop.html`: one template for every address, inside the core's `zt/base.html`.
- `static/js/app.js`: state, calls and actions.
- `static/js/lib/vals*.js`: turn the state into the values the views read.
- `static/js/lib/modal.js`: the dialogs' keyboard.
- `static/js/views/*.js`: the views, with the design's markup.

![The top bar signed out: the core's brand and language, the shop's two slots and «Entrar»](img/edgefolio_es_bar.png)

<sub>Signed out: «Edgefolio» and «Estrategias de TradingView» (core), Lite | Pro and Mis estrategias, Ver tutorial, Conectar TradingView (since 2026-12-22, «Cómo instalarla en TradingView») and EUR (shop), the language and «Entrar» (core). Below, the ticker strip.</sub>

**Top bar.** The core's: Edgefolio's logo (since 2026-12-06 the mark, the «e» with two candles in the blob, then «Edgefolio»; [MARCA.md](MARCA.md)) and, next to it, the tool name («Estrategias de TradingView», in the page language), both linking to `/` with a reload; the language menu («ES Español»), the account and the stripe. Signed out, the account is «Entrar»; signed in, the initial and the email, with a menu: Mi cuenta, Créditos, Historial de créditos, Contacto and Salir (credits are the core's: the shop charges through PayPal). The shop fills two slots:
- at the start, **Lite | Pro** and **Mis estrategias**;
- before the language, **? Ver tutorial**, **TradingView** and the **currency**.

| Element | Click → result |
|---|---|
| **Lite \| Pro** | Switches mode [Browser `tuisku-sf-mode`] and goes to the shop from any page. A radio group: the arrow keys switch too |
| **Mis estrategias** | Signed in: screen 8, without reload. Signed out: goes to `/mine`, the core sends to `/login?next=/mine` (screen 8, «Sign-in») and then back to `/mine` |
| **? Ver tutorial** | The welcome tour from step 1 (screen 1), over whatever page is open (also the strategy page, Thanks or Mis estrategias), as in the design. Step 1 tells Lite's or Pro's text, by mode |
| **TradingView** | It reads «Cómo instalarla en TradingView» (`instTourTitle`) and opens the 5-step install tutorial (screen 7), over the page, with the strategy on screen on its page; elsewhere the first on screen (a receipt, My strategies, Lite's or Pro's list) or, with none, one asked of the server before it opens (since 2026-12-24, EF-3b). Until 2026-12-22 it read «Conectar TradingView» and turned into «TradingView ● Conectado», which connected nothing (TradingView has no API for it): the necio test's EF-3. The old choice [Browser `edgefolio-tv`] is forgotten |
| **Currency** | Toggles between the language's currency (EUR for es, pt, fr, de; INR hi; CNY zh; SAR ar) and USD. Local prices are rounded, with «≈» («≈ 67 €»), and the cart says the USD paid («Pagas 73,00 US$ con PayPal»). Needs the day's dated rates from API #5 (the ECB's, from the `fx_update` task): in English (USD), with only the repository's undated example rates (`catalogue/fx.json`; since 2026-11-15) or without API #5, it stays on USD, disabled (`aria-disabled`). Not saved: a reload resets it |
| **Language** (core) | Eight, each with its code («ES Español»); first the browser's, else Spanish. Switches at once, without reload (`zt:language`): texts, bar, footer, tab title and each indicator's explanation, fetched again in the new language (API #2 and #3 with `ind_lang=`) without moving. Arabic runs right to left, with Latin digits. Every count is plural-aware (in Arabic, 2 takes the dual, 3–10 the plural, «9 صفقات», 11–99 the singular, «36 صفقة»): each card's grade and trades, the overfitting notice, Pro's count, dropdowns and histogram bars, bundles' strategies, a link's days and downloads (trust row, the free dialog's «Hecho», Thanks, receipt and free emails), Mis estrategias' days left, what «Arma tu pack» still needs, `errPackSize`, the alert emails, and Cómo decide's trees, rules, results and paid branches. Kept in the `zt_lang` cookie and, signed in, on the account, which wins. Esc closes it (the core does) |
| **Entrar** (core) | Goes to `/login` and then back to the address the page was loaded with, not the current one (after moving to another strategy page without reload, back to the first). Same for Contacto's `from=`. Asked of the core in `CAMBIOS.md` («Para el núcleo» 9) |

- **Page:** 1320 px wide, with full-width bands under the bar.
- **Footer (core):** Privacidad, Cookies, Condiciones de uso, Aviso legal and Contacto (the core's form, `/contacto`). On the right, the mark and «Edgefolio» with «Estrategias de TradingView» below; the title of «Edgefolio» shows the core version.
- **No ads, no cookie banner** (`tool.json`: `"ads": false`).
- **Tab title:** «Edgefolio · Estrategias de TradingView»; on a strategy page, the strategy (screen 3).
- **Prices** [Server]: PayPal, in USD, no credits (`tool.json` has no `"prices"`). Every price, discount and total is the server's (API #7); no discount code ever reaches the page.

**Addresses:**

| Screen | Address | What the server does |
|---|---|---|
| Shop | `/` | — |
| Strategy page | `/s/<id>` | An unknown id → 302 to `/`, no notice. An alias or a key → 301 to `/s/<id>` |
| Cómo decide | `/s/<id>/tree` | Same as the strategy page |
| Thanks | `/thanks?token=<order>` | — (the page captures the order, API #9). Without `token`, back to the shop. An unknown order: the shop and the notice `errUnknownOrder` («No encontramos ese pedido.») |
| Mis estrategias | `/mine` | Needs a session |

- Back, Forward and reload keep the page.
- With a trailing slash (`/s/<id>/`, `/mine/`, `/thanks/`), and at any other address, the core's «Esta página no existe.» page.
- Old `#s=<id>` links still open the strategy page, and `#s=<id>/tree` Cómo decide. The address keeps the `#s=`; an alias turns into `/s/<id>`. An unknown or malformed id (a cut link): the shop and the notice `errUnknownStrategy` («No encontramos esa estrategia.»).

**On arrival:**
1. The core's texts arrive (`zt.i18nReady`). **Until then nothing of the shop is drawn.**
2. Meanwhile API #1 (config), #4 (bundles), #5 (FX rates) and #2 (the ticker strip, on every screen) go out; in the shop, also #2 for its list; if the page came with a session, also #14. Then API #3 for each strategy the page names and doesn't have yet: those in bundles, the cart, the pack, Compare and favourites (on a fresh visit, today up to 9: the strategies of the three bundles that didn't come with the strip). Catalogue calls (#2, #3) carry the page language (`ind_lang=`).
3. Signed in, the browser's favourites move to the account (API #21, one call each): one gone from the catalogue (404) is dropped silently; one the server refuses stays in the browser for next time, with a notice. Then, on any screen, Mis estrategias and the account's favourites are fetched (API #15), replacing the browser's; on failure a notice (on 401, to `/login`). With them, what the account owns says «Ya es tuya» (screens 1–3). After a capture, a signed-in free claim or a proven email, the shop and the strategy page fetch it again, quietly.
4. The address picks the screen. These parameters work once and are removed from the address bar on arrival, except the last:
   - `?checkout=cancel`: back from PayPal without paying; the cart is unchanged.
   - `?link=<key>`: a download link that no longer works; a notice says why.
   - `?news=confirmed` / `?news=expired` / `?news=unsubscribed`: the newsletter notice («Suscripción confirmada», «Ese enlace de confirmación ha caducado», «Baja hecha»).
   - `/mine?proof=<token>`: screen 8, to prove an email. It stays in the address bar until the email is confirmed or the page sees the link no longer works (a reload asks again, without spending it).
5. A saved strategy no longer in the catalogue (API #3 answers 404) leaves the cart, the pack, Compare and this browser's favourites silently. If it was the address's, the shop and `errUnknownStrategy`.

**Notices** (the shop's; the design has none):
- Every server refusal is a floating notice: «No se pudo hacer» plus its translated text. Only its × closes it (not Esc, not a timer); a new one replaces it.
- The newsletter ones (step 4), «Ya está confirmado» (screen 8) and «Carrito actualizado» (screen 5) use the same place with their own title and icon, after any refusal is closed.
- Their × is named «Cerrar» (`dialogClose`, the core's) for screen readers.
- In Lite they sit above the floating cart and the Compare pill (the page measures their height). With a dialog open they go to the top and the dialog moves down or shrinks: a notice never covers a dialog.

**States on arrival:**
- **Loading:** the core's bar and footer, without the shop's chips (Lite | Pro, Mis estrategias, Ver tutorial, TradingView, currency). The content stays blank until the texts arrive; the shop's calls have already gone out.
- **Error:**
  - if the texts don't arrive, `errShopNetwork` («No hay conexión con la tienda. Comprueba tu internet e inténtalo de nuevo.»), written by the server into the template; the rest stays blank;
  - if another start-up call fails, the page draws with a notice: `errLater` (server failure), `errShopNetwork` (no network, or a response cut halfway) or `errTooMany` (429);
  - without API #5 (or with only the example rates), everything in USD, no notice.
- **No JavaScript:** the core's bar and footer, without the chips, and the `noScript` text («Edgefolio necesita JavaScript para enseñar las estrategias.»).
- **Done:** the address's screen.

**Differs from the design:**
- Real addresses instead of `#s=`.
- The bar, language, account and footer are the core's:
  - signed in on the desktop, the bar shows the full email and fits one row only up to about 136 px of it in Spanish (about 23 characters; «cuenta@example.com» fits) and 145 px in English. A longer one wraps to two rows (88 px instead of 59) at 1366, 1440 and 1600 px, with «Lite | Pro» on the second. Asked of the core in `CAMBIOS.md` («Para el núcleo» 6);
  - the language shows its code («ES Español»), not a flag.
- 📱 As in the design, at 390 px the bar takes four rows (165 px; five in Portuguese), fixed at the top; signed in, still four (only the initial shows).
- The TradingView chip opens the install tutorial and has no on or off (the mock-up shows it on, as an example); the currency chip changes nothing in English or without the day's rates (in the design it always does).
- In Arabic, USD amounts read «US$ 172.25» and Lite's discount chip «−15%»; the design draws «$US 172.25» and «35%−».
- The floating notices.

<table>
<tr>
<td width="50%"><img src="img/edgefolio_arabic.png" alt="The shop in Arabic, right to left"></td>
<td width="50%"><img src="img/edgefolio_spanish.png" alt="A strategy page in Spanish, with prices in euros"></td>
</tr>
<tr>
<td><sub>In Arabic, right to left, with prices in the local currency.</sub></td>
<td><sub>In Spanish, with prices in euros. The core's menu switches the language at once.</sub></td>
</tr>
</table>

---

## 1 · Lite (default)

**Files:** `static/js/views/lite.js`, `views/dialogs.js` (the tour and the pack picker), `lib/vals_shop.js`, `lib/vals_cart.js`, `lib/vals.js` (each card) and `lib/vals_pages.js` (the tour).

<table>
<tr>
<td width="50%"><img src="img/edgefolio_es_lite.png" alt="Lite with an empty cart: the ticker strip, the search, the tabs, the overfitting notice, the bundles and the first cards"></td>
<td width="50%"><img src="img/edgefolio_lite.png" alt="Lite with three strategies and a code in the floating cart"></td>
</tr>
<tr>
<td><sub>On arrival, empty cart: the strip, the headline with the search, the tabs with «Novedades · 94» (October 2026: the tab is hidden since 13 Nov, see «The list»), the notice «Estas 94 estrategias se eligieron entre 1531 probadas…», the bundles «Top 5 por beneficio», «Inicio en cripto» and «Pareja Amazon», «Arma tu pack» and the first cards.</sub></td>
<td><sub>Lite with three strategies in the cart and the code «demo20»: −35 % (15 % tier and 20 % code).</sub></td>
</tr>
</table>

### Welcome tour

![The welcome tour, step 1 of 3](img/edgefolio_tour.png)

<sub>Step 1, with six logos of tickers the catalogue sells: MSFT, NVDA, AMZN, ADBE, BTC and SOL.</sub>

- The shop's own, not the core's: the core's only shows with a session.
- Shows in the shop the first time `/` loads in this browser [Browser `edgefolio-tour-v1`]. Entering by another address (a strategy page, `/mine`) neither shows it nor marks it seen; nor does moving to the shop without reload (Lite, Pro, «Volver a la tienda»): it shows the next time `/` loads.
- 3 steps, each with «Paso N de 3»:
  1. «Elige un mercado», with Lite's or Pro's text. Pro's has no figure: «Acota el catálogo con los filtros del panel: beneficio neto, precio, símbolo, temporalidad, indicadores y 16 más.»;
  2. «Lee la curva»;
  3. «Compra y cárgala en TradingView», ending with how long download links last: `DOWNLOAD_DAYS` (API #1), plural-aware, like the trust row («Los enlaces de descarga valen 7 días.»; until 2026-11-25 the 7 was written into the text).
- **Controls:**
  - **Continuar**, **Atrás** (from step 2) and **Empezar** (step 3);
  - **×**, **Esc** or **Empezar** close it and mark it seen; a click on the dark backdrop doesn't;
  - **→ / ←** change step (reversed in Arabic), stopping at the first and last;
  - a tap on the picture moves on, and a swipe of more than 40 px changes step, by finger or mouse: also when it starts on the curve or a logo, or ends outside the picture;
  - focus and the page behind: see «Keyboard» (opened from «Ver tutorial», focus returns to the chip).

### The list

| Zone | What happens | Call |
|---|---|---|
| **Ticker strip** | Up to 12 paid strategies in `hot` order: each ticker's best %, in turns (today the 9 paid ones on sale, starting with ADBE 2BV0, META 2BB0 and BTCUSDT 1SMA). Not clickable. It doesn't move by itself: it scrolls sideways | API #2 `paid=1&sort=hot&size=12` |
| **Search** | Searches as you type in the name, ticker, indicator and key. Case-insensitive, ignores surrounding spaces. Matches word fragments: «eth» finds the 26 crypto ones, all named «… / TetherUS». Works inside the selected tab; switching tab keeps what was typed. Up to 100 characters, what the server accepts. While something is typed, the answer goes right under the notice and the bundles after it (EF-18). **Enter** (the phone keyboard's «Search») leaves the box and, if the answer is not in the upper half of the screen, brings it just under the bar. A search that finds nothing offers the nearest word, if the catalogue has one that finds something: «¿Querías decir NVIDIA?» for «nvida» (EF-25). A reload keeps the text and the tab, and so does Back after one; a new visit starts clean (EF-26) | API #2 `q=…` (100 at most), 150 ms after the last key; `near` in the answer. [Browser: that entry of its history] |
| **Tabs** | In this order: Destacadas (`hot`, free ones included), Tasa de acierto (`win`, highest first), Acciones, Cripto, **Novedades · N** (published in the last `NEW_DAYS`, 30 days, counted by UTC day; N = `counts.new`, over the whole catalogue) and Gratis. All in `hot` order except Tasa de acierto. Novedades is hidden while N is 0, unless it is the selected tab: since the whole catalogue was published on 13 Oct 2026, from 13 Nov 2026 on (today). Clicking the selected tab fetches its first page again, with the current search. In any tab but Destacadas the list goes before the bundles, as with a search (since 2026-12-31, EF-40). 📱 The tabs do not all fit: the one that is on is always in sight. A search that finds nothing in its tab, when the shop has it, offers «Buscar en toda la tienda» (EF-41) | API #2 `tab=…` |
| **List** | 24 cards. «Mostrando N de M», with the server's total | API #2 `size=24&page=1` |
| **Ver más** | Adds the next 24. Only while more remain | API #2 `page=2…` |
| **Overfitting notice** | Always visible. When it is known among how many tested strategies the catalogue's were chosen (`tried`), it ends with it: «Estas 11 estrategias se eligieron entre 1531 probadas; sus cifras salen de datos que los modelos nunca vieron.» (`riskTried`), and with the filter they passed (`riskRule`) | API #1: `strategies` and `rule` (`catalogue/listed.json`) and `tried` (from `catalogue/release.json`) |

Only the newest response counts: an old search arriving late doesn't overwrite the new one.

### Bundles and «Arma tu pack»

- Bundles and the pack appear when API #4 arrives; until then, or if it fails (a notice), there is no «Packs» section.
- **Catalogue bundles** (API #4, from `catalogue/bundles.json`). Today, two (since 2026-12-30; the pictures still show the three of before):
  - «Top 5 por beneficio»: ADBE 2BV0, META 2BB0, ADBE 2TV0, ADBE 2CM0 and ADBE 1BOL, the five paid ones with the best backtest; 249 US$ (loose, 361 US$: «Ahorra un 31 %»);
  - «Pareja Adobe»: ADBE 2MT0 and ADBE 1ULT; 119 US$ (loose, 138 US$: 14 %);
  - each shows an icon per ticker, its name, «N estrategias · TICKERS», the crossed-out "before" (its strategies loose), the price and «Ahorra un N %»;
  - for icons and tickers, the page fetches each strategy it doesn't have yet (API #3);
  - a bundle that lost a strategy doesn't show, nor one that isn't cheaper than its strategies bought separately.
- **Add bundle:** goes into the cart [Browser]. Its button becomes «✓ En el carrito»; clicking again removes it.
  - Its loose strategies leave the cart, and so do the bundles sharing any strategy with it.
  - [Server] A cart with the same strategy in two bundles is refused (`errBundleOverlap`).
  - [Server] A bundle or the pack never makes the cart dearer: if at the tier its offer price reaches the cart would cost more than with its strategies loose, the tier is counted on their loose value (2026-11-15).
- **The pack** («Arma tu pack», `packTitle`): 5 strategies for 249 US$ (`PACK_SIZE`, `PACK_PRICE`). Its card says how many are missing and the `PACK_SIZE` size: «Elige 5 más · 5 por ≈ 229 €» and, with all 5, «5 por ≈ 229 €» (`packHint`, `packReady`).
  - Its «Ahorra un N %» compares 249 US$ with 5 × the median paid price (API #4; today 345 US$, 28 %); with the pack in the cart, with the sum of the 5 picked (API #7). No crossed-out price.
  - The picker («Arma tu pack», «N / 5») opens from any of the 5 slots, or from **Añadir pack** while some are missing. It searches the whole paid catalogue (API #2 `paid=1&sort=hot&size=40&q=…`, up to 100 characters) and shows the picked ones on top and, below, up to 40 matches, without repeats (with 5 picked outside those 40, 45 rows).
  - A strategy already in a bundle in the cart can be picked; it shows «✓ En el carrito». Adding the pack then removes that bundle from the cart.
  - With 5 picked, no more can be ticked (no notice).
  - No ×: **Hecho** or **Esc** close it (focus: «Keyboard»). As in the design, a click on the backdrop closes neither it, Compare nor the free dialog.
  - The pack only goes into the quote with all 5: with fewer, **Añadir pack** is grey and opens the picker. Removing one of the 5 takes the pack out of the cart; it has to be added again.
  - [Server] It costs 249 US$, or the sum of its prices if lower (with today's prices, 48 to 73 US$, that doesn't happen).

<table>
<tr>
<td width="50%"><img src="img/edgefolio_es_pack_picker.png" alt="Arma tu pack: the picker searching «USDT», with the two strategies of «Inicio en cripto» marked «En el carrito»"></td>
<td width="50%"><img src="img/edgefolio_pack.png" alt="Arma tu pack: the picker with five strategies picked"></td>
</tr>
<tr>
<td><sub>Searching «USDT», with «Inicio en cripto» in the cart: its two strategies say «✓ En el carrito» and can be picked.</sub></td>
<td><sub>With all five picked, on top.</sub></td>
</tr>
</table>

### Cards

| Element | Click → result |
|---|---|
| Ticker or curve | The strategy page (screen 3). The name under the ticker does nothing |
| «?» on each figure | A bubble with the explanation, over the curve and the figures row (one at a time). Closed by its × («Cerrar») or, for net profit, by the same «?». Esc and a click outside don't close it; while open it covers the win-rate and trades «?» |
| **Grade** A–D | [Server] How much evidence backs the backtest, by closed trades: A from 100, B from 50, C from 25, D below (`GRADE_CUTOFFS`, sent by API #1). On hover, the explanation with the cut-offs: «Muestra: 37 operaciones cerradas. Menos operaciones, más riesgo de sobreajuste. A desde 100 operaciones, B desde 50, C desde 25; D, menos de 25.» (`gradeTip`, `gradeCuts`); 📱 without a mouse it can't be seen. Today 8 are B, 22 C and 64 D: none has more than 63 trades |
| «Novedades» | Shows if `is_new` [Server, `NEW_DAYS`]. Today on none (see the Novedades tab) |
| «Desde su publicación» | The server's `live`. Hidden while no strategy has a figure (`since_release` of API #1 is 0: today there is no `catalogue/since_release.csv`). It comes back by itself with the first figure: its own or, on those without one, «—» |
| ♡ | Signed out, saved in the browser [`edgefolio-favs-v1`]. Signed in, API #21 / #22; if the server doesn't save it, it reverts, with a notice. The second click of a double click doesn't count (EF-23) |
| Comparar | Up to 3 strategies; a fourth is ignored, no notice. Not saved: lost on reload. The **Comparar · N** pill appears bottom left or, with something in the cart, above the floating cart; without reload it follows to the strategy page, Cómo decide, Thanks and Mis estrategias, and opens Compare over them. The dialog: screen 2 |
| **Ficha técnica** / **Cómo decide** | Screens 3 and 4 |
| **Comprar** / «✓ En el carrito» | Into or out of the cart [Browser `edgefolio-cart-v1`]. If it is in a bundle, removes the bundle. Each change asks for a quote (API #7), except the one that empties the cart. Taking it out shows the core's toast «Quitada del carrito: <name · ticker>» with **Deshacer**, which puts back only that (since 2026-12-22, EF-7: a double click took it out without a word) |
| **Descargar** (free) | Screen 6 |
| «Ya es tuya · Descargar» / «Ya es tuya · Mis estrategias» | Signed in, on a strategy the account already owns (API #15: bought or claimed free, also via a proven email), in green and without the price, instead of **Comprar** or **Descargar**. «Descargar» downloads its .pine (spending one of its downloads) if its link works and is today's version; otherwise «Mis estrategias» goes to screen 8 without reload. Never adds it to the cart. It counts as owned while its link works or can be renewed: a free claim of a strategy that has since become paid, with its link spent or expired, or v1 of an expired strategy whose v2 isn't included, can be bought (2026-11-15). Back from Thanks or after a free claim it already says so, without reload |

Card images are WebP thumbnails (API #6).

<table>
<tr>
<td><img src="img/edgefolio_es_owned.png" alt="Signed in, the card of a strategy already bought says «Ya es tuya · Descargar», without price, and the next one keeps its price and «Comprar»"></td>
</tr>
<tr>
<td><sub>Signed in, the card of the AMZN strategy just bought says «Ya es tuya · Descargar», without price, and the next one (NIO) keeps its price and «Comprar».</sub></td>
</tr>
</table>

**The floating cart** is in screen 5.

**States:**
- **Empty:** «Ninguna estrategia coincide» (`noMatch`) and below «Mostrando 0 de 0», no **Ver más**. The tabs and notice stay, and the bundles come after the message when something is typed (EF-18). With a likely typo, «¿Querías decir …?» under it (EF-25).
- **Loading:** the first time the list is empty, no indicator; the bundles wait for API #4. When the search or tab changes, the previous list shows until the new one arrives.
- **Error:** a notice with the reason («El servicio no respondió…»; with no network, or a response cut halfway, «No hay conexión con la tienda…»). The previous list stays, though the new tab already shows selected. To retry, click the selected tab again. If **Ver más** fails, the button stays to retry.
- **Done:** the cards and the counter.

**📱 (390 px):**
- The tabs scroll sideways: «Cripto» is cut at the edge, and the rest off-screen until swiped.
- Bundles, «Arma tu pack» and the cards in one column.
- The floating cart sits above the bottom bar, about 190 px with its PayPal row, links and receipt (opening the code box doesn't change it; with a code applied, its message and the crossed-out subtotal take it to about 265 px). The Compare pill goes inside it, on top, adding about 46 px.
- The tour and the pack picker take the width minus 16 px per side.
- The win-rate and trades «?» (13 px tall), **Ficha técnica** and **Cómo decide** (20 px) are small for a finger.

**Differs from the design:**
- Real figures: the list's total; «Novedades · N», hidden at 0; «Desde su publicación», hidden while no strategy has a figure (the design always shows both, with sample figures).
- The overfitting notice says among how many tested strategies they were chosen (owner's decision E1), and the grade explanation the trades of each letter (E10).
- «Ya es tuya», without the price (E8): not in the design.
- 24 cards per page (the design shows 8); «Ver más» works, and the pack picker searches the whole catalogue.
- Bundles are those of `catalogue/bundles.json` and show when they arrive (the design doesn't wait); «Arma tu pack» says `PACK_SIZE` (the design writes 5).
- Pro's step 1 has no figure and says «16 más» (the design: «las 2.834 estrategias» and «15 más»); the step 1 logos are catalogue tickers (the design had Apple and Ethereum, which aren't sold).
- Dialogs keep the keyboard (see «Keyboard»); the search boxes take 100 characters.

---

## 2 · Pro

**Files:** `views/pro.js`, `lib/filters.js` (builds the query) and `lib/vals_shop.js`.

![Pro: the filter panel, the list in rows and the cart strip](img/edgefolio_pro.png)

**Filter panel** (📱 above the list). Each filter, sort or search change fetches the list again (API #2) 150 ms after the last change, with `facets=1` (histograms and counts); paging and «Ver más», without `facets`.
- The count («94», with «estrategias mostradas» below; with one, «1 estrategia mostrada») and **Restablecer filtros**, the same as **Borrar filtros**: clears the ranges, dropdowns, «Solo GRATIS», the buyer's collection (EF-28) and the search, and folds what is open. Sort and view stay.
- **Solo GRATIS** → `free=1`.
- **A buyer's collection** (`collectionPrivate`, «Colección privada», since 2026-12-06; with its buyer's name until 2026-12-30) → `col=<name>`: a switch with a padlock, shown while the catalogue has a collection. On, the list, its count and the panel are those of that collection alone; off, the catalogue's, and nothing of the collection counts in the ranges, the dropdowns or the bars of the strategy page (since 2026-12-24, EF-16 and EF-17). Going to Lite turns it off, except for the account the collection is of: Lite shows no sign of it (EF-28). Whether everyone should see the switch is the owner's to decide (EF-4, [ESTADO.md](ESTADO.md)).
- **16 ranges** → `<key>_min` / `<key>_max`. Keys: `np`, `price`, `npp`, `trades`, `win`, `pf`, `months`, `mlu`, `mlp`, `avg`, `avgp`, `bars`, `act`, `candles`, `prec` and `tree`.
  - Histograms and each bar's scale come from the server, from the catalogue: each bar runs from its strategies' minimum to maximum, rounded outward. With the 2026-10 catalogue: Operaciones cerradas 0–70, Beneficio neto ($) 0–5000 US$, Beneficio neto (%) 0–0,5 % and Actividad por vela 0–0,3.
  - Only the ranges the design makes logarithmic (Beneficio neto in $ and %, Factor de beneficio and Beneficio medio in $) can be, and only if their values span more than two orders of magnitude: today only Factor de beneficio (1–200).
  - Each histogram counts with all other filters but its own.
  - A handle at the end sends nothing: it means "no limit".
  - Until the first response, the min and max boxes are empty; what is typed or dragged before keeps its value when the catalogue's scale arrives.
  - Labels and boxes show the figure that is sent: Beneficio neto (%) and Beneficio medio (%), two decimals below 10; Pérdida máxima (%), two; Factor de beneficio, up to two below 10; Actividad por vela, up to three; the rest, none.
  - «Actividad por vela» (`act`) is the backtest's trades per candle: the catalogue's `Trade Activity Per Candle` column, 0.002 to 0.238.
  - A strategy without the value doesn't pass an active range on it (e.g. SPOT 1Day 1FIB has no profit factor).
  - Beneficio neto ($) and Precio ($) are always open. The other 14 unfold one at a time: opening one folds the previous, another click folds it. Unlimited they read «cualquiera»; an active range is bold, with its values.
  - **Min and max boxes:** applied with Enter or on leaving the box. They accept a decimal comma and «$» or «%», and round to what the label shows (70,5 → 71 US$). Not a number: nothing is sent and the previous value returns. A minimum above the maximum stays at the maximum, and the bar's end sets no limit.
- **5 dropdowns** → `sym`, `tf`, `ind`, `idx` and `rel`, repeated once per ticked option. All ticked (on arrival) sends nothing; unticking one sends the rest.
  - The row says «N seleccionados» («1 seleccionado» with one: today Fecha de publicación, with a single date); with one or two picked, their names; with none, «—».
  - Options, their counts and icons come from the server. The dropdown's search filters the options in the page, without calling the server.
  - **Quitar todo** sends the key empty (`sym=`) and the list goes empty («Ninguna estrategia coincide», «0–0 de 0»). **Seleccionar todo** removes the filter.
  - Open, it covers the rows below. Closed by Esc (focus back to its button) or a click outside (also on its row); that click only closes: it doesn't sort or open another dropdown.
- [Server] Filters combine with AND, a dropdown's options with OR.

![Pro with the Símbolo dropdown open, two symbols and a win rate of 60 % or more](img/edgefolio_es_pro_filters.png)

<sub>The Símbolo dropdown open, with Cardano and Avalanche (ADAUSDT and AVAXUSDT) ticked, and win rate from 60 %: «4 estrategias mostradas»; the tags with «Borrar filtros», the histograms and the list come from the server.</sub>

**Above the list:**
- **Sort tabs** (Beneficio neto, Tasa de acierto, Precio, Operaciones cerradas; no «Ordenar» label) → `sort`, always descending: on Precio, the dearest first.
- The search → `q` (up to 100 characters), once, 150 ms after the last key.
- **Filas / Tarjetas / Tabla** [Browser `tuisku-sf-pview5`].
- One tag per active filter, with its × («Quitar» plus the filter): also «Solo GRATIS» and the search («“texto”»); a dropdown with nothing ticked shows «Símbolo: —». **Borrar filtros** clears everything, search included (like **Restablecer filtros**).
- The overfitting notice, in blue, ending with `riskTried`, as in Lite.
- Filters, sort and the Compare list aren't saved: they survive opening a strategy page and coming back with Back, or a trip through Lite, but are lost on reload. The search survives a reload too (EF-26), and the view is remembered.

**Views:**
- **Filas** and **Tarjetas:** 25 per page; «Ver más» adds the next page («1–50 de 94»).
- **Tabla:**
  - 25 per page, fixed («Filas por página 25 ▾» doesn't change), and the pager changes page («a–b de N»). Coming from Filas or Tarjetas after «Ver más», it shows the last page loaded;
  - numeric headers sort, descending. Beneficio neto %, Beneficio medio and Meses de entrenamiento sort only from here: with them, no sort tab is selected, in Filas either;
  - a click on a row (outside its buttons) unfolds it, one at a time, and another folds it; by keyboard, **Enter** or **Space** on its ticker, which is a button (`aria-expanded`). Unfolded, it shows its two charts and the indicator's explanation, with **Abrir en TradingView** (the symbol's page), **Ficha técnica** and **Cómo decide**, which stay in the visible part even when the table scrolls sideways; 📱 in one column;
  - Compare and the cart (or Descargar) at the end of the row. Signed in, on what the account owns, instead of the cart or Descargar, a green ✓ named «Ya es tuya · Descargar» or «Ya es tuya · Mis estrategias» (as in Lite) that doesn't open the row; the price stays in its column;
  - it is wider than the list and scrolls sideways on the desktop too (at 1366 px, about 1,744 px in Spanish).
- In **Filas** and **Tarjetas**, what the account owns says «Ya es tuya · …», as in Lite, instead of **Añadir al carrito** or **Descargar**.
- «KEY · indicator»: in Tarjetas it opens the indicator's TradingView page (`ind_url`); in Filas and the Tabla it is text. On hover, its explanation (`ind_text`) in the page language: `catalogue/indicators.csv` has it in all 8. On a language switch, Pro fetches the visible pages again (API #2 with `ind_lang=`) and the explanation changes without changing page or folding the row. A missing one would show in English, marked as English (`lang="en"`).

![The same filters in the Tabla view](img/edgefolio_table.png)

![The Tabla with the first row unfolded: its two charts, the indicator and its three actions](img/edgefolio_es_table_row.png)

<sub>The first row (PYPL 1MAC) unfolded: the two charts, the indicator's explanation in Spanish, the page language, «Abrir en TradingView», «Ficha técnica» and «Cómo decide».</sub>

**Compare:**
- Up to 3 strategies, from Lite's cards and Pro's Tabla (Pro's Filas and Tarjetas don't have it). A fourth is ignored, no notice.
- The **Comparar · N** pill (in Pro, bottom left over the panel; right in Arabic) opens the comparison table, each row's best value in green. On price the lowest wins; on a tie, all green. The «Desde su publicación» row only shows when some catalogue strategy has a figure (today none), and one without («—») doesn't win.
- Each column's × («Quitar TICKER · CLAVE») removes it; **Esc** or the top × («Cerrar») close it; emptied, it closes by itself (focus: «Keyboard»).
- No server call; the list is lost on reload.

![Three strategies compared (SNOW 1BOL, AMD 1MAC and ADBE 2BV0), each row's best value in green and no «Desde su publicación» row](img/edgefolio_compare.png)

**The cart strip and the ladder** are in screen 5.

**States:**
- **Empty:** «Ninguna estrategia coincide» (`noMatch`) and «0–0 de 0».
- **Loading:** on arrival, until the first list, the count reads «0», dropdowns have no value, range boxes are empty and «0–0 de 0» shows at the bottom. After that, the previous list shows until the new one arrives.
- **Error:** a notice («No se pudo hacer» and the reason; `errShopNetwork` with no connection or a cut response), until its × is pressed. The previous list, count and histograms stay, though the search and tags already show the new state. If it fails on arrival, the panel stays at «0» until the next change or a reload. A typed value that isn't a number never reaches the server.
- **Done:** the list.

📱 The cart strip (about 344 px) and the filter panel (about 1,180 px) come before the list: «Estrategias» is at about 1,730 px and the first strategy at about 2,160 px (two and a half screens). The bottom bar's **Buscar** goes straight to the search.

**Differs from the design:**
- The Tabla's pager and «Ver más» work; its unfolded row stays in the visible part (with the design's grid, as wide as the table, the explanation fell outside).
- Filter rows, Tabla headers and each Tabla row's ticker are buttons (`aria-expanded`, `aria-sort`).
- Range scales come from the catalogue; the design's (§12) were the 2024 catalogue's, and the 94 strategies fell into one corner of each bar.
- «Actividad por vela» is the catalogue's; the mock-up, lacking that column, used trades per training month.
- Counts are singular with one («1 estrategia mostrada», «1 seleccionado»; the design: «1 seleccionados») and plural-aware in Arabic. In English the depth range says «Tree depth» (owner's decision E12d; the mock-up «Tree Deep», noted for the designer in `CAMBIOS.md`).
- The × buttons say what they remove («Quitar Símbolo: ADAUSDT, AVAXUSDT»); the design names them «×».
- «Ya es tuya» in Filas, Tarjetas and Tabla (E8), and the indicator explanation in the page language: as in Lite and screen 3.
- 43 strategies (of 94, those with the 17 combined indicators: 2BB0, 2BT0, 2CS0…) link to TradingView's scripts list, because `indicators.csv` gives them no page. Their name, from `indicators.csv`, joins their parts as Cómo decide names them («Bull Bear Power + Triple EMA»); the generator calls them «Bull_Bear_Power & Triple_EMA Combined».
- The search box takes 100 characters.

---

## 3 · Strategy page (/s/<id>)

**Files:** `views/detail.js` and `lib/vals_pages.js`.

**On opening it fetches:**
- the full record (API #3, in the page language: `ind_lang=`): the indicator, its explanation and link, the versions and its script's levels for Cómo decide (`buy_at`, `close_at`; screen 4). It also carries the indicator's author (`ind_author`), which the page doesn't show;
- the preview from `/static/assets/previews/…pine` (cut), and the two PNG charts;
- signed in, what Mis estrategias says (API #15; fetched as in «On arrival», 3, and again, quietly, after an `errAlreadyOwned`). Opening another strategy page without reload doesn't fetch it. It says whether the strategy is the account's and whether to show «Actualización disponible».

![A strategy page: header, buying, backtest, charts and results](img/edgefolio_strategy.png)

**What you see and do:**
1. **Header:** **Volver a la tienda**, the name and the ticker; **Abrir en TradingView** opens the symbol's page in a new tab (`tradingview.com/symbols/NYSE-SNOW/`), from `tv_symbol`: `NYSE:SNOW`, or `BINANCE:BTCUSDT` for crypto; the timeframe (`1Day` or `1Hour`), the market (NASDAQ, NYSE or CRYPTO) and the key.
2. **Buy:** the price in the bar's currency («≈ 67 €» in Spanish), with **Añadir al carrito** / «✓ En el carrito», or **Descargar** if free (screen 6).
   - Adding asks for a quote (API #7). Another click on «✓ En el carrito» removes it; if it was in a bundle (or the pack), the whole bundle goes (the pack's picks stay on its card).
   - There is no cart here: you pay from the shop (screen 5). 📱 The bottom bar counts what is in the cart, and **Carrito** goes to the shop.
   - **Ya es tuya:** as on the cards (screen 1), instead of the price and **Añadir al carrito** (or «Gratis» and **Descargar**): «Ya es tuya · Descargar» (`ownedYours`), or «Ya es tuya · Mis estrategias» if its link expired, was spent or there is a new version. No price above (owner's decision of 26 Oct 2026).
   - [Server] Nor is it sold loose (`errAlreadyOwned`, screen 5); in a bundle or the pack it still is.
3. **Abrir en otra pestaña** (always `/s/<id>`, the overview) and **♡ Favoritas**: signed out, saved in this browser [Browser `edgefolio-favs-v1`]; signed in, on the account (API #21 to add, #22 to remove). No notice unless the server doesn't save it.
4. **Tabs Ficha técnica | Cómo decide.** The address becomes `/s/<id>/tree`; the «Mira cómo decide esta estrategia» card also opens the tab.
5. **Ficha técnica**, top to bottom:
   - **«Qué compras exactamente»** (on a free one, «Qué te llevas exactamente»; since 2026-12-30, EF-33 and EF-34): when it expires, with how much money and since when it was tested, what its grade means, and that new versions are free until it expires. Each line without its figure is left out (API #3: `expiry`, `trade_usd`, `account_usd`, `tested_from`);
   - the Cómo decide card;
   - the timeframe to set in TradingView, by its menu name: «En TradingView, pon el gráfico en la temporalidad 1D.» (1h for 1Hour ones), like the install tutorial;
   - the overfitting notice;
   - the backtest box, with the grade (hover: its explanation with cut-offs, as in Lite). While no catalogue strategy has a since-release figure (today), it is called «Backtest» and has one bar, «Beneficio neto %», without «Desde su publicación» or «Aún sin medir…». With the first figure the design's comes back by itself: «Backtest frente a resultado real», with the «Backtest» bar and the «Desde su publicación» one («Medido hasta el …»; on one without a figure, «—», an empty bar and «Aún sin medir: …»). The bars measure against the catalogue's best backtest (`npp_max`, API #1): today PYPL 1Day 1MAC (+0.44 %) fills the bar and SNOW 1Day 1BOL (+0.40 %) reaches 91 %;
   - **Versiones**;
   - the two charts;
   - the **14 results**, «—» where a value is missing;
   - **Sobre el indicador:** «KEY · name», the explanation and «Ver el indicador en TradingView». Name, explanation and link come from `catalogue/indicators.csv`, the shop's file (the catalogue row's name only if it lacks one). The explanation is in the page language (`Explanation`, the English one, and `Explanation_es` … `Explanation_hi`) and switches with the language without reload (API #3 with `ind_lang=`), as in Pro;
   - the Pine Script **preview**, cut;
   - the **formats**: .pine, .md (the rules in words, each value with the name Cómo decide gives it), .py (beta) and .js (beta). Under them, where to ask: «Comprobamos cada fichero antes de entregártelo. Si alguno no te funciona, consulta con soporte:» and the contact email (`formatsSupport`; also in Thanks, right under the files: at the foot, a tester on the phone did not see it, 2026-12-31).
6. **On a free one,** the preview and formats don't talk about buying: «El resto del script te llega gratis por correo» (`scriptRestFree`), «Lo que recibes: el script completo» (`buyScriptTitleFree`), «Para TradingView. Es lo que te llega por correo.» (`fmtPineDescFree`) and «Formatos incluidos. Te llegan por correo y están en Mis estrategias.» (`formatsNoteFree`).
7. **Versions** [Server]: from the current one down to 1; only the current one is dated. The server sends no notes: v1 says «Primera publicación» (shop text), the rest nothing.
   - «Actualización disponible» shows only to someone who bought an earlier version (`update` in API #15), and only while the strategy hasn't expired: until the «Expiry date» in its script header, which its preview shows (today 13 Jun 2027 for all 94). In the 2026-10 catalogue all 94 are v1: it shows to nobody yet.
   - A renewed free download already gives the new version (while the strategy is still free).
8. **Tab title:** «Name · TICKER · KEY · timeframe · Edgefolio», e.g. «Snowflake · SNOW · 1BOL · 1Day · Edgefolio»; in Cómo decide, «… · 1Day · Cómo decide · Edgefolio». [Server] Written into the page, also for a link preview (`og:title`). The page updates it when moving around and on a language switch.

<table>
<tr>
<td width="50%"><img src="img/edgefolio_es_detail_free.png" alt="The page of a free strategy: «Gratis» and «Descargar», the tabs, the timeframe, the notice and the backtest"></td>
<td width="50%"><img src="img/edgefolio_es_detail_preview.png" alt="The cut preview of a paid strategy and its four formats"></td>
</tr>
<tr>
<td><sub>A free one (PYPL 1MAC): «Gratis» and «Descargar», the timeframe «1D» and the backtest box with one full bar (it is the catalogue's best), without «Desde su publicación».</sub></td>
<td><sub>A paid one (SNOW 1BOL): the cut preview, «El resto del script se entrega tras la compra», and the formats.</sub></td>
</tr>
</table>

**States:**
- **Loading:** until the page has the strategy's row (from API #3, or from a list already loaded: the strip, Lite or Pro), nothing of the strategy page or Cómo decide is drawn: only the bar with the shop's chips and the footer (📱 and the bottom bar). With a list's row, the page appears at once, indicator explanation included, and what only API #3 brings (versions and levels) follows. The preview editor is empty until it arrives.
- **Error:**
  - a `/s/<id>` that no longer exists (e.g. a 2024 catalogue strategy) is redirected to the shop by the server (302), **no notice**;
  - an old `#s=<id>` link that no longer exists, or API #3 answering 404 with the page open: the notice `errUnknownStrategy` and back to the shop;
  - if the preview doesn't arrive, the editor stays empty, no message;
  - if API #3 fails otherwise (no network, `errLater`, `errTooMany`), its notice and the address doesn't change; if the page didn't already have a list's row, the strategy page stays blank and isn't fetched again until a reload (or a language switch).
- **Done:** the full page.

📱 Cards stack, and the editor scrolls sideways inside its box.

**Differs from the design:**
- Every public preview is cut, free ones included: the first tree and nothing after it. The design showed the free one whole (a review point in `API_ENDPOINTS_referencia.md`).
- Versions are the server's: only v1 has a note («Primera publicación», as in the design; the design's v2 note doesn't show), and only the current one is dated (in the design, v1).
- Without since-release figures the box is the backtest's only; the design always sets it against «Desde su publicación», with sample figures (owner's decision E11).
- The bars measure against the catalogue's best backtest, not 100 %: the design drew them for backtests of mostly 71–86 % (0.49 to 85.80 %), and the catalogue's 0.03–0.44 % looked empty.
- The timeframe uses TradingView's menu name («1D»); the design writes the catalogue's «1Day».
- On a free one the preview and formats don't talk about buying; the design uses the buying texts there too.
- «Ya es tuya», with no price above, isn't in the design.
- The tab title names the strategy; in the mock-up it doesn't change.
- The indicator explanation is in the page language and says what its code in the generator computes, promising nothing; the mock-up has the English one of its sample data.

---

## 4 · Cómo decide (/s/<id>/tree)

**Files:**
- `static/js/tree.js`, loaded when the tab opens;
- `views/tree/*.js`;
- `static/trees/features.json` and `static/trees/ui.json`.

<table>
<tr>
<td width="50%"><img src="img/edgefolio_tree.png" alt="Cómo decide: the tree, the sliders and the tree's result with its score"></td>
<td width="50%"><img src="img/edgefolio_es_tree_blocks.png" alt="Cómo decide in the Bloques view, as a visitor without levels, with «Comprar para desbloquear»"></td>
</tr>
<tr>
<td><sub>The Árbol view of SNOW 1BOL (in English), as a visitor; it has one tree, so the visitor gets no levels. Under the three steps, «The strategy has one tree, this one, so its signal is this tree’s result.»; «Score +1.00», the −1 / +1 scale in grey, the two examples («Highest score», «Lowest score») and each result with its score.</sub></td>
<td><sub>The Bloques view, as a visitor without levels: each result neutral, with «Puntuación ±x,xx», the sentence «Las puntuaciones con las que este script compra y cierra están en su script completo: aquí cada resultado enseña solo su puntuación.» and the box with «Comprar para desbloquear».</sub></td>
</tr>
</table>

**Where the tree comes from:**
- **Visitor:** the cut preview: the first tree, with its paid branches locked.
- **Owner** (signed in, with the strategy in Mis estrategias: bought, or claimed free signed in or via a proven email): the full script (API #17), so the tree is complete. If its forest has more than one tree (today 28 of 94: 17 with 5 trees and 11 with 3; the other 66 have one, as their preview header says, «RANDOM FOREST AI: 1 tree(s)»), any can be chosen («Árbol 1 del bosque» becomes one button per tree). The green box says «Vista de propietario: este es el árbol completo. Descarga el script para usarlo en TradingView.», with **Descargar .pine**.
- If the strategy is yours, the tree opens in owner view. After a signed-in free claim it switches to that view by itself, without reload.
- **How many trees the forest has:** the sentence under the three steps, read from the script header («RANDOM FOREST AI: N tree(s)», which the preview also carries). With one (66 of 94), «La estrategia tiene un solo árbol, este, así que su señal es el resultado de este árbol.»; with more, «La estrategia combina 5 árboles como este, así que su señal no la decide un solo árbol.», plural-aware (in Arabic, «5 أشجار»). Without that header, the old one: «La estrategia combina muchos árboles como este, así que su señal no la decide un solo árbol.»

**What each result says:**
- The script buys when its forest's score reaches its buy level and closes when it falls to its close level (`buyThreshold` and `sellThreshold`, chosen by the generator per model: 0.4 to 1 to buy, −1 to −0.5 to close). The preview is cut before those lines.
- **With the levels**, each result says Comprar, Vender or Esperar, with its strength and colour, as in the design. The owner gets those of their full script. The visitor gets those the shop publishes in `catalogue/levels.json` (all 94, since 2026-11-15), which API #3 sends as `buy_at` and `close_at` **only for forests of several trees** (28 of 94; owner's decision E9 in its most conservative form): with one tree, the preview's tree and its levels would be the whole model that is sold.
- **Without them** (the visitor on the 66 one-tree strategies), no result says Comprar, Vender or Esperar: each shows its score («Puntuación +0,89», dark grey, with a gauge icon), in the tree, in Bloques, in «Resultado del árbol» and in its explanation. Also:
  - the legend says «Puntuación» and, below, why: «Las puntuaciones con las que este script compra y cierra están en su script completo: aquí cada resultado enseña solo su puntuación.» (`noLevels`);
  - the third step says «El camino termina en un resultado: su puntuación, de −1 a +1.»;
  - «Resultado del árbol» shows the score the path reaches (on open, the tree's highest: «Puntuación +1,00» on SNOW 1BOL); its scale says −1 and +1, without «Venta» or «Compra», in grey, like the two examples «Puntuación más alta» and «Puntuación más baja»;
  - the sliders don't paint the Compraría, Vendería and Esperaría zones, which would tell what the strategy would do: their legend keeps «Umbral comprobado en el camino actual», and their help says you see which result is reached;
  - «Ver todas las reglas en frases» puts them in one group, «Resultados», highest score first («Da esta puntuación cuando se cumplen estas 2 condiciones a la vez:»).
- Never 0.55 and −0.9, the 2024 scripts' levels, for the visitor: they only apply to a full script that doesn't state its own.

**Texts and languages:**
- Under the title, a line explains the strategy's pattern in the page language: es and en from `static/trees/features.json`; the other six from `pat` in `static/trees/ui.json`. It follows the page direction: in Arabic right to left, even when starting with a Latin name («WaveTrend…»). An untranslated pattern would show in English, marked as English (`lang="en"`).
- Each value's description (hovering a box, tapping it, or its «i») is in the page language: es and en from `static/trees/features.json`; the other six from `featDesc` in `static/trees/ui.json`, all 225. A missing one would show in English, marked (`lang="en"`, `dir="ltr"`).
- **Indicator names:** boxes, sliders and the path use the value's name if it belongs to one of the strategy's patterns (the fifth field of each value in `static/trees/features.json`; in the other six languages, `feat` in `static/trees/ui.json`). A name two patterns share carries its own in the key (`d@Wave_Trend_Calculation`: WaveTrend's `d` isn't the stochastic RSI's %D). A 2026 generator value divided by the close (`macd__close`) takes the value's name without `__close`, and its explanation adds «Tal como lo ve el modelo: dividido por el cierre de la vela.». `features.json` names, with 216 of its 225 entries, every value the catalogue's trees use (the other 9 are TMA Overlay's, a pattern none of the 94 uses any more: it belonged to four of the intraday stock strategies that left on 26 Oct). They are written from what the generator's code computes, and a test fails if a published preview asks about an unnamed one. An unnamed one would show its code and «Valor de este indicador tal como se usó al entrenar el modelo.».
- **Arabic:** signs (−1, +1, VI+, DI−, %K) carry a left-to-right mark, and a score's + is placed by the language's format, like the − («+0.89», not «0.89+»). The «Resultado del árbol» scale runs left to right, like its bar and the sliders, each end in its language.

**Controls:** the design's:
- **Árbol | Bloques** (tabs with `aria-selected`: a screen reader says which is on);
- **Visitante | Propietario** (`aria-pressed`). If the strategy isn't yours, Propietario explains how to get it: signed out, with **Entrar** (goes to `/mine`, not back to the tree); signed in, that it isn't among your purchases. Both with **Comprar para desbloquear** (**Conseguirla gratis** on a free one);
- click a question or its Sí / No;
- the results, with their rule (hover; 📱 tap). For a screen reader each result box is named after what it shows («Esperar −0,45», «Puntuación +0,89»), in the page language;
- drag the tree with the mouse. It opens on its first question, and what is pressed takes the view to the end of its path (EF-31);
- the indicators' sliders, and **No | Sí** on true/false ones. Values that come from one indicator (MFI − 80, MFI − 20 and the money flow ratio from the MFI; %K − 3 and %D − 3) move together, by hand and in the examples (EF-19);
- each indicator's «i», with its explanation, value and thresholds. For a screen reader the «i» is «¿Qué es macd__close?» and an explanation's × «Cerrar», in the page language;
- the buy and sell examples («Puntuación más alta» and «Puntuación más baja» without levels): they set the values that lead to the visible tree's highest or lowest result. With levels, the buy example can end in an Esperar result if no result in the visible part reaches the script's buy level;
- «Ver todas las reglas en frases (N)» and «Volver a la ficha técnica».

**Buy and download buttons:**
- **Comprar para desbloquear** (in the paid-branches notice, the Propietario box and a branch's lock) only adds to the cart, and its label follows the page's cart: with the strategy in the cart (alone, in a bundle or in the pack already added), «Añadida al carrito», which doesn't add it again; removed with the header button, «Comprar para desbloquear» again, which re-adds it. It doesn't go to the cart.
- **Ya es tuya** (signed in; API #15, as on the strategy page): in visitor view, the notice says «N ramas de este árbol están en la parte de pago. Ya es tuya: el árbol completo y todos los árboles de su bosque están en la vista de propietario.» and a branch's lock «Ya es tuya: esta rama y el árbol completo están en la vista de propietario.». Its button, **Ver como propietario**, switches to that view and leaves focus on **Propietario**. Never adds to the cart or claims again, free ones included.
- On a free strategy, the tree says «Script completo» and «Conseguirla gratis», which opens screen 6. On a free one that isn't yours, owner view says it is claimed free by email and which email to sign in with (the claim's), with **Entrar** (signed out) and **Conseguirla gratis**; never «compraste» or «Cómprala».
- **Descargar .pine** (owner) opens its download link (API #10) or, without one, Mis estrategias.

**States:**
- **Loading:** until the page has the strategy's row, nothing (as on screen 3); then the tree's loading message. For the owner, while the full script arrives (API #17), the box and the lock say «Cargando el árbol…», with **Descargar .pine**, over the preview's tree.
- **Error:**
  - if the tree code doesn't arrive, the notice `errShopNetwork` and the tab stays empty. To retry, click Cómo decide again (the tab or the strategy page's button) or return to its tab (from the overview, another page or Back): the page asks again at another address (`tree.js?retry=N`), because the browser remembers the failure; never by itself. When it arrives, the notice goes away. If what failed was a piece of the tree (`views/tree/…`), only a reload helps;
  - if its data doesn't arrive, the tree's error message with the reason («No se pudo cargar el árbol: …»);
  - if the owner's full script doesn't arrive (API #17 answers `errFileMissing`, or `errUpdateExpired` for someone holding an earlier version of an expired strategy that has a newer one, or the network fails), the owner box says so in amber: «Vista de propietario: no pudimos cargar tu script completo. Descárgalo desde Mis estrategias o inténtalo más tarde.», with **Descargar .pine**. The preview's tree shows, and a branch's lock offers the same; in owner view, never «Comprar para desbloquear». If the file is missing from the shop, **Descargar .pine** goes to Mis estrategias with the notice «El fichero de esta estrategia no está disponible ahora. Escríbenos y te lo mandamos.».
- **Done:** the tree.

📱 The sliders go above the tree. Tapping a box opens its explanation and brings the path to it; the explanation stays open even if the page and tree move by themselves right after, and closes with its × or when the page or tree is scrolled.

**Differs from the design:**
- Results are read with the levels the script trades with (owner: their full script's; visitor: `levels.json`, E9), not the preview's `// buy|sell` comments, which mark ±0.7 everywhere.
- The score-only state (no levels), the owner's amber box when the script doesn't arrive, and visitor view not selling what is yours: none is in the design, which always says buy, sell or wait.
- In Arabic the «Resultado del árbol» scale runs left to right, like its bar (in the design «بيع −1» sat under the +1 end, a buy's); the sliders, too.
- Result boxes are named after what they show; the design named them by their Pine line (`ret := 0.452000 // buy`), so a screen reader heard «buy» where the box says Esperar.
- Every catalogue pattern and every value its trees use has its name and explanation in all 8 languages; the design had 7 patterns, in es and en.
- «Comprar para desbloquear» follows the page's cart; the design kept its own «Añadida al carrito».
- «Vista de propietario: este es el árbol completo», without «primer»: the owner sees and picks any tree of the forest.
- The sentence under the three steps counts the forest's trees; the design tells every strategy «La estrategia combina muchos árboles como este…».
- On a phone, a tapped box's explanation stays open; in the design it closed at once.
- The «i» and the explanations' × speak the page language; the design says «What is …?» and «Close» in all.

---

## 5 · Cart and checkout

**Files:** `views/lite.js` (the floating cart), `views/pro.js` (the strip) and `lib/vals_cart.js`.

**The cart** [Browser `edgefolio-cart-v1`] keeps the strategies, bundles, the pack and the code. Each change asks for a quote (API #7) 120 ms later, except the one that empties it (then the quote is dropped); only the newest response counts. Until the first one is in, the amounts say «…» (EF-20). «Carrito · N» counts every strategy, those in a bundle included.

![Pro's strip with a bundle, two strategies and the code demo20: the ladder and what is missing for 20 %](img/edgefolio_es_strip.png)

<sub>A cart of the same amount as the design's (237 US$; there, three strategies at 79 US$): «Inicio en cripto» (119 US$) and two 59 US$ strategies, with «demo20»: «15 % de descuento por volumen + 20 % con el código» and «Añade 53,01 US$ más para llegar al 20 %». Screenshot of 2026-10-26: its trust row still says «Factura por correo»; the shop says «Recibo por correo» (below, «Trust row»).</sub>

| Element | Behaviour |
|---|---|
| «Carrito · N» | — |
| ¿Tienes un código? (Lite) / Code + **Aplicar** | The code goes to the server on **Aplicar** or Enter (not while composing in Chinese or Hindi). Case and spaces don't matter; the box takes 64 characters at most. By `code_status`, «Código de descuento aplicado» or, in red, «Código no válido: sin descuento». An invalid code stops applying but stays typed in the box. With an empty cart nothing shows until something goes in. Applying the same one again doesn't clear the message, and an empty box removes the code. In Lite the box no longer closes, and is open on arrival if a code is applied. [Server] After 20 invalid codes in an hour from one IP (an IPv6 /64), any code gets `errTooMany` (429) until the hour is up; without a code the quote still works |
| Ladder (Pro) | Tiers come from API #1. «Añade X más para llegar al Y %» uses `next_tier.missing` (see below the table). No tier yet: «Aún sin descuento por volumen» (with a code, «Aún sin descuento por volumen + 20 % con el código»); past the last one, «Descuento máximo alcanzado»; when the cap already leaves the next tier nothing to add, no «Añade …». With a flat-price code there is no ladder: «Aún sin descuento por volumen», no «Añade …», and the subtotal crossed out if the price goes down |
| Totals | The subtotal crossed out only with a discount, and the total. In local currency, «≈ …» («≈» sticks to the amount: never alone at a line end) and «Pagas X US$ con PayPal» |
| Trust row | «PayPal: nunca vemos tu tarjeta»; «Enlaces: 7 días, 10 descargas», with API #1's figures, plural-aware («1 día»; in Arabic, «الروابط لمدة يومين وحتى 11 تنزيلًا»); «Recibo por correo» (it said «Factura por correo» until 2026-11-25: it is a receipt, without tax details); the contact email (`CONTACT_EMAIL`, sales@tuisku.ai) |
| **Vaciar carrito** (Pro) | Removes strategies, bundles and the pack from the cart, with the toast «Carrito vaciado» and its «Deshacer» (EF-30). The «Arma tu pack» picks stay on its card, and the code stays, with its message |

On the ladder: a tier counts only above its amount. Hence 53,01 US$ where the design says 53,00 (with the same 237 US$ cart), and 160,01 US$ with an empty cart.

![Pro in Spanish with two strategies in the cart: the total in euros and what is paid in dollars with PayPal](img/edgefolio_pro_es.png)

<sub>In local currency: the total in euros and, below, «Pagas … US$ con PayPal». Lite's floating cart, with a code, is in screen 1.</sub>

**Discounts** [Server]:
- By tier: over 160 US$ → 15 %; over 290 → 20 %; over 500 → 25 %; over 1,000 → 40 %; over 2,500 → 70 %.
- A code adds its percentage to the tier's, with a 70 % cap on the total (`MAX_DISCOUNT`): the code only takes what is left up to the cap. In the 70 % tier it takes nothing, and Pro's strip says just «70 % de descuento por volumen», without «+ N % con el código» (still «Código de descuento aplicado»). The quote gives what each part takes after the cap (`tier_rate`, `code_rate`).
- A flat-price code sets that price on each loose strategy, and then no tier applies; bundles and the pack keep their price. Since 2026-11-15 no loose strategy goes below the cap, and if the cart would cost less without the code, it is charged as without it.

**Pay:**
1. With an empty cart there is nothing to press: Pro shows **Pagar** like the design, but grey and off (EF-30).
2. API #8 creates the PayPal order for the server's total. **Pagar** goes busy (grey, with a spinner), so a double click doesn't create two orders. With something the account owns in the cart (`errAlreadyOwned`, below), no order: **Pagar** is pressed again once the page has removed it.
3. The browser goes to PayPal (`approve_url`).
4. Approved, PayPal returns to `/thanks?token=<order>` (screen 7).
5. Cancelled, back to `/?checkout=cancel`: the shop in its mode, cart and code intact, no notice. With the browser's Back button, **Pagar** is freed.

**States:**
- **Empty:** Lite doesn't show the cart; Pro shows «Carrito · 0», «Aún sin descuento por volumen», «Añade 160,01 US$ más para llegar al 15 %» and a total of 0 (in local currency, «≈ 0 €» and «Pagas 0,00 US$ con PayPal»).
- **Loading:** the previous quote shows until the new one arrives; **Pagar** is busy while the order is created.
- **Error:**
  - invalid code;
  - a notice with `errPackSize`, `errNothingToPay`, `errPayPal`, `errTooMany` or `errLater`. E.g. a saved pack holding a strategy that is now free gives `errPackSize`; a saved cart of only strategies that are now free totals 0 US$, and **Pagar** gives `errNothingToPay`;
  - `errBundleOverlap` never comes from the page: on arrival, of two bundles sharing a strategy the first is kept;
  - strategies or bundles no longer sold leave the cart by themselves, no notice; a saved code the server can't take (over 64 characters) is forgotten;
  - [Server] signed in, a loose strategy the account owns (a cart from before signing in, or from another tab) isn't quoted or charged: quote and order answer `errAlreadyOwned` (409) with its ids. The page removes it from the cart, quotes the rest again and shows «Carrito actualizado»: «Lo que ya es tuyo no se vuelve a cobrar: lo hemos quitado del carrito. Está en Mis estrategias.». In a bundle or the pack it is still sold.
- **Done:** PayPal.

📱 The floating cart sits 76 px above the edge, over the bottom bar.

**Differs from the design:**
- Real PayPal (in the mock-up **Pagar** goes straight to Thanks), **Pagar** busy while the order is created, and the server's figures: the ladder says 53.01 instead of 53.00, and with the cap the strip adds only what the code takes (the mock-up ignores the cap).
- Enter applies the code.
- What the account owns isn't sold loose, and «Carrito actualizado» (owner's decision E8): not in the design.
- The trust row says the settings' days and downloads, plural-aware; the mock-up writes them fixed.

---

## 6 · Free strategy by email (dialog)

**Files:** `views/dialogs.js` and `lib/vals_pages.js`.

<table>
<tr>
<td width="50%"><img src="img/edgefolio_free_error.png" alt="The dialog with a mistyped email: the message under the field and the red border"></td>
<td width="50%"><img src="img/edgefolio_es_free_sent.png" alt="The dialog after sending: «Hecho. Mira tu correo: el enlace vale 7 días.»"></td>
</tr>
<tr>
<td><sub>A mistyped email: the core's text under the field, with a red border.</sub></td>
<td><sub>Done: the link goes by email, never in the response.</sub></td>
</tr>
</table>

1. **Opens** with **Descargar** on a free strategy (screens 1–3), or «Conseguirla gratis» in the tree (focus: «Keyboard»).
2. **The newsletter box** starts **unticked** every time the dialog opens.
3. **Enviarme el enlace:**
   - **Empty email:** `errEmailRequired`, under the field with a red border (core text).
   - **Mistyped email:** `errEmailInvalid`, likewise (core text).
   - **Well-formed email:** sent (API #12). If the server refuses the address, the error also goes under the field. Other refusals are notices, with the dialog open: `errFreeDaily` (more than 10 a day for the same email by the same requester, the account or the IP, or 20 a day for that email from everyone; since 2026-11-15), `errTooMany` (more than 20 an hour from the same IP), `errFileMissing` (the script isn't on the server), `errNotFree`, `errUnknownStrategy` or `errLater`.
   - **While it waits** (since 2026-12-22, EF-8): the button turns grey with a spinner (`aria-busy`, `aria-disabled`, like «Pagar»); a second click or Enter sends nothing more.
   - **Done:** «Hecho. Mira tu correo: el enlace vale 7 días.» and **Volver a la tienda**, which takes focus (on a touch screen, the dialog itself). Signed in and sent to the account's own email (or one it proved), also **Ir a Mis estrategias** (since 2026-12-22, EF-5): it is already there. The days are `DOWNLOAD_DAYS` (API #1), plural-aware («1 día»; in Arabic, «11 يومًا»).
   - **Again:** the typed email stays in the field until reload. Signed in, the field isn't prefilled with the account's email.
4. **The email** («Tu estrategia gratis: …») carries the .pine and .zip links (7 days, 10 downloads) and the Mis estrategias link. The link never goes in the server's response.
5. **With the box ticked,** the email asks to confirm the newsletter (double opt-in, GDPR) and carries an unsubscribe link (`/api/news/unsubscribe`, which deletes the sign-up and leads to `/?news=unsubscribed` and «Baja hecha»; since 2026-11-15).
   - The confirm link leads to `/?news=confirmed` and «Suscripción confirmada».
   - Expired (it lasts 30 days) or already used: `/?news=expired` and «Ese enlace de confirmación ha caducado».
   - If that email already confirmed the newsletter, the email has no confirm link.
   - [Server] The daily `purge` task (04:00 Madrid) deletes sign-ups unconfirmed for 30 days and free claims whose link expired 90 days ago.
6. **Where the strategy shows:** signed in and sent to the account's own email (or one it has proven), in Mis estrategias at once; the tree switches to owner view and its card and strategy page say «Ya es tuya», without reload. Sent to another address, or signed out: once an account proves that email (screen 8).
7. **Closing:** **×** («Cerrar») or **Esc**; a click outside doesn't. **Enter** sends (not while composing Chinese or Hindi).

**States:**
- **Empty:** the form.
- **Loading:** the button turns grey with a spinner and doesn't send again while waiting.
- **Error:** under the field, or as a notice.
- **Done:** the green message.

📱 If it is taller than the screen (a phone on its side, 844×390, in German or with a notice on top), the dialog scrolls inside: «Enviarme el enlace» is always reachable.

**Differs from the design:**
- The newsletter box starts unticked every time (the design keeps it as it was), and is a button that Tab and Space reach (not in the design).
- It scrolls inside when it doesn't fit, and keeps the keyboard; the design does neither.
- The link really goes by email; refusals show under the field or as notices (the design has no notices).
- «Hecho» says the settings' days, plural-aware; the mock-up writes 7.

---

## 7 · Thanks (/thanks)

**Files:** `views/thanks.js`; the install tutorial is in `views/dialogs.js`.

<table>
<tr>
<td width="50%"><img src="img/edgefolio_install.png" alt="Right after paying: the install tutorial, step 1 of 5"></td>
<td width="50%"><img src="img/edgefolio_thanks.png" alt="The Thanks page: the order and one row per strategy with its downloads"></td>
</tr>
<tr>
<td><sub>The first time, the install tutorial opens by itself.</sub></td>
<td><sub>Once closed: the order, «Descargar todo» and one row per strategy.</sub></td>
</tr>
</table>

1. PayPal returns to `/thanks?token=<order>`. Without `token`, the page goes to the shop.
2. **The capture** (API #9) captures the order and returns the receipt.
   - Repeating it (a reload, say) doesn't charge again. If the capture call fails, the server first asks PayPal about the order: a capture PayPal made without its answer arriving counts as done (since 2026-11-14).
   - The first capture emails the receipt: the lines, the total, the Mis estrategias link with how to see a purchase made without an account (confirm the email in «¿Compraste sin cuenta?»), the links' days and downloads, and the contact address for an invoice with tax details. It goes to the email of the account that bought or, signed out, to the PayPal one.
   - Email amounts are in English format («47.45 USD»), also in Spanish: per-language formatting on the server is asked of the core (`CAMBIOS.md`, «Para el núcleo» 8).
3. **This browser's cart** empties with the capture that pays the order (`paid_now`): strategies, bundles and the pack. The applied code stays. Opening the Thanks page again (history, a bookmark), or in another browser, doesn't touch the cart. While capturing, the cart doesn't ask for a quote: signed in, what was just paid is already the account's, and the server would refuse it (`errAlreadyOwned`).
4. **The order:** the total in USD and «Pagado con PayPal · Pedido <PayPal id>». The capture also returns the payer's masked email, only to whoever may see the links; the page doesn't show it.
5. **The links:**
   - **Who sees them:** the browser that placed the order, the account that placed it or, for a guest order, an account that proved its email (the order's or the PayPal one). They see one row per strategy (bundle ones included) with:
     - **.pine** and **.zip** (API #10);
     - **Ficha técnica ↗** and **Cómo decide ↗**, in a new tab.

     Above, **Descargar todo** (API #11): one .zip with the .pine of each link still valid; spent or expired ones are left out, no notice. Each download spends one of the link's 10.
   - **Anyone else** sees «Tus enlaces están en Mis estrategias» (`linksHiddenTitle`, `linksHiddenText`), with **Entrar para descargar** (`signInToDownload`). Signed out, the button goes to sign-in (`/login?next=/mine`; the core offers password, email link or passkey) and then to Mis estrategias; signed in as another account, straight to Mis estrategias.
   - **A spent or expired link** (a click here or a link in an email) leaves this page: signed out to the shop, signed in to Mis estrategias, with a notice of the reason: `errDownloadLimit`, `errLinkExpired`, `errLinkNotFound`, `errStrategyGone` (the strategy left the catalogue, like the 49 intraday stock ones on 26 Oct 2026), `errFileMissing` (the script isn't on the server), `errFormatCheck` (a zip with a format that fails its check: not handed over, no download spent; the .pine still comes down) or, for an earlier version of an expired strategy that has a newer one, `errUpdateExpired`. A `HEAD` request (a mail scanner, a link preview) only looks, without spending a download.
6. **The install tutorial** (5 steps), only with the links visible:
   - opens by itself until it is closed once [Browser `edgefolio-install-v1`];
   - uses the order's first strategy: its file, its chart and «Abrir TICKER en TradingView» with its interval;
   - **×**, **Esc** or **Listo** close it; a click outside doesn't;
   - swipes like the tour, also with the mouse from its step 2 TradingView logo;
   - reopens with **Ver el tutorial** (from step 1) or the step boxes (from that step).

   With hidden links there is no «Añádela a TradingView» block nor **Ver el tutorial**, and the tutorial doesn't open: links and tutorial are in Mis estrategias.
7. **Ir a Mis estrategias** (signed out, sign in first) and **Volver a la tienda**: signed in, what was just bought already says «Ya es tuya» on its cards, without reload.

![The Thanks page opened in another browser: the order, without links, with «Entrar para descargar»](img/edgefolio_es_thanks_other.png)

<sub>A paid order opened in another browser: «Tus enlaces están en Mis estrategias» and «Entrar para descargar», no install block.</sub>

**States:**
- **Loading:** only the core's bar and footer: there's no order to show until the capture answers.
- **Error:** a notice, and the shop.
  - `errPayment` (PayPal didn't capture the order's amount), `errPayPal`, `errUnknownOrder`, `errAccountClosed` (the account that placed the order was deleted while paying: not captured) or `errStrategyGone` (a strategy of the order left the catalogue while paying: not captured): back to the shop.
  - `errPayPalCapture` (PayPal hasn't confirmed the capture), `errPaymentPending` (PayPal is reviewing it) or no network: the shop shows, but the address keeps `/thanks?token=…`, so a reload asks again; the notice says not to pay again.
- **Done:** the order and its links.

**Differs from the design:**
- The order number is PayPal's, not «EF-xxxxx».
- Links expire, are counted, and only the buyer sees them.
- With hidden links, no install block (the design has no such state).

---

## 8 · Mis estrategias (/mine)

**Files:** `views/mine.js` and `lib/vals_pages.js`.

<table>
<tr>
<td width="50%"><img src="img/edgefolio_mine_proof.png" alt="Mis estrategias on opening the email's link: confirm that the email used to pay belongs to the account"></td>
<td width="50%"><img src="img/edgefolio_mine.png" alt="Mis estrategias: each purchase with its .pine and .zip, its strategy page and Cómo decide, and the favourites"></td>
</tr>
<tr>
<td><sub>Bought without an account: the email's link asks whether that email belongs to the account.</sub></td>
<td><sub>Once confirmed, that email's purchases show in the list.</sub></td>
</tr>
</table>

**Sign-in:**

![The core's sign-in page: password, email link, passkey and sign-up](img/edgefolio_es_login.png)

<sub>Signed out, `/login?next=/mine` (core 0.31): password, «Entrar con un enlace por correo», «Entrar con una llave de acceso» and «Regístrate aquí».</sub>

- Needs a session. Without one, the core goes to `/login?next=/mine`, and every way out of that page returns here:
  - email and password («Entrar»);
  - «Regístrate aquí» (`/register?next=/mine`): the new account lands straight on `/mine`;
  - «Entrar con un enlace por correo» (core 0.26, `/cuenta/enlace?next=/mine`): an email with a link and an 8-digit code, valid 15 minutes and once. The link asks to press «Entrar»; the code is typed on the screen that asked for it. An email without an account creates one;
  - «Entrar con una llave de acceso» (core 0.31), with a passkey the account already has; shown with `ZLECITOOL_PUBLIC_URL` on `https` (in development, on `localhost`).
- The first time an account with a password signs in by link without having proven its email, the password stops working (the core warns first) and its other sessions close. The core then goes to «Mi cuenta», not `/mine`.
- With a second factor on the account (core 0.31), the core asks for the code before returning. The shop doesn't require it: `tool.json` doesn't ask for it.
- [Core] At most 3 links per email and 10 per IP an hour. Then `errTooManyResets` («Ya se han pedido varios enlaces. Prueba otra vez dentro de una hora.»).
- Signing in by link proves the email for the core, not for the shop: «¿Compraste sin cuenta?» still shows.
- On sign-in, the browser's favourites move to the account (API #21), then the list is read (API #15).

**What belongs to the account** [Server]:
- what it did while signed in (a free claim, only if sent to the account's own email or one it has proven);
- what was done without an account with an email the account has proven in the shop. A proof lasts 12 months; then it is asked again (since 2026-11-15).

Nothing ever comes in just because it matches the sign-up email.

**One row per strategy**, even if bought twice or its link renewed; newest on top:
- «Comprada el …» or «Descarga gratuita el …», with the date of the first time, and the order if paid.
- «Enlace válido N días más» or «El enlace caducó». It also expires after the 10 downloads, and an earlier version's link stops working when there is a newer one and the paid strategy has expired (it would give the new one).
- **.pine** and **.zip**, while the link works.
- **Pedir un enlace nuevo**, once the link no longer works (API #16).
  - Gives another 7 days and 10 downloads.
  - Date and order stay; the script is today's version.
  - With a link still valid, nothing changes; two clicks at once give one link.
  - [Server] With a newer version and the paid strategy expired, none: the shop keeps one script per strategy, today's. It answers `errUpdateExpired` («Esta estrategia caducó: su versión nueva ya no está incluida en tu compra.»); the strategy can then be bought again.
  - [Server] A free claim of a strategy that has since become paid isn't renewed: `errNoLongerFree` («Esta estrategia ya no es gratis: para tener un enlace nuevo, cómprala.»). Its link serves the claimed version until it expires; after that the strategy can be bought (2026-11-15).
- **Obtener la actualización · vN**, if there is a newer version than the link's and the strategy hasn't expired (its «Expiry date», screen 3, item 7). Same call, no charge: the update is free until then (owner's decision of 26 Oct 2026). After that it doesn't show, and API #16 doesn't give the new version (`errUpdateExpired`). On a free one it always shows, while it stays free. Today all are v1: it shows to nobody.
- **Ficha técnica ↗** and **Cómo decide ↗**, in a new tab.
- A download link that no longer works, opened in a tab (the email's or Thanks'), comes back here with the reason in a notice (screen 7, «The links»). Signed out, to the shop.
- A free claim's row goes 90 days after its link expired (the `purge` task, screen 6).

**¿Compraste sin cuenta?** (`proofTitle`, `proofText`). Shows while the account's email isn't proven in the shop (`proof_needed`), or after a used or expired link; once sent, it stays with `proofSent`. Since 2026-12-22 (EF-11) it is **folded**: its title is a button (`aria-expanded`) that opens the rest; a used or expired link, or «Hecho», opens it.
1. Type the email; by default the account's. «Enviarme el enlace» or **Enter** → API #18 → `proofSent` («Hecho. Revisa ese correo: el enlace vale 24 horas.»), and the field goes. The answer is always the same, so it doesn't reveal whether anything was bought with that email (nor whether it went out: nothing goes to an address that already got 5 that day from any account, again within 60 seconds, or with 5 already pending on the account).
   - **Empty or mistyped email:** not sent. Under the field, with a red border, `errEmailRequired` or `errEmailInvalid` (core texts); typing clears it. If the server refuses the address (its rule is stricter), `errEmailInvalid` under the field too. Other refusals are notices: `errTooMany` (more than 10 in 10 minutes from one IP), `errLater`, or `errLoginRequired` if the session closed.
   - The field can be emptied for another email (the account's doesn't come back); **Enter** doesn't send while composing (Chinese, Hindi).
   - **Done:** `proofSent`, which stays, also when the block came from a used or expired link. A screen reader hears it: it sits with the block's title in a live region (`aria-live`) already on the page before the link is asked for.
   - If the email is already proven on this account (`emails` of API #15), the page doesn't call API #18: the notice «Ya está confirmado» (`proofProvenTitle` / `proofProvenText`) shows. The block stays for another email, and typing clears the notice. (If API #15 hasn't arrived yet, the call goes and the server answers as always, sending nothing.)
2. The email («Confirma tu correo en Edgefolio») carries `/mine?proof=<token>`, valid 24 hours, once, and only for this account. Opened signed out, the core asks to sign in and returns to `/mine?proof=<token>`.
3. On opening, the page asks which email it is for (API #19) without spending it: «Confirma tu correo» (`proofConfirmTitle`), the `proofConfirm` text and the «Sí, <correo> es mío» button (`proofAs`), with the Privacidad link. A reload doesn't spend the link.
4. The click confirms (API #20): `?proof=` leaves the address and the list is read again with that email's orders and free downloads. If the proven email is the account's, the block goes; if another (e.g. the PayPal one), it stays, because the account's isn't proven yet.
5. A used, expired or other-account link brings the block back with `errProofExpired` inside, as an orange note (not a floating notice), and the form to ask for another. Same when reopening an already confirmed link.

**Favourites:**
- The account's (API #15).
- The alerts **Versión nueva**, **Bajada de precio** and **En un pack** and the ♥ change at once and are saved with API #21 / #22. If the server doesn't save (a 401 because the session closed in another tab, or another failure), they revert to the account's state, the favourite back in its place in the list, with a notice (on 401, `errLoginRequired`).
- [Server] Alert emails go out daily at 09:00 Madrid, by the `send_alerts` task on the core's clock (`"schedule"` in `tool.json`), once across all processes and servers; `flask --app app edgefolio send-alerts` runs it by hand. Their links use `ZLECITOOL_PUBLIC_URL`: without it, in production, none go out. Only to an email proven in the shop («¿Compraste sin cuenta?»): signing in with the core's link isn't enough. Never to a deleted account (`privacy.closed`).

**Buttons:**
- **Añádela a TradingView** opens the install tutorial with the list's first strategy (or the one just bought, if coming from Thanks). Only when the account has one (API #15).
- **Volver a la tienda.**
- **Salir** (`signOut`), next to «Has entrado como …», signs out and goes to the shop.

**Mis datos** (core 0.30): not on this screen. Downloading the data and deleting the account are in the account menu → «Mi cuenta» → «Mis datos» (`/cuenta/datos`).
- The shop's part is exported and erased by `edgefolio/your_data.py`: what was done signed in and what was done without an account with a proven email. There the account's own email also counts if the core proved it (sign-in by link); Mis estrategias, instead, needs the shop's proof.
- On account deletion, orders stay (tax law requires them), without the email, the PayPal one or the buyer cookie's hash. The rest goes: free downloads, favourites, email proofs and, for each proven email, its newsletter sign-up and its mailbox row (`edgefolio_mailbox`).

**States:**
- **Loading:** until API #15 arrives: the title, «Has entrado como …» with **Salir**, the Favoritas box and **Volver a la tienda**; no rows, no proof block, no «Añádela a TradingView». Meanwhile the favourites don't claim there are none.
- **Empty:**
  - no purchases: no list and no «Añádela a TradingView» (not designed);
  - no favourites: «Pulsa el corazón de una estrategia para seguirla.», once API #15 has arrived.
- **Error:**
  - a 401 on opening (API #15) or with the proof link (API #19) goes to sign-in;
  - with the session closed in another tab, an alert, the ♥, «Pedir un enlace nuevo» or «Enviarme el enlace» leave `errLoginRequired` («Tu sesión ha caducado. Vuelve a entrar para seguir.») and the page stays;
  - other refusals, a notice.
- **Done:** rows and favourites.

**Differs from the design:**
- Needs an account.
- Has the «¿Compraste sin cuenta?» block, which says under the field what is wrong.
- **Salir** next to «Has entrado como …»: not in the design.
- With nothing on the account, no «Añádela a TradingView»; in the design Mis estrategias always has purchases.
- A new link gives today's version, not the purchased one.
- «Obtener la actualización» only while the strategy hasn't expired; in the design, always.

---

## 9 · Phone (390 px) with the bottom bar

**File:** `views/phonebar.js`. Shows below 640 px.

<table>
<tr>
<td align="center"><img src="img/edgefolio_phone.png" alt="Lite on a phone, with the bottom bar" width="240"></td>
<td align="center"><img src="img/edgefolio_phone_cart.png" alt="The floating cart and the Compare pill, above the bottom bar" width="240"></td>
<td align="center"><img src="img/edgefolio_phone_tree.png" alt="Cómo decide on a phone: the three steps that explain it and the tree's result" width="240"></td>
</tr>
<tr>
<td><sub>Lite, with the bottom bar.</sub></td>
<td><sub>The floating cart and Compare, above the bar. Screenshot of 2026-10-26: «Invoice by email» is now «Receipt by email» («Recibo por correo»).</sub></td>
<td><sub>Cómo decide without levels (SNOW 1BOL has one tree): the three steps and, below, «The strategy has one tree, this one…»; «Score +1.00» in the tree's result; further down, the sliders, above the tree.</sub></td>
</tr>
<tr>
<td align="center"><img src="img/edgefolio_es_phone_pro.png" alt="Pro on a phone: the core's bar in four rows, the cart strip and the start of the panel" width="240"></td>
<td align="center"><img src="img/edgefolio_es_phone_mine.png" alt="Mis estrategias on a phone, with «Mías» in blue" width="240"></td>
<td></td>
</tr>
<tr>
<td><sub>Pro: the core's bar in four rows, the cart strip and the start of the panel.</sub></td>
<td><sub>Mis estrategias, with «Mías» in blue.</sub></td>
<td></td>
</tr>
</table>

| Button | What happens |
|---|---|
| **Tienda** | The shop, at the top. Blue if you're already there |
| **Buscar** | The shop with the cursor in its search (`data-search`). In Lite, the shop at the top; in Pro, the search just under the fixed bar |
| **Carrito** (with count) | In Pro, the cart strip, under the bar. In Lite nothing moves: the floating cart is already in view. From another page, the shop at the top |
| **Mías** | Screen 8. Blue when there. Signed out, the core's sign-in page (`/login?next=/mine`), which has no bottom bar |

**Sizes and placement:**
- The bar is 61 px, its buttons 44 px tall.
- The bar carries `data-zt-bottom` (core 0.28): the shell measures what it covers and leaves that room under the footer. The footer ends just above the bar.
- The floating cart and the Compare pill sit 76 px from the edge, notices above them. In Lite, with something in the cart, «Comparar · N» goes inside the floating cart.
- With a dialog open, the backdrop covers the floating cart and the bar: the notice goes to the top, and the dialog moves down or shrinks so as not to sit under it. «Enviarme el enlace» stays in view; with the phone on its side (844×390), the free dialog scrolls inside to it.

**How the page adapts:**
- The core's bar takes four rows (165 px) and stays at the top on scroll.
- Cards in one column.
- Pro's panel goes above the list, and the Tabla scrolls sideways inside its box: the page doesn't.
- Dialogs take the width minus 16 px per side (358 px), and their backdrop covers the bottom bar. On open, focus goes to the dialog itself, without keyboard or outline.
- The bottom bar shows on the shop (Lite and Pro), the strategy page, Cómo decide, Thanks and Mis estrategias. The core's pages (sign-in, «Mi cuenta», «Mis datos») don't have it.
- No screen scrolls sideways at 390 px, Arabic included.

**Differs from the design:**
- The bar carries `data-zt-bottom` and the core's shell leaves its room under the footer (core 0.28); the design puts a fixed 64 px gap behind the bar.
- Notices are the shop's (the design has none): above the floating cart and the pill and, with a dialog open, at the top.

---

## Keyboard

| Key | Where | Result |
|---|---|---|
| **Tab** | Bar | In order: «Edgefolio», the selected Lite \| Pro mode, Mis estrategias, Ver tutorial, TradingView, currency, language and Entrar (or the account). Then the strip and the page |
| **← → ↑ ↓** | Lite \| Pro | Switch mode, like a click, and focus goes with it. The group is a single Tab stop: the selected mode |
| **Enter**, **Space** | Lite \| Pro, TradingView, currency | Activate them |
| **Enter**, **Tab**, **Esc** | Language and account menus (core) | Enter opens, Tab walks its options, Esc closes. Leaving with Tab doesn't close it |
| **Esc** | Welcome tour, install tutorial | Closes it and marks it seen |
| **Esc** | Compare, pack picker, free dialog, Pro dropdown | Closes one at a time, in that order. From the dropdown, focus returns to its button |
| **Tab**, **Shift+Tab** | Tour, install tutorial, pack picker, Compare, free dialog | Wrap around inside the dialog |
| **→ / ←** | Both tutorials | Next or previous step (reversed in Arabic) |
| **Enter** | A Pro dropdown's button | Opens it; Tab goes to its search |
| **Enter** | Pro's min and max boxes | Applies the value |
| **Enter** | Code box (Lite and Pro) | Applies the code; not while composing (Chinese, Hindi) |
| **Enter** | Email in the free dialog and in «¿Compraste sin cuenta?» | Sends; not while composing (Chinese, Hindi) |
| **Tab**, **Space**, **Enter** | Newsletter box, «Solo GRATIS», filter rows, Tabla headers, each Tabla row's ticker | Reach and activate them: they are buttons |
| — | Floating notices | Only their × closes them; Esc doesn't |

- **Dialogs keep the keyboard.** On open, focus enters their forward button (**Continuar**, or **Listo** if the install tutorial opens on its last step), the search (pack picker), the × (Compare) or the email field (free dialog); on a touch screen, the dialog itself, without outline. While open, the page behind can't be reached (by Tab, mouse or screen reader) and doesn't scroll; notices can: their × works. On close (×, **Esc**, **Hecho**, **Empezar**, **Listo** or Compare's last column), focus returns to the opener. If it opened by itself (the first-visit tour, the /thanks tutorial) or that button is gone (the Compare pill, with no strategies left), focus goes to the page (`<main>`), and the next Tab continues from the start of the content.
- **Focus is visible** on everything clickable: the core's outline and, in the four search boxes (Lite, Pro, a Pro dropdown and the pack picker), their box, with the design's blue border and halo.
- **The × say what they do:** «Cerrar» (`dialogClose`, core) on the free dialog, Compare, notices, Lite's card explanations and the tree's; «Quitar …» (`removeName`) on each Compare column («Quitar NVDA · 1M00») and each active Pro filter («Quitar Símbolo: ADAUSDT, AVAXUSDT»). The tour and the install tutorial say «Cerrar el tutorial» (`tourClose`, core). In the design, the others are named «×».
