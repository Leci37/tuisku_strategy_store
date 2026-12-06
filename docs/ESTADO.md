# Edgefolio status

What is done, what is missing and what is asked of the core (the core's `docs/estandar/DOCS.md`, §1). It starts on
2026-11-15, with the logs round; earlier work is in the README ("What changed since the FastAPI version" and "Before
selling again"), in `design/STATUS.md` (the design's) and in the repo history.

## Done

### Its own logo, on core 0.36.0 (2026-12-06, branch `claude/marca-propia`, not deployed)

The owner's pick in the family's logo round: the lowercase «e» with two candles and the tuisku wind, inside the
tuisku blob ([MARCA.md](MARCA.md)).

- The kit from one drawing, `brand/` with `brand/generar.py`; what the web serves, in `static/brand/`, and
  `static/favicon.svg` (the server's panel) is now the small drawing, no longer the white «E».
- `tool.json`: `"mark"`, `"favicon"`, `"favicon_ico"` and `"og_image"` beside the `"wordmark"`. The bar and the
  footer carry the mark and «Edgefolio», with no tuisku in view; «Entrar» too; the tab and `/favicon.ico` are the
  shop's, and the share image is `static/brand/og.png`. Bag mode's `"brand"` (`tool.bag.json`) names the same files,
  plus the phone icon.
- `requirements.txt` on `v0.36.0`, which `"mark"` needs, with [DATOS.md](DATOS.md) (the core's generated tables,
  which its `check_tool()` requires) and `accesslog = None` in `gunicorn.conf.py` (below, «With 0.36»).
- `tests/test_brand.py`: both tool cards, the kit at its sizes from the owner's drawing, and what the pages show and
  serve.
- Waiting for core 0.37 (not tagged yet): the phone icon and the installed app's icons (`"touch_icon"`,
  `"icon_192"`, `"icon_512"`, `"icon_maskable"`, with their files ready in `static/brand/`) and the mark on the HTML
  mails. When it is tagged: pin it and add the four keys to `tool.json`. Not retaken: the screenshots in `docs/img/`
  still show the bar without the mark (`tools/screenshots.py` makes them again).

### Bag mode (2026-12-05, branch `claude/quant-bag`, not deployed)

For one buyer's test (bots mined and validated only before a cutoff, sealed before he looks), an Edgefolio instance
can run in **bag mode** (`EDGEFOLIO_BAG_DIR`): the same code with `tool.bag.json`, a business ficha (no open sign-up,
only members of a company with the tool), the bag's pages instead of the shop's, and `flask --app app edgefolio
bag-import` to publish the generator's sealed package into a private folder, checked in full first. With the setting
off the shop does not change. The second instance on the server (its install file, database, keys, unit and site) is
the owner's to write, from [BAG_MODE.md](BAG_MODE.md), «The second instance». Nothing was asked of the core: invite-only
is the core's business type.

### Deployed (2026-12-03/04)

The shop runs at https://edgefolio.tuisku.ai on the family server, from `_ztool_main` (merged by the owner on
2026-12-04), on core 0.35.0 (the core's `docs/familia/SERVIDOR.md` §9.5). **It does not sell yet**: `PAYPAL_MODE`
is still `fake` (so `gunicorn.conf.py` runs a single process), and the paid scripts are not in the server's
`STRATEGIES_DIR` (a paid download answers `errFileMissing`). What is left, under "What is missing". The user guide,
`GUIA_USO.md`, was written on the published site.

### Core 0.35.0 — wrapping up the 0.36 cycle (2026-11-25)

What the cycle's coordinator answered, delegated by the owner (`pruebas/2026-11-24_ciclo_036/RESPUESTAS.md`,
«Edgefolio»; rule 1: nothing is promised that is not true today):

- **The trust row says «Recibo por correo»** (`trustInvoice`, in the 8 languages): it said «Factura por correo», and
  what arrives is a receipt with no invoice number or VAT. It goes back to «Factura» with the core's VAT receipt
  (below, "What is missing"). `tests/test_texts.py` watches it.
- **Step 3 of the welcome tour** (`tour3Text`) states the days of `DOWNLOAD_DAYS`, in its number's form, like the
  trust row and the free strategy's «Hecho»: it had a hard-coded 7 in the 8 languages. Its test, in a Chromium, is in
  `tests/test_texts.py`.

### Core 0.35.0 — the 0.36 cycle in the documents (2026-11-25)

Without touching the code: `docs/` in the core's four blocks (a new `README.md`; `VISION.md`, `DECISIONES.md`,
`COSTES.md`, `DATOS.md` and `FLUJO_ADMINISTRADOR.md`, written from the code and what already existed; the previous
index and the shop's 2024 notes, to `historico/`), the links to the core's new paths, `market/` (how it is sold) and
the videos of the two flows (`market/videos/VIDEOS.md`). What the code already asks of 0.36 is still waiting: below,
"With 0.36".

### Core 0.35.0 — the logs round (2026-11-15)

- Every state change leaves its line (orders and captures, links and downloads, free strategies and the newsletter,
  email proofs, favourites, Your data), with ids and counts, never an email, a code or a token; every refusal, a
  single line, with the route's rule; every task says what it did; the ECB and PayPal failing, a WARNING; the
  unexpected, with its traceback. File by file, in [tecnico/LOGS.md](tecnico/LOGS.md); the tests, in
  `tests/test_logs.py`.
- The second round (2026-11-16 and 2026-11-24, the owner asked for 25 % more and at least 30 per layer): client from
  1 to 37 lines, server from 52 to 71 and endpoint from 5 to 30. The client has its own helper,
  `static/js/lib/log.js`: it writes to the console until 0.36 and will then use `zt.log` with no other change. The
  endpoint gets what the route decides and the per-request line does not say. In
  [tecnico/LOGS.md](tecnico/LOGS.md), "Second round".

## What is missing

- **Selling on the published shop** (deployed above): the paid scripts of the 94 into the server's `STRATEGIES_DIR`
  (from the private repo `Leci37/tuisku_strategy_scripts`; README, "Deploying", step 5), then `PAYPAL_MODE=sandbox`
  with its keys and, after a test purchase, `live` (step 4). Before that, what the README asks in "Before selling
  again".
- **Payments, through the core.** `edgefolio/paypal.py` is the shop's own PayPal client, and since 0.35 payments
  belong to the core (CONTRATO §10, «Pagar: Stripe y PayPal»). Its migration was pending before the logs round, and
  its logs go with it. The owner's decisions for it (Luis, 2026-11-24):
  1. **VAT is included in the price.**
  2. **Gateway: PayPal and Stripe, both**; we do not tie ourselves to one.
  3. **Receipt: a single one, the core's**, which already itemises VAT; the shop shows and links it (and stops
     sending its own, `mailReceiptBody`). With it, the trust row goes back to «Factura por correo» (`trustInvoice`,
     in the 8 languages; until then, «Recibo por correo»: 2026-11-25).
  4. **Its tests wait for nothing:** the core's test gateway exists since 0.35 (`testing.fake_payments`,
     `testing.FakeGateway`; CONTRATO).

  The work was defined as WP1, WP2 and WP3 in the «trade» chat on claude.ai, which is not written in this repo: what
  each one is has to be brought here before starting them. The Alpaca keys, only through the secure form, never
  through a chat.
