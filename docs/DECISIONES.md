# Edgefolio · The owner's decisions

What the shop's owner has decided, with its date and where it is told in full. Until 2026-11-25 these decisions were
scattered: October's walk-through ones in `handoff/2026-10-06/CAMBIOS.md` («Las preguntas abiertas de STATUS.md»,
which says how each was done); November's in `ESTADO.md` and `CLAUDE.md`. They are gathered here, none changed; the
detail stays where it was. What is not decided yet: «Lo que sigue abierto» in that `CAMBIOS.md` and "What is
missing" in `ESTADO.md`.

What applies to the whole family (the guide videos, `market/`, the order of documents) is the core's: its
`docs/plan/DECISIONES.md`.

## 2026-10-25

- **The first step of the welcome tour in Pro** (`tour1Pro`) says «…indicadores y 16 más», without the total, so it
  does not go stale; in the 8 languages. (`CAMBIOS.md`, question 5.)

## 2026-10-26

From the shop walk-through of 25 and 26 October (`CAMBIOS.md`, «Y las del dueño»):

- **E1, how they are listed:** the overfitting notice in Lite and Pro says out of how many tried they were chosen
  (`tried`, from `catalogue/release.json`) and that their figures come from data the models did not see. How to
  choose them is the generator's job.
- **E2, hourly stock strategies out:** the 49 hourly stock strategies leave the catalogue (their figures cannot be
  reproduced with TradingView's free data); the 6 crypto ones stay. The catalogue ends at 94 (84 paid and 10 free)
  over 36 tickers, and the bundles are rebuilt with the same rule.
- **E4, the tasks:** `fx_update` and `send_alerts` move to the core's clock (`"schedule"` in `tool.json`), no cron;
  the commands stay for running by hand.
- **E8, what the account already owns:** it is not sold again on its own (`errAlreadyOwned`); in a bundle or the
  pack, it is. The strategy cards say «Ya es tuya», **without the price**.
- **E9, the visitor's tree:** it is coloured with the levels of each script the shop publishes
  (`catalogue/levels.json`); without them, it shows each result's score and says why.
- **E10, the grade:** A from 100 closed trades, B from 50, C from 25; D, fewer (`GRADE_CUTOFFS`).
- **E11, «Desde su publicación»:** it does not show while no strategy has a figure, and comes back on its own with
  the first.
- **E12, content and translations:** each indicator's explanation and the tree's 225 values, in the 8 languages,
  promising nothing; the zh, ar and hi texts reviewed by the shop (a native review is still missing); «Tree depth» in
  English.
- **A strategy's new version** is free while it has not expired (its script's «Expiry date»); after that, it is not
  offered. A free strategy always updates.
- **The dark backdrop** of the shop's dialogs does not close them when clicked: Esc and the × do.

## 2026-11-15

- **One Chromium for the whole pytest session**, in every tool: CI minutes are paid for (rule 24 of `CLAUDE.md`).
- **The per-request line:** when moving to core 0.36, `accesslog = "-"` becomes `accesslog = None` in
  `gunicorn.conf.py`, in the same change. Until then it is not touched (`ESTADO.md`, "For the core" 4).
- **The visitor's tree gets the levels only for forests of several trees** (E9 in its most conservative form; commit
  `b680201d`, `edgefolio/catalogue.py`): with one tree, the public preview's tree plus its levels are the whole model
  that is sold. `catalogue/levels.json` is published for the 94; API #3 sends them for 28.

## 2026-11-25

From the coordinator of the 0.36 cycle, delegated by the owner and open to his review
(`pruebas/2026-11-24_ciclo_036/RESPUESTAS.md`, «Edgefolio»):

- **«Recibo por correo»**, not «Factura por correo», in the trust row: it is what arrives (nothing is promised that
  is not true today). It goes back to «Factura» with the core's VAT receipt.
- **The welcome tour states the days of `DOWNLOAD_DAYS`**, like the trust row, without a hard-coded 7.
- **`docs/design/` stays where it is**: `tools/design_update.py` and its tests read it (`market/artifacts/README.md`
  links to it).
