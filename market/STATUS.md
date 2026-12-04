# Status · Edgefolio's market/

What is really there, on 2026-12-04.

| What | Where | Status |
|---|---|---|
| The shop (its own commercial website) | `templates/edgefolio/shop.html` and its views; its address, `edgefolio.tuisku.ai` (the core's `docs/familia/HERRAMIENTAS.md`, «Un servidor para todas») | done. **Published** at https://edgefolio.tuisku.ai (deployed 2026-12-03/04 from `_ztool_main`), but **not selling yet**: PayPal is still in `fake` mode and the paid scripts are not on the server yet. Before selling again, the README asks to regenerate the catalogue («Before selling again») |
| Its sales texts | `i18n/ui.json`, in the 8 languages ([MESSAGES.md](MESSAGES.md)) | done |
| Its screenshots | `docs/img/edgefolio_*.png`, from `tools/screenshots.py` | done; `web/img/`, empty |
| SEO (`web/SEO.md`) | the core puts it with the tool sheet (`name`, `description` of `tool.json`) | not written |
| The user guide video | [videos/VIDEOS.md](videos/VIDEOS.md) | recorded, no voice |
| The admin guide video | [videos/VIDEOS.md](videos/VIDEOS.md) | recorded, no voice |
| The commercial video | — | to write and to record |
| App stores | — | not going to any |

**Not needed yet** (MARKET.md §1, «when they apply»): `OFFER.md` (no sales to companies or on-premise) and
`stores/`.

**The current round:** none. The shop's design rounds (v2 to v7 and the «Improvements Lab», from Claude Design,
2026-10-06) are in `docs/design/` and `docs/handoff/`, and [artifacts/README.md](artifacts/README.md) links them.
The brief for the next one with Artifacts, in [artifacts/BRIEF.md](artifacts/BRIEF.md).

**What holds back selling** (from `docs/handoff/2026-10-06/CAMBIOS.md`, «Lo que sigue abierto», and
`docs/ESTADO.md`; the owner decides):

- TradingView's terms: since 2026-11-01, its scripts are sold only in its Marketplace (its §23), and the EU and
  Spanish rules for selling strategies;
- the catalogue expires on 13 Jun 2027 (the «Expiry date» of its scripts) and, without a new one, it would keep
  being sold afterwards;
- payments, which move to the core (PayPal and Stripe, VAT included, the core's receipt);
- the receipt is the shop's, with no tax data: the trust row says «Recibo por correo» (before, «Factura», changed
  on 2026-11-25) until the core's arrives, with VAT ([MESSAGES.md](MESSAGES.md)).
