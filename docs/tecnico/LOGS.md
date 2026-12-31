# Edgefolio's logs

The family's logs round, 15-11-2026, on `_ztool_dev` (63de2159) with core 0.35.0. What the shop writes in each layer,
each `except`/`catch` with its decision, each state change, each outside call and each task; what was added and what
waits for core 0.36. Messages and keys are in English since 2026-12-04 (last section).

## The policy, in short

- Format `What happened | key=value key=value`, in English since 2026-12-04 (the owner's decision; the core's
  `docs/estandar/LANGUAGE.md`): `Order created | order=<PayPal id> user_id=…`. Keys in lowercase English snake_case.
  The core's own lines are still in Spanish (`Cuenta creada | user_id=1`).
- People by their id (`user_id=`); the shop's things by their reference: `order=<PayPal id>`, `strategy=<id>` (the one
  in the URL, `AAPL_1Day_1ADX_aaaa1111`), `proof=<id>`, `bundle=<key>`. **Never** an email, anything typed (the
  search, a discount code), an IP, a link token (`/api/download/<token>`, the confirm ones), a script's content.
- Levels: DEBUG, development; INFO, what happened; WARNING, something odd or an outside service failing, and it carries
  on; ERROR, it failed (with the traceback if unexpected).
- A person's refusal (a `Refusal`, `{"error": "errAlgo"}`) is **one line**, the `routes.py` handler's (INFO; WARNING
  on a 5xx): the modules do not repeat it.
- Nothing in code that runs per row or per image request: loading the catalogue counts what is missing in one line,
  not one per strategy.

## How it was checked (F0)

`.env` with `ZLECITOOL_LOG_DIR=C:\Users\leci\Documents\tuisku\logs`, `python app.py` on port 5125 and a walk-through
with a single headless Chromium: the shop as a guest (Lite, a strategy page and its tree, a search for «Zelda
Logsprueba»), a free strategy to `logs-edgefolio@example.test` with the newsletter, a quote with an invalid code and
with `demo20`, an order in the test PayPal and its capture, downloading the `.pine` and the `.zip`, signing up,
proving the email, «Mis estrategias», renewing, two favourites and removing one, signing out; and refusals on purpose
(`size=abc`, a made-up link, an empty cart, «Mis estrategias» without an account). Then the three tasks by hand
(`flask --app app zt task run …`; the alerts one twice).

What `edgefolio-2026-11-15.log` showed:

- it is written, with one `Arranca | núcleo 0.35.0` line per process (also the `flask zt …` ones);
- the core's lines (tasks, mail, accounts: `Cuenta creada | user_id=1`, `Sesión cerrada | user_id=1`) and the dev
  server's per-request line (`werkzeug`);
- **none from the shop**: the walk-through hits none of its 7 lines (they are for failures);
- the tasks only say `empieza` and `bien en 2.0 s`: not how many rates `fx_update` brought, what `send_alerts` sent,
  what `purge` deleted, nor that the second `send_alerts` run did nothing;
- no logger outside the slug (`edgefolio.catalogue`, `edgefolio.levels`, `edgefolio.orders` and the app's);
- the browser console: only the «Failed to load resource» of the refusals on purpose; the page writes nothing of its
  own except `console.error` on a page failure (`App.fail`), which the walk-through did not trigger;
- the account's email is not in the log (the core masks it: `l•••@example.test`); **the typed name is**, through
  werkzeug's line (below, «Privacy»).

## Before the round (F1, 15-11-2026)

| Layer | Lines | Levels | Where |
|---|---|---|---|
| Front end | 1 | `console.error` | `static/js/app.js:271` (`App.fail`: a failure with no code that is not network) |
| Server | 6 | 4 ERROR, 2 WARNING | `catalogue.py:352,358` (a bundle dropped), `levels.py:102,113` (`levels.json`), `orders.py:131,165` (PayPal, outside call) |
| Endpoint | 1 | WARNING | `routes.py:293` (the receipt without `ZLECITOOL_PUBLIC_URL`); the per-request line is the core's (werkzeug or gunicorn's `accesslog`) |
| View change | 0 | — | — |
| **Total** | **8** (7 in Python) | | |

`except` in Python: 37, 2 of them in `paypal.py` (outside this round: they go with the move to the core's payments,
below). Of the 35 in this round, 19 rethrow or write and 16 stay silent with a default. `catch` in the JavaScript: 37
(26 in `app.js`, 5 in `tree.js`, 3 in `lib/saved.js`, 2 in `lib/api.js`, 1 in `lib/route.js`).

## File by file

"Before" is the `_ztool_dev` code on 15-11-2026; "Decision", what the code does after the round, with its lines as
written today. A "nothing" carries its reason.

### `app.py`

| Site | Before | Decision |
|---|---|---|
| `MissingSecretError` at start-up | `sys.exit` with the message | stays: it stops the process and says so on the console (no app or log yet) |

### `edgefolio/tasks.py` — the three tasks

| Site | Before | Decision |
|---|---|---|
| `done(run)`: the run was already done | nothing (the core says «bien en 0.0 s») | INFO `Task already done: nothing to do \| task= run=` |
| `fx_update` | nothing of its own | `fx.update` says it (below): INFO with the day and how many rates, or WARNING if the ECB fails |
| `fx_update`: `except fx.FAILURES` | rethrows `RuntimeError` (the run ends as failed and the core alerts, CONTRATO §22) | stays; before it, `fx.update`'s WARNING |
| `send_alerts` | nothing of its own | `alerts.run` says it (below) |
| `purge` | nothing of its own | INFO `Purge of what is no longer kept \| unconfirmed= free= mailboxes=`, with what `free.purge` returns |
| `public_link` without `ZLECITOOL_PUBLIC_URL` | `RuntimeError` | stays: the task fails and the core logs it |

### `edgefolio/fx.py` — outside call (frankfurter.app, the ECB)

| Site | Before | Decision |
|---|---|---|
| fetching the rates | `fetch()` without a line | `update(out)`, used by the task and the command: INFO `ECB rates saved \| day= rates=`; on `fx.FAILURES`, WARNING `No new ECB rates: <file> left as it was \| error=` and rethrows |
| the call's trace (`API → / API ←`) | — | **0.36**: the core's `external_call` (in its CONTRATO since 0.36) |

### `edgefolio/alerts.py` — favourite alerts

| Site | Before | Decision |
|---|---|---|
| the first run (snapshot only) | nothing | INFO `Favourite alerts: first run, snapshot only \| strategies=` |
| a run | nothing (returns the counts to the caller) | INFO `Favourite alerts \| changes= mails= unproven= closed=` |
| deleted accounts (`privacy.closed`) | skipped, silently | counted in `closed=` |

### `edgefolio/free.py` — free strategies and the newsletter