- **Sales in the core's panel** wait until payments move to the core.

## 2026-11-24

- **Logs:** no layer under 30 lines (client, server and endpoint), after asking for 25 % more in the second round
  (`ESTADO.md`, "Done"; rule 25 of `CLAUDE.md`).
- **Payments, when they move to the core** (`ESTADO.md`, "What is missing"): VAT included in the price; PayPal and
  Stripe, both; a single receipt, the core's, with VAT itemised; and their tests wait for nothing (the core's test
  gateway already exists).

## 2026-12-04

- **Docs, log messages and operator output in English** (the core's `docs/estandar/LANGUAGE.md`), "for token
  economy"; user-facing texts unchanged (`i18n/ui.json`, emails, the published video scripts). `docs/README.md` lists
  what stays in Spanish on purpose.
- **The shop stays on core 0.35.0** (the core's `docs/plan/DECISIONES.md`): when 0.36.0 came out, the owner decided
  that only alter moves up; the tools that work on 0.35.0 adopt 0.36 when they need it (`ESTADO.md`, "With 0.36").

## 2026-12-06

- **Its own logo** ([MARCA.md](MARCA.md), `brand/`): the owner chose it in the family's logo round, **a lowercase
  «e» with two candles (one white, one yellow) and the tuisku wind, inside the tuisku blob** (proposal C), and wants
  it in everything under the domain: the bar and the footer, «Entrar», the tab, the share image, the phone, the
  emails and the server's panel. In `tool.json`, `"mark"`, `"favicon"`, `"favicon_ico"` and `"og_image"` beside the
  `"wordmark"`; bag mode's `"brand"` names the same kit. What stays tuisku's: the legal pages and the stripe under
  the bar (the family's), and, until core 0.37, the phone icon and the emails.
- **The shop moves to core 0.36.0**, which the mark needs (the decision of 2026-12-04 above: adopt 0.36 when it is
  needed): `requirements.txt` pins `v0.36.0`, [DATOS.md](DATOS.md) carries the tables the core generates, and
  `gunicorn.conf.py` has `accesslog = None` (2026-11-15).
- **The new logos everywhere** (the owner, later the same day: "the new logos have to appear everywhere: the admin
  panel, statistics, the commercial web, the app icons, everywhere"): the core's 0.37 carries a public tool's whole
  brand, so `tool.json` adds `"touch_icon"`, `"icon_192"`, `"icon_512"` and `"icon_maskable"`, and with `"mark"` the
  core's mails and the admin panel and statistics of every tool carry the drawing (and an offline page or a printed
  document would, if the shop ever has one; [MARCA.md](MARCA.md), «Where it shows»). It is built and tested on the
  core's `_ztool_dev` (0.37, not tagged); `requirements.txt` stays on `v0.36.0` and **`_ztool_main` and the server
  wait for the 0.37 tag**: a 0.36.0 core refuses the four keys ([ESTADO.md](ESTADO.md), «With 0.36»).

## 2026-12-30

The owner, on the page of before and after of everything pending:

- **Only 11 of the 94 on sale** (`catalogue/listed.json`): those whose backtest closes 30 trades or more, wins at least
  1.3 for every 1 lost and beats 95 % of its own random copies (the generator's «Luck»). A filter on the
  past promises nothing about the future: the shop says which one they passed and says that too, never that they are
  the best. The other 83 stay in the catalogue, off sale: whoever has one keeps
  it, and deleting the file brings them back.
- **What is bought, said next to the price** («Qué compras exactamente»: EF-33 and EF-34) and the dollars charged under a
  price in another currency. Refunds are still his to decide (EF-36): the page does not mention them.
- **No buyer's name in the shop** (EF-4): the collection is «Colección privada», and `private` in the catalogue.
- **The bundles, with what is on sale**: «Top 5 por beneficio» with the best five paid ones (four are Adobe's: the shop
  only has three paid tickers) and «Pareja Adobe» in place of «Pareja Amazon», at the same prices. «Inicio en cripto»
  goes: one crypto strategy is left.
