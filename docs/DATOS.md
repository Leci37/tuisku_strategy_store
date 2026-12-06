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
changed table comes with its docstring and this section remade in the same commit.

<!-- zt:tablas:inicio -->

<!-- Lo escribe el núcleo desde los modelos (flask --app app zt tables --write docs/DATOS.md): no se edita a mano. El para qué de cada tabla va en el docstring de su modelo. -->

Las 9 tablas de `edgefolio` (`edgefolio_`), por orden alfabético; en el diagrama, también las del núcleo a las que apuntan. El para qué de cada una es el docstring de su modelo. Al exportar una cuenta, lo suyo sale en `edgefolio/` del zip, como lo escribe su `export`.

```mermaid
erDiagram
    core_user {
        entero id PK
    }
    edgefolio_alert_state {
        texto item_key PK
    }
    edgefolio_download {
        texto token PK
        texto paypal_id FK
    }
    edgefolio_email_proof {
        entero id PK
        entero user_id FK
    }
    edgefolio_favourite {
        entero user_id PK, FK
        texto item_key PK
    }
    edgefolio_free_claim {
        texto token PK
        entero user_id FK
    }
    edgefolio_mailbox {
        texto email PK
    }
    edgefolio_order {
        texto paypal_id PK
        entero user_id FK
    }
    edgefolio_subscriber {
        texto email PK
    }
    edgefolio_task_done {
        texto run_key PK
    }
    edgefolio_order ||--o{ edgefolio_download : "paypal_id"
    core_user ||--o{ edgefolio_email_proof : "user_id"
    core_user ||--o| edgefolio_favourite : "user_id"
    core_user |o--o{ edgefolio_free_claim : "user_id"
    core_user |o--o{ edgefolio_order : "user_id"
```

### `edgefolio_alert_state`

Each strategy as it was at the last alerts run: a change is alerted once.

- **De quién:** ninguna columna apunta a `core_user` ni a `core_org`.
- **Al borrar una cuenta:** no la toca (no apunta a ninguna cuenta).

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `item_key` | texto (200) | sí | no |  |  |  |
| `version` | entero |  | no |  |  |  |
| `price` | texto (20) |  | no |  |  |  |
| `bundles` | JSON |  | no |  |  |  |
| `updated_at` | fecha y hora |  | no |  |  |  |

### `edgefolio_download`

A download link for one strategy of a paid order (and the ones that renew it).

- **De quién:** ninguna columna apunta a `core_user` ni a `core_org`.
- **Al borrar una cuenta:** no la toca (no apunta a ninguna cuenta).

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `token` | texto (64) | sí | no |  |  |  |
| `paypal_id` | texto (64) |  | no |  | sí | `edgefolio_order.paypal_id` |
| `item_key` | texto (200) |  | no |  |  |  |
| `expires_at` | fecha y hora |  | no |  |  |  |
| `count` | entero |  | no |  |  |  |
| `version` | entero |  | no |  |  |  |
| `created_at` | fecha y hora |  | no |  |  |  |

### `edgefolio_email_proof`

That an account has proven an email is its own: it opened the link it was sent and confirmed it.

- **De quién:** de una cuenta (`user_id` → `core_user.id`).
- **Al borrar una cuenta:** lo borra su `erase`: no queda ninguna fila que apunte a la cuenta.
- **Únicas juntas:** (`user_id`, `email`).

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `id` | entero | sí | no |  |  |  |
| `user_id` | entero |  | no |  | sí | `core_user.id` |
| `email` | texto (254) |  | no |  | sí |  |
| `token_hash` | texto (64) |  | no |  | sí |  |
| `requested_at` | fecha y hora |  | no |  |  |  |
| `expires_at` | fecha y hora |  | no |  |  |  |
| `verified_at` | fecha y hora |  | sí |  |  |  |

### `edgefolio_favourite`

An account's favourites, with their alerts (new version, price drop, in a bundle).

- **De quién:** de una cuenta (`user_id` → `core_user.id`).
- **Al borrar una cuenta:** lo borra su `erase`: no queda ninguna fila que apunte a la cuenta.

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `user_id` | entero | sí | no |  |  | `core_user.id` |
| `item_key` | texto (200) | sí | no |  |  |  |
| `alerts` | JSON |  | no |  |  |  |
| `email` | texto (254) |  | no |  |  |  |
| `lang` | texto (8) |  | no |  |  |  |
| `created_at` | fecha y hora |  | no |  |  |  |

