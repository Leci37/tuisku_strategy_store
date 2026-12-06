# Edgefolio status

What is done, what is missing and what is asked of the core (the core's `docs/estandar/DOCS.md`, §1). It starts on
2026-11-15, with the logs round; earlier work is in the README ("What changed since the FastAPI version" and "Before
selling again"), in `design/STATUS.md` (the design's) and in the repo history.

## Done

### Its logo everywhere, on core 0.37 (2026-12-06, branch `claude/marca-propia`, not deployed)

The owner, the same day: "the new logos have to appear everywhere: the admin panel, statistics, the commercial web,
the app icons, everywhere". The core's `_ztool_dev` (0.37.0, merges `21d8d7a` and `2296d2c`, **not tagged**) carries
a public tool's whole brand; the shop asks for it ([MARCA.md](MARCA.md), «Where it shows»):

- `tool.json`: `"touch_icon"` (the phone icon), `"icon_192"`, `"icon_512"` and `"icon_maskable"` (the installed
  app's and phone notices' icons; the shop has no `"app"` or `"notices"` yet), the files that were already in
  `static/brand/`. With `"mark"`, the core's HTML mails carry the drawing and «Edgefolio» on top, and every tool's
  admin panel and statistics paint it beside the shop's name (`core_tool.icon`, recorded at start-up). The bag card
  (`tool.bag.json`) does not change: its `"brand"` already had the phone icon, and its `check_tool()` passes.
- [DATOS.md](DATOS.md): its generated tables, written again by the 0.37 core, now in English (its CHANGELOG, «For
  the tools»).
- `tests/test_brand.py`: the four keys in the card, `<link rel="apple-touch-icon">` naming ours on the shop and on
  «Entrar», the sign-in link mail with our drawing attached (`cid:zt-mark`) and «Edgefolio», and `zt_tool_icon`
  painting our drawing (tuisku's blob for a tool without one).
- Checked for tuisku's logo where Edgefolio's should be: the shop's own mails are plain text (no image), the zip's
  `README.txt` is plain text headed «Edgefolio», and nothing in `i18n/ui.json`, the templates or `market/` names
  tuisku's logo for the shop. What still shows it: the screenshots in `docs/img/` and the two guide videos, made
  before the logo (below, "What is missing").
- **Not shippable on v0.36.0**: `requirements.txt` still pins `v0.36.0`, whose core refuses the four new keys (an
  unknown key in `tool.json` is an error: the shop would not start). The suite passes against the core's
  `_ztool_dev`, which the CI installs. **Before merging into `_ztool_main` or deploying: pin the 0.37 tag**
  (below, «With 0.36»).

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
- The phone icon, the installed app's icons and the mark on the HTML mails waited for core 0.37: done the same day
  on its `_ztool_dev` (above, «Its logo everywhere»), with the 0.37 tag still to pin.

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
- **The screenshots and the guide videos with the logo**: `docs/img/` (`tools/screenshots.py`, with the shop
  running) still shows tuisku's logo on «Entrar» and the bar without the mark, and so do the two guide videos
  (`market/videos/VIDEOS.md`: both to re-record).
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
- **Pin core 0.37 when the owner tags it** (`v0.37.0` in `requirements.txt` and in the README's «Deploying»): the
  four keys of «Its logo everywhere» are already in `tool.json` and only a 0.37 core accepts them, so `_ztool_main`
  and the server wait for it. With the pin, read its CHANGELOG («For the tools»: the logs and `check_tool()` texts
  in English) and run the suite against the tag.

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
