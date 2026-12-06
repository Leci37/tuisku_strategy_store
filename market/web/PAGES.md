# Pages · Edgefolio

The shop is its own commercial website: there is no landing page (`templates/landing.html`) or other sales pages.
Whoever arrives at `/` enters Lite, and what sells is spread across the shop. Here, section by section, only what
sells (the rest, in `docs/PANTALLAS.md`); its texts, with their key, in [MESSAGES.md](../MESSAGES.md). All of it is
in `templates/edgefolio/shop.html` and its views (`static/js/views/`), on the core's `zt/base.html`.

![Lite: la cinta, la cabecera con la búsqueda, las pestañas, el aviso de sobreajuste, los packs y las tarjetas](../../docs/img/edgefolio_lite.png)

The screenshot is from `tools/screenshots.py` (in `docs/img/`, the README's); the sales side has none of its own in
`web/img/` yet.

1. **The bar** (the core's): Edgefolio's logo (the «e» with two candles in the blob and the word Edgefolio, since
   2026-12-06; `docs/MARCA.md`) and «Estrategias de TradingView»; the shop's chips (Lite | Pro, Mis estrategias,
   ? Ver tutorial, Conectar TradingView, the currency), the language and «Entrar». The screenshot above is from before
   the logo.
2. **The ticker strip**, with each ticker's curve.
3. **The Lite header**: «Estrategias para TradingView», «Elige un mercado, mira la curva y descarga el Pine
   Script.» and the search box.
4. **The tabs**: Destacadas, Tasa de acierto, Acciones, Cripto, Novedades and Gratis.
5. **The overfitting notice**: the risk, how many tested it was chosen from and that its figures come from data the
   models did not see.
6. **The packs**: the bundles with «Ahorra un N %» and «Arma tu pack».
7. **The cards**: the curve, the grade, the hit rate, the trades and the price (or «Gratis»), with Compare and
   Favourite; «Ya es tuya» on what is already the account's.
8. **The welcome tour** (the first visit, and with «? Ver tutorial»): Elige un mercado, Lee la curva, Compra y
   cárgala en TradingView.
9. **The cart and the trust row** under «Pagar»: PayPal, the links and the receipt
   («Recibo por correo»; [MESSAGES.md](../MESSAGES.md)).
10. **Thanks** (after paying): the downloads and the install tutorial in five steps.
11. **The footer** (the shell's): legal and Contacto; on the right, the mark and «Edgefolio».

**When the link is shared:** `static/brand/og.png` (1200 × 630: the logo on a light wash of its gradient, the
`"og_image"` of `tool.json`), from `brand/generar.py`.

**On a phone's home screen** (core 0.37): the mark on white, `static/brand/apple-touch-icon.png` (`"touch_icon"`),
named by every page; before 0.37, tuisku's. The tab icon is the small drawing (`"favicon"`).

**SEO**: the core puts it with the tool sheet (`name` and `description` of `tool.json`) and the tab title
(«Edgefolio · Estrategias de TradingView»; on the strategy page, the strategy). No `web/SEO.md` yet.

**Videos:** once the user guide is on YouTube ([videos/VIDEOS.md](../videos/VIDEOS.md)), its link would go inside
the shop, as a link or a thumbnail leading to YouTube (the core's CSP does not allow loading the player): where,
in [IDEAS.md](../IDEAS.md).