| Site | Before | Decision |
|---|---|---|
| `claim`: the free strategy goes out | nothing | INFO `Free strategy sent \| strategy= user_id= newsletter=pending\|confirmed\|no` |
| `add_claim`: the daily cap | `None` → `errFreeDaily` 429 | the refusal line (second round: which cap, below) |
| `request_news` | nothing | INFO `Newsletter awaiting confirmation \| source=` |
| `confirm_news` | nothing | INFO `Newsletter confirmed`, or `Newsletter not confirmed: link used, old or made up` |
| `unsubscribe` | nothing | INFO `Newsletter unsubscribed`, or `Unsubscribe: the link matches no one (already unsubscribed, or another server key)` (the response is the same on purpose) |
| `purge` | nothing (returns the counts) | the `purge` task writes the line (above) |

### `edgefolio/orders.py` — buying and capturing (PayPal, outside call)

| Site | Before | Decision |
|---|---|---|
| `create`: `except PayPalError` | rethrows `errPayPal` 502, no line | WARNING `PayPal did not create the order \| strategies= total= currency= \| <error>`; the refusal line too (5xx: WARNING) |
| `create`: the order | nothing | INFO `Order created \| order= user_id= strategies= bundles= pack=yes\|no total= currency= code=yes\|no` (the code itself, never) |
| `settled`: `except PayPalError` | WARNING with the order and the error | stays: WARNING `PayPal did not return the order \| order= \| <error>` |
| `capture`: `except PayPalError` | asks PayPal; with no answer, WARNING and rethrows 502 | stays: WARNING `Capture unconfirmed \| order= \| <error>`; if PayPal had already captured it, INFO `Capture PayPal had already made: taken as is \| order= status=` |
| `capture`: pending at PayPal | `PENDING`, 402, no line | INFO `Capture pending at PayPal \| order=` |
| `capture`: mismatch (another amount, currency or status) | `FAILED`, 402, no line | WARNING `Capture mismatch: the order is FAILED \| order= status= amount=ok\|different` |
| `capture`: paid | nothing | INFO `Order captured \| order= user_id= strategies= total= currency=` (only the capture that made it paid) |
| `capture`: deleted account, strategy that left | `errAccountClosed`, `errStrategyGone` | the refusal line (second round: a line of its own, below) |
| `issue_links`: new links | nothing | INFO `Download links \| order= new=` (asking for the receipt again writes nothing) |
| `email_receipt` without an email | nothing | nothing: an order without an email has no one to send it to; the mail that goes out is logged by the core |

`PayPalError`'s text (`paypal.py`) carries up to 200 characters of PayPal's response: its error (name, reason,
`debug_id`), not the buyer's data. It stays until the migration.

### `edgefolio/downloads.py` — download links

| Site | Before | Decision |
|---|---|---|
| `one`: a download spent | nothing | INFO `Download \| strategy= kind=paid\|free format=pine\|zip` (the token, never) |
| `all_in_one`: the zip of everything | nothing | INFO `Download all in one zip \| files= refused=` |
| `all_in_one`/`usable`: `except Refusal` | keeps the first and goes on | stays: if none comes out, the first refusal goes to the response (and its line); the rest are counted in `refused=` |
| `checked`/`spend` | `Refusal` (404, 410, 429, 403) | the refusal line |

### `edgefolio/mine.py` — «Mis estrategias» and favourites

| Site | Before | Decision |
|---|---|---|
| `renew`: new paid link | nothing | INFO `Link renewed \| user_id= strategy= kind=paid order= version=` (if another request already did it, nothing) |
| `renew`: new free link | nothing | INFO `Link renewed \| user_id= strategy= kind=free version=` |
| `set_favourite` | nothing | INFO `Favourite saved \| user_id= strategy= new=yes\|no alerts=nv,pd` |
| `delete_favourite` | nothing | INFO `Favourite removed \| user_id= strategy= deleted=` |
| `strategy_or_404`, `errNotOwned`, `errUpdateExpired`, `errNoLongerFree` | `Refusal` | the refusal line |

### `edgefolio/proofs.py` — proving an email

| Site | Before | Decision |
|---|---|---|
| `request`: new link | nothing | INFO `Email proof requested \| user_id= proof=` |
| `request`: not sent (already proven, one less than a minute ago, five pending) | `None`, the same response (on purpose) | INFO `Email proof not sent \| user_id= reason=proven\|recent\|pending`, with `proof=` or `n=`: the response does not say it, the log does |
| `forget` | nothing | INFO `Email proof cancelled: the mail did not go out \| user_id=` |
| `confirm` | nothing | INFO `Email proven \| user_id= proof=`; an invalid link, the refusal line (`errProofExpired`) |

### `edgefolio/your_data.py` — Your data (the core runs them on its clock)

| Site | Before | Decision |
|---|---|---|
| `erase` | nothing (the core says «hecha en 0.1 s») | INFO `Your data: the shop's part erased \| user_id= orders_anonymised= free= favourites= newsletter= mailboxes= proofs=` |
| `export` | nothing | nothing: it is a read, and the core logs the export (`exportada en …`); second round: a line of its own (below) |

### `edgefolio/routes.py` — the endpoint

