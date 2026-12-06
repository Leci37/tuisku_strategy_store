# CLAUDE.md — zlecitool tool `edgefolio`

This is a **zlecitool** tool: a small Flask app that holds only its own work. What is common comes from the core,
`zlecitool-core`, installed as a dependency (its version is pinned in `requirements.txt`).

It is **public**: anyone browses the shop without an account and buys without one; accounts are the core's (the same
in every tool). It has its own logo (the «e» with two candles in the blob, 2026-12-06; `docs/MARCA.md`, `brand/`):
the mark and the word Edgefolio in the top bar, the footer and «Entrar», and its favicon and share image
(`"wordmark"`, `"mark"`, `"favicon"`, `"favicon_ico"` and `"og_image"` in `tool.json`); with core 0.37, also its phone
and app icons (`"touch_icon"`, `"icon_192"`, `"icon_512"`, `"icon_maskable"`), the core's mails and every admin
panel (pin the 0.37 tag before `_ztool_main`: a 0.36.0 core refuses those keys). It has no ads, and **sells
with PayPal, not credits** (no `"prices"`).

Before writing code, read what the core offers: its **CONTRATO.md** (in development, `../zlecitool-core/CONTRATO.md`;
if missing, on GitHub: `Leci37/zlecitool-core`, at the tag in `requirements.txt`). And this repo's README: the
database, purchases, the email proof.

The order of work is the core's `docs/estandar/CICLO.md`: from the idea to the published site, which document comes
before each thing. This repo's documents are in `docs/` (index: `docs/README.md`, in the four blocks of
`docs/estandar/DOCS.md`); how it is sold, in `market/` (`docs/estandar/MARKET.md`).

## Rules

1. **What is common is not written here.** Accounts, security, look, languages, mail, tests: they come from the
   core. If something is missing, **stop and say so**: it is added to the core, in another session and in its repo,
   a new version is released and this repo upgrades. No local patches.
2. **Nothing copied** from the core or from another tool.
3. **Import from the core only what its CONTRATO.md lists.**
4. **Prefixed tables:** `__tablename__ = "edgefolio_something"`, always explicit. `core_*` tables are the core's:
   never read or written.
5. **Everything in its place:** `app.py` only starts the app; `edgefolio/routes.py` takes the request and answers;
   the modules beside it (`search`, `pricing`, `orders`, `downloads`, `free`, `mine`, `proofs`, `alerts`…) do the
   work, without Flask, so they can be tested alone; `edgefolio/models.py` holds the tables.
