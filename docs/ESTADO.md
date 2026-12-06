# Edgefolio status

What is done, what is missing and what is asked of the core (the core's `docs/estandar/DOCS.md`, §1). It starts on
2026-11-15, with the logs round; earlier work is in the README ("What changed since the FastAPI version" and "Before
selling again"), in `design/STATUS.md` (the design's) and in the repo history.

## Done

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
- **What of the logs waits for 0.36** (below, "For the core"): the front end, screen changes, the trace of the ECB
  call and the `check_tool()` checks. What the shop will do with each, in [tecnico/LOGS.md](tecnico/LOGS.md).
- **What is still open from October**, for the owner to decide (TradingView's terms for selling scripts, expired
  strategies that keep being sold, the levels on the server…): in «Lo que sigue abierto» of
  [handoff/2026-10-06/CAMBIOS.md](handoff/2026-10-06/CAMBIOS.md). What is already decided, in
  [DECISIONES.md](DECISIONES.md).

## With 0.36

Core 0.36.0 came out on 2026-12-04, but the owner decided that day that only alter moves up: the tools that work on
0.35.0 stay pinned to it and adopt 0.36 when they need it (the core's `docs/plan/DECISIONES.md`). When the shop moves
up (the core's `docs/estandar/ESTRUCTURA.md` §12), all of this goes in the same change, and none of it before:

- **The pin**, in `requirements.txt`.
- **`docs/DATOS.md`, its "Tables"**, generated (`flask --app app zt tables --write docs/DATOS.md`): the docstrings of
  the nine tables are already there.
- **`tests/test_flow.py`** with `testing.flow` and `flow.assert_walked` (today the purchase walk-through is
  `tests/test_walkthrough.py`); the `<!-- zt:paso … -->` markers in the two flows, their screenshots (`FLOW_SHOTS=1`,
  in `docs/img/flujo/`) and `tests/test_docs.py` with `flow.doc_problems`.
- **`check_tool()` with `logs_check`**, and the logs work already waiting: `zt.log` instead of the
  `static/js/lib/log.js` helper, `external_call` for the ECB, the per-request line and `accesslog = None` (below,
  "For the core"; the plan, in [tecnico/LOGS.md](tecnico/LOGS.md)).

## For the core

1. **The front end: `zt.log`** (0.36, CONTRATO §27: `debug`/`info` to the console, `warn`/`error` also to the server
   via `POST /zt/log`, and `zt.log.view(tipo, nombre)`). Since the second round, the shop already writes in place with
   its helper, `static/js/lib/log.js`, with the same signatures: in `App.fail` (the shop fetches with its own
   `lib/api.js`, not `zt.fetchJSON`, so the core does not see its network failures), in the `catch` blocks that were
   silent, and in `App.componentDidUpdate` for its screens, tabs and dialogs (its dialogs are not `zt.openDialog`).
   Until 0.36 it only writes to the console; after the upgrade, the helper uses `zt.log` and `warn` and `error` reach
   the server, with nothing else touched.
2. **`external_call`** (0.36: `from zlecitool_core.observability.trace import external_call`): the trace of the ECB
   call (`edgefolio/fx.py`). Waits for the move to 0.36.
3. **The `check_tool()` checks**: no own handlers and no `print` in the package, and, with `privacy_sample`, that the
   test account's email and name do not show in the logs. Waits for 0.36.
4. **The per-request line.** With `python app.py`, the core sends werkzeug's line to the day's file, and it carries
   the IP, the path with its credentials (`/api/download/<token>`, `/api/news/confirm?token=…`,
   `/api/download/all?t=…`), the query the person typed (`GET /api/strategies?q=…`, seen with the test account on
   2026-11-15) and, at start-up, werkzeug's `Debugger PIN`. With gunicorn, the `accesslog = "-"` of
   `gunicorn.conf.py`, in its default format (IP, request with its query, referer and agent), sends it to standard
   output. 0.36 solves it: the per-request line is the core's (`zlecitool.requests`, by the route's rule, with the
   account by its id, the result, the time and `error=errAlgo` on a refusal; no IP or query) and werkzeug's goes.
   And when moving to 0.36, in the same change, `accesslog = "-"` becomes `accesslog = None` in `gunicorn.conf.py`,
   like the template (decided on 2026-11-15; the core will say so in «Para las herramientas» of its CHANGELOG). Until
   then it is not touched.
