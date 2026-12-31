# Edgefolio · Calls per screen

- **What it is:** what each screen sends to the server and what it gets back, as programmed on `_ztool_dev`. Read from the code on 12 Oct 2026, checked against `edgefolio/routes.py` on 26 Oct 2026 (after the browser walk of 25 and 26 Oct and the owner's decisions of 26 Oct) and again on 4 Dec 2026.
- **Numbering:**
  - screens 1–9 are those of `PANTALLAS.md` and `FLUJO_USUARIO.md`;
  - calls #1–#22 are those of `API_ENDPOINTS_referencia.md`, which has the full detail: every server rule, the request and response examples, limits, configuration and tables. This document is the short map per screen.
- **Repository:** `Leci37/tuisku_strategy_store`, branch `_ztool_dev`, core zlecitool-core 0.36.0 (since 2026-12-06).
  - Routes: `edgefolio/routes.py`.
  - The page's calls: `static/js/app.js`, through `static/js/lib/api.js`.

## Rules for every call

The full rules are in the reference («Rules for every request»). In short:

- **Session:** calls marked "session" need one. Without it, a browser goes to `/login?next=<path>` and a script gets `401 {"error": "errLoginRequired"}`.
- **CSRF:** the core's `csrf.js` adds the token to every POST, PUT and DELETE.
- **Body:** always a JSON object; otherwise `400 errRequest` with `field: "body"`.
- **Errors:** `{"error": "<key>"}`, a dictionary key, with extras when needed (`field`, `vars`, `items`, `bundles`, `item`, `detail`, `paid`). The page shows it translated as a toast, or under the field for email errors. With no answer (offline), or a GET answer cut halfway, it shows `errShopNetwork`.
- **Language:** #2 and #3 take `ind_lang=<the page's language>` (never `lang=`, which the core stores in the `zt_lang` cookie). When the language changes, the page asks again for the strategy page in view and the Pro pages shown.
- **Money:** always USD. Quotes and receipts send strings with two decimals (`"154.05"`); rows and bundles, numbers; the configuration (#1), strings as in the settings (`"249"`, `"0.70"`).
- **Prices:** the page only sends ids, bundle keys, the build-your-pack ids and the code the user typed. It never computes a price and never receives the code list.
- **Ids:** `TICKER_INTERVAL_KEY_HASH`, for example `SNOW_1Day_1BOL_7abec5de`. The catalogue key (`TICKER - INTERVAL - KEY - HASH`) and the old shop's base64 alias also work.

## The strategy row (ROW)

Lists, the strategy page, receipts and My strategies send each strategy with the same fields: the table is in the reference («The strategy row»). A missing number is `null`. Two facts the screens rely on:

- `grade` (A–D by closed trades, `GRADE_CUTOFFS` 100/50/25): with the 2026-10 catalogue, 8 B, 22 C and 64 D.
- `live`, `live_as_of` (since release): `null` for all, because `catalogue/since_release.csv` doesn't exist yet.

---

## On load, on any screen

| Call | Sends | Receives |
|---|---|---|
| #1 `GET /api/config` | — | `mode`, `currency`, `max_discount`, `tiers`, `pack`, `download_days`, `max_downloads`, `new_days`, `contact_email`, `strategies` (11: those on sale), `rule` (the filter they pass, from `catalogue/listed.json`), `npp_max` (0.44: the scale of the strategy page's bars, from the catalogue's own strategies), `npp_max_of` (the same for each buyer's collection, by name), `tried` (1531: the overfitting notice says it), `since_release` (0: the page then shows «Desde su publicación» nowhere) and `grade_cutoffs` (`[100, 50, 25]`: the grade's explanation) |
| #4 `GET /api/bundles` | — | `bundles`: `[{key, name_key, ids, price, was}]`; `pack`: `{size, price, was}` |
| #5 `GET /api/fx` | — | `base`, `date`, `rates`, `source`. With today's rates (`fx_update`), every ECB currency plus `USD` and `SAR`; with the repository's example rates (`"source": "example"`), only `USD`, `EUR`, `INR`, `CNY` and `SAR`. The page uses `EUR`, `INR`, `CNY` and `SAR`; if the call fails, everything is in USD |
| #2 `GET /api/strategies` (the ticker strip) | `paid=1&sort=hot&size=12&ind_lang=…` | The 12 of the strip |
| #14 `GET /api/me` (only if the page came with a session) | — | `{"email": "…"}` or `{"email": null}` |
| #21 `PUT /api/favourites/<id>` (session; one call per favourite kept in the browser) | `{"alerts": {"nv", "pd", "bd"}}` | `{id, alerts, row}`. One the server refuses stays in the browser for next time; on a 404 (no longer in the catalogue) it is dropped |
| #15 `GET /api/mine` (if the page came with a session, after the #21s) | — | My strategies and the account's favourites, which replace the browser's (screen 8); with them, what the account owns says «Ya es tuya» (screens 1–3). A failure is a toast; a `401` sends the user to sign in. After a capture, a free claim or a proven email, the shop and the strategy page ask again, quietly |
| #3 `GET /api/strategies/<id>` (each strategy the page names and hasn't loaded: bundles, cart, build-your-pack, Compare, favourites, the free dialog, the install tutorial) | `ind_lang=…` | The row. On a 404 the page removes it from the cart, the build-your-pack, Compare and favourites, without a toast |

**Parameters in the address** (read once and removed on arrival, except `proof`):

| Parameter | Comes from | What it shows |
|---|---|---|
| `/?checkout=cancel` | PayPal, on cancel | The shop, with the cart unchanged |
| `?link=<error key>` | A download link that no longer works (#10) | The reason, as a toast |
| `/?news=confirmed` or `/?news=expired` | The newsletter confirmation link (#13) | The notice |
| `/?news=unsubscribed` | The unsubscribe link in every newsletter email (`GET /api/news/unsubscribe?t=…`, not numbered) | The notice |
| `/mine?proof=<token>` | The email that proves an address (#18) | Screen 8, at the confirm step. It stays in the address until the address is confirmed (#20) or #19 says the link no longer works |

---

## 1 · Lite

| When | Call | Sends | Receives |
|---|---|---|---|
| On open, on typing (150 ms after the last key), on changing tab and on pressing the tab already marked | #2 `GET /api/strategies` | `tab=<tab>&q=<text>&size=24&page=1&ind_lang=<language>`; the tab is `hot`, `win`, `stocks`, `crypto`, `new` or `free`; `q` up to 100 characters | `rows` (24), `total` («Mostrando N de M»), `near` when the search finds nothing but looks like a word that does («¿Querías decir NVIDIA?») and `counts.new` (the «Novedades · N» tab, hidden at 0: today 0, since all 94 were released on 13 Oct 2026 and `NEW_DAYS` is 30) |
| **Ver más** | #2 | The same, with `page=2, 3…` | The next 24 |
| On painting each card | #6 `GET /thumbs/<stem>.webp` | — | The thumbnail (640 px WebP), or a `307` to the PNG |
| The first time the pack picker opens, and on searching in it (150 ms after the last key) | #2 | `paid=1&sort=hot&size=40&q=<text>` (no `q` on opening; up to 100 characters), with `ind_lang=`. Reopened with the same search, no call | The paid strategies |
| **Comprar**, **Añadir pack**, a complete build-your-pack | #7 `POST /api/quote` | See screen 5 | See screen 5 |
| «Ya es tuya · Descargar» (session, on what the account owns, from #15) | #10, with its link | — | The `.pine` (uses one download). «Ya es tuya · Mis estrategias» makes no call: it goes to screen 8 |
| ♡ with a session | #21 / #22 | See screen 8 | See screen 8 |
| ♡ without a session | — | Kept in the browser (`edgefolio-favs-v1`) | — |

Only the newest answer counts. On `400 errRequest` (with `field`), a toast, and the previous list stays.

---

## 2 · Pro

| When | Call | Sends | Receives |
|---|---|---|---|
| Each change of filter, sort or search (150 ms after the last) | #2 `GET /api/strategies` | The active filters, `size=25&page=1`, `facets=1` and `ind_lang=` | `rows` and `total`, plus `hist` (one histogram per range), `ranges` (`{min, max, log, bins}` per range) and `options` (per dropdown: `[{v, label, count, icon}]`), all three from the strategies on show: the catalogue's own or, with `col=`, the collection's |
| A Table page | #2 | The same, with `page=n`, without `facets` | The page, which replaces the previous one |
| **Ver más** (Rows and Cards) | #2 | `page=n`, without `facets` | Added to the list |
| On changing language | #2 | The same without `facets`, one call per page shown, with the new `ind_lang=` | The same rows, with the indicator explanation in the new language |
| Images | #6 | — | Thumbnails |
| Cart | #7 | See screen 5 | See screen 5 |
| «Ya es tuya · Descargar» (Rows, Cards and the Table's ✓) | #10, with its link | — | The `.pine` (uses one download), as in Lite |
| Compare | — | Browser only | — |

**What each filter sends:**

| Filter | Parameter |
|---|---|
| Search box | `q` (up to 100 characters) |
| Sort (the sort tabs and the Table's headers) | `sort`: `np` (on arrival), `npp`, `win`, `price`, `trades`, `avg` or `months`, always highest first; sent with every query. Pro never sends `hot`, the order of the ticker strip and the pack picker |
| Solo GRATIS | `free=1` |
| 16 ranges | `<key>_min` and `<key>_max`, with the decimals the label shows. Keys: `np`, `price`, `npp`, `trades`, `win`, `pf`, `months`, `mlu`, `mlp`, `avg`, `avgp`, `bars`, `act`, `candles`, `prec`, `tree`. A handle at its end sends nothing |
| 5 dropdowns | `sym`, `tf`, `ind`, `idx` and `rel`, repeated per ticked option (`sym=ADAUSDT&sym=AVAXUSDT`). With everything unticked, the empty parameter (`sym=`), and the list comes back empty |

Each histogram and count applies every filter except its own. A bad parameter gets `400 errRequest` with `field`, and a toast.

---

## 3 · Strategy page

| When | Call | Sends | Receives |
|---|---|---|---|
| Opening `/s/<id>` (server) | `GET /s/<id>` | — | The page, with the strategy's title (also in `og:title`). An unknown id → `302` to `/`; an alias or a key → `301` to `/s/<id>` |
| On open | #3 `GET /api/strategies/<id>` | `ind_lang=<language>` | The row, plus `ind_author` (not shown), `versions` (`[{v, date, note}]`, current down to 1) and `buy_at` and `close_at`, its script's levels from `catalogue/levels.json`, for «Cómo decide». Since 15 Nov 2026 (the owner's decision E9) they are sent only for strategies of several trees (28 of 94); `null` for the 66 of one tree. On `404 errUnknownStrategy` (page already open, or an old `#s=` link), a toast and back to the shop |
| On changing language | #3 again | The new `ind_lang=` | The indicator explanation in the new language, without moving |
| On open | `GET /static/assets/previews/<file>.pine` | — | The preview, cut |
| On open | `GET /static/assets/charts/<file>.png` | — | The two charts |
| Arriving with a session, the call in «On load, on any screen» (a toast if it fails; the strategy page doesn't ask for it separately, not even when opening another without reloading), and again, quietly, after a capture, a free claim, a proven email or an `errAlreadyOwned` | #15 `GET /api/mine` | — | If the strategy is in `items`: «Ya es tuya», without the price (with its `url` if valid and there's no `update`; otherwise My strategies). If `items[].update` brings a newer version of a purchase (sent only while the strategy hasn't expired): «Actualización disponible» |
| **Añadir al carrito** | #7 | See screen 5 | See screen 5 |
| «Ya es tuya · Descargar» | #10, with its link | — | The `.pine` (uses one download) |
| ♡ (session) | #21 / #22 | See screen 8 | See screen 8 |
| **Descargar** (free) | — | Opens screen 6 | — |

---

## 4 · «Cómo decide»

| When | Call | Sends | Receives |
|---|---|---|---|
| Opening `/s/<id>/tree` (server) | `GET /s/<id>/tree` | — | The same page as `/s/<id>`, on the «Cómo decide» tab; the title adds «Cómo decide» (in the page's language) before «Edgefolio». Unknown id → `302` to `/`; alias or key → `301` to `/s/<id>/tree`. Switching tabs without reloading only changes the address (no call) |
| On opening the tab | `GET /static/js/tree.js` (on a retry, `tree.js?retry=N`), its parts `views/tree/*.js`, `/static/trees/features.json` and `/static/trees/ui.json` | — | The tree's code, the indicators and their texts. If the code doesn't arrive, `errShopNetwork`; it is asked again on pressing «Cómo decide» or coming back to the tab |
| Always (the owner too) | `GET /static/assets/previews/<file>.pine` | — | The cut preview, from which the visitor's tree is drawn; the owner sees it while their full script arrives, or if it doesn't |
| Visitor | #3, the one the strategy page asked for | — | `buy_at` and `close_at`: with them (strategies of several trees), each result says Buy, Sell or Wait; without them (`null`: one tree), each shows its score |
| Owner (session) | #17 `GET /api/mine/<id>/script` | — | The full script, as text, with its levels; uses no download. Errors: `404 errUnknownStrategy`, `errNotOwned`, `errFileMissing`, and `403 errUpdateExpired` (an older version of an expired paid strategy, with a newer one published): the owner box says so in amber |
| **Comprar para desbloquear** | #7 | See screen 5 | See screen 5 |
| **Conseguirla gratis** | — | Opens screen 6 | — |
| **Descargar .pine** (owner) | #10, with its link | — | The `.pine`. Without a valid link, goes to screen 8 |

---

## 5 · Cart and checkout

### #7 `POST /api/quote`: the quote

- **When:** 120 ms after each change to the cart, the bundles, the build-your-pack or the applied code; only the newest answer counts. On `/thanks`, not before the capture (#9) answers: what was just paid for would be `errAlreadyOwned`.
- **Sends:** `{"items": […], "bundles": […], "pack": […], "code": "…"}`. `pack` is `[]` until the build-your-pack, with its 5, is in the cart; `code` is `""` until **Aplicar** or Enter. Up to 500 ids, 50 bundles, 50 pack ids; the code up to 64 characters.
- **Receives:** the lines with their prices, the totals and the tiers. Example and pricing rules: reference #7.

| Field | Where it shows |
|---|---|
| `total`, `subtotal`, `discount_rate` | The totals, the crossed-out subtotal and the «−N %» label |
| `code_status` | `applied` → «Código de descuento aplicado»; `invalid` → «Código no válido: sin descuento», and the code stops applying; `""` → nothing |
| `tier_rate`, `code_rate` | What each part takes off after the `MAX_DISCOUNT` cap, the tier first: Pro's ladder («15 % de descuento por volumen + 20 % con el código»). At the 70 % tier, `code_rate` is `"0.00"` and the strip doesn't add it |
| `tier_index`, `next_tier` | Pro's ladder and «Añade X más para llegar al Y %» |
| `pack` (`{ids, price, was, save}`) | The build-your-pack card |

**Errors and what the page does** (400, except `409 errAlreadyOwned` and `429 errTooMany`):

- `errUnknownItems`, `errUnknownBundles`: removed from the cart, without a toast (an old cart can have them).
- `errAlreadyOwned` (signed in, a single strategy the account already owns; not if it's also in a bundle or the build-your-pack: the owner's decision E8): removed from the cart, the notice «Carrito actualizado» with the key's text, a new quote and, quietly, #15. Without a session the server doesn't check.
- `errBundleOverlap`: a toast (the page never sends it: it drops the older bundle first).
- `errPackSize` (`vars.n`), `errRequest` (`field`), `errTooMany` (after 20 invalid codes in an hour from one network, any code is refused until the window passes): a toast.
- `errCartEmpty`: never asked; the page doesn't quote an empty cart.

### #8 `POST /api/orders`: create the PayPal order

- **When:** on **Pagar**. One order at a time: the button stays busy.
- **Sends:** the same as #7.
- **Receives:** `{"id": "<PayPal id>", "approve_url": "…", …the quote}`, and the `edgefolio_buyer` cookie (30 days), which marks this browser as the buyer.
- **Then:** the browser goes to `approve_url`. PayPal returns to `/thanks?token=<id>` (screen 7), or to `/?checkout=cancel` on cancel.
- **Errors:** those of #7 (on `409 errAlreadyOwned` the page does the same, and no order is made), plus `400 errNothingToPay` (total 0, for example a saved cart of strategies that are now free), `502 errPayPal` (`detail`) and `503 errLater` (no public URL).
- **With `PAYPAL_MODE=fake`:** `approve_url` goes straight to `/thanks?token=FAKE-…&PayerID=FAKE`.

---

## 6 · Free strategy by email

**Before sending,** the page checks the email with the core's texts: empty → `errEmailRequired`; malformed → `errEmailInvalid`.

### #12 `POST /api/free`

- **Sends:** `{"id": "PYPL_1Day_1MAC_2a2425c6", "email": "ana@example.com", "news": false}`
- **Receives:** `{"sent": true}`. The link never comes in the answer: it goes by email.
- **Errors:** under the field, `400 errEmailInvalid`; as toasts over the open dialog, `400 errRequest` (`field` `id` or `news`), `400 errUnknownStrategy`, `400 errNotFree`, `429 errTooMany` (more than 20 requests an hour from one IP), `404 errFileMissing`, `503 errLater` and `429 errFreeDaily` (more than 10 a day to the same address from the same account or IP, or 20 a day to it from everyone). The order of the checks: reference #12.

**What the email brings:**
- the `.pine` and `.zip` links (#10; 7 days, 10 downloads) and the My strategies link;
- with `news: true`, if that address hasn't confirmed yet, the newsletter confirmation link, #13 `GET /api/news/confirm?token=…`: a `303` to `/?news=confirmed`, or to `/?news=expired` if the link is used, expired (it lasts 30 days) or unknown; and the unsubscribe link.

---

## 7 · Thanks

### #9 `POST /api/orders/<PayPal id>/capture`

- **When:** on opening `/thanks?token=<id>`. Without `token`, the page goes to the shop.
- **Sends:** nothing; the id is in the path.
- **Receives:** the receipt: `order_id`, `status`, `total`, `currency`, `payer` (masked; not shown), `valid_days`, `max_downloads`, `links_hidden`, `download_all`, `paid_now` and `downloads` (one ROW per strategy, a bundle's and the pack's included, with `url` and `zip`). Example: reference #9.
- Asking again (a reload) returns the same receipt and charges nothing.
- **`paid_now`:** `true` only on the capture that made the order paid (the one that emails the receipt). The page empties the cart only then.
- **Who sees the links:** the browser that bought, the account that bought or, for an order without an account, an account that proved the order's email or the PayPal one. Anyone else gets `links_hidden: true`, `downloads: []` and `download_all: null`, and the page shows no install block.
- The first capture emails the receipt to the account or to the PayPal email.
- The first time, with the links shown, the page opens the install tutorial.
- **Errors:** `404 errUnknownOrder`, `409 errAccountClosed` (the account that ordered was deleted: not charged), `409 errStrategyGone` (a strategy left the catalogue while paying: not charged), `402 errPayment` (`paid` says what PayPal charged), `502 errPayPalCapture` (the capture wasn't confirmed: reload, don't pay again) and `402 errPaymentPending` (PayPal is reviewing it; reopening the page completes it). A toast. On `errPayPalCapture`, `errPaymentPending` or no network, the shop shows but the address keeps `/thanks?token=…`, so a reload asks again; on the others, back to the shop.

### #10 `GET /api/download/<token>` and #11 `GET /api/download/all?t=…`

| Button | Call | Receives |
|---|---|---|
| **.pine** | #10 | `Edgefolio_<id>.pine` (text) |
| **.zip** | #10 with `?format=zip` | `Edgefolio_<id>.zip`: the `.pine`, the rules as `.md` (each value named as «Cómo decide» names it), the `.py` and `.js` (beta) and a `README.txt` |
| **Descargar todo** | #11, up to 100 tokens | `edgefolio-strategies.zip`, with the `.pine` of each valid link (invalid ones are skipped, without a notice) |

- Each download uses one of the link's 10; a `.zip` counts as one.
- **Errors:** `404 errLinkNotFound`, `410 errLinkExpired` (`vars.e` = the contact email), `429 errDownloadLimit`, `404 errStrategyGone`, `403 errUpdateExpired` (the link of an older version of an expired paid strategy with a newer one published), `404 errFileMissing` and, with `format=zip`, `409 errFormatCheck` (a format fails its check: it is not handed over nor spent; `vars.e` = the contact email).
- **Opened in a tab,** an error becomes a `303` to `/mine?link=<key>` (session) or `/?link=<key>`.

The install tutorial calls nothing; it only links to tradingview.com.

---

## 8 · My strategies

| When | Call | Sends | Receives |
|---|---|---|---|
| Opening `/mine` without a session (server) | `GET /mine` | — | The core sends to `/login?next=/mine` |
| On open | #15 `GET /api/mine` | — | See below. A `401` sends the user to sign in |
| **Pedir un enlace nuevo**, **Obtener la actualización · vN** | #16 `POST /api/mine/renew` | `{"id": "<id>"}` | The item, as in #15. Errors: `400 errRequest` (`field: "id"`), `404 errNotOwned`, `404 errUnknownStrategy`, `403 errUpdateExpired` (a newer version of an expired paid strategy: the shop keeps one script per strategy, today's, so it gives no link) and `403 errNoLongerFree` (a free strategy that has become paid: its link works until it expires; a new one is bought) |
| **.pine**, **.zip** | #10 | — | As on screen 7 |
| «¿Compraste sin cuenta?» → send (or Enter) | #18 `POST /api/mine/proofs` | `{"email": "…"}`. Not called with an empty or malformed address (error under the field) or one already in `emails` (notice «Ya está confirmado») | Always `{"sent": true}`. Errors: `400 errEmailInvalid` (under the field), `429 errTooMany`, `503 errLater` |
| Opening `/mine?proof=<token>` | #19 `POST /api/mine/proofs/peek` | `{"token": "…"}` | `{"email": "…"}`, or `{"email": null}` if the link doesn't work (used, expired or another account's). Doesn't use the link up. Error: `400 errRequest` (`field: "token"`) |
| «Sí, <correo> es mío» | #20 `POST /api/mine/proofs/confirm` | `{"token": "…"}` | `{"email": "…"}`, then #15 again. Errors: `400 errProofExpired`, `400 errRequest` (`field: "token"`) |
| Alerts, and ♡ on adding | #21 `PUT /api/favourites/<id>` | `{"alerts": {"nv": true, "pd": false, "bd": false}}` | `{id, alerts, row}`. Errors: `400 errRequest` (`field`), `404 errUnknownStrategy`. On failure the page goes back to what the account has |
| ♥ on removing | #22 `DELETE /api/favourites/<id>` | — | `{"id": "…", "deleted": true}`, also if it wasn't a favourite. Error: `404 errUnknownStrategy`. On failure the favourite comes back |
| **Salir** | `POST /logout` (core) | — | Signs out |

**What #15 brings** (example: reference #15):

| Field | Where it shows |
|---|---|
| `email` | The account's email, the same as #14 («Has entrado como …» takes it from #14) |
| `emails`, `proof_needed` | The emails proven in the shop. With `proof_needed`, «¿Compraste sin cuenta?» shows |
| `kind`, `date`, `order` | «Comprada el …» or «Descarga gratuita el …», and the order |
| `valid`, `days_left` | «Enlace válido N días más» or «El enlace caducó». `valid` is also `false` for the link of an older version of an expired paid strategy with a newer one; `expires` isn't shown |
| `url`, `zip` | The **.pine** and **.zip** buttons (`null` if the link isn't valid) |
| `update` | **Obtener la actualización · vN** (`null` without a newer version or, for a paid strategy, once it has expired: the «Expiry date» of its script) |
| `items` | Also say «Ya es tuya» in the shop and on the strategy page (screens 1–3): «· Descargar» with its `url` if valid and there's no `update`; otherwise «· Mis estrategias» |
| `items` empty | No list and no «Añádela a TradingView» |
| `favourites` | The favourites, with their alerts |

---

## 9 · Phone

No calls of its own: it sends and receives the same as screens 1–8. The bottom bar only navigates; **Mías** without a session goes to `/login?next=/mine`.

---

## Summary: each call and its screens

| # | Call | Session | Screens |
|---|---|---|---|
| 1 | `GET /api/config` | no | All, on load |
| 2 | `GET /api/strategies` | no | All on load (the ticker strip); 1, 2 |
| 3 | `GET /api/strategies/<id>` | no | 3, and any that names a strategy it hasn't loaded |
| 4 | `GET /api/bundles` | no | All, on load (used in 1 and 5) |
| 5 | `GET /api/fx` | no | All, on load |
| 6 | `GET /thumbs/<stem>.webp` | no | 1, 2 |
| 7 | `POST /api/quote` | no | 5 (from 1, 2, 3 and 4) |
| 8 | `POST /api/orders` | no | 5 |
| 9 | `POST /api/orders/<id>/capture` | no | 7 |
| 10 | `GET /api/download/<token>` | no (the token is the key) | 7, 8, 1–3 («Ya es tuya · Descargar»), 4 (owner) and the emails |
| 11 | `GET /api/download/all` | no | 7 |
| 12 | `POST /api/free` | no | 6 |
| 13 | `GET /api/news/confirm` | no | The newsletter email → 1 |
| 14 | `GET /api/me` | no | All, if the page came with a session |
| 15 | `GET /api/mine` | yes | All on load, if the page came with a session; 8; and 1, 2 and 3 quietly, after a capture, a free claim or a proven email |
| 16 | `POST /api/mine/renew` | yes | 8 |
| 17 | `GET /api/mine/<id>/script` | yes | 4 (owner) |
| 18 | `POST /api/mine/proofs` | yes | 8 |
| 19 | `POST /api/mine/proofs/peek` | yes | 8 |
| 20 | `POST /api/mine/proofs/confirm` | yes | 8 |
| 21 | `PUT /api/favourites/<id>` | yes | 1, 3, 8, and on sign-in |
| 22 | `DELETE /api/favourites/<id>` | yes | 1, 3, 8 |

Not numbered: `GET /api/news/unsubscribe?t=…` (public), the unsubscribe link in every newsletter email: it deletes the subscription and goes (`303`) to `/?news=unsubscribed`.

## What never reaches the page

- The list of discount codes or their rates: only the result of the code the user typed.
- The full script, except to its owner (#17) and through a download link.
- The free download link in #12's answer: it goes by email; afterwards only to the account that holds it (#15: My strategies and «Ya es tuya · Descargar» on the strategy page and the cards).
- The PayPal keys.

## Points to check

The nine points that came up reading the code (free previews, the owner's script, updates, versions, «Desde su publicación», the invoice, per-process limits, the repository name, buying twice) are at the end of `API_ENDPOINTS_referencia.md`; the owner's open decisions, in «Las preguntas abiertas» of `docs/handoff/2026-10-06/CAMBIOS.md`.