- **What of the logs is left from 0.36** (below, «With 0.36»): the trace of the ECB call (`external_call`) and the
  `Refused |` lines the core's per-request line now repeats. What the shop will do with each, in
  [tecnico/LOGS.md](tecnico/LOGS.md).
- **What is still open from October**, for the owner to decide (TradingView's terms for selling scripts, expired
  strategies that keep being sold, the levels on the server…): in «Lo que sigue abierto» of
  [handoff/2026-10-06/CAMBIOS.md](handoff/2026-10-06/CAMBIOS.md). What is already decided, in
  [DECISIONES.md](DECISIONES.md).

## With 0.36

Core 0.36.0 came out on 2026-12-04, but the owner decided that day that only alter moves up: the tools that work on
0.35.0 stay pinned to it and adopt 0.36 when they need it (the core's `docs/plan/DECISIONES.md`). The shop needed it
for its own logo (`"mark"`), so it moved up on 2026-12-06 (above, «Its own logo»), with only what the move itself
asks. **Done**:

- **The pin**, `v0.36.0` in `requirements.txt`; the whole suite passes against the tag (on Windows, 479 passed and
  2 skipped: no symlinks, no paid scripts on this machine).
- **`docs/DATOS.md`, its "Tables"**, generated (`flask --app app zt tables --write docs/DATOS.md`) and checked by
  `check_tool()`.
- **`check_tool()` with `logs_check`**: nothing to fix (no own handlers, `print` or loggers outside the slug).
- **The per-request line is the core's** (`zlecitool.requests`), and `accesslog = None` in `gunicorn.conf.py`
  (decided on 2026-11-15). **`zt.log`** is on every page: `static/js/lib/log.js` uses it with no change («For the
  core», 1).

**Still to do** (the core's `docs/estandar/ESTRUCTURA.md` §12 and its CHANGELOG, «Para las herramientas»):

- **`tests/test_flow.py`** with `testing.flow` and `flow.assert_walked` (today the purchase walk-through is
  `tests/test_walkthrough.py`); the `<!-- zt:paso … -->` markers in the two flows, their screenshots (`FLOW_SHOTS=1`,
  in `docs/img/flujo/`) and `tests/test_docs.py` with `flow.doc_problems`.
- **`external_call` for the ECB** («For the core», 2), the `Refused |` lines the core's line now says, and the
  browser tests of a failure reaching `POST /zt/log` ([tecnico/LOGS.md](tecnico/LOGS.md), «What depends on 0.36», 1
  to 3).
- **Core 0.37** (not tagged yet), for the logo: `"touch_icon"`, `"icon_192"`, `"icon_512"` and `"icon_maskable"` in
  `tool.json` (above, «Its own logo»).

## For the core

1. **The front end: `zt.log`** (0.36, CONTRATO §27: `debug`/`info` to the console, `warn`/`error` also to the server
   via `POST /zt/log`, and `zt.log.view(tipo, nombre)`). Since the second round, the shop already writes in place with
   its helper, `static/js/lib/log.js`, with the same signatures: in `App.fail` (the shop fetches with its own
   `lib/api.js`, not `zt.fetchJSON`, so the core does not see its network failures), in the `catch` blocks that were
   silent, and in `App.componentDidUpdate` for its screens, tabs and dialogs (its dialogs are not `zt.openDialog`).
   Until 0.36 it only writes to the console; after the upgrade, the helper uses `zt.log` and `warn` and `error` reach
   the server, with nothing else touched. **On 0.36 since 2026-12-06.**
2. **`external_call`** (0.36: `from zlecitool_core.observability.trace import external_call`): the trace of the ECB
   call (`edgefolio/fx.py`). The shop is on 0.36 since 2026-12-06: still to do («With 0.36»).
3. **The `check_tool()` checks**: no own handlers and no `print` in the package, and, with `privacy_sample`, that the
   test account's email and name do not show in the logs. **Passing on 0.36 since 2026-12-06**, with nothing to fix.
4. **The per-request line.** With `python app.py`, the core sends werkzeug's line to the day's file, and it carries
   the IP, the path with its credentials (`/api/download/<token>`, `/api/news/confirm?token=…`,
   `/api/download/all?t=…`), the query the person typed (`GET /api/strategies?q=…`, seen with the test account on
   2026-11-15) and, at start-up, werkzeug's `Debugger PIN`. With gunicorn, the `accesslog = "-"` of
   `gunicorn.conf.py`, in its default format (IP, request with its query, referer and agent), sends it to standard
   output. 0.36 solves it: the per-request line is the core's (`zlecitool.requests`, by the route's rule, with the
   account by its id, the result, the time and `error=errAlgo` on a refusal; no IP or query) and werkzeug's goes.
   And when moving to 0.36, in the same change, `accesslog = "-"` becomes `accesslog = None` in `gunicorn.conf.py`,
   like the template (decided on 2026-11-15; the core will say so in «Para las herramientas» of its CHANGELOG).
   **Done on 2026-12-06**, with the move to 0.36.
