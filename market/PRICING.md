# Pricing · Edgefolio

The prices the shop shows and where they come from. **No price is written here**: each strategy's is in the
catalogue and the rest in the configuration; why and how it is calculated, in `docs/COSTES.md`.

| What is seen | Where | Where it comes from |
|---|---|---|
| Each strategy's price (or «Gratis») | the Lite cards, the Pro rows, the strategy page | `Price` of `catalogue/catalogue.csv` (published by the generator) |
| The approximate in your currency, «≈ 67 €» | in the 7 non-English languages | the day's ECB FX rates (the `fx_update` task); payment is in USD |
| The packs, with «Ahorra un N %» | Lite, the packs row | `catalogue/bundles.json` |
| «Arma tu pack · 5 por 249 US$» | Lite, the last pack card | `PACK_SIZE`, `PACK_PRICE` |
| The volume discount ladder | Pro, at the top; the cart | `DEFAULT_TIERS` of `edgefolio/settings.py`, which the page asks of `/api/config`: they cannot differ |
| The discount code | the cart | `DISCOUNT_CODES` (never reaches the page: only whether it is valid and how much it takes off) |
| «Pagas X US$ con PayPal» | the cart | the total the server calculates (`/api/quote`) |

No credits or core price table: the shop has no `"prices"` in `tool.json`. With payments in the core, the price
will include VAT (decided on 2026-11-24, `docs/DECISIONES.md`).
