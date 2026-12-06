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

Since 2026-12-06 (the shop on core 0.36.0), what follows between the `zt:tablas` markers **is not written by hand**:
the core generates it from the models (each table with its purpose, whose it is, what happens when an account is
deleted, its columns and its diagram) with `flask --app app zt tables --write docs/DATOS.md`, and `check_tool()`
fails if it is not up to date. A table's purpose is the docstring of its model in `edgefolio/models.py`; a new or
changed table comes with its docstring and this section remade in the same commit. Since core 0.37 (its
`_ztool_dev`, what the CI installs; not tagged yet) the generated text is in English: a 0.36.0 core's `check_tool()`
would call it out of date, one more reason to pin the 0.37 tag before `_ztool_main` ([ESTADO.md](ESTADO.md)).

<!-- zt:tablas:inicio -->

<!-- Written by the core from the models (flask --app app zt tables --write docs/DATOS.md): do not edit by hand. What each table is for goes in its model's docstring. -->

The 9 tables of `edgefolio` (`edgefolio_`), in alphabetical order; the diagram also shows the core tables they point to. What each one is for is its model's docstring. When an account is exported, its data goes in `edgefolio/` in the zip, as its `export` writes it.

```mermaid
erDiagram
    core_user {
        integer id PK
    }
    edgefolio_alert_state {
        text item_key PK
    }
    edgefolio_download {
        text token PK
        text paypal_id FK
    }
    edgefolio_email_proof {
        integer id PK
        integer user_id FK
    }
    edgefolio_favourite {
        integer user_id PK, FK
        text item_key PK
    }
    edgefolio_free_claim {
        text token PK
        integer user_id FK
    }
    edgefolio_mailbox {
        text email PK
    }
    edgefolio_order {
        text paypal_id PK
        integer user_id FK
    }
    edgefolio_subscriber {
        text email PK
    }
    edgefolio_task_done {
        text run_key PK
    }
    edgefolio_order ||--o{ edgefolio_download : "paypal_id"
    core_user ||--o{ edgefolio_email_proof : "user_id"
    core_user ||--o| edgefolio_favourite : "user_id"
    core_user |o--o{ edgefolio_free_claim : "user_id"
    core_user |o--o{ edgefolio_order : "user_id"
```

### `edgefolio_alert_state`

Each strategy as it was at the last alerts run: a change is alerted once.

- **Whose:** no column points to `core_user` or `core_org`.
- **On erasing an account:** not touched (it points to no account).

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `item_key` | text (200) | yes | no |  |  |  |
| `version` | integer |  | no |  |  |  |
| `price` | text (20) |  | no |  |  |  |
| `bundles` | JSON |  | no |  |  |  |
| `updated_at` | date and time |  | no |  |  |  |

### `edgefolio_download`

A download link for one strategy of a paid order (and the ones that renew it).

- **Whose:** no column points to `core_user` or `core_org`.
- **On erasing an account:** not touched (it points to no account).

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `token` | text (64) | yes | no |  |  |  |
| `paypal_id` | text (64) |  | no |  | yes | `edgefolio_order.paypal_id` |
| `item_key` | text (200) |  | no |  |  |  |
| `expires_at` | date and time |  | no |  |  |  |
| `count` | integer |  | no |  |  |  |
| `version` | integer |  | no |  |  |  |
| `created_at` | date and time |  | no |  |  |  |

### `edgefolio_email_proof`

That an account has proven an email is its own: it opened the link it was sent and confirmed it.

- **Whose:** an account's (`user_id` → `core_user.id`).
- **On erasing an account:** deleted by its `erase`: no row pointing to the account is left.
- **Unique together:** (`user_id`, `email`).

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `id` | integer | yes | no |  |  |  |
| `user_id` | integer |  | no |  | yes | `core_user.id` |
| `email` | text (254) |  | no |  | yes |  |
| `token_hash` | text (64) |  | no |  | yes |  |
| `requested_at` | date and time |  | no |  |  |  |
| `expires_at` | date and time |  | no |  |  |  |
| `verified_at` | date and time |  | yes |  |  |  |

### `edgefolio_favourite`

An account's favourites, with their alerts (new version, price drop, in a bundle).