6. **Files only inside** `current_tool().data_dir` (the paid scripts, the thumbnails, the day's FX rates). What is
   published (catalogue, charts, cut previews) goes in the repo.
7. **Tests green:** `pytest`. `testing.check_tool(app)` is the core's contract: never removed or bypassed.
8. **Upgrading the core** is a decision: read its CHANGELOG, change the tag in `requirements.txt` and run the tests.
9. **Language: English** (the owner, 2026-12-04; the core's `docs/estandar/LANGUAGE.md`). Documents, log messages
   (text and `key=value` keys), what an operator reads (the output of `flask --app app edgefolio …`, config and
   PayPal errors) and new or edited comments and docstrings, in English; existing comments are translated when a
   file is edited for a real change, model docstrings already are. Code names in English. What users see stays in
   their language: templates, `i18n/ui.json`, mails to users, the published text of `market/` (the video scripts);
   what the zip delivers (its formats) is in English, like the script. Paths and file names do not change, and history
   is not rewritten (`docs/historico/`, the dated `docs/handoff/<date>/CAMBIOS.md`). What Claude Design delivered
   stays as it came (`docs/design/handoff/`, the templates): it is the three-way-merge base of
   `tools/design_update.py` (rule 17). The shop's copies of its notes (`docs/design/*.md`) are in English; a design
   change to one comes in as a conflict, and its new text is translated.
10. **Every route requires a session** by default; what a guest uses (browsing, buying, downloading with their link,
    the free strategy) is marked `@public`. No hand-written `login_required`. Signing in is the core's, also with an
    email link (0.26): no `login_user` and no shop-made "sign in by email" (the shop dropped its own when it moved to
    the core); to send someone there, `url_for('zlecitool_accounts.link_request', next=…)`. What is done signed in
    carries `user_id` → `core_user.id`.
11. **An email is not an account.** The core does not verify the email at sign-up: what was done as a guest with an
    email (an order, a free strategy) belongs only to an account that has **proven** that email (`proofs`, table
    `edgefolio_email_proof`). Nothing is ever shown just because the account's email matches. Nor are favourite
    alerts sent without proof. Since 0.26 the core proves the account's email when signing in with a link
    (`accounts.email_proven()`); My strategies still asks for the shop's proof, and Your data (rule 23) accepts
    either.
12. **Prices only on the server.** The browser sends ids, bundle keys and the typed code; the server sets the price,
    the discount (capped by `MAX_DISCOUNT`) and the total asked from PayPal, and checks the amount on capture. No
    discount code ever reaches the browser.
13. **Full scripts** only leave through a link the shop gave, which expires and has counted downloads (a conditional
    `UPDATE`, never read-then-write). Public previews are cut.
14. **The session is shared by every tool:** only `edgefolio.something` keys, small. The shop's own cookie
    (`edgefolio_buyer`, the buyer's) carries only a token, and the database its hash.
15. **A refusal is a dictionary key** (`{"error": "errSomething"}`), never a sentence in the code. Every POST from the
    page carries the CSRF token (the core's `csrf.js` adds it to each `fetch`).
16. **UI texts** in `i18n/ui.json`, in the 8 languages at once; no key may repeat one of the core's. The page reads
    them from the core's dictionary (`zt.i18nReady`) and repaints on `zt:language`.
17. **The page extends `zt/base.html`** (`templates/edgefolio/shop.html`, full width): the top bar, language,
    account, footer and legal pages belong to the shell; the shop's items in the bar go in `topbar_start` and
    `topbar_end`. The views are the design's (`docs/design/`), with its markup and inline styles: they change the
    way the design changes, not by eye. A new export comes in with `tools/design_update.py` (three-way merge): in a
    conflict, what the shop adapted stays (routes, `data-*` hooks, `dir="auto"`, busy «Pagar», notices) and the
    design's change goes in. The zip goes as is to `docs/handoff/<date>/` with its `CAMBIOS.md` ("For the core":
    top bar, footer, account, language, cookies, the core's tour). An app screen (on the phone, with `"app"` in the
    tool file) extends `zt/app.html` (compact bar, the tool file's tabs, no footer).
18. **No inline JavaScript** (no `<script>…</script>`, no `onclick=`): it goes in `static/js/`, as modules.
19. **Mails** with `zlecitool_core.mail.send`, in the request's language; their links with
    `http.external_url(…, trusted_host_ok=False)`: from `ZLECITOOL_PUBLIC_URL`, never from the Host header.
20. **What runs at a time or every N minutes** is declared in `"schedule"` in `tool.json`, and its function, in
    `edgefolio/`, is registered with `add_task(app, "name", function)` in `create_app()`, before
    `create_tables(app)` (core 0.25). No threads with `sleep`, no `cron`, no APScheduler: with two processes or two
    servers it would run twice. It runs in another thread, without anyone's request or `current_user`, and **may
    repeat**: count from `run.scheduled_for` (when it was due), never from "now", and record what was done with
    `run.key` in a unique column of its table, in the same transaction. Before waiting on something slow that is not
    the core's (the ECB or PayPal, with httpx), `db.end_idle_transaction()`. Its links with
    `external_url(…, trusted_host_ok=False)`. In its tests, `testing.run_task(app, "name", at=…)` twice and
    `testing.tick(app, at)`. This is how `fx_update` (the ECB rates, weekdays at 17:00 Madrid) and `send_alerts`
    (favourite alerts, daily at 09:00) run since 2026-10-26, and `purge` (04:00), in `edgefolio/tasks.py`; the
    `fx-update` and `send-alerts` commands stay for running them by hand. An old `cron` on the server is removed
    (README, «Deploying»).
21. **The phone is the core's** (0.28). The app is requested in the tool file (`"app"`; the shop has none); no own
    service worker or manifest; nothing of anyone's in browser caches (what is someone's is never
    `Cache-Control: public`). New `localStorage` keys carry the slug (`edgefolio.something`; the old ones,
    `tuisku-sf-…` and `edgefolio-…`, stay: renaming them would forget what was chosen). The design's bottom bar
    (`views/phonebar.js`) carries `data-zt-bottom`: the shell measures what it covers and leaves room, never a
    hand-made `padding-bottom`. New dialogs and sheets with `zt.openDialog`; browser tests with `testing.mobile`
    (`tests/test_phone_bar.py`).
22. **Notices and the device are the core's** (0.29). A tray or phone notice uses `notices.send` (its kinds in
    `"notices"` in `tool.json` and its texts in `i18n/ui.json`; in a task or a job, with `key`): no own push, bell or
    notification permission (the permission with `zt.push.ask()` inside a tap). The shop's mails (free strategies,
    favourite alerts, the receipt) stay mails (rule 19). Motion, camera, sharing and keeping the screen on use
    `zt.motion`, `zt.scan`, `zt.share` and `zt.keepAwake`, with their permission in `"permissions"`; what a scanned
    code says is external input: check it on the server.
23. **Your data is the core's** (0.30). "My data" (download my data, delete my account) belongs to the core; the
    shop's part is exported and erased by `edgefolio/your_data.py`, registered with
    `privacy.add_privacy(app, export=…, erase=…, keep=…)` in `create_app()`, before `create_tables(app)`. Both run on
    their own clock, without `current_user`, and **may repeat**; `erase` does not commit. Every column holding an
    account id uses `db.ForeignKey("core_user.id")`. What was done as a guest belongs to an account only through a
    proven email: the account's if the core proved it (`subject.email`) or one of its proofs (rule 11); never an
    unproven one. **Orders stay** (`keep`: tax law requires them), without email, without the PayPal email and
    without the buyer cookie hash; an account's orders point at the deleted account. Everything else of the account
    goes. A new table or column with personal data goes into `export` and `erase` in the same change. Whatever writes
    or mails accounts outside a request (favourite alerts) checks `privacy.closed(ids)` first, and an order of a
    deleted account is not captured. No exporting or erasing on our own. `check_tool(app, privacy_sample=…)` checks
    it (`tests/test_privacy.py`, with `testing.export_account` and `testing.close_account`).
24. **One Chromium for the whole pytest session.** The `chromium` fixture in `tests/conftest.py` is session-scoped
    (`scope="session"`), and each test opens its context with `mobile.open_page` and closes it. Never a
    `with mobile.browser()` or a `chromium.launch()` inside a test, nor a browser fixture that is not session-scoped:
    launching Chromium costs 1-2 s each time and **CI minutes are paid for** (in SolarVillage, one per test ate 20 of
    its 82 minutes). `tests/test_layout.py` guards it. The owner's rule, 15-11-2026: never again in any tool.
25. **Logs.** Each change brings its lines in the same commit: a new route, screen, service, task or job, with its
    own; a new `except` or `catch`, with its decision (its line, or a comment saying why it stays quiet).
    `docs/tecnico/LOGS.md` stays up to date, layer by layer and with its count. **No layer below 30**: client,
    server and endpoint (on 24-11-2026, 37, 71 and 30). In the endpoint (`edgefolio/routes.py`) goes what only the
    route knows: what it refuses before calling the service, which response it picks and why, how many results;
    never a copy of the core's per-request line, nor what was searched. In the browser, the shop's helper
    `static/js/lib/log.js`, which writes through the core's `zt.log` (0.36) (`log.debug`, `info`, `warn`, `error` and
    `log.view(type, name)`, the latter only on a change of screen, tab or dialog). Format «What happened |
    key=value key=value», in English (since 2026-12-04), keys in lowercase English snake_case; nothing personal (no
    email, name, typed text, IP, tokens, codes or PINs: accounts by their id, strategies by theirs); no filler: each line a real event, repeats at DEBUG. What matters
    gets its `caplog` test in `tests/test_logs.py`. The full guideline: the core's `docs/estandar/LOGS.md` and its
    CONTRATO §27.