| Site | Before | Decision |
|---|---|---|
| `_refused`: each `Refusal` | the response, no line | INFO `Refused \| method= route=<rule> key= status= user_id= [field=]` (WARNING on a 5xx), from `_log_refusal`; the rule (`/api/download/<token>`), never the path with its token |
| `_download`: a refusal opened in the tab | redirects to the shop | the same refusal line, before redirecting |
| `link`: without `ZLECITOOL_PUBLIC_URL` | `errLater` 503 | WARNING `Link not built: ZLECITOOL_PUBLIC_URL missing \| endpoint=`, and the refusal line |
| `_email_receipt` without a public address | WARNING with the order | stays: WARNING `Receipt not sent: ZLECITOOL_PUBLIC_URL missing \| order=` (with the module's logger, `edgefolio.routes`) |
| `ask_proof`: the address's cap (`proof_to`) | does not send, the same response | INFO `Email proof not sent \| user_id= reason=address_cap` |
| `ask_proof`: without a public address | `forget` and `errLater` 503 | WARNING `Email proof not sent: ZLECITOOL_PUBLIC_URL missing \| user_id=`, and the refusal's |
| `thumb`: `except KeyError` | 404 | nothing: a stem that is not a catalogue chart (an old link, a bot); the response says it |
| `thumb`: `except OSError` | 404 | WARNING `Thumbnail not made \| chart= \| <error>`: the chart was there at start-up and no longer is (an `import --prune` with the shop running), or it is broken |
| `client_key`: `except ValueError` | the key is `remote_addr` as is | nothing: it is not an IP (a socket), and the rate-limit key still works |
| `_guarded`: an invalid code | counts toward the cap | nothing: the response says it (`code_status`), and passing the cap is a refusal with its line (second round: one WARNING per window, below) |
| the per-request line (rule, account, result, time) | werkzeug's or gunicorn's | **0.36**: the core's, `zlecitool.requests` (`GET /s/<strategy_id> 200 \| ms=12 user=42`, with `error=errAlgo` on a refusal), without IP or query; werkzeug's goes. The shop writes no per-request lines |

### `edgefolio/catalogue.py` and `edgefolio/shop.py` — loading the catalogue

| Site | Before | Decision |
|---|---|---|
| `_bundles`: a bundle dropped | 2 × ERROR, in another format | ERROR `Bundle dropped: it names strategies the catalogue lacks \| bundle= missing=`, `Bundle dropped: no strategies \| bundle=` and `Bundle dropped: not cheaper than its strategies bought singly \| bundle= price= single=` |
| the catalogue, loaded | nothing | INFO `Catalogue loaded \| strategies= bundles= levels= previews_missing= charts_missing=`, one per load; WARNING if anything is missing |
| `Shop`: the shop set up | nothing | INFO `Shop started \| paypal=fake\|sandbox\|live strategies= bundles=` |
| `number`: `except (TypeError, ValueError)` | `None` | nothing: an empty or non-numeric cell is "no data"; runs per cell |
| `forest_size`, `script_expiry`, `chart_version`: `except OSError` | 0, `None`, `""` | nothing in each: the load line counts them (`previews_missing=`, `charts_missing=`) |
| `script_expiry`: `except ValueError` | `None` | WARNING `Expiry that is not a date: the script never expires for the shop \| file=` (a broken header; rare) |
| `read_release`: `except OSError`, `except ValueError` | `{}` | without the file, nothing (a catalogue from before packages); broken, WARNING `release.json unreadable: the shop does not say how many were tried \| file= \| <error>` |
| `release_date`: `except ValueError` | `None` | nothing: a row without a release date; runs on every request |
| `resolve`: `except (binascii.Error, …)` | `None` | nothing: an id that is nobody's; the response (404 or the shop) says it; runs on every request |

### `edgefolio/levels.py`

| Site | Before | Decision |
|---|---|---|
| `load`: `except (OSError, ValueError)` | ERROR, in another format | ERROR `Levels unreadable: the tree shows the score \| file= \| <error>` |
| invalid entries | ERROR | ERROR `Invalid levels dropped \| file= entries=` (`entries=not_an_object` if the file is not an object) |
| `number`: `except` | `None` | nothing: a read with a default |

### `edgefolio/media.py`

| Site | Before | Decision |
|---|---|---|
| `except ImportError` (Pillow) | no thumbnails: the whole PNG | WARNING `No Pillow: thumbnails are PNG (requirements.txt has it)`, on import |
| `make_thumb`: `except BaseException` | deletes the temp file and rethrows | stays; a thumbnail made, DEBUG `Thumbnail made \| chart=` (one per chart, not needed in production) |
| `thumb`: `except FileNotFoundError` | whichever there is | nothing: it is the first time (no thumbnail yet) |
| `fx`: `except (OSError, ValueError)` | dollars only | WARNING `FX rates unreadable: prices in dollars only \| file= \| <error type>`, once per process (it runs on every page) |

### `edgefolio/formats.py`

| Site | Before | Decision |
|---|---|---|
| `feature_names`: `except (OSError, ValueError)` | `{}` | WARNING `features.json unreadable: the zip goes without the value names \| file= \| <error type>` (once: `lru_cache`) |

### `edgefolio/release.py` and `edgefolio/cli.py` — the commands

| Site | Before | Decision |
|---|---|---|
| `import_package`: `except pub.ContractError` | rethrows `Refused` | stays; the command logs it |
| `import_package`: `except Exception` | rethrows `Refused` with the type and message, without the traceback | ERROR with the traceback (`log.exception`, `Import failed \| written=`) if it is neither `Refused` nor `ContractError`: something unexpected failed halfway |
| `import_package`: done | the command says it with `click.echo` | INFO `Catalogue imported \| contract= strategies= files= scripts= thumbs_deleted= commit=` |
| `import`: `except release.Refused` | `ClickException` | WARNING `Import refused \| package= problems=`, and the exception |
| `import`: `except ModuleNotFoundError` | rethrows (or `ClickException` without pandas) | stays |
| `levels` | `click.echo` | INFO `Levels published \| strategies= of=`; with no script at all, nothing (the command says so and changes nothing) |
| `restore-scripts` | `click.echo` | INFO `Paid scripts restored \| n= commit=` |
| `fx-update`: `except fx.FAILURES` | `ClickException` | stays; `fx.update` says it |
| `send-alerts`: `except RuntimeError` | `ClickException` | stays; `alerts.run` says it |
| `subscribers` | the CSV to stdout | INFO `Newsletter list exported \| addresses=`: it takes out people's emails, so it leaves a trace |

`catalogue/publish.py` (outside the package: the script the shop and the generator share) writes with `print`: that is
its command output, not a log.

### `edgefolio/search.py`, `edgefolio/settings.py`

`integer` and `number_param` rethrow a `Refusal` (the refusal line); `_cutoffs` rethrows the `ValueError` with its
explanation (the shop does not start with a mistyped `GRADE_CUTOFFS`). They stay.

### `edgefolio/paypal.py` — outside this round

An own PayPal client, without a line, with 2 `except` (the network, and a response without the usual shape). It
clashes with 0.35 (payments are the core's, CONTRATO §10, «Pagar: Stripe y PayPal»): **it goes with that migration**,
already pending, and its logs with it. It blocks nothing in this round: the order and capture lines are in
`orders.py`, which stays.

## The front end and screen changes

The core's 0.36 brings `zt.log` (CONTRATO §27, «Los logs»; `log.js`, on every page): `zt.log.debug` and
`zt.log.info(what, data)`, to the console only; `zt.log.warn` and `zt.log.error(what, data, error)` (the `Error` in
`data` or third), to the console and to the server (WARNING, ERROR) via `POST /zt/log`, with the logger
`zlecitool.front`, in the shop's log; `zt.log.view(type, name)` for view changes (also to the server, INFO). `data`: a
flat object of ids and references (8 keys at most, short values), never content. The core itself catches `error`,
`unhandledrejection` and the `zt.fetchJSON` calls with no network or a 5xx: the shop does not repeat that.

Until the shop moves to 0.36, it writes with its own helper, `static/js/lib/log.js` (second round, below): the same
signatures, to the console only. It uses `zt.log` as soon as the page has it, with nothing else changed.

**Why `App.fail` writes**: the shop fetches with its own `lib/api.js`, not `zt.fetchJSON`, so the core does not see
its network failures or its 5xx. `App.fail` decides:

- a page failure (no code, not network): `log.error('Page failure', e)`;
- a network one: `log.info('No answer from the server (network)')` (console only: it never reached the server, and
  sending it there would fail too);
- a 5xx: `log.info('The server failed', {status})` (the server already logged it, and its alert, CONTRATO §22);
- a refusal with its key (4xx): nothing (the refusal line and the per-request line are on the server).

### Each `catch`

Line numbers as of 2026-12-04.

| Site | Decision |
|---|---|
| `app.js` `fail` (receives 18 of the 26 `catch` in `app.js`) | above |
| `app.js:106, 107, 110` (`componentDidMount`), `390` (`reloadPro`), `412` (`loadTree`), `440` (`loadLite`), `457` (`loadPro`), `466` (`loadPack`), `688` (`renew`) | `this.fail(e)` |
| `app.js:348` (`fetchOne`), `484` (`loadQuote`), `530` (`checkout`), `548` (`capture`), `597` (`askProof`), `614` (`peekProof`), `626` (`confirmProof`), `677` (`loadMine`), `756` (`sendFree`) | what is expected (a 404, a 400 on a field, a 401) is handled, some with their line (second round, below); the rest, `fail` |
| `app.js:109` (`/api/fx`) | warn `FX rates not loaded: prices in dollars`, with `status`; prices in dollars |
| `app.js:111` (`/api/me`) | warn `Account not loaded: the page goes on as a guest`, with `status` |
| `app.js:397` (`fetchPreview`) | warn `Script preview not loaded`, with `status`; the preview stays empty |
| `app.js:578` (`signOut`, `/logout`) | nothing: back to the shop anyway, and the core logs the sign-out |
| `app.js:770, 805, 830` (`scrollTo`), `870` (`setPointerCapture`) | nothing: the browser does not support it, and nothing happens |
| `tree.js:119` (the tree's `ui.json`) | warn `Tree texts not loaded: base texts only`; `{}` |
| `tree.js:120` | rethrows |
| `tree.js:138` (`signDisplay`) | nothing: an old browser; `false` |
| `tree.js:216` (the tree does not mount) | error `Tree not mounted`, with `strategy` and `reason` (the error's name); the error on screen |
| `tree.js:231` (the owner's forest) | warn `Owner's forest not loaded`, with `strategy`; a failure on screen |
| `lib/api.js:23, 29` | rethrow as a network error (no response; a GET whose body cannot be read): `fail` says it |
| `lib/route.js:5` | nothing: the id as is; the strategy page says it cannot find it |
| `lib/saved.js:7, 16, 23` | nothing: without `localStorage` (private, blocked), it goes on without remembering |

Whatever is left uncaught (`error`, `unhandledrejection`) the core collects, from 0.36.

### Each view change

The shop's screens are a single page (`/`, `/s/<id>`, `/s/<id>/tree`, `/mine`, `/thanks`, with
`history.pushState`): arriving is logged by the per-request line, and the rest does not reload. So the shop calls
`log.view` itself, in one place, `App.componentDidUpdate` → `views(prevState)`, comparing with the previous state:
once per change, never per paint, and it works for `go()` and for back/forward (`onPop`). Always with a fixed name of
the shop, **never data** (neither the strategy on the page nor the search). Without `zt.log`, the helper writes
`[edgefolio] info View | type=tab name=pro`.

| Type | Name | When |
|---|---|---|
| `"screen"` | `shop`, `detail`, `mine`, `thanks` | `page` changes |
| `"tab"` | `detail.overview`, `detail.tree` | `detTab` changes while the strategy page stays (the page and «Cómo decide») |
| `"tab"` | `lite`, `pro` | `mode` changes |
| `"tab"` | `lite.<tab>` (`hot`, `new`, `free`…) | `liteTab` changes |
| `"tab"` | `pro.table`, `pro.rows`, `pro.cards` | `pview` changes (Pro's view) |
| `"dialog"` | `free`, `tour`, `install`, `compare`, `pack` | one opens (`freeFor`, `tourStep`, `instStep`, `cmpOpen`, `packOpen`) |

The shop's dialogs are not `zt.openDialog` (they are the design's layers, `lib/modal.js`): the core does not log them
by itself, so they are in the table. The name comes from the state key, not from the `aria-label` (which is
translated).

## Privacy

- **The per-request line** (the core's): with `python app.py`, the core sends werkzeug's line to the day's file, and it
  carries the IP, the path with its credentials (`/api/download/<token>`, `/api/news/confirm?token=…`,
  `/api/download/all?t=…`, `/thanks?token=<order>`) and the typed query: in this walk-through,
  `GET /api/strategies?q=Zelda%20Logsprueba`. Also werkzeug's `Debugger PIN` at start-up. With gunicorn, the
  `accesslog = "-"` of `gunicorn.conf.py` (its default format: IP, request with its query, referer and agent) sends it
  to stdout. It belongs to the whole family and the core: it is in «For the core» of `ESTADO.md`; it is not patched
  here. 0.36 replaces it with its own (`zlecitool.requests`, by the rule, without IP or query) and drops werkzeug's;
  the `accesslog` of `gunicorn.conf.py` is the shop's, and when moving to 0.36 it becomes `accesslog = None`, like the
  template (decided on 15-11-2026; below, «What depends on 0.36», 5).
- The shop's lines name accounts by their id and the rest by their key; never an email (the order and proof lines go
  without it), a discount code (only whether one was applied) or a link token.

## What depends on 0.36

Core 0.36.0 came out on 2026-12-04, but the shop stayed on 0.35.0 until it needed it (the owner, 2026-12-04). It
needed it for its own logo, and the `requirements.txt` pin moved to 0.36.0 on 2026-12-06
([../ESTADO.md](../ESTADO.md), «With 0.36»): 4 and 5 are done, and 1 in the code (`lib/log.js` now writes through
`zt.log`); 1's tests of `POST /zt/log`, 2 and 3 are still to do (CONTRATO §27, «Los logs»):

1. **The front end**: no code change: `lib/log.js` already uses `zt.log` when the page has it (above, «The front end
   and screen changes»); `warn`, `error` and the view changes then reach the server. Its tests, in the pytest
   session's browser (a single Chromium): a page failure reaches `POST /zt/log` and lands in the log with
   `zlecitool.front`; a screen, tab and dialog change, with its fixed name. (`tests/test_logs.py` already accepts both
   consoles, the helper's and `zt.log`'s.)
2. **`external_call`** (`from zlecitool_core.observability.trace import external_call`) around `fx.fetch`'s
   `httpx.get`: the «API → / API ← / API ✗» lines with their time. `fx.update`'s WARNING stays (it says which file is
   left as it was). PayPal's goes with the payments migration.
3. **The per-request line is the core's** (`zlecitool.requests`, with `error=errAlgo` on a refusal). The `Refused |`
   line of `routes.py` stays only where it says what the core's cannot see: the invalid field (`field=`), the refusal
   of a link opened in the tab (the core sees a 303, not the key) and 5xx as WARNING; the other refusals are already
   said by `error=errAlgo`. The decisions that are not refusals (the missing public address, an address's cap, the
   thumbnail) stay.
4. **The `check_tool()` checks** (no own handlers or `print`; with `privacy_sample`, that the test account's email and
   name do not show in the logs): `tests/test_privacy.py` already passes `privacy_sample`.
5. **gunicorn's `accesslog`**: with the core's line it is redundant and carries the IP and the query. In the same
   change that moves the pin, `accesslog = "-"` becomes `accesslog = None` in `gunicorn.conf.py`, like the template
   (decided on 15-11-2026; the core's 0.36 CHANGELOG says so in «Para las herramientas»). Until then it is not
   touched. **Done on 2026-12-06.**

## What was added (F3, 15-11-2026)

What does not depend on the core, already in the code; the rest, in «For the core» of [../ESTADO.md](../ESTADO.md).

| Layer | Before | After | What |
|---|---|---|---|
| Front end | 1 | 1 | untouched: waited for 0.36's helper (6 more `catch` would write, 10 would stay silent with their reason); done on 16-11-2026 with the shop's own helper (below) |
| Server | 6 | 53 | the three tasks, orders and captures, links and downloads, free strategies and the newsletter, email proofs, favourites, Your data, loading the catalogue, the commands; the ECB (2) and PayPal (4), outside calls |
| Endpoint | 1 | 6 | one line per refusal (by its rule), the missing public address (3), the thumbnail that fails and an address's mail cap |
| View change | 0 | 0 | waited for 0.36 |
| **Total** | **8** | **60** | 59 sites in Python (`log.…`), in 17 files of `edgefolio/` |

`except` of the round: all 35 with their decision. 28 rethrow or write (before, 19; 3 of them in the line that sums up
the catalogue load) and 7 stay silent with their reason written beside them (`number`, `release_date`, `resolve`,
`levels.number`, the first thumbnail, `client_key`, a thumbnail stem that is nobody's). `catch` in the JavaScript: 37,
untouched.

Along the way:

- `fx.update(out)`: shared by the task and the `fx-update` command (before, each had its own `fetch` and `write`).
- `downloads.claim_download` returns which link it was (`"paid"`, `"free"` or `""`) instead of `True`/`False`: the
  download line says it.
- `routes.py` writes with its own logger (`edgefolio.routes`), not with `current_app.logger`.
- `release.py` has a logger: an import that fails halfway for an unexpected reason leaves its traceback.

The tests, in `tests/test_logs.py` (16, no browser): an error leaves its line (PayPal not creating the order, a capture
mismatch, a broken `levels.json`, the ECB down), a state change its own (the order, its capture and its links once
even if captured twice, the downloads, the free strategy and the newsletter, the email proofs, the favourites,
deleting an account), each task says what it did (and a repeat, that nothing), a refusal leaves a single line with its
route's rule, the `What happened | key=value` format holds, and neither the test account's email, nor anything typed,
nor a code, nor a token shows in any line, the shop's or the core's.

## Verified (F4, 15-11-2026)

- `pytest`: 396 pass and 1 is skipped (`test_formats.py`: the real paid scripts are not on this machine); the 16 of
  `tests/test_logs.py` among them.
- The F0 walk-through again, with a new database, and the three tasks by hand (`send_alerts` twice) and
  `flask --app app edgefolio subscribers`, reading `edgefolio-2026-11-15.log`. Each step leaves its line (quoted as the
  code writes them since 2026-12-04; that day they were in Spanish):
  `Refused | method=GET route=/api/strategies key=errRequest status=400 user_id=- field=size`,
  `Free strategy sent | strategy=PYPL_1Day_1MAC_2a2425c6 user_id=- newsletter=pending`,
  `Download | … kind=free format=pine`, `Newsletter confirmed`,
  `Order created | order=FAKE-… user_id=- strategies=1 bundles=0 pack=no total=58.40 currency=USD code=yes`,
  `Order captured`, `Download links | … new=1`, the two paid downloads, `Email proof requested | user_id=1 proof=1`,
  `Email proven`, the «Mis estrategias» refusals (`errProofExpired`, `errNotOwned`), two `Favourite saved` and one
  `Favourite removed`; and `ECB rates saved | day=2026-11-13 rates=31`,
  `Favourite alerts: first run, snapshot only | strategies=94`,
  `Purge of what is no longer kept | unconfirmed=0 free=0 mailboxes=0`,
  `Task already done: nothing to do | task=send_alerts run=…` and `Newsletter list exported | addresses=1`.
- The browser console, as in F0: only the «Failed to load resource» of the refusals on purpose.
- In the whole `C:\Users\leci\Documents\tuisku\logs` folder, the test account's email (`logs-edgefolio@example.test`,
  also with `%40`) shows up zero times. The name typed («Zelda Logsprueba», in the search) shows up twice in
  `edgefolio-2026-11-15.log`, both in the core's werkzeug line (`GET /api/strategies?q=Zelda%20Logsprueba`), one per
  walk-through: it is point 4 of «For the core» in [../ESTADO.md](../ESTADO.md). In the shop's lines, zero.

## Second round (+25 %), 16-11-2026

The owner sees too few lines: each layer goes up 25 %, and none stays below 30. The starting point is the
coordinator's count on `_ztool_dev` (e682d91d). In Python it counts each `….debug/info/warning/error/exception/critical(`,
and it goes to the endpoint if the file is a routes file (here, only `routes.py`). In JS it counts each `console.*(`,
`zt.log…(` and `log.debug/info/warn/error/view(`.

| Layer | Today | Target | Planned |
|---|---|---|---|
| Client | 1 | ≥ 30 | 37 |
| Server | 52 | ≥ 65 | 71 |
| Endpoint | 5 | ≥ 30 | 17; 30 with the decision of 24-11-2026 (below) |

**Two lines the count did not see.** `Catalogue loaded` (`catalogue.py`) and `Refused` (`routes.py`) were written with
`(log.warning if … else log.info)(…)`, which the count misses. They become an `if` with its two calls: not new events,
but now they count (2 in the server and 2 in the endpoint).

### Client: the helper `static/js/lib/log.js`

Until 0.36 there is no `zt.log`, so the shop brings a minimal helper, in its own module:
`log = (window.zt && zt.log) || <fallback>`, checked on every call. The fallback writes only to the console,
«[edgefolio] level What | k=v k=v», with `debug`, `info`, `warn`, `error` and `view(type, name)`; nothing goes to the
server. After the move to 0.36 it uses `zt.log` with nothing else changed. Its four `console.*` count (4). The data
carries only ids and references (the strategy, the order, an HTTP status, how many): never an email, the search or a
code.

| File, function | Line | Level |
|---|---|---|
| `lib/log.js` (the fallback) | its `console.debug/info/warn/error` | — (4) |
| `app.js` `componentDidUpdate` → `views(prev)` | the 10 `log.view(…)` (names in «Each view change», above) | view |
| `app.js` `fail` | `Page failure`, with the `Error` (instead of the `console.error`) | error |
| ″ | `No answer from the server (network)` | info |
| ″ | `The server failed \| status=` (the server already logged it) | info |
| `app.js` `componentDidMount`, `/api/fx` | `FX rates not loaded: prices in dollars \| status=` | warn |
| ″, `/api/me` | `Account not loaded: the page goes on as a guest \| status=` | warn |
| `app.js` `fetchPreview` | `Script preview not loaded \| status=` | warn |
| `app.js` `fetchOne` | `Strategy no longer listed: forgotten in this browser \| strategy=` (a 404: dropped from the cart, Compare and favourites) | info |
| `app.js` `loadQuote` | `Cart: dropped what the server no longer sells \| n=` | warn |
| `app.js` `dropOwned` | `Cart: dropped what the account already owns \| n=` | info |
| `app.js` `checkout` | `Order placed: to PayPal \| order=` | info |
| `app.js` `capture` | `Receipt \| order= paid_now= links=` (back from PayPal) | info |
| ″ | `Capture unconfirmed: the address keeps its order \| key=` (unconfirmed or pending) | warn |
| `app.js` `afterSignIn` | `This browser's favourites, to the account \| n= unsaved=` | info |
| `app.js` `renew` | `Link renewed \| strategy=` (in «Mis estrategias») | info |
| `app.js` `setFav` | `Favourite saved to the account` or `Favourite removed from the account`, with `strategy=` | info |
| ″ | `Favourite not saved to the account \| strategy= status= reverted=` (back to how it was) | warn |
| `app.js` `askProof` | `Email proof requested` (without the email) | info |
| `app.js` `peekProof` | `Email proof link no longer valid` | info |
| `app.js` `confirmProof` | `Email proven` | info |
| `app.js` `sendFree` | `Free strategy requested \| strategy=` | info |
| `tree.js` `sharedData` | `Tree texts not loaded: base texts only` (`trees/ui.json`) | warn |
| `tree.js` `load` | `Tree not mounted \| strategy= reason=` (`reason`, the error's name) | error |
| ″ | `Owner's forest not loaded \| strategy=` | warn |

That makes 37: 4 from the fallback, 10 view changes, 3 from `fail` (before, 1) and 20 events. `scrollTo`,
`setPointerCapture`, `localStorage`, `decodeURIComponent` and `signDisplay` still write nothing (reasons in «Each
`catch`», above). Nothing per paint: view changes only when their key changes; the quote (which runs on every cart
change) only when it drops something.

### Server (+17 events and the line not seen)

| File, function | Line | Level |
|---|---|---|
| `catalogue.py` `Catalogue.__init__` | `Catalogue loaded \| …`, in an `if` (already existed) | info / warning |
| `search.py` `index_of` | `Search index built \| strategies= ms=` (one per catalogue) | debug |
| `downloads.py` `_tokens` (from `usable` and `all_in_one`) | `More links than are checked: the first 100 \| links=` | warning |
| `downloads.py` `spend` | `Download not spent: a concurrent request took the last one, or the link expired` | info |
| `downloads.py` `one` | `Formats not delivered: they fail their check \| strategy= formats=` (`errFormatCheck`: bought and not handed over; support has to answer) | error |
| `formats_check.py` `check_all` | `Formats checked \| strategies= failed= without_script= node=yes\|no` (the import and `check-formats`) | info |
| `downloads.py` `checked` | `Paid script missing from STRATEGIES_DIR \| strategy=` (`errFileMissing`) | warning |
| `free.py` `claim` | `Free strategy's script missing from STRATEGIES_DIR \| strategy=` | warning |
| `free.py` `add_claim` | `Free strategy: daily cap \| by=requester\|mailbox cap=` (the refusal does not say which) | info |
| ″ | `Free strategy reused: another request already gave a valid link (a double click)` | debug |
| `mine.py` `script_path` | `Owner's script missing from STRATEGIES_DIR \| user_id= strategy=` | warning |
| `mine.py` `listing` | `My strategies: items no longer in the catalogue, hidden \| user_id= strategies= favourites=` | debug |
| `orders.py` `capture` | `Capture repeated: the order was already paid \| order=` | info |
| ″ | `Order not captured: the account that placed it was deleted \| order= user_id=` | info |
| ″ | `Order not captured: strategies left the catalogue during payment \| order= missing= of=` | warning |
| `your_data.py` `export` | `Your data: the shop's part exported \| user_id= parts= left_out=` | info |
| ″ | `Your data: shop parts that do not fit in the zip, left out \| user_id= parts=` | warning |
| `release.py` `import_package` | `Import starts \| package= scripts=copy\|skip\|in_place prune=yes\|no` | info |
| ″ | `Import: package checked \| contract= rows= scripts= missing= outdated=` | info |
| `cli.py` `restore-scripts` | `Paid scripts: the folder already has them, left as they are (--force copies them)` | info |

### Endpoint (+10 events and the line not seen)

| File, function | Line | Level |
|---|---|---|
| `routes.py` `_log_refusal` | `Refused \| …`, in an `if` (already existed) | info / warning |
| `routes.py` `confirm_news` | `Newsletter not confirmed: the link is not shaped like ours` (`free.confirm_news` is not even called) | info |
| `routes.py` `_strategy_page` | `Unknown strategy page: to the shop \| tab=` (without the typed id) | info |
| ″ | `Strategy page by its old address (the old shop's base64): to the new one \| strategy=` | info |
| `routes.py` `_guarded` | `Discount codes: a network hit the cap of invalid codes (guessing them?) \| cap= window_s=`, once per window | warning |
| `routes.py` `create_order` | `Buyer cookie, new in this browser` | debug |
| `routes.py` `capture` | `Receipt without links: neither the buying browser nor its account \| order= user_id=` | info |
| `routes.py` `_looked_at` | `Link checked without spending it (HEAD: a mail scanner, a preview) \| links=` | info |
| `routes.py` `my_strategies` | `My strategies without guest purchases: the account's email is unproven \| user_id=` | debug |
| `routes.py` `script` | `Full script, to its owner \| user_id= strategy=` (the owner's tree) | info |
| `routes.py` `peek_proof` | `Email proof: the link is not valid for this account \| user_id=` (another account's, used or expired) | info |

**Why the endpoint stayed at 17** (the plan of 16-11-2026; on 24-11-2026 the owner decided it reaches 30, in
«Endpoint up to 30», below). The shop's routes are thin on purpose (rule 5 of `CLAUDE.md`): `routes.py` receives and
responds, and the deciding happens in the modules beside it, which the count adds to the server. For example, a
download's permission (`downloads.checked`), «Mis estrategias»' (`mine`) or the capture (`orders.capture`). The shop
has 28 routes, and the per-request line is the core's (0.36: `zlecitool.requests`, with `error=errAlgo` on a refusal).
Reaching 30 would mean writing one line per request or repeating in the route what its module already says, and both
are filler. The 17 are decisions the core's line does not see.

### What was added (second round, 16-11-2026)

| Layer | Before | After | Target |
|---|---|---|---|
| Client | 1 | 37 | ≥ 30 |
| Server | 52 | 71 | ≥ 65 |
| Endpoint | 5 | 17 (30 on 24-11-2026: below) | ≥ 30 |

The plan's table, with one change in the endpoint. The `_start` line (real PayPal without `ZLECITOOL_PUBLIC_URL`) was
not needed: `Settings.from_env` no longer lets it start that way, with its explanation. In its place goes the
`confirm_news` one, the newsletter link not shaped like ours, which until then redirected without a trace.

- **The helper**, `static/js/lib/log.js`: `log.debug/info/warn/error/view`, with `zt.log`'s signatures. It checks
  `window.zt.log` on every call; without it, it writes to the console «[edgefolio] level What | k=v». `app.js` and
  `tree.js` import it. `App.fail` no longer uses `console.error`.
- **The tests** (in `tests/test_logs.py`, plus one in `tests/test_release.py`):
  - a repeated capture, and another from a browser without the buyer's cookie (the receipt without links);
  - a strategy that leaves the catalogue during payment (WARNING, not captured);
  - a paid script missing on the server (WARNING);
  - a HEAD that only looks, and more than 100 links in one request;
  - the free strategies' daily cap, saying which of the two;
  - a strategy page by its old address, and one that does not exist, without what was typed;
  - the cap of invalid discount codes (a single WARNING, and never the code);
  - an email proof link that is nobody's, «Mis estrategias» without the proven email, and the owner's script;
  - the Your data export;
  - the three steps of the import;
  - and, in the session's Chromium, the page: a failing `/api/fx` gives its `warn`, and the «Cómo decide» tab, going
    back to the shop and Pro give their three `View` lines, with their fixed name and without the strategy.

### Endpoint up to 30 (24-11-2026)

The owner decides that the endpoint also reaches 30, thin routes or not. To get there without putting logic in
`routes.py` or filler, it writes what the route knows and the service does not: what it received and what was invalid
before calling it, which response it chose and why, and how many results, never what was searched. That is what the
core's per-request line will not say (it says the rule, the status, the time and the account), and none copies it.

| File, function | Line | Level |
|---|---|---|
| `routes.py` `limited` | `Rate limit hit \| limit=free\|proof cap= window_s=`: which cap tripped (the refusal only says `errTooMany`) | info |
| `routes.py` `text_language` | `Explanations in a language we lack: the request language's instead` (an `ind_lang` that is not ours; without the value) | debug |
| `routes.py` `strategies` | `List \| results= rows= page= per_page= filters= search=yes\|no`: how many and with how many filters, never which or what was searched | debug |
| `routes.py` `strategy` | `Strategy asked for by its old alias: served by its id \| strategy=` (an old cart) | debug |
| `routes.py` `fx` | `FX rates: the repo's sample, no daily rates yet (the fx_update task)` (once per process) | info |
| `routes.py` `quote` | `Quote \| strategies= bundles= pack=yes\|no code=applied\|invalid\|none total=` (the code itself, never) | debug |
| `routes.py` `capture` | `Receipt with links \| order= by=cookie\|account\|email user_id=`: why it sees them (`orders.link_access`, new; `may_see_links` uses it) | info |
| `routes.py` `_email_receipt` | `Receipt mailed \| order= lang=` (only if the order has an email) | info |
| `routes.py` `download` | `Download: a format that is neither pine nor zip, serving the .pine` (without the value) | info |
| `routes.py` `free_claim` | `Free strategy to an address other than the account's \| user_id= strategy=`: it does not show in «Mis estrategias» until proven | info |
| `routes.py` `my_strategies` | `My strategies \| user_id= strategies= favourites= proven_emails=` | debug |
| `routes.py` `ask_proof` | `Email proof for an address other than the account's \| user_id=` (without either address) | info |
| `routes.py` `peek_proof` | `Email proof: link opened, not confirmed yet \| user_id=` (opening it does not spend it) | info |

The `debug` ones are for what the page asks for often (each list, each quote, each visit to «Mis estrategias»): in
development, in the day's file; in production the core keeps the package at INFO and they do not show.

| Layer | Before | After | Target |
|---|---|---|---|
| Client | 1 | 37 | ≥ 30 |
| Server | 52 | 71 | ≥ 65 |
| Endpoint | 5 | 30 | ≥ 30 |

The tests, in `tests/test_logs.py`:

- the receipt says why it carries links and that it was mailed, without the email;
- a list says how many without what was searched, and so do a language we lack and the strategy page by its alias;
- the quote, without the code;
- the sample FX rates, only once;
- the route's cap says which;
- a download format that does not exist gives the `.pine`, without the value;
- an account that asks for a free strategy and a proof for another address, and opens the link, without either
  address.

## Messages and keys in English (2026-12-04)

On 24-11-2026 the keys lost their accents (rule 25 of `CLAUDE.md` and the core's `docs/estandar/LOGS.md`: lowercase
and without accents, to grep them without doubt). On 2026-12-04 the messages, the keys and the fixed values moved to
English (the owner's decision; the core's `docs/estandar/LANGUAGE.md`): keys are lowercase English snake_case
(`strategy=`, `order=`, `reason=`, `left_out=`), and so are the values (`yes`, `mailbox`, `in_place`). For example,
`Rechazo | metodo= ruta= clave= estado=` is now `Refused | method= route= key= status=`, and the browser's view line
is now `[edgefolio] info View | type=tab name=pro`. The tables above quote the lines as the code writes them today.
Logs are kept 30 days, so until early January 2027 the day files also hold the Spanish lines; their wording is in the
git history of `edgefolio/` and `static/js/` before 2026-12-04.

Counted again on 2026-12-04, after the change: client 37, server 71, endpoint 30 (as on 24-11-2026). `except` in
Python: 39 (38 in `edgefolio/`, 1 in `app.py`; since F1, `read_release` has two); `catch` in the JavaScript: 37.

## Bag mode (2026-12-05)

Bag mode ([../BAG_MODE.md](../BAG_MODE.md)) came with its lines, in the same format and under the same rules: the
buyer's account by its id, a bot by its id (`bot=`, as in its URL), the bag by its release folder and the first 12
characters of its seal; **never** the bag's title or name, what was asked, the package's path (any of them could carry
the buyer's name), a typed address (an unknown bot id is not repeated) or a file's content.

| File, function | Line | Level |
|---|---|---|
| `bag_import.py` `publish` | `Bag import starts \| prune=yes\|no` | info |
| `bag_import.py` `publish` | `Bag package checked \| bots= files= seal=`: the whole package passed, before anything is written | info |
| `bag_import.py` `publish` | `Bag published \| release= bots= files= seal= replaced=<previous seal>\|none pruned=` | info |
| `bag_import.py` `publish`: `except Exception` | `Bag import failed: the bag shown is unchanged \| seal=`, with its traceback (the unexpected: a full disk); a `Refused` stays quiet here and the command logs it | error |
| `bag_import.py` `prune_releases` | `Old bag releases deleted \| releases=` | info |
| `bag_import.py` `read_pointer` | `Bag pointer unreadable: no bag shown \| file=current.json \| <error>`; `Bag pointer names no release folder: no bag shown \| file=current.json`. A missing one is quiet: no bag yet | error |
| `bag_cli.py`: `except Refused` | `Bag import refused \| problems=`: one line, how many (the command prints which) | warning |
| `bag.py` `load` | `Bag loaded \| release= bots= seal=`: once per release and process | info |
| `bag.py` `_read_release` | `Bag release unreadable`, `Bag manifest changed since its import`, `Bag file changed since its import: no bag shown \| release= file=bag.json` | error |
| `bag.py` `Bag.read` | `Bag file changed since its import: not handed over \| release= file=`: a sealed file changed on the server (then `Tampered`: the core's 500, its log and its alert) | error |
| `bag_routes.py` `_start` | `Bag mode \| published=yes\|no bots=`: at start-up | info |
| `bag_routes.py` `home` | `Bag home \| user_id= platform= direction= shown= of=` (each visit: debug); `Bag home: a filter that is not ours, ignored` (without the value); `Bag home without a published bag \| user_id=` | debug, info |
| `bag_routes.py` `bot_page` | `Bot page \| user_id= bot=` | info |
| `bag_routes.py` `_bot` | `Bot not in the bag: 404 \| user_id= published=yes\|no` (without what was typed) | info |
| `bag_routes.py` `bot_file`, `bot_zip` | `Bot file downloaded \| user_id= bot= kind=`, `Bot zip downloaded \| user_id= bot= files=`; `Bot file not in the bag: 404 \| user_id= bot=` | info |
| `bag_routes.py` `seal_page` | `Seal page \| user_id= published=` | debug |
| `bag_routes.py` `manifest_file`, `report_file`, `package_zip` | `Bag manifest downloaded`, `Bag report downloaded`, `Bag package downloaded \| user_id= seal= files= bytes=`; `The bag has no REPORT.md: 404`; `Sealed file asked for without a published bag: 404 \| user_id= kind=` | info |

The equity image (`/bots/<id>/equity.png`) writes nothing: the bot page asks for it, and its line already says the
bot was seen. Every quiet `except` of `bag_import.py` (a value that is not a date, a file that cannot be read, a CSV or
JSON that does not parse) adds one of the problems the refusal lists, and says so in a comment. The bag pages have no
JavaScript of their own: the client layer does not change.

| Layer | Before (2026-12-04) | After | Target |
|---|---|---|---|
| Client | 37 | 37 | ≥ 30 |
| Server | 71 | 84 (+5 `bag.py`, +7 `bag_import.py`, +1 `bag_cli.py`) | ≥ 65 |
| Endpoint | 30 | 45 (+15 `bag_routes.py`, the bag's endpoint) | ≥ 30 |

`except` in Python: 11 more, all in `bag.py`, `bag_import.py` and `bag_cli.py`. The tests, in `tests/test_logs.py`
(«bag mode»): an import says what it checked and published by its seal, without the bag's title or the package's path;
a refused import is one warning with how many problems; the pages log by ids, never the email or a typed id, in the
format; a sealed file changed on the server is an error line.

## What is on sale, 2026-12-30

`catalogue/listed.json` brings seven lines, all in the server or the endpoint; their tests, in `tests/test_on_sale.py`:

- on loading the catalogue, INFO `Only part of the catalogue is on sale (listed.json) | on_sale= strategies=`, WARNING
  `listed.json names strategies the catalogue lacks | missing=` and ERROR `Nothing is on sale: …` (`catalogue.py`);
  `Shop started` also says `on_sale=`, and a script whose backtest start is not a date is a WARNING, with its `file=`;
- INFO `A strategy taken off sale is not sold | strategy=` (`orders.py`) and `A free strategy taken off sale is not
  given | strategy=` (`routes.py`, `/api/free`): the refusal only says the key;
- WARNING `COLLECTION_USERS names a collection the catalogue lacks | user_id=` (`routes.py`, `/api/me`).

| Layer | Before | After | Target |
|---|---|---|---|
| Server | 84 | 88 | ≥ 30 |
| Endpoint | 46 (31 the shop) | 48 (33 the shop) | ≥ 30 |

## A buyer's collection, 2026-12-06

The switch «Private collection» (the catalogue's optional `collection` column) brings two lines: in the
client, INFO `Collection filter changed | on=` (`static/js/app.js`, when the switch or its chip changes it, also when an
account starts with it on); in the endpoint, DEBUG `Account with a collection of its own: the shop starts with it |
user_id= collection=` (`routes.py`, `/api/me`), by the account's id, never its email. A collection that does not exist
is the usual refusal (`errRequest`, field `col`), with its line. Its test is in `tests/test_collections.py`.

| Layer | Before | After | Target |
|---|---|---|---|
| Client | 37 | 38 | ≥ 30 |
| Endpoint | 30 (shop) | 31 (shop) | ≥ 30 |

## The necio test's fixes, 2026-12-22

«Comprar» is a toggle; taking a strategy out of the cart now shows the core's toast with «Deshacer» (EF-7). Undoing
it brings one client line, INFO `Cart: removal undone | strategy=` (`static/js/app.js`, `leftCart`), by the
strategy's id (`strategy=all` after «Vaciar carrito», since 2026-12-24, EF-30). Taking it out writes nothing: it is the
page's state, like putting it in.

| Layer | Before | After | Target |
|---|---|---|---|
| Client | 38 | 39 | ≥ 30 |

On 2026-12-24 (EF-3b), the bar's «Cómo instalarla en TradingView» asks the server for an example strategy when the page
has none: if the catalogue gives none, WARNING `Install tutorial not opened: the catalogue gave no strategy to show`
(`static/js/app.js`, `openInstall`); a failed request is `App.fail`'s, with its line. Client: 39 → 40.
