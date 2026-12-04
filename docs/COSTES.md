# Edgefolio · Costs

What is charged and where each price comes from. Written on 2026-11-25 from the code (`edgefolio/pricing.py`,
`edgefolio/settings.py`), the catalogue (`catalogue/catalogue.csv`, `catalogue/bundles.json`), the root `README.md`
("A purchase", "Configuration") and the owner's decisions of 2026-11-24 (`ESTADO.md`, "Payments, through the core").
If they disagree, the code rules. Keeping the catalogue up to date (repo size, monthly bundles) is in
`catalogue-updates.md`, "Costs and risks".

## What is charged

The shop **does not use the core's credits**: `tool.json` has no `"prices"`. Payment is in **USD, with PayPal**; in
the language's currency the page only shows an approximation («≈ 67 €»), with the day's ECB rates (the `fx_update`
task), and the cart states what is paid in USD.

| What | Price | Where it comes from |
|---|---|---|
| A single strategy | its own, the catalogue's `Price` column; free strategies, 0 (on 2026-11-25: 10 free and 84 paid, from 48 to 73 US$) | `catalogue/catalogue.csv`, published from the generator (`flask --app app edgefolio import`) |
| A bundle | its own, cheaper than its strategies bought one by one (checked by `tests/test_pricing.py` and `tests/test_bundles.py`) | `catalogue/bundles.json` |
| «Arma tu pack» | `PACK_SIZE` paid strategies for `PACK_PRICE` (5 for 249 US$), or for the sum of their prices if lower | `edgefolio/settings.py` |
| Amount tiers | over 160 US$, 15 %; 290, 20 %; 500, 25 %; 1,000, 40 %; 2,500, 70 % | `DEFAULT_TIERS`, `edgefolio/settings.py` |
| A discount code | its own (`DISCOUNT_CODES`), added to the tier, with the `MAX_DISCOUNT` cap (70 %) on both together; a flat-price code (`FLAT_PRICE_CODES`) sets a price for every single strategy and is not added | `edgefolio/settings.py`, `edgefolio/pricing.py` |
| Renewing a link or downloading the new version | free, while the strategy has not expired (its script's «Expiry date»; decided on 2026-10-26) | `edgefolio/mine.py` |
| A free strategy | 0: the link goes by email, up to 10 a day per address | `edgefolio/free.py` |

The server computes every price, discount and total (`POST /api/quote` and `POST /api/orders`), and at capture checks
that PayPal charged that amount. A strategy is never charged twice in a cart, and one the account already owns is not
sold on its own (`errAlreadyOwned`; in a bundle or the pack, it is: decided on 2026-10-26).

## VAT and the receipt

Decided by the owner on 2026-11-24, for when payments move to the core (`ESTADO.md`, "What is missing"): **VAT is
included in the price**, payment is by **PayPal and Stripe**, and the receipt is **the core's**, with VAT itemised.
Until then, the shop emails its own receipt (a receipt, not an invoice with tax data: for that it gives
`CONTACT_EMAIL`).

## What it costs

No AI and no server-side PDF: a purchase costs what PayPal charges for it, which no document in the repo states (it
goes to «Para el dueño» in the 0.36 cycle report). Making the strategies costs in the generator, not here. Keeping
the catalogue (the monthly bundles; the charts in the repo, about 19 MB for today's 94 strategies, while the git
history with the earlier catalogues packs to about 1.1 GB) is in `catalogue-updates.md`.