## The twin app

This is the user interface. The data (strategies, results, charts, scripts) are produced by
[Leci37/tuisku_strategy_generator](https://github.com/Leci37/tuisku_strategy_generator/tree/_ztool_dev) (branch
`_ztool_dev`). They connect through **a versioned package**: its step 7 leaves it in its `d_result/package/` and
here it is published with `flask --app app edgefolio import <generator>/d_result/package --scripts
<generator>/d_result/pine_TW_b [--prune]` (`edgefolio/release.py`), which checks it in full before writing anything
and copies the paid scripts to `STRATEGIES_DIR`. The package is never made public: the free strategies' previews go
in full.

The contract is `catalogue/contract.json` (version 1): columns, folders and the name of the paid scripts.
`publish.py` reads it from there; there, `CONTRACT_VERSION` next to `SHOP_COLUMNS`. A change of columns or folders
bumps the version and is made in both repos at once: here `contract.json`, `tests/test_publish.py` and
`tests/test_release.py`; there `S_04_ladding_file_info_to_see_in_web.py` and `tests/test_export.py`. It goes up here
first (or at the same time), also when merging into `_ztool_main`: the generator's CI tests against the `catalogue/`
of our `_ztool_dev` (or `_ztool_main`). The README («The twin app») tells it in full, and the generator's `CLAUDE.md`
the same from its side. Its branches are the same: `_ztool_dev` and `_ztool_main`.

## Branches

Work happens in `_ztool_dev`; `_ztool_main` only for what is stable (merged from `_ztool_dev` when publishing). The
same names in the core and in every tool. `main` is the old shop, and `main_2025-07-29` its copy as it was at its
last change, for the record (`main_original_2025-07-29` is the same commit): not touched.

## Commands

```
pip install -r requirements-dev.txt
playwright install chromium
flask --app app edgefolio restore-scripts     # the paid scripts, from the repo's history
python app.py                                 # http://localhost:5105
pytest
python tools/screenshots.py                   # the walkthrough in a browser (with the server running)
python tools/design_update.py ZIP [--apply]   # a new design export (without --apply, it only reports)
python docs/design/serve.py                   # the design mock-up, to compare
```
