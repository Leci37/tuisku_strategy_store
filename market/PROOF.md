# What can be claimed · Edgefolio

Everything the shop claims, with its proof (the core's MARKET.md §4). What is not here is not said.

| What is claimed | Where | The proof |
|---|---|---|
| Each strategy's figures (net profit, hit rate, trades…) are its **backtest** on data the model did not see | Lite, Pro, the strategy page; `riskTried` | published by the generator with each package (`catalogue/catalogue.csv`, `catalogue/release.json`: run 2d00ddc); the overfitting notice says so next to each list |
| «Se eligieron entre 1.531 probadas» (the {m} of `riskTried`) | the overfitting notice | `tried` of `catalogue/release.json`; checked by `tests/test_listing_page.py` |
| The grade, A to D, says how much testing backs the backtest | the cards and the strategy page | `GRADE_CUTOFFS` (100, 50 and 25 trades), decided on 2026-10-26; its explanation states them (`gradeCuts`) |
| «PayPal: nunca vemos tu tarjeta» | the trust row | payment is on PayPal (`edgefolio/paypal.py`); the shop keeps the order and what PayPal says about the payer, not the card (`docs/DATOS.md`) |
| «Enlaces: 7 días, 10 descargas» (and the days, in step 3 of the welcome tour) | the trust row; the tour | `DOWNLOAD_DAYS` and `MAX_DOWNLOADS`, as configured (`tests/test_texts.py`); downloads are spent with a conditional `UPDATE` (`tests/test_orders.py`) |
| «Recibo por correo» | the trust row | the receipt the shop sends on capture: each line, the total, how long the links last and Mis estrategias (`tests/test_receipt.py`); no tax data |
| The full script only for whoever bought it | the strategy page («el resto del script…») | public previews are cut (`tests/test_site.py`, `tests/test_media.py`) |
| 8 languages, Arabic right to left | the whole page | `i18n/ui.json` in all 8 (`tests/test_texts.py`, `tests/test_page_code.py`) |
| Your data: download it and delete the account | the account menu (the core's) | the core's CONTRATO §5; the shop's part, `edgefolio/your_data.py` and `tests/test_privacy.py`; `docs/DATOS.md` |

**What cannot be claimed:**

- that a strategy will win, or any «since publication» figure while no strategy has one (decided on 2026-10-26,
  E11). The generator warns that, tested on data they did not see, they **lose on average after costs** (README,
  «Before selling again»);
- «Factura por correo» or «con IVA»: today it is a receipt, and the trust row already says so (since 2026-11-25;
  [MESSAGES.md](MESSAGES.md));
- how many people at once: the shop has no `loadtest/` (the family's target, in the core's `docs/plan/PLAN.md`
  §10).