- **Whose:** an account's (`user_id` → `core_user.id`).
- **On erasing an account:** deleted by its `erase`: no row pointing to the account is left.

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `user_id` | integer | yes | no |  |  | `core_user.id` |
| `item_key` | text (200) | yes | no |  |  |  |
| `alerts` | JSON |  | no |  |  |  |
| `email` | text (254) |  | no |  |  |  |
| `lang` | text (8) |  | no |  |  |  |
| `created_at` | date and time |  | no |  |  |  |

### `edgefolio_free_claim`

A free strategy sent to an email: the link goes in the mail, never in the response.

- **Whose:** an account's (`user_id` → `core_user.id`).
- **On erasing an account:** deleted by its `erase`: no row pointing to the account is left.

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `token` | text (64) | yes | no |  |  |  |
| `user_id` | integer |  | yes |  | yes | `core_user.id` |
| `email` | text (254) |  | no |  | yes |  |
| `item_key` | text (200) |  | no |  |  |  |
| `news` | boolean |  | no |  |  |  |
| `consent_at` | date and time |  | no |  |  |  |
| `expires_at` | date and time |  | no |  |  |  |
| `count` | integer |  | no |  |  |  |
| `version` | integer |  | no |  |  |  |
| `lang` | text (8) |  | no |  |  |  |
| `requester_hash` | text (64) |  | yes |  |  |  |

### `edgefolio_mailbox`

One row per address the shop writes to. It keeps nothing but when: so that what is counted per address (a day's free downloads) is counted and written at once, also with concurrent requests and several processes (its row is locked, in SQLite and in Postgres).

- **Whose:** no column points to `core_user` or `core_org`.
- **On erasing an account:** not touched (it points to no account).

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `email` | text (254) | yes | no |  |  |  |
| `first_seen_at` | date and time |  | no |  |  |  |
| `last_seen_at` | date and time |  | no |  |  |  |

### `edgefolio_order`

A PayPal order: what was bought, the total the server worked out and how it ended.

- **Whose:** an account's (`user_id` → `core_user.id`).
- **On erasing an account:** stays (`keep`), pointing to the erased account and without its e-mail.

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `paypal_id` | text (64) | yes | no |  |  |  |
| `user_id` | integer |  | yes |  | yes | `core_user.id` |
| `items` | JSON |  | no |  |  |  |
| `code` | text (64) |  | no |  |  |  |
| `total` | text (20) |  | no |  |  |  |
| `currency` | text (3) |  | no |  |  |  |
| `status` | text (10) |  | no |  |  |  |
| `payer` | text (254) |  | no |  |  |  |
| `email` | text (254) |  | no |  | yes |  |
| `lines` | JSON |  | no |  |  |  |
| `buyer_hash` | text (64) |  | no |  |  |  |
| `created_at` | date and time |  | no |  |  |  |

### `edgefolio_subscriber`

Someone who asked for the newsletter: it only counts once confirmed from the mail (double opt-in).

- **Whose:** no column points to `core_user` or `core_org`.
- **On erasing an account:** not touched (it points to no account).

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `email` | text (254) | yes | no |  |  |  |
| `news` | boolean |  | no |  |  |  |
| `consent_at` | date and time |  | no |  |  |  |
| `source` | text (20) |  | no |  |  |  |
| `lang` | text (8) |  | no |  |  |  |
| `token_hash` | text (64) |  | no |  | yes |  |
| `confirmed_at` | date and time |  | yes |  |  |  |

### `edgefolio_task_done`

Each run of the core's clock that a shop task already did (``"schedule"`` in tool.json: fx_update, send_alerts, purge). A run can repeat (a process that dies as it ends, ``flask zt task run``): the repeat finds it here and does nothing. It is written in the same transaction as what the task changes.

- **Whose:** no column points to `core_user` or `core_org`.
- **On erasing an account:** not touched (it points to no account).

| Column | Type | Primary | Nullable | Unique | Index | Points to |
|---|---|---|---|---|---|---|
| `run_key` | text (80) | yes | no |  |  |  |
| `task` | text (32) |  | no |  |  |  |
| `scheduled_for` | date and time |  | no |  |  |  |
| `result` | JSON |  | no |  |  |  |
| `done_at` | date and time |  | no |  |  |  |

<!-- zt:tablas:fin -->