### `edgefolio_free_claim`

A free strategy sent to an email: the link goes in the mail, never in the response.

- **De quién:** de una cuenta (`user_id` → `core_user.id`).
- **Al borrar una cuenta:** lo borra su `erase`: no queda ninguna fila que apunte a la cuenta.

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `token` | texto (64) | sí | no |  |  |  |
| `user_id` | entero |  | sí |  | sí | `core_user.id` |
| `email` | texto (254) |  | no |  | sí |  |
| `item_key` | texto (200) |  | no |  |  |  |
| `news` | sí o no |  | no |  |  |  |
| `consent_at` | fecha y hora |  | no |  |  |  |
| `expires_at` | fecha y hora |  | no |  |  |  |
| `count` | entero |  | no |  |  |  |
| `version` | entero |  | no |  |  |  |
| `lang` | texto (8) |  | no |  |  |  |
| `requester_hash` | texto (64) |  | sí |  |  |  |

### `edgefolio_mailbox`

One row per address the shop writes to. It keeps nothing but when: so that what is counted per address (a day's free downloads) is counted and written at once, also with concurrent requests and several processes (its row is locked, in SQLite and in Postgres).

- **De quién:** ninguna columna apunta a `core_user` ni a `core_org`.
- **Al borrar una cuenta:** no la toca (no apunta a ninguna cuenta).

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `email` | texto (254) | sí | no |  |  |  |
| `first_seen_at` | fecha y hora |  | no |  |  |  |
| `last_seen_at` | fecha y hora |  | no |  |  |  |

### `edgefolio_order`

A PayPal order: what was bought, the total the server worked out and how it ended.

- **De quién:** de una cuenta (`user_id` → `core_user.id`).
- **Al borrar una cuenta:** se queda (`keep`), apuntando a la cuenta borrada y sin su correo.

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `paypal_id` | texto (64) | sí | no |  |  |  |
| `user_id` | entero |  | sí |  | sí | `core_user.id` |
| `items` | JSON |  | no |  |  |  |
| `code` | texto (64) |  | no |  |  |  |
| `total` | texto (20) |  | no |  |  |  |
| `currency` | texto (3) |  | no |  |  |  |
| `status` | texto (10) |  | no |  |  |  |
| `payer` | texto (254) |  | no |  |  |  |
| `email` | texto (254) |  | no |  | sí |  |
| `lines` | JSON |  | no |  |  |  |
| `buyer_hash` | texto (64) |  | no |  |  |  |
| `created_at` | fecha y hora |  | no |  |  |  |

### `edgefolio_subscriber`

Someone who asked for the newsletter: it only counts once confirmed from the mail (double opt-in).

- **De quién:** ninguna columna apunta a `core_user` ni a `core_org`.
- **Al borrar una cuenta:** no la toca (no apunta a ninguna cuenta).

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `email` | texto (254) | sí | no |  |  |  |
| `news` | sí o no |  | no |  |  |  |
| `consent_at` | fecha y hora |  | no |  |  |  |
| `source` | texto (20) |  | no |  |  |  |
| `lang` | texto (8) |  | no |  |  |  |
| `token_hash` | texto (64) |  | no |  | sí |  |
| `confirmed_at` | fecha y hora |  | sí |  |  |  |

### `edgefolio_task_done`

Each run of the core's clock that a shop task already did (``"schedule"`` in tool.json: fx_update, send_alerts, purge). A run can repeat (a process that dies as it ends, ``flask zt task run``): the repeat finds it here and does nothing. It is written in the same transaction as what the task changes.

- **De quién:** ninguna columna apunta a `core_user` ni a `core_org`.
- **Al borrar una cuenta:** no la toca (no apunta a ninguna cuenta).

| Columna | Tipo | Primaria | Vacía | Única | Índice | Apunta a |
|---|---|---|---|---|---|---|
| `run_key` | texto (80) | sí | no |  |  |  |
| `task` | texto (32) |  | no |  |  |  |
| `scheduled_for` | fecha y hora |  | no |  |  |  |
| `result` | JSON |  | no |  |  |  |
| `done_at` | fecha y hora |  | no |  |  |  |

<!-- zt:tablas:fin -->
