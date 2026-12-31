# Edgefolio (`edgefolio`) · the TradingView strategy shop

The tuisku.ai shop, sold as **Edgefolio**: a catalogue of **TradingView strategies** (Pine Script v5; 94 in the
October 2026 catalogue, 11 of them on sale since 2026-12-30), each with its backtest. Browse them in a simple view, **Lite**, or filter them in **Pro**;
see how each one decides; buy with PayPal and download the script. The server prices every cart, captures the
payment, and hands out paid scripts only through signed links that expire.

It is a **zlecitool tool**: a Flask app on [zlecitool-core](https://github.com/Leci37/zlecitool-core), like
`cv_lin` or `md_pdf`. The bar (with Edgefolio's logo, `docs/MARCA.md`), language, accounts, security, email, footer
and legal pages belong to the core; only the shop lives here. It is public, has no ads, and **sells with PayPal, not
credits**.

This app is **the user interface**: it shows, charges and delivers. The data is made by its **twin app**,
[**tuisku_strategy_generator**](https://github.com/Leci37/tuisku_strategy_generator/tree/_ztool_dev) (the strategy
generator, branch `_ztool_dev`): it downloads the candles, trains the forests, writes each strategy in Pine Script,
runs its backtest and draws its two charts, and leaves the catalogue and its files in **a versioned package** (its
`d_result/package/`; the paid scripts apart). Here, `flask --app app edgefolio import` checks it whole and publishes
it; what it carries is fixed by `catalogue/contract.json`, the contract between the two: see
[The twin app](#the-twin-app-the-strategy-generator).

<p align="center">
  <img src="docs/img/edgefolio_lite.png" alt="Lite: the ticker strip, search, tabs, the overfitting notice, three bundles and Arma tu pack, and the strategy cards with their curve, grade and price" width="900">
</p>

<table>
<tr>
<td width="50%"><img src="docs/img/edgefolio_pro.png" alt="Pro: the discount ladder with the cart, the filter panel with a histogram on each slider, and the list"></td>
<td width="50%"><img src="docs/img/edgefolio_strategy.png" alt="A strategy page: the charts, the 14 backtest results, the indicator and the first lines of the script"></td>
</tr>
<tr>
<td><sub><b>Pro.</b> 21 filters, each slider with its histogram, filtered and counted on the server.</sub></td>
<td><sub><b>The strategy page</b> (<code>/s/&lt;id&gt;</code>): charts, results, the start of the script and what you buy.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_tree.png" alt="Cómo decide: the strategy's decision tree (its forest has just one, as the sentence under the three steps says), box by box, with the indicator values as sliders"></td>
<td><img src="docs/img/edgefolio_thanks.png" alt="The Thanks screen: the order, one row per strategy with its .pine and .zip, and the five install steps"></td>
</tr>
<tr>
<td><sub><b>«Cómo decide»</b> (<code>/s/&lt;id&gt;/tree</code>): the free part of the tree, read from the public preview.</sub></td>
<td><sub><b>After paying:</b> the downloads and the tutorial to put the strategy in TradingView.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_mine.png" alt="My strategies: each purchase with its .pine and .zip, its strategy page and Cómo decide, how long its link lasts, the card to confirm an email, and the favourites"></td>
<td align="center"><img src="docs/img/edgefolio_phone.png" alt="The shop on a phone, with the bottom bar" width="260"></td>
</tr>
<tr>
<td><sub><b>My strategies</b> (<code>/mine</code>, with the core account): what was bought signed in, and what was bought without an account with an email the account has confirmed.</sub></td>
<td><sub>Every page works from 390 px, in 8 languages, Arabic right to left.</sub></td>
</tr>
</table>

### The shop at work

<table>
<tr>
<td width="50%"><img src="docs/img/edgefolio_pro_filters.png" alt="Pro with two symbols and a win rate of 60 % or more"></td>
<td width="50%"><img src="docs/img/edgefolio_table.png" alt="The same filters in the table view"></td>
</tr>
<tr>
<td><sub><b>Filtering.</b> Cardano and Avalanche (ADAUSDT and AVAXUSDT), win rate ≥ 60 %: the count, the chips, the histograms and the list come from the server.</sub></td>
<td><sub>The same result, in a sortable table.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_install.png" alt="Right after paying: the install tutorial, step 1 of 5"></td>
<td><img src="docs/img/edgefolio_tour.png" alt="The welcome tour, step 1 of 3, on the first visit"></td>
</tr>
<tr>
<td><sub><b>After paying</b> (test PayPal): the 5-step tutorial to put it in TradingView, shown once.</sub></td>
<td><sub><b>First visit:</b> the 3-step welcome tour.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_compare.png" alt="Three strategies compared, with the best of each row in green"></td>
<td><img src="docs/img/edgefolio_pack.png" alt="Arma tu pack: five strategies picked from the list"></td>
</tr>
<tr>
<td><sub><b>Compare</b> up to 3; the best of each row in green.</sub></td>
<td><sub><b>«Arma tu pack»:</b> 5 strategies for one price, searched across the whole paid catalogue.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_free.png" alt="A free strategy: the email has been sent"></td>
<td><img src="docs/img/edgefolio_arabic.png" alt="The shop in Arabic, right to left"></td>
</tr>
<tr>
<td><sub><b>Free strategies</b> go by email (the newsletter, in a separate unticked box).</sub></td>
<td><sub><b>In Arabic</b>, right to left, with prices in riyals and the capture in dollars.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_spanish.png" alt="A strategy page in Spanish, with prices in euros"></td>
<td align="center"><img src="docs/img/edgefolio_phone_tree.png" alt="Cómo decide on a phone" width="260"></td>
</tr>
<tr>
<td><sub><b>In Spanish</b>, with prices in euros; 8 languages in all, those of the core's menu.</sub></td>
<td><sub><b>«Cómo decide»</b>, on a phone.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_pro_es.png" alt="Pro in Spanish with two strategies in the cart: the total in euros and what is paid in dollars with PayPal"></td>
<td align="center"><img src="docs/img/edgefolio_phone_cart.png" alt="Lite on a phone with the floating cart and the Compare pill above it, over the bottom bar" width="260"></td>
</tr>
<tr>
<td><sub><b>Pro in Spanish:</b> the total in euros and, below it, «Pagas … US$ con PayPal».</sub></td>
<td><sub><b>The cart on a phone,</b> with Compare above it, both over the bottom bar.</sub></td>
</tr>
<tr>
<td><img src="docs/img/edgefolio_free_error.png" alt="The free-strategy dialog with a mistyped email: the message under the field and the red border"></td>
<td></td>
</tr>
<tr>
<td><sub><b>A mistyped email</b> is flagged under the field, with the core's texts.</sub></td>
<td></td>
</tr>
</table>

<sub>The screenshots come from `tools/screenshots.py`, which walks the shop in a real browser against the local
server in test mode: a cart with a code, the filters, a purchase without an account and a real download, signing up
in the core and confirming the email used to pay, Compare, the pack, a free strategy, three languages and a phone;
and every change of the 6 October design (the code result, Esc, the email errors, the Compare pill, the keyboard).
It stops at the first step that fails, and on any console error (CSP included).</sub>

## Starting

### With the family launcher

`arrancar.ps1` is the launcher for every tool: **it is in no repo**; it lives in the folder that holds them all
side by side (`zlecitool-core`, `tuisku_cv_builder`, `tuisku_strategy_store`…). From that folder:

```
pwsh ./arrancar.ps1          # on Windows: powershell -ExecutionPolicy Bypass -File arrancar.ps1
```

It clones or updates each repo, builds **one** Python environment in which each tool's `requirements-dev.txt`
installs the core from `../zlecitool-core`, writes **the same `.env`** in all of them (the same `FLASK_SECRET_KEY`,
`ZLECITOOL_DATA_DIR`, `DATABASE_URL`, `ZLECITOOL_INSECURE_COOKIES=1`, `ZLECITOOL_ADMINS`, `PAYPAL_MODE=fake`…; no
`DISCOUNT_CODES`), copies the paid scripts the first time (`flask --app app edgefolio restore-scripts`) and starts
each tool with `python app.py` on its port. **The shop is at http://localhost:5105**. One account works for all of
them (on `localhost`, not `127.0.0.1`).

The generator (`tuisku_strategy_generator`, branch `_ztool_dev`) sits in the same folder, beside the shop. It is not
a website and is not started: it is there so that its bridge test finds the shop and so that, when publishing, the
package and its scripts are at hand. The launcher also clones `tuisku_strategy_scripts` (private, branch `main`),
the paid scripts of today's catalogue (see [Deploying](#deploying), step 5).

### By hand

```
git clone https://github.com/Leci37/tuisku_strategy_store     # beside zlecitool-core
cd tuisku_strategy_store
python -m venv .venv && . .venv/bin/activate              # Python 3.10 or later (3.11 recommended)
pip install -r requirements-dev.txt                       # the core, editable, from ../zlecitool-core
cp .env.example .env                                      # and a FLASK_SECRET_KEY in it (48 characters)
flask --app app edgefolio restore-scripts                 # the paid scripts, to <data>/edgefolio/strategies
python app.py                                             # http://localhost:5105
```

`.env.example` has `PAYPAL_MODE=fake` and `DISCOUNT_CODES=demo20=0.20`: without PayPal, «Pagar» goes straight to the
Thanks screen as if paid, and the code `demo20` takes 20 % off. Without `ZLECITOOL_SMTP_HOST`, **no email leaves**:
the core leaves each one in `<data>/mail/*.eml` (a free strategy's link, the email-confirmation link, the alerts, a
purchase receipt); any mail reader opens them. Without the paid scripts everything works, and a download answers
that the file is missing (the ones `restore-scripts` brings are the old catalogue's: see [Commands](#commands)).

`requirements-dev.txt` installs the core from `../zlecitool-core` as its branch stands, which may be another version
than production's. To test with production's afterwards, install the tag that `requirements.txt` pins:
`pip install "zlecitool-core[dev] @ git+https://github.com/Leci37/zlecitool-core@<tag>"` (with the GitHub read
token, like the server).

## Tests

```
pip install -r requirements-dev.txt
python -m playwright install chromium        # the browser tests and tools/screenshots.py
pytest
```

No test goes to the network: PayPal is the fake one and emails stay in `testing.mail_outbox()`.
`tests/test_smoke.py` runs `testing.check_tool(app, privacy_sample=sample)`, the core's contract as a test (since
0.30 also Your data: it exports an account's data, deletes the account and checks that nothing is left outside the
orders). The paid-script tests (`test_formats.py`, `test_cli.py`) take the scripts from the repo history
(`test_formats.py` from `STRATEGIES_DIR` if it is set); in a clone without that history they are skipped. The test
that parses the script of every catalogue strategy is skipped with the history ones too: those belong to the old
catalogue (it is the one skip of every run), and it only runs with `STRATEGIES_DIR` on the real scripts. The browser
tests (`test_phone_bar.py`, `test_keyboard.py`, `test_listing_page.py`, `test_buying_page.py`, `test_mine_page.py`,
`test_page_inputs.py`, `test_walkthrough.py`, `test_flow.py`, `test_necio.py` and `test_scales.py`, and part of `test_lists_cart.py`,
`test_strategy_page.py`, `test_tree.py`, `test_texts.py` and `test_logs.py`) use a Chromium (the core's kit,
`testing.mobile`); without it they are skipped and test nothing.

**One Chromium for the whole pytest session** (the owner's rule, 2026-11-15): the session-scoped `chromium` fixture
of `tests/conftest.py`, and a new context per test (`mobile.open_page`, closed at the end). Never a
`with mobile.browser()` or a `chromium.launch()` inside a test, nor a browser fixture that is not session-scoped:
launching Chromium costs 1–2 s each time, and CI minutes are paid for (in SolarVillage, one per test ate 20 of its
82 minutes). `tests/test_layout.py` watches for it.

| File | What it tests |
|---|---|
| `test_smoke.py` | the core's contract (with Your data); `tool.json` (public, no credit prices, the Edgefolio wordmark); what is public and what needs a session; the page in the shell's language |
| `test_privacy.py` | Your data: what «Descargar mis datos» exports (the account's data and what was done without it with a proven email, proven here or in the core; never with an unproven one, nor another account's, nor a link or a hash); when the account is deleted, orders stay without who placed them and the rest goes; a deleted account's order is not captured; the alerts do not write to it |
| `test_phone_bar.py` | in a Chromium, the phone's bottom bar with the core's hook (`data-zt-bottom`): the page leaves room for what it covers, and the footer stays above it; a toast never covers an open dialog; on a desktop, no bar and no room |
| `test_pricing.py`, `test_bundles.py` | prices only from the catalogue; tiers and code added with the 70 % cap; flat-price codes; bundles and the pack; a strategy never twice; the published bundles, each cheaper than its strategies bought one by one |
| `test_on_sale.py` | `catalogue/listed.json`: what is off sale is not listed, sold or given, and whoever has it keeps it; the published list passes its own rule; «Qué compras exactamente» on the strategy page, on a phone and in every language |
| `test_search.py` | filters, sorting, pages and histograms against the real catalogue; that they are fast; the grade by `GRADE_CUTOFFS`; what `/api/config` says (out of how many tried, `tried`); the indicator's explanation in the language `ind_lang` asks for |
| `test_orders.py` | paying and downloading; the PayPal amount checked; links that expire and get used up (also at once); the receipt with links only for the browser that bought, the account that bought or the one that proved the email; what the account already owns (also through its proven emails and its free strategies) is not sold on its own again (`errAlreadyOwned`), never because of another account's purchase |
| `test_receipt.py` | the receipt by email: once per order, in the page's language, line by line; without a public address it is not sent and the payment goes on |
| `test_publish.py` | the bridge with the generator: `contract.json` is what `publish.py` reads, and missing or extra columns are refused (also in the export); the package, checked whole before writing anything (contract, sha256, paths, files outside the manifest, what the rows name, each row's script, no full script as a chart) and published as it was checked; the shop's logos; a failure halfway leaves the shop as it was; no paid-script path and the previews cut; intraday stock strategies left out (unless `--intraday-stocks`), also in the published catalogue; `tried` in `release.json`; a package's `since_release.csv`, checked as the shop reads it; `publish.py` alone, with pandas |
| `test_release.py` | `flask edgefolio import`: only the manifest's scripts, with their sha256; without `--scripts`, already in `STRATEGIES_DIR`; `--skip-scripts` says how many are missing; if anything fails, nothing written; the thumbnails emptied; the logos that stay; the bundles that lose a strategy; the scripts' levels, checked, in `catalogue/levels.json`; intraday stock strategies left out (with `LIST_INTRADAY_STOCKS=1`, in); `tried` and the package's `since_release.csv` |
| `test_formats_check.py` | every format compiled and validated before anyone gets it (`edgefolio/formats_check.py`): good scripts pass, long and short; a damaged `.py`, `.js` or `.md` is caught; `import` refuses it, `check-formats` names it, and a zip that fails is neither handed over nor spent |
| `test_levels.py` | each script's levels (`edgefolio/levels.py`), only from the script that carries its strategy's name; `flask edgefolio levels` writes them from `STRATEGIES_DIR` and, with no script of its strategy, leaves the file alone |
| `test_tasks.py` | the core's clock tasks (`"schedule"`): `fx_update`, `send_alerts` and `purge`, at their time (`testing.tick`) and once even if repeated (`testing.run_task` twice); the FX rates without an open transaction; a failure keeps the previous rates; without a public address, the alerts fail and send nothing; nothing to a deleted account; `purge` forgets what is no longer kept |
| `test_free.py` | free strategies by email; the daily limit (also at once); the newsletter with double opt-in; the email's language |
| `test_mine.py` | My strategies: the account's purchases and those of a proven email; renewing; new versions, free until the strategy expires (at 00:00 UTC on its script's «Expiry date»; after that, `errUpdateExpired`, also on the old link and on the owner's script); the owner's script; favourites; an order's zip; what was bought of a strategy that left the catalogue |
| `test_proofs.py` | the email proof: single use, in two steps, only for the account that asked, hashes only, no flooding of mailboxes, CSRF, the language |
| `test_alerts.py` | favourite alerts: once, in their language, only to a proven email; without a public address, the command sends nothing |
| `test_security.py` | links never built from the Host header; the buyer cookie; emails a program would read differently; per-IP limits; the shape of refusals; CSRF |
| `test_formats.py` | the zip formats (.md, .py, .js) against the script; every paid script parsed; the .md names each value as «Cómo decide» does |
| `test_texts.py` | the texts in the 8 languages: each indicator's explanation (true to its code, no promises, asked with `ind_lang`), its name and its link from `indicators.csv`; each count in its number's form, on the page and in the emails; signs and plurals in Arabic; Chinese and Hindi punctuation; «Tree depth»; the pack size; the days in the free strategy's «Hecho» |
| `test_site.py`, `test_media.py`, `test_cli.py`, `test_layout.py` | the page on the shell; nothing private in `static/`; the cut previews, also inside an archived design zip; thumbnails and FX rates; the commands; the shape of the repo |
| `test_page_code.py` | the page's code after merging the design: no conflict markers; every value, row field and text the views read is provided by `static/js`; the shop's texts in the 8 languages, with the same variables and no key repeating a core one; the hooks `app.js` looks for (`data-search`, `data-sf-cart`, `data-sf-bundles`); every download-link refusal explained |
| `test_page_inputs.py` | in a Chromium, what reaches the page from outside: a malformed `#s=` link says not found, and a saved discount code the server refuses is forgotten |
| `test_keyboard.py` | in a Chromium, the keyboard: dialogs keep the focus and give it back; the × buttons say what they remove; Lite \| Pro with the arrows; a Table row and the Pro drop-downs with the keyboard |
| `test_lists_cart.py` | in a Chromium, the lists, the cart and the tour: the packs wait for the bundles; the search boxes stop at 100; Enter applies the code; Arabic; Pro's singular; the Table's expanded row; on arrival, the dictionary, the favourites and the Thanks screen |
| `test_listing_page.py` | in a Chromium, what the shop says about its catalogue: out of how many tried in the overfitting notice, the grade cutoffs, and «Desde su publicación» only with figures |
| `test_buying_page.py` | in a Chromium, «Ya es tuya» in Lite, Pro and the strategy page (no price) and the cart that loses it with its notice; the Thanks screen, which does not refuse what was just paid; the update only until expiry; the free strategy on a phone in landscape; «Hecho» announced; the Pro search box under the bar |
| `test_walkthrough.py` | in a Chromium, the purchase path end to end, click by click: «Comprar» in Lite, the search box, the strategy page and «Añadir al carrito», «Pagar» with the fake PayPal, Thanks with what was paid; then, with an account, «¿Compraste sin cuenta?», the email's link, «Sí, … es mío» and My strategies with the purchase (half a minute) |
| `test_flow.py` | in a Chromium, the main road of `docs/FLUJO_USUARIO.md` by clicks, without paying: search (with a typo), the strategy page and its charts, «Cómo decide» and Back, a free one, its .pine from Mis estrategias, and again another day |
| `test_necio.py` | in a Chromium, one test per finding of the necio test of 2026-12-24 (EF-18 to EF-32 of `docs/ESTADO.md`): the answer of a search first, the tree's values that agree, no «0 €» while the price arrives, 24 px and contrast, the tutorial's ×, the double click on Favoritas, the nearest word for a typo, the search a reload keeps, the filters that clear, the cart that empties and comes back, the tree from its first question |
| `test_strategy_page.py`, `test_scales.py` | in a Chromium, the strategy page: TradingView's time frame, the indicator's explanation in the page's language, a free strategy, «Ya es tuya», the tab title, «Cómo decide» asked for again and following the cart; Pro's scales and the strategy page's bars, from the catalogue |
| `test_tree.py`, `test_mine_page.py` | «Cómo decide»: every pattern and value of the published previews with its name, in the 8 languages; in a Chromium, the tab as a visitor (with the published levels or, without them, with each result's score; the scale and signs in Arabic; the sentence saying how many trees the forest has) and as the owner, and on a phone. My strategies in a Chromium: the email proof, favourites, the tutorial and a cut-off answer |
| `test_logs.py` | the logs (rule 25, `docs/tecnico/LOGS.md`): each state change, refusal, task and outside failure leaves its line, with ids and counts, never an email, what was typed, a discount code or a link token; in a Chromium, the page's views and failures |
| `test_bag.py` | [bag mode](#bag-mode), with a synthetic bag made in the test (`tests/bagpkg.py`): the import checks every sha256, the seal, every path (nothing escapes the package, no symlink, nothing unlisted) and that nothing is from the buyer's period before writing anything, and publishes in one step (`--prune`, a failure leaves the bag as it was); nothing without a session, no sign-up, nobody outside the company, none of the shop's routes; the pages, the filters and every download against the package's bytes; a file changed on the server is not handed over; `check_tool()` on the bag instance; with the setting off, the shop unchanged |
| `test_brand.py` | Edgefolio's own logo ([docs/MARCA.md](docs/MARCA.md)): `tool.json` and bag mode's `tool.bag.json` name the kit; the kit in `static/brand/` at its sizes, from the owner's drawing; the bar, the footer and «Entrar» with the mark and «Edgefolio», no tuisku; the favicon, `/favicon.ico` and the share image |
| `test_design_update.py` | applying a design export: one equal to the previous changes nothing; a design change reaches the adapted view; the shape of the October ones (`vendor/`, the new notes, `versions/` and `offline/` left out); `docs/design/serve.py` finds the core |

## How it works

### A purchase

```
browser                                   server (edgefolio/)                         PayPal
  │ POST /api/quote {items, bundles,       prices from catalogue.csv and bundles.json,
  │       pack, code} ───────────────────▶ tiers + code, ≤ 70 %
  │ ◀──────────────── total, discount ─────
  │ POST /api/orders (the same) ──────────▶ the same price ────────────────────────▶ create the order
  │ ◀──────────────────── approval link (and the edgefolio_buyer cookie) ──────────┘
  │ paid at PayPal, which returns to /thanks?token=<order>
  │ POST /api/orders/<id>/capture ────────▶ capture ────────────────────────────────▶ the money moves
  │                                          amount = order total? ◀────────────────┘
  │ ◀──────── receipt + one link per file (only to whoever may see them)
  │                                          the receipt, emailed to the payer
  │ GET /api/download/<token>[?format=zip] ▶ the file, from the private folder
```

The browser only sends strategy ids, bundle keys and the typed code: it holds no price it could change, no discount
code and no paid file path. A strategy is never charged twice: what is in a bundle or in the pack is not charged on
its own, and two bundles that share a strategy are refused. Every POST carries the core's CSRF token (`csrf.js`
adds it to each `fetch`).

### Downloads

Each strategy of a paid order has its own link (`/api/download/<token>`): it lasts `DOWNLOAD_DAYS` days and
`MAX_DOWNLOADS` downloads, spent with a single conditional `UPDATE` before anything is sent (two requests at once do
not both get the last download). `?format=zip` adds the rules in Markdown and the beta versions in Python and
JavaScript; `/api/download/all?t=…&t=…` bundles an order's `.pine` files. The `.zip` and «Descargar todo»
spend from the same link as the `.pine`: `MAX_DOWNLOADS` in total per strategy, not per format. A `HEAD` (an email
scanner, a chat's link preview) checks whether the link is valid and spends nothing. Full scripts are in the private folder
(`STRATEGIES_DIR`), never in `static/`; public previews are cut at the end of their first tree, or 50 lines into it
if it is longer.

**Who sees the receipt's links:** the browser that placed the order (its `edgefolio_buyer` cookie, HttpOnly,
30 days; the database keeps only its hash), the account that bought while signed in and, for a purchase without an
account, an account that has proven the PayPal email. Anyone else (someone with the order id, which is in PayPal's
return address) gets the receipt without links.

**The receipt by email** (the «Recibo por correo» of the trust row under «Pagar»; it said «Factura» until
2026-11-25): an order's first capture sends it to the order's email (the account's or, without an account,
PayPal's), in the page's language: each line with its price, the total, how long the links last and the address of
My strategies, with no download links (an email proves nothing; see below). It is a receipt, not an invoice with tax
data: for that the shop gives `CONTACT_EMAIL`. The same row shows `DOWNLOAD_DAYS`, `MAX_DOWNLOADS` and
`CONTACT_EMAIL` as configured.

### My strategies and the email proof

Accounts are **the core's**: signing in to the shop is signing in to every tool. `/mine` needs a session (the core
sends you to `/login?next=/mine`). But **the core does not check the email of whoever signs up**: if My strategies
showed the orders whose email is the account's, anyone could register with a buyer's email and take their links. So:

- what is bought or claimed free **while signed in** carries `user_id`: it belongs to that account;
- what is done **without an account** (you can buy without one) only shows in an account once it has **proven**
  that email. My strategies offers «¿Compraste sin cuenta?»: `POST /api/mine/proofs {email}` sends that address a
  single-use link (24 hours, only for the account that asked). Opening it (`/mine?proof=<token>`) only asks which
  email it is for (`/api/mine/proofs/peek`, spending nothing: a mail reader that opens it confirms nothing); the
  person's click confirms it (`/api/mine/proofs/confirm`) and it is stored in `edgefolio_email_proof`. A proof
  lasts 12 months (`PROOF_VALID_DAYS`); after that it is asked for again, like the first time.

Favourite alerts need the same proof: nobody gets emails because someone else signed up with their address and
ticked some boxes.

From My strategies you ask for a new link when one expires or is used up (or there is a new version; a working one
is not replaced, so the button does not reset the limit), read the full script (the owner's view of «Cómo decide»)
and keep favourites with their alerts.

### Your data: download it and delete the account

My data (in the account, core 0.30) gives every account **«Descargar mis datos»** and **«Borrar mi cuenta»** in all
tools. The pages, the zip, the queue and the check are the core's; the shop's part is done by
`edgefolio/your_data.py`, registered in `app.py` with `privacy.add_privacy`, on the shop's clock (without anyone's
request):

- **What belongs to the account:** what was done signed in, and what was done without an account with a proven
  email: the account's own, if the core proved it (by signing in with an email link), and those proven here
  («¿Compraste sin cuenta?»). Never what merely matches an unproven email.
- **The zip** holds, in `edgefolio/`: its orders and download links, its free strategies, its favourites, its email
  proofs and, for each proven email, its newsletter sign-up and its mailbox row. Without the link tokens, the buyer
  cookie's hash or a confirmation link's hash.
- **When the account is deleted, the orders stay**: they are the record of a sale, which tax law requires (what was
  sold, the amount, the date). They lose who placed them: the email, the PayPal one and the hash of the buying
  browser's cookie; those placed signed in still point to the deleted account, and their links, which nobody sees
  any more, expire on their own. Everything else goes: its free strategies, favourites, proofs, newsletter sign-ups
  and mailbox rows. What was done without an account with a proven email also goes if another account proved the
  same email (it belongs to whoever controls it).
- From the deletion on, favourite alerts do not write to it (even before the shop's part is served: it takes
  minutes), and an order of the account coming back from PayPal is not captured (409 `errAccountClosed`).

### Free strategies and the newsletter

The 10 free strategies go by email (`POST /api/free`): the link is in the email, never in the response. At most 10 a
day per address and per requester (the account or the IP: nobody can use up someone else's) and 20 a day per address
from everyone, counted with the address's row locked (ten requests at once do not slip through), and 20 per IP per
hour. Signed in, a free strategy shows in My strategies if it was sent to the account's email or to a proven one. If
it becomes paid, its link works until the version claimed expires; it is no longer renewed and, once expired, can be
bought. The newsletter is a separate, unticked box: you are signed up only if you tick it, and it only counts once
confirmed from the email (`/api/news/confirm`, double opt-in). Every newsletter email carries its unsubscribe link
(`/api/news/unsubscribe`; `flask edgefolio subscribers` gives each subscriber's link), and the `purge` task deletes,
every day at 04:00, unconfirmed sign-ups older than 30 days, free strategies expired more than 90 days ago and
mailbox rows silent for 90 days.

### Languages and texts

The shop's texts are in `i18n/ui.json`, in the core's 8 languages; the page reads them from the core's dictionary
(`/zt/i18n.json`, with the common ones) and follows the shell's language: when it changes in its menu, the page
repaints without reloading (`zt:language`). Emails go out in the request's language. A server refusal is a key
(`{"error": "errLinkExpired", "vars": {…}}`) and the page shows its text.

## Routes

| | |
|---|---|
| `/`, `/thanks`, `/s/<id>`, `/s/<id>/tree` | the shop (a single template; the page reads the route), public |
| `/mine` | My strategies, with a session |
| `GET /api/strategies` | the catalogue filtered, sorted and paged on the server: `q`, `tab` (`hot`, `win`, `stocks`, `crypto`, `new`, `free`), `free=1`, `paid=1`, `sort`, `page`, `size` (≤ 100), ranges as `<key>_min` / `<key>_max`, lists as repeated `sym`, `tf`, `ind`, `idx`, `rel`; `facets=1` adds every histogram and count |
| `GET /api/strategies/<id>`, `GET /api/bundles` | one strategy with its indicator and versions; the bundles and the pack |
| `POST /api/quote`, `POST /api/orders`, `POST /api/orders/<id>/capture` | the price, the PayPal order, the capture and the receipt |
| `GET /api/download/<token>`, `GET /api/download/all` | the downloads |
| `POST /api/free`, `GET /api/news/confirm`, `GET /api/news/unsubscribe` | a free strategy by email; confirming the newsletter; unsubscribing |
| `GET /api/config`, `GET /api/fx`, `GET /api/me`, `GET /thumbs/<stem>.webp` | what the page needs (never a code), the FX rates, who is signed in, the thumbnails |
| `GET /api/mine`, `POST /api/mine/renew`, `GET /api/mine/<id>/script` | My strategies, a new link, the owner's script (with a session) |
| `POST /api/mine/proofs`, `/peek`, `/confirm` | the email proof (with a session) |
| `PUT` / `DELETE /api/favourites/<id>` | favourites and their alerts (with a session) |

Without a session, a script gets `401 {"error": "errLoginRequired"}` on what needs one. Accounts (`/register`,
`/login`, `/cuenta`), the language, the legal pages (`/legal/…`) and contact belong to the core. An instance in [bag mode](#bag-mode)
has none of these routes: only the bag's.

## Commands

```
flask --app app edgefolio import PACKAGE [--scripts DIR | --skip-scripts] [--prune]
                                                      # a generator package (see Publishing a new catalogue)
flask --app app edgefolio check-formats               # every format of each script in STRATEGIES_DIR, validated
flask --app app edgefolio levels                      # each script's levels from STRATEGIES_DIR, for the tree
flask --app app edgefolio restore-scripts [--force]   # the paid scripts, from the repo history
flask --app app edgefolio fx-update                   # the day's ECB rates, by hand (the clock fetches them)
flask --app app edgefolio send-alerts                 # favourite alerts, by hand (the clock sends them)
flask --app app edgefolio subscribers                 # who confirmed the newsletter, as CSV
flask --app app edgefolio bag-import PACKAGE [--prune]  # bag mode only: publish a sealed bag (see Bag mode)
```

`levels` writes `catalogue/levels.json`: the score at which each script of the published catalogue buys and the one
at which it closes (`buyThreshold` and `sellThreshold`), read from `STRATEGIES_DIR`, so that the visitor's tree can
say buy, sell or wait. API #3 sends them (`buy_at`, `close_at`) only for forests of several trees (the owner,
2026-11-15: with one tree, the preview's tree plus its levels would be the whole model that is sold); without them
the tree shows each result's score. Only the script that carries its strategy's name counts: if none does (another
machine's test copies), the file is left alone. Run it where the real scripts are, commit the `levels.json` it leaves
and restart the shop. Today's file covers the 94 (2026-11-15, from the scripts in `tuisku_strategy_scripts`).

The paid scripts **are not in the repo**; the old catalogue's are only in its history
(`c3fa796:d_result/pine_TW_b`). `restore-scripts` copies them to `STRATEGIES_DIR` with `git archive`, **without
touching the working copy or the index**, and only if the folder is empty (or with `--force`): it is what the
launcher does the first time. They are the old catalogue's (4,578 scripts, the 2024 one): none belongs to the 94 of
2026-10, and without its own a download or a free strategy answers `errFileMissing`. Today's 94 are in the private
repo `Leci37/tuisku_strategy_scripts` ([Deploying](#deploying), step 5); a new catalogue's arrive with
`import --scripts`, from the `d_result/pine_TW_b/` of the generator run that wrote them. Since the old ones stay in
the history, anyone with the repo can get them: to close that completely, publish the shop in a new repo (or rewrite
the history) before selling again.

`send-alerts` compares the catalogue with the previous round and sends one email per person with what is new in
their favourites (new version, price drop, a new bundle); the first time it only records how things are.
`fx-update` writes `<data>/edgefolio/fx.json`; until then the sample rates in `catalogue/fx.json` apply. The core's
clock does both on its own (`"schedule"` in `tool.json`, core 0.25), once across all processes and servers:
`fx_update` on weekdays at 17:00 Madrid time (after the ECB publishes) and `send_alerts` every day at 09:00; a third
task, `purge`, runs at 04:00 (see [Free strategies and the newsletter](#free-strategies-and-the-newsletter)). The
commands are for running by hand (to rerun a clock run that failed: `flask --app app zt task run fx_update`). The
three tasks record each run done in `edgefolio_task_done`: if it repeats, it does nothing. The alert links need
`ZLECITOOL_PUBLIC_URL`: without it, in production, the run fails («Sistema» and the error alert) and sends nothing.

## Configuration

The common settings use the core's variables (all in `.env.example`): `FLASK_SECRET_KEY` (the same in every tool),
`ZLECITOOL_DATA_DIR`, `DATABASE_URL`, `ZLECITOOL_PUBLIC_URL` (the public address: email links and the PayPal return
are built with it, never with the Host header), `ZLECITOOL_SMTP_*` and `ZLECITOOL_MAIL_FROM` (email),
`ZLECITOOL_TRUSTED_PROXIES`, `ZLECITOOL_LEGAL_*`, `ZLECITOOL_ADMINS`… The shop's own (`edgefolio/settings.py`):

| Variable | Default | |
|---|---|---|
| `PAYPAL_MODE` | `fake` | `fake`, `sandbox` or `live`. With `sandbox` or `live` it does not start without `ZLECITOOL_PUBLIC_URL` |
| `PAYPAL_CLIENT_ID`, `PAYPAL_CLIENT_SECRET` | | from a REST app in PayPal's developer dashboard; required outside `fake` |
| `DISCOUNT_CODES` | none | `code=rate` pairs: `spring20=0.20,partner40=0.40` |
| `FLAT_PRICE_CODES` | none | `code=price` pairs that set one price for every single strategy |
| `MAX_DISCOUNT` | `0.70` | the cap on tier plus code, together |
| `PACK_SIZE`, `PACK_PRICE` | `5`, `249` | «Arma tu pack»: how many strategies and for how much; its card states that size («Elige N más · 5 por …») |
| `DOWNLOAD_DAYS`, `MAX_DOWNLOADS` | `7`, `10` | what a download link is worth |
| `NEW_DAYS` | `30` | how long a strategy stays under «Novedades» |
| `GRADE_CUTOFFS` | `100,50,25` | the closed trades from which a strategy gets grade A, B or C (with fewer, D): how much evidence backs its backtest. The page's explanation states them |
| `LIST_INTRADAY_STOCKS` | `0` | with `1`, `edgefolio import` also publishes intraday stock strategies (minutes or hours), which it otherwise leaves out: TradingView's free plan shows other intraday stock data (only Cboe BZX), so they trade there differently from their backtest |
| `CONTACT_EMAIL` | `sales@tuisku.ai` | the address the page gives for problems |
| `STRATEGIES_DIR` | `<data>/edgefolio/strategies` | the paid `.pine` files |
| `PORT` | `5105` | the one of `python app.py` (and `gunicorn.conf.py`) |
| `EDGEFOLIO_BAG_DIR` | not set | [bag mode](#bag-mode): the private folder of one buyer's bag (relative: inside `<data>/edgefolio/`; never under `static/`). Set, the instance is not the shop |

A malformed value (say, a discount code that is not a rate between 0 and 1 with at most two decimals) stops the shop
from starting, with the reason. The amount tiers (over $160: 15 %, $290: 20 %, $500: 25 %, $1,000: 40 %, $2,500:
70 %) are in `edgefolio/settings.py` (`DEFAULT_TIERS`); the page draws its ladder from `/api/config`, so the two
cannot disagree.

## The database

The one shared by **all tools** (the core's, `DATABASE_URL`; without it, SQLite in
`<ZLECITOOL_DATA_DIR>/zlecitool.db`). Tables are created on their own at start-up (`create_tables`). The shop reads
and writes no `core_*` table: its rows point to **`core_user.id`** (the core account), and accounts, the session,
the chosen language and the rest of the family's data are kept by the core in its tables.

| Table | Columns | What it stores |
|---|---|---|
| `edgefolio_order` | `paypal_id` (key), `user_id` → `core_user` (empty without an account), `items` (JSON: the keys), `code`, `total`, `currency`, `status` (`CREATED`, `PAID`, `FAILED`), `payer`, `email`, `lines` (JSON: what was charged, line by line), `buyer_hash`, `created_at` | a PayPal order; `email` is the account's or, without an account, PayPal's (lower case); `buyer_hash`, the SHA-256 of the buying browser's cookie |
| `edgefolio_download` | `token` (key), `paypal_id` → `edgefolio_order`, `item_key`, `expires_at`, `count`, `version`, `created_at` | a download link for one strategy of a paid order (and those that renew it) |
| `edgefolio_free_claim` | `token` (key), `user_id` → `core_user` (empty without an account), `email`, `item_key`, `news`, `consent_at`, `expires_at`, `count`, `version`, `lang`, `requester_hash` | a free strategy sent to an email, with its link and its consent; `requester_hash` is who asked (account or IP), for the daily limit |
| `edgefolio_subscriber` | `email` (key), `news`, `consent_at`, `source`, `lang`, `token_hash`, `confirmed_at` | who asked for the newsletter; it only counts with `confirmed_at` (double opt-in) |
| `edgefolio_favourite` | `user_id` → `core_user` and `item_key` (key), `alerts` (JSON: `nv`, `pd`, `bd`), `email`, `lang`, `created_at` | an account's favourites, with their alerts, and the email and language they go to |
| `edgefolio_alert_state` | `item_key` (key), `version`, `price`, `bundles` (JSON), `updated_at` | how each strategy was at the last alerts round: a change is announced once |
| `edgefolio_email_proof` | `id`, `user_id` → `core_user`, `email` (unique together), `token_hash`, `requested_at`, `expires_at`, `verified_at` | that an account has proven an email (`verified_at`); until then, the hash of the link sent |
| `edgefolio_mailbox` | `email` (key), `first_seen_at`, `last_seen_at` | one row per address the shop writes to: it is locked to count what goes per address (the day's free strategies) in one go, in SQLite and in Postgres |
| `edgefolio_task_done` | `run_key` (key: `run.key`), `task`, `scheduled_for`, `result` (JSON, figures only), `done_at` | each clock run of a shop task (`fx_update`, `send_alerts`, `purge`) already done, recorded in the same transaction as what it changes: a repeat finds it and does nothing |

When an account is deleted (Your data, above), `edgefolio_order` loses its email, `payer` and `buyer_hash`, and
`edgefolio_download` stays with it; the account's rows in `edgefolio_free_claim`, `edgefolio_favourite` and
`edgefolio_email_proof` go, and so do those of its proven emails in `edgefolio_free_claim`, `edgefolio_subscriber`
and `edgefolio_mailbox`. `edgefolio_alert_state` and `edgefolio_task_done` hold nothing about anyone.

Single-use links and the buyer cookie are stored only as hashes. Outside the database, in
`<ZLECITOOL_DATA_DIR>/edgefolio/`: `strategies/` (the paid scripts), `thumbs/` (the WebP thumbnails, made the first
time they are asked for, and again if their chart is newer) and `fx.json` (the day's rates). `flask --app app zt
backup` (the core's) copies the database; the data folder goes with the rest of the server.

## The twin app: the strategy generator

| | |
|---|---|
| **What it is** | [Leci37/tuisku_strategy_generator](https://github.com/Leci37/tuisku_strategy_generator/tree/_ztool_dev), branch `_ztool_dev` (stable work in `_ztool_main`): the repo that generates the data (private). Its README tells the steps, how long they take and what was fixed; its `CLAUDE.md`, this connection from its side |
| **What it does** | Alpaca (stocks) and Binance (crypto) candles → indicators → scikit-learn forests → one Pine script per forest → backtest (in TradingView, or in Python with the same rules) with its two charts → the export and the package for the shop |
| **This one** | the interface: it never trains or backtests, it only publishes the generator's package |

**The contract** is `catalogue/contract.json`, the shop's (version 1): the catalogue's columns (plus the optional
one, `version`, and the one dropped, `pine_path`), which package folder holds each file a row names, which
`static/assets/` folder it goes to, and how each strategy's full script is named. `catalogue/publish.py` reads it
from there. The generator keeps `CONTRACT_VERSION = 1` next to `SHOP_COLUMNS`
(`S_04_ladding_file_info_to_see_in_web.py`) and its bridge tests compare the two. A change of columns or folders
raises the version and goes into both repos at once; a package of another version is not imported.

**The package** is written by the generator's step 7 (`python S_04_ladding_file_info_to_see_in_web.py`, also from
`run_pipeline.py`), after the export, into its `d_result/package/`: outside git, emptied and rewritten on every run,
and deleted if no strategy comes out or if writing it fails. It holds:

- `manifest.json`: the contract, when it was made (UTC), the generator (repo and commit), the rows, the sha256 of
  every file in the package and, under `private`, the `pine_TW_b` folder and the sha256 of each row's full script;
- `catalogue.csv`: the contract's columns, without `pine_path`;
- `pine_TW_img/`, `icons/`, `pine_TW_hide/`: the charts, logos and previews the rows name (hard links to those in
  `d_result/`, or copies where the disk does not allow it). A logo that is not in `d_result/icons/` is not included:
  with `SHOP_ICONS_DIR`, it is one the shop already has.

The full scripts are not in the package: they stay in `d_result/pine_TW_b/`. And **the package is never made
public**: the free strategies' previews are the whole script; the shop cuts them when publishing.

Where they connect (what the generator writes → what the shop reads):

| What | The generator writes (its step) | The shop reads it from | How it passes |
|---|---|---|---|
| The catalogue rows | `d_result/pine_TW_img_info_6_WEB.csv` (step 7, `S_04_ladding_file_info_to_see_in_web.py`; its columns are `SHOP_COLUMNS`) and, without `pine_path`, the package's `catalogue.csv` | `catalogue/catalogue.csv` | in the package; `edgefolio import` checks its columns against the contract and writes it |
| Each strategy's two charts | `d_result/pine_TW_img/*_profit.png`, `*_candel.png` (step 6a or 6b) | `static/assets/charts/` | in the package (`pine_TW_img/`), with their sha256; `import` replaces those that changed |
| The logos | `d_result/icons/` | `static/assets/icons/` | in the package (`icons/`); `import` adds the missing ones: a real logo of the shop stays even if the package's is different, and a provisional one (the generator's grey circle) makes way for the package's. With `SHOP_ICONS_DIR=<shop>/static/assets/icons`, step 7 makes no logos the shop already has |
| The public previews | `d_result/pine_TW_hide/` | `static/assets/previews/` | in the package (`pine_TW_hide/`); `import` cuts them to their public part |
| The paid scripts | `d_result/pine_TW_b/` | `STRATEGIES_DIR` (default `<ZLECITOOL_DATA_DIR>/edgefolio/strategies`) | never in the package, only their sha256 in the manifest: `import --scripts <generator>/d_result/pine_TW_b` copies those on the list, checked |
| Which run it is | the package's `manifest.json` | `catalogue/release.json` | `import` copies the contract, the date and the generator, and records the rows it publishes, out of how many tried they were chosen (the manifest's `tried`, if it has one) and those it leaves out, with why |
| The result since release | nothing yet: when it writes one, the package's `since_release.csv` (`id`, `pct`, `as_of`) | `catalogue/since_release.csv` | `import` checks and copies it; with `--prune`, it deletes an earlier one if the package brings none |
| The way back to the shop | each script, when it expires, asks to download the new version from `SHOP_URL` (the generator's `settings.py`, default `tuisku.ai`) | — | the script's text |

What does not pass: the generator's step 8 mosaics (`d_result/mosaico/`) were for the old page; this one does not use
them.

The test watching the bridge is on both sides: `tests/test_publish.py` and `tests/test_release.py` here, and
`tests/test_export.py` there, which checks that its contract is this `contract.json` and publishes a real package
(and an export) with this `publish.py` when `tuisku_strategy_store` is cloned beside the generator. Its CI
(`.github/workflows/pruebas.yml`, Python 3.11, 3.12 and 3.13) puts beside it the shop's `catalogue/` folder and its
root files, without the assets (it is public: no secret is needed), from `_ztool_dev`, or from `_ztool_main` when it
runs on `_ztool_main` or on a pull request into it; with `REQUIRE_SHOP=1` those tests fail instead of being skipped.
So **the push order matters**: a contract change reaches the shop's branch before the generator's, or at the same
time; and the same when merging into `_ztool_main`: the shop first.

## Publishing a new catalogue

With the generator's package (above), from the shop:

```
flask --app app edgefolio import path/to/generator/d_result/package --scripts path/to/generator/d_result/pine_TW_b --prune
```

It needs pandas, which is in `requirements-dev.txt` and not in `requirements.txt`: import with the development
environment (the launcher's), where the generator is beside the shop.

- `--scripts DIR`: copies the manifest's full scripts to `STRATEGIES_DIR` (only those, never another file in the
  folder), with their sha256 checked. Without `--scripts`, they must already be in `STRATEGIES_DIR` with their
  sha256; otherwise nothing is imported (it says how many are missing and how many have other content).
- `--skip-scripts`: publishes even if they are missing or old, and says how many: missing ones are not delivered
  until they arrive, and old ones are delivered in their old version. Not with `--scripts`.
- `--prune`: deletes the charts and previews no row uses any more, and an earlier `catalogue/since_release.csv` if
  the package brings none.

Without `LIST_INTRADAY_STOCKS=1`, it leaves out intraday stock strategies (minutes or hours; crypto ones stay): it
neither publishes them nor asks for or copies their scripts, and says how many and why. That rule took the 49 hourly
stock strategies out of the 2026-10 catalogue (94 remain, with the 6 hourly crypto ones); `catalogue/release.json`
records them under `left_out`, with why.

Before writing anything it checks everything, and if something fails it lists every failure and writes nothing: the
package's contract is that of `catalogue/contract.json` and its columns those of the contract; every file has the
manifest's sha256 and none is outside it; every manifest path is safe (inside the package, in a contract folder);
every file a row names is in the package or already in `static/assets/`; the private list has one script per row,
and only those; and no chart or logo is a full script. Then it checks the scripts, as the options above say.

Then it copies the scripts, writes each one's levels to `catalogue/levels.json` (from those checked with their
sha256; see `levels` in [Commands](#commands)) and publishes `catalogue/catalogue.csv` and `static/assets/` as they
were checked: one row per strategy, relative paths, no `pine_path`, a readable name for those that carry the stock
exchange code, each preview cut to its public part; charts and previews that changed are replaced, and missing logos
are added (see the table above). It records in `catalogue/release.json` which generator run it is: its contract,
date and commit, the rows the shop shows, out of how many tried strategies they were chosen (`tried`, if the manifest
says; if not and it is the same run, the existing value stays: the 2026-10 ones, out of 1,531) and those it left out,
with why. The page states that `tried` in the overfitting notice. If the package brings `since_release.csv` (`id`,
`pct`, `as_of`: what each strategy has made since release; the generator does not write it yet), it is checked with
the rest and copied to `catalogue/`; while no strategy has a figure, the page says nothing about «Desde su
publicación». Everything is written first next to its place and renamed at the end: a failure halfway leaves the
shop as it was (if renaming, the last step, fails, it says how many files were already in place: import again).
Finally it empties the WebP thumbnails, says how many of the new catalogue `catalogue/listed.json` puts on sale (none of
a new one until its ids are written there, by the owner's choice), which bundles in `catalogue/bundles.json` lose a strategy (the shop
leaves the whole bundle out: change or remove it) and reminds you to **restart the shop**, which reads the catalogue
at start-up. Then `pytest`. What is published (`catalogue/`, `static/assets/`) goes in the repo; the scripts, in the
private folder of the machine where you import.

Two other ways, without Flask (pandas only):

- **Every format is validated before it is published or handed over** (the owner, 2026-12-30;
  `edgefolio/formats_check.py`). The `.pine` has to be read whole; the `.py` and the `.js` have to compile (the `.js`
  with Node, where there is one; without it, it is read back) and give the Pine's very score and signal; the `.md`,
  rebuilt from its rules alone, has to decide the same: on a bar inside every leaf of every tree and just across each of
  its thresholds. `import` refuses a package with a script that fails, before writing anything;
  `flask --app app edgefolio check-formats` goes over the ones already on the server; and a zip whose formats fail is not
  handed over (`errFormatCheck`: no download is spent, the `.pine` still downloads and the buyer is sent to support).
- `python catalogue/publish.py --package DIR [--prune] [--intraday-stocks]`: the same package checks and the same
  publishing (without `--intraday-stocks`, also without intraday stock strategies), but the scripts are copied by
  hand, their levels are not written (`flask --app app edgefolio levels`, with the scripts already copied), the
  thumbnails are not emptied (one older than its chart is remade on its own) and the bundles are not checked.
- `python catalogue/publish.py EXPORT.csv [--assets DIR] [--prune] [--intraday-stocks]`, the way before packages: it
  also checks the columns against the contract (and leaves out intraday stock strategies), but there is no sha256 or
  private list, it leaves the files the shop already has as they are, and it deletes `catalogue/release.json`, which
  would no longer say what is shown.

`docs/catalogue-updates.md` covers the monthly and the daily refresh.

## Bag mode

One buyer asked for a test: bots mined, chosen and tested only before a cutoff, for MetaTrader 5 (CFDs) and
NinjaTrader 8 (index futures), each with its backtests and robustness tests, sealed with sha256 before he looks;
he measures what comes after the cutoff himself. The generator makes that **bag** (`run_bag.py`, its
`bag/package.py`), and **bag mode** shows it to him on a private Edgefolio of his own: the same code as a second
instance on its own subdomain, with its own install file, database, port and keys
(`tuisku_servidor/quant/`). The whole of it, in [docs/BAG_MODE.md](docs/BAG_MODE.md).

- **On** with `EDGEFOLIO_BAG_DIR` (the bag's private folder; relative, inside the data folder). Off (the default),
  the shop does not change at all. On, `app.py` starts the core with `tool.bag.json` (same slug; a **business**
  ficha: no open sign-up, the core's door lets in only members of a company that has the tool, a host-only cookie
  with the instance's own key, no ads or cookie notice) and registers the bag's blueprint instead of the shop's:
  no prices, no PayPal, none of the shop's routes or tasks.
- **Importing:** `flask --app app edgefolio bag-import PACKAGE [--prune]` (`edgefolio/bag_import.py`) checks every
  sha256, the seal (the sha256 of the manifest's canonical file list), every path (nothing may escape the package)
  and that nothing in it is from the buyer's period, before writing anything; then it publishes the files into
  `releases/<seal>-<stamp>/` of the private folder and switches `current.json` to it in one step. The pages see it
  on the next request.
- **Pages** (all with a session and a company with the tool; light theme): `/` (the periods with the buyer's
  after the cutoff, «no usado»; the honest numbers of every candidate; the bots by instrument and timeframe,
  filtered by platform and direction), `/bots/<id>` (rules, metrics per platform and contract, net by year,
  robustness, equity, downloads), `/seal` (the seal and how to check it) and their downloads. Every file leaves only
  if it still has its sealed sha256.
- **The second instance** needs, in its own install file, `EDGEFOLIO_BAG_DIR` in `tools.edgefolio.env` and, in its
  own `env_files`, its own `DATABASE_URL` and `FLASK_SECRET_KEY`; its unit must set `PORT` (the shop's
  `gunicorn.conf.py` binds `$PORT`, default production's 5105). [docs/BAG_MODE.md](docs/BAG_MODE.md), «The second
  instance».

## Deploying

**Today** (2026-12-04) the shop runs at https://edgefolio.tuisku.ai on the family server, from `_ztool_main` (the
core's `docs/familia/SERVIDOR.md` §9.5), still with `PAYPAL_MODE=fake` and without the paid scripts in its
`STRATEGIES_DIR`: steps 4 and 5 are what is left (`docs/ESTADO.md`).

1. **The server**: Python 3.10 or later (3.11 recommended), with HTTPS in front.
2. **The core** is private: a GitHub token with read access to `Leci37/zlecitool-core` so that `pip` installs it at
   the tag pinned in `requirements.txt` (**v0.37.0**). Pinned on 2026-12-06: `tool.json` carries the logo's 0.37 keys
   (`"touch_icon"`, `"icon_192"`, `"icon_512"`, `"icon_maskable"`), which an older core refuses.
3. `pip install -r requirements.txt`
4. **The environment**: the family's common one (`FLASK_SECRET_KEY` the same as the others, `DATABASE_URL` to
   Postgres, `ZLECITOOL_PUBLIC_URL`, SMTP, `ZLECITOOL_TRUSTED_PROXIES=1` behind nginx, the legal data) and the
   shop's: `PAYPAL_MODE=sandbox` with its test keys first; with `live`, the first real purchase is the test. Discount
   codes, in `DISCOUNT_CODES`.
5. **The paid scripts**, into `STRATEGIES_DIR` (outside what is served, and kept across deploys). Today's 94 are in
   the private repo `Leci37/tuisku_strategy_scripts` (`strategies/`, generator run 2d00ddc, with `tuisku.ai` written
   in; its README says how to clone it on the server and point `STRATEGIES_DIR` at it). A new catalogue's come from
   the generator's `d_result/pine_TW_b/` (`import --scripts` copies them, checked against the package manifest, into
   the `STRATEGIES_DIR` of the machine where you import: take them to the server from there). `restore-scripts` only
   brings the old catalogue's, no longer sold. `catalogue/levels.json` is already in the repo for the 94; for scripts
   published without it, `flask --app app edgefolio levels` with the real scripts in place writes it (see
   [Commands](#commands)): commit it and restart the shop; until then the visitor's tree shows each result's score.
6. **Start**: `gunicorn -c gunicorn.conf.py "app:create_app()"` (the `Procfile`), without `--preload`: the core's
   clock lives in each process, and Your data with it. With `PAYPAL_MODE=fake`, `gunicorn.conf.py` forces a single
   process (the fake PayPal lives in each process's memory). Tables are created on their own. «Borrar mi cuenta»
   appears on its own once every tool on the database runs 0.30 or newer and has sent its heartbeat; after restoring
   a backup, run `flask --app app zt privacy reclose` before opening the doors.
7. **The daily jobs** are done by the core's clock (the `fx_update`, `send_alerts` and `purge` tasks of
   `tool.json`), in the same gunicorn processes, once across all of them. If the server had a cron for
   `send-alerts` or `fx-update`, remove it: otherwise they would run twice. The alerts need `ZLECITOOL_PUBLIC_URL`
   (step 4).
8. **The FastAPI version's data** (`private/shop.db`) is not brought over on its own: its orders have no core
   account, so they would become orders without an account (each buyer sees them by proving their email). If
   needed, copy them into `edgefolio_order` / `edgefolio_download` with a one-off script.

## Before selling again

Today's strategies, the 94 of 2026-10, come from run 2d00ddc of the generator's `_ztool_dev` branch, which already
fixes what its review found (a third computed their indicators in TradingView differently from the Python that
trained them, and the Ichimoku family used future prices when training): they were created on 13 Oct 2026 and
expire on 13 Jun 2027 (each script's «Expiry date»). Its README warns that, tested on data they did not see, the
strategies lose on average after costs, and leaves to the owner how to list them. Not done, because they need data
or jobs the shop does not have: the daily job that measures each strategy since release
(`catalogue/since_release.csv`) and paid versions beyond v1.

## What changed since the FastAPI version

- **A zlecitool tool**: Flask on the core (`app.py` like the template's, `tool.json`, the `edgefolio/` package), with
  `testing.check_tool(app)` in the tests. FastAPI and uvicorn are gone.
- **The core's shell**: the bar with the Edgefolio wordmark, the language menu, the account («Entrar»), the colour
  stripe, the footer and the legal pages are the family's; the shop's items in the bar (Lite | Pro, «Mis
  estrategias», «Ver tutorial», TradingView, the currency) go in its slots, with the design's markup. The page looks
  as before; what changes is «Entrar», «Preferencias de cookies» in the footer and the family's cookie notice.
- **The core's accounts**: the shop's link sign-in and its `ef_session` cookie are gone. A purchase made without an
  account shows once the email is proven (the `edgefolio_email_proof` table).
- **The shared database** (SQLAlchemy, `edgefolio_*` tables) instead of `private/shop.db`; private files in the
  tool's data folder.
- **The core's emails** (`zlecitool_core.mail.send`): without SMTP, in `<data>/mail/`. The `outbox` table,
  `MAIL_MODE`, `SMTP_*`, `PUBLIC_URL` (now `ZLECITOOL_PUBLIC_URL`) and `tools/outbox.py` are gone. The core sends
  them in the background: an SMTP failure stays in its log (the free download is already recorded and can be asked
  for again).
- **The texts** in `i18n/ui.json` with the core's dictionary and language; the keys that clashed with its own,
  renamed; every refusal, a translated key.
- **The jobs** are commands: `restore-scripts`, `fx-update`, `send-alerts`, `subscribers` (before,
  `tools/update_fx.py`, `tools/send_alerts.py`, `tools/outbox.py`); since 2026-10-26 the core's clock runs the daily
  ones ([Commands](#commands)).
- **Per-address limits** are counted with the address's row locked (also with several processes and with Postgres);
  before, with a per-process lock.

## The design

The views in `static/js/views/` are the templates of the Claude Design design (`docs/design/`) turned into Preact
views one by one, with what the shop adapted (the routes, the core's bar, the counted links…). A new export comes in
with a three-way merge:

```
python tools/design_update.py PATH/TO/ZIP             # says what would change; writes nothing
python tools/design_update.py PATH/TO/ZIP --apply     # applies it: views, texts, docs/design/ and notes
```

Where the shop and the design touched the same thing, the conflict is left marked: resolve it by keeping what the
shop adapted and taking the design's change; `tests/test_page_code.py` flags anything left half-done. Then `pytest`,
`python tools/screenshots.py` and a comparison with the mock-up (`python docs/design/serve.py`, at 1366, 768 and
390 px). The zip is kept as it came in `docs/handoff/<date>/` with its `CAMBIOS.md`: each difference, marked tool or
core. Anything about the core's bar, footer, account, language or tutorial goes to «Para el núcleo», never to a
patch here.

## What is here

```
app.py, tool.json          start-up and the tool's manifest
tool.bag.json              bag mode's ficha (business, invite-only), which app.py picks with EDGEFOLIO_BAG_DIR
edgefolio/                 the shop: routes.py (the routes), models.py (the tables), cli.py (the commands);
                           catalogue, search, pricing, paypal, orders, downloads, formats, free, mine,
                           proofs, alerts, levels, media, fx, settings, shop, web (the work, without Flask);
                           tasks (the clock tasks); your_data (an account's part of Your data: export and
                           erase); release.py (importing a generator package); bag mode: bag_import.py
                           (checking and publishing a sealed bag), bag.py (reading it), bag_routes.py and
                           bag_cli.py (its pages and its command)
templates/edgefolio/       shop.html, the page on zt/base.html; bag/, bag mode's pages
static/                    the page as it is (not compiled): js/ (Preact + htm, the design's views),
                           css/ (edgefolio.css, theme.css and bag.css), vendor/, trees/, img/, assets/ (two
                           charts and one preview per strategy, icons)
i18n/ui.json               the shop's texts, in 8 languages
catalogue/                 catalogue.csv, indicators.csv, bundles.json, fx.json; contract.json (the contract
                           with the generator); listed.json (which of its
                           strategies are on sale, chosen by the owner; without it, all of them);
                           release.json (which generator run the catalogue comes from:
                           written by a package import); levels.json (each script's levels, for the tree:
                           the import and `levels`); publish.py (the bridge with the generator) and previews.py
tests/                     the tests (above)
tools/screenshots.py       the browser walk-through (the screenshots above)
tools/design_update.py     applying a new design export (with dc2htm.py, which makes the views)
docs/                      in the four blocks of its index, docs/README.md: VISION, DECISIONES and COSTES;
                           PANTALLAS, FLUJO_USUARIO, FLUJO_ADMINISTRADOR and GUIA_USO; API_ENDPOINTS (and its
                           _referencia), DATOS and tecnico/LOGS.md; ESTADO. IMPLEMENTATION-v7.md, USER-FLOW-v7.md
                           and catalogue-updates.md (the design's, updated with each export); design/ (the
                           reference design and its flow, with its vendor/: python docs/design/serve.py opens
                           it), handoff/<date>/ (each export as it came and its CAMBIOS.md), historico/, img/
market/                    how it is sold (the shop is its own commercial website): market/README.md
```
