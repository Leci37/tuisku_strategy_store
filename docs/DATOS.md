# Edgefolio · Data

What the shop stores, who sees what and for how long. Written on 2026-11-25 from the code and the docstrings of
`edgefolio/models.py`, `edgefolio/your_data.py` and `edgefolio/tasks.py`, and the root `README.md` (the database,
Your data, downloads, My strategies and the email proof, free strategies and the newsletter, with each table's
columns). If they disagree, the code wins. Accounts (email, password, session, language) belong to the core: its
`docs/familia/TABLAS.md`.

## What is stored

In the database shared by every tool (the core's), nine `edgefolio_*` tables; none reads or writes a `core_*` one:
what belongs to someone points at `core_user.id`.

| Table | What it stores | Whose |
|---|---|---|
| `edgefolio_order` | a PayPal order: what was bought, the total the server worked out, how it ended, the email (the account's or, for a guest, PayPal's), what PayPal says about the payer and the hash of the buying browser's cookie | the account that bought while signed in; for a guest, the email's |
| `edgefolio_download` | each download link for one strategy of a paid order: when it expires and how many times it was used | the order's |
| `edgefolio_free_claim` | a free strategy sent to an email, with its link, whether the newsletter box was ticked, when it was asked for and the hash of who asked (the account or the IP) | the account's, if signed in; otherwise the email's |
| `edgefolio_subscriber` | someone who asked for the newsletter, with their consent; it only counts once confirmed from the mail | the email's |
| `edgefolio_favourite` | an account's favourites, with their alerts, and the email and language they go to | the account's |
| `edgefolio_alert_state` | each strategy as it was at the last alerts run | nobody's |
| `edgefolio_email_proof` | that an account has proven an email; until then, the hash of the link it was sent | the account's |
| `edgefolio_mailbox` | one row per address the shop writes to, with only when (to count a day's free strategies at once) | the email's |
| `edgefolio_task_done` | each clock run a task already did, with what it did in numbers | nobody's |

Outside the database, in the shop's data folder (`<ZLECITOOL_DATA_DIR>/edgefolio/`): the paid scripts
(`strategies/`), the WebP chart thumbnails (`thumbs/`) and the day's FX rates (`fx.json`). None of it is personal.
The published catalogue (`catalogue/`, `static/assets/`) is in the repo.

An instance in bag mode (`EDGEFOLIO_BAG_DIR`, [BAG_MODE.md](BAG_MODE.md)) keeps the nine tables, empty, and in its
private bag folder one buyer's sealed bag (`current.json` and `releases/<release>/`: bots, backtests, the manifest):
it belongs to the company that has the instance, it is read only by its members, and it stays until an import with
`--prune` replaces it or the folder is deleted. It holds no account's data.

**In the browser** (localStorage, no account): Lite or Pro mode, the cart, the pack, Compare, a guest's favourites,
the TradingView chip and whether the welcome tour was seen (`docs/FLUJO_USUARIO.md`, «[Browser]»). And one cookie
of its own, `edgefolio_buyer` (HttpOnly, 30 days): a token saying which browser placed an order; the database keeps
only its hash.

**Never stored in clear**: one-time links (newsletter confirmation, email proof) and the buyer cookie, only their
hash. Logs carry no emails, names, typed text, IPs, tokens or codes (`docs/tecnico/LOGS.md`).

## Who sees what

- **An order** and its download links: the browser that placed it (its cookie), the account that bought while
  signed in and, for a guest order, an account that has proven the PayPal email. Whoever only has the order id (it
  is in PayPal's return address) sees the receipt without links.
- **My strategies**: what was done while signed in, and guest purchases made with a proven email (in the shop,
  «¿Compraste sin cuenta?», or by the core, when signing in with an email link). Never by an email that merely
  matches the account's (rule 11 of `CLAUDE.md`).
- **Favourite alerts** go only to a proven email, and never to a deleted account.
- **A free strategy's mail** is the only place its link goes: the page's response does not carry it.

## How long it lasts

| What | How long | Decided in |
|---|---|---|
| An order's download link | `DOWNLOAD_DAYS` (7) days and `MAX_DOWNLOADS` (10) downloads, shared by the `.pine`, the `.zip` and «Descargar todo»; renewed from My strategies | `edgefolio/settings.py` |
| The link that proves an email | 24 hours, one use, only for the account that asked | `edgefolio/proofs.py` (`PROOF_HOURS`) |
| The buyer cookie | 30 days | `edgefolio/orders.py` (`BUYER_DAYS`) |
| An unconfirmed newsletter sign-up | deleted after 30 days (the `purge` task, daily at 04:00) | `edgefolio/free.py` (`UNCONFIRMED_DAYS`), `tool.json` |
| An expired free strategy | deleted 90 days after expiring (same task) | `edgefolio/free.py` (`EXPIRED_CLAIM_DAYS`) |
| An address's mailbox row | deleted after 90 days without mail (same task) | `edgefolio/free.py` (`MAILBOX_DAYS`) |
| An order | kept: tax law requires it. When the account is deleted, without email, PayPal data or the cookie hash | `edgefolio/your_data.py` (`KEEP`) |

## Your data

«Descargar mis datos» and «Borrar mi cuenta» belong to the core («Mis datos», in the account); the shop's part is
exported and erased by `edgefolio/your_data.py`. The zip holds the account's orders and links, free strategies,
favourites, email proofs and, for each proven email, its newsletter sign-up and mailbox row; no links and no hashes.
When the account is deleted, its orders stay without who placed them and the rest goes (README, «Your data»).
Tested by `tests/test_privacy.py`, with `check_tool(app, privacy_sample=…)`.

## Tables

From core 0.36 on, `flask --app app zt tables --write docs/DATOS.md` generates this section from the models (each
table with its purpose, whose it is, what happens when an account is deleted, its columns and its diagram), between
the `zt:tablas` markers. Until then (the shop pins 0.35.0), each table's columns are in the README («The
database») and its purpose in each model's docstring in `edgefolio/models.py` (all nine have one, in English since
2026-12-04).
