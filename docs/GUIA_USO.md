# Edgefolio user guide

**Edgefolio** is a shop of TradingView strategies: each one is a Pine Script script with its backtest. In the
shop you can filter them, see their curve, see how each one decides and download the script.

Written on 2026-12-04 against the published shop. Button and screen texts are quoted in Spanish, as the
screenshots show them.

- **Where:** [https://edgefolio.tuisku.ai](https://edgefolio.tuisku.ai)
- **Without an account** you can look at everything, buy and claim the free strategies. An account keeps your
  purchases together in **Mis estrategias** and saves favourites. It is the same account in every tuisku tool.
- **You pay with PayPal, in US dollars (USD).** The shop never sees your card.
- **Eight languages:** Spanish, English, Portuguese, French, German, Chinese, Hindi and Arabic.

> **Before buying.** Each strategy's figures are TradingView backtests on past prices. A strategy fitted to the
> past can do worse on new data: past results don't guarantee future ones. The shop itself says so in the
> «Riesgo de sobreajuste» notice.

---

## 1. Browsing the strategies

Top left you choose how to see the shop: **Lite** (cards, to start with) or **Pro** (filters and table). The
shop remembers the choice.

The first time, a **three-step tour** opens («Elige un mercado», «Lee la curva» and «Compra y cárgala en
TradingView»). Close it with the ×, with **Esc** or with **Empezar**, and see it again with **? Ver tutorial**.

![The welcome tour, step 1 of 3](img/edgefolio_tour.png)

### Lite

![Lite on arrival: the ticker strip, the search box, the tabs, the overfitting notice, the bundles and the first cards](img/edgefolio_es_lite.png)

- **The search box** finds by company, crypto, indicator or key as you type («eth» finds the cryptos against
  TetherUS).
- **The tabs:** «Destacadas», «Tasa de acierto», «Acciones», «Cripto» and «Gratis» (and «Novedades» when there
  are strategies from the last 30 days).
- **Each card** shows the backtest curve and its figures. The **?** of each figure explains it.
  - The **A–D grade** says how much evidence backs the backtest, from its closed trades: A from 100, B from 50,
    C from 25 and D below. Few trades, more risk of overfitting.
  - A click on the ticker or the curve opens its **strategy page** (section 2).
  - **♡** saves it as a favourite; **Comparar** puts it in the comparison table (up to 3).
  - **Comprar** puts it in the cart; on a free one, **Descargar** (section 5).
- **Ver más** brings the next 24.

### Pro

![Pro with the Símbolo dropdown open and the win rate from 60 %](img/edgefolio_es_pro_filters.png)

- **The filter panel:** «Solo GRATIS», 16 ranges (net profit, price, trades, win rate, profit factor…) with
  their histogram, and 5 dropdowns (symbol, timeframe, indicator, index and release date). Move the ranges with
  the handles or by typing the minimum and maximum (Enter applies).
- **Sort** by net profit, win rate, price or closed trades, highest first.
- **Three views:** «Filas», «Tarjetas» and «Tabla». In the Table, a click on a row expands it with its charts,
  the indicator's explanation and the buttons **Abrir en TradingView**, **Ficha técnica** and **Cómo decide**.
- Each active filter shows as a tag with its ×; **Borrar filtros** (or **Restablecer filtros**) removes them
  all.

### Compare

Tick up to three strategies with **Comparar** (on Lite's cards or in Pro's Table) and press the **Comparar · N**
pill. The best value of each row is in green (for the price, the lowest).

![Three strategies compared, with the best value of each row in green](img/edgefolio_compare.png)

---

## 2. A strategy's page and «Cómo decide»

![A strategy page: header, buy button, backtest, charts and results](img/edgefolio_strategy.png)

On the strategy page (`/s/…`) you have:

- the price and **Añadir al carrito** (or **Descargar**, if it's free);
- **Abrir en TradingView**, the symbol's page;
- the **timeframe** to set in TradingView («En TradingView, pon el gráfico en la temporalidad 1D.»): the
  strategy was trained on that interval;
- the backtest with its grade, the **versions**, the two charts and the 14 results;
- **Sobre el indicador:** what it measures and a link to its TradingView page;
- a **preview** of the script (cut) and the **formats** you get: .pine (for TradingView), .md (the rules in
  words), .py and .js (in beta).

The **Cómo decide** tab shows its decision tree step by step: each box asks a question about an indicator on
the chart; if the answer is Yes, the path goes up; if No, down; it ends in a result from −1 to +1 (a score or,
on strategies of several trees, an action: buy, sell or wait). It takes a few seconds to load.

![«Cómo decide» on a phone: the three steps that explain it and the tree's result](img/edgefolio_phone_tree.png)

---

## 3. Buying

### The cart

In Lite, the cart floats at the bottom as soon as you add something; in Pro it is the strip above the list. It
keeps what you add even if you close the page (in this browser).

![Pro's strip with a bundle, two strategies and a code: the discount ladder](img/edgefolio_es_strip.png)

- **Approximate price in your currency:** with a language of another currency, prices show rounded and with
  «≈» («≈ 67 €»), and the cart says what you really pay: «Pagas … US$ con PayPal». The currency button in the bar
  switches between your currency and USD.
- **Discount by amount**, automatic: over 160 US$, 15 %; over 290, 20 %; over 500, 25 %; over 1,000, 40 %; over
  2,500, 70 %. In Pro, the ladder says how much is missing for the next tier.
- **Discount code:** type it in «¿Tienes un código?» and press **Aplicar** (or Enter). It adds to the discount
  by amount, with a cap of 70 % in total.
- **Trust row:** «PayPal: nunca vemos tu tarjeta», what the links are worth (7 days, 10 downloads), «Recibo por
  correo» and the contact email.

### Bundles

- **Catalogue bundles** (for example «Top 5 por beneficio», «Inicio en cripto» or «Pareja Amazon»): several
  strategies for less than separately; each says how much you save. **Añadir pack** puts it in the cart.
- **Arma tu pack:** pick any 5 paid strategies for 249 US$. Open the picker with a slot or with **Añadir pack**,
  search, tick the 5 and press **Hecho**.

![Arma tu pack: the picker with five strategies chosen](img/edgefolio_pack.png)

### Paying

1. Press **Pagar**: the shop creates the order in PayPal for the total the server computes and takes you there.
2. Approve the payment in PayPal.
3. PayPal brings you back to the **Gracias** page (section 4).

If you cancel in PayPal, you come back to the shop with the cart and the code as they were.

Signed in, what you already own says **«Ya es tuya»** instead of the price and isn't charged again.

---

## 4. After paying: Thanks and installing

![The thank-you page: the order and one row per strategy with its downloads](img/edgefolio_thanks.png)

- **The order:** the total in USD and the PayPal order number. Reloading the page doesn't charge again.
- **One row per strategy** (a bundle's too) with **.pine** and **.zip**, its strategy page and «Cómo decide».
  **Descargar todo** downloads one .zip with all of them.
- **The links last 7 days and 10 downloads.** When they expire, ask for another in Mis estrategias (section 6).
- **The receipt** comes by email: to your account's address or, if you bought without an account, to your
  PayPal one.
- Only the browser that placed the order, or the account that placed it, sees the links. If you open the page
  elsewhere, you'll see «Tus enlaces están en Mis estrategias» and **Entrar para descargar**.

### The install tutorial (5 steps)

It opens by itself the first time, with your first strategy; open it again with **Ver el tutorial**.

![Right after paying: the install tutorial, step 1 of 5](img/edgefolio_install.png)

1. **Descarga y copia el script:** press .pine, open the file with Notepad or another editor, select all
   (Ctrl+A) and copy it (Ctrl+C). On a Mac, ⌘ instead of Ctrl.
2. **Entra en TradingView:** from a computer, at tradingview.com, with your account (the free plan is enough).
3. **Abre el gráfico correcto:** search for the symbol and pick the interval the tutorial says. The strategy
   was trained on that symbol and interval: use it only on that chart.
4. **Pégalo en el Pine Editor:** open it from the right sidebar, create a new script, select all the sample
   code, paste yours over it (Ctrl+V) and press «Save».
5. **Añádela al gráfico:** press «Add to chart». You'll see its buys and sells on the chart and its results in
   «Strategy Tester». On a phone it is under «Indicators» › «My scripts».

---

## 5. Free strategies

1. Press **Descargar** on a free strategy (the **Gratis** tab in Lite, or «Solo GRATIS» in Pro).
2. Type your email and press **Enviarme el enlace**. If you tick the newsletter box, another email will ask you
   to confirm it (you are not signed up without that confirmation).
3. You get «Tu estrategia gratis: …» with the .pine and .zip link (7 days, 10 downloads). The link never shows
   on the page: only by email.

![The dialog after sending: «Hecho. Mira tu correo: el enlace vale 7 días.»](img/edgefolio_es_free_sent.png)

At most 10 free strategies a day with the same email.

---

## 6. Your account and Mis estrategias

### Signing in

**Entrar** (top right) or **Mis estrategias** without a session take you to the sign-in page:

![The sign-in page: password, email link, passkey and sign-up](img/edgefolio_es_login.png)

- with your **email and password**;
- **Entrar con un enlace por correo:** you get a link and an 8-digit code, valid for 15 minutes and once;
- **Entrar con una llave de acceso**, if your account already has a passkey;
- **Regístrate aquí** to create the account.

After signing in you come back to Mis estrategias. The account menu (your initial and your email) includes
**Mi cuenta**, **Contacto** and **Salir**.

### Mis estrategias

![Mis estrategias: each purchase with its .pine and .zip, its strategy page and «Cómo decide», and the favourites](img/edgefolio_mine.png)

- **One row per strategy**, newest on top: when you bought it (or claimed it free), how many days its link has
  left, **.pine** and **.zip**.
- **Pedir un enlace nuevo**, when the link expired or you used up its downloads: another 7 days and 10
  downloads, with today's version of the script.
- **Obtener la actualización**, when a new version comes out: free until the strategy's expiry date (the
  «Expiry date» in its script's header).
- **Añádela a TradingView** opens the install tutorial.

### ¿Compraste sin cuenta?

What you bought without an account moves to your account only when you **prove** the email is yours; never
because it matches your account's.

![Mis estrategias on opening the email's link: confirming that the email used to pay belongs to the account](img/edgefolio_mine_proof.png)

1. In **¿Compraste sin cuenta?**, type the email you paid with (your PayPal one or the one you gave) and press
   **Enviarme el enlace**.
2. Open the email «Confirma tu correo en Edgefolio» (the link lasts 24 hours).
3. Press **«Sí, … es mío»**: the purchases and free strategies of that email show in your list.

### Favourites and alerts

Press ♡ on any strategy. Without an account they are kept in this browser; when you sign in, they move to the
account. In Mis estrategias you choose their email alerts: **Versión nueva**, **Bajada de precio** and **En un
pack**. They arrive once a day, and only to an email proven in the shop.

---

## 7. On a phone

![Lite on a phone, with the bottom bar](img/edgefolio_phone.png)

The shop works the same on a phone, with a bar at the bottom: **Tienda**, **Buscar** (goes to the search box),
**Carrito** (with the number of strategies) and **Mías** (Mis estrategias). Cards go in one column and Pro's
Table scrolls sideways inside its box. Installing a strategy in TradingView needs a computer (step 2 of the
tutorial).

---

## 8. Language and currency

- **The language** is changed in the bar's menu («ES Español») and changes the page at once, without reloading.
  The first time, your browser's is used. Arabic runs right to left.
- **The currency:** EUR in Spanish, Portuguese, French and German; INR in Hindi; CNY in Chinese; SAR in Arabic;
  USD in English. It is an approximate price: you always pay in USD.

---

## 9. Your data

In the account menu › **Mi cuenta** › **Mis datos** you can **download your data** and **delete the account**.
When you delete it, the orders are kept (tax law requires them) but without your email; the rest of the shop's
data (free strategies, favourites, email proofs) is deleted. The **Privacidad** and **Cookies** pages in the
footer explain it.

---

## 10. If something goes wrong

- **The shop's toasts** show at the top, with «No se pudo hacer» and the reason («Este enlace de descarga ha caducado: …»,
  «No hay conexión con la tienda.»…). Close them with their ×.
- **A download link that no longer works** takes you to the shop (or to Mis estrategias, signed in) with the
  reason: ask for a new one there.
- **Contact:** the **Contacto** link in the footer (or the account menu) opens a form. The shop's email is in
  the cart's trust row.
