# Edgefolio · The admin's flow

- **What it is:** what tuisku's admin does with the shop. Edgefolio **has no admin of its own**: no companies, members or admin screens of its own. The admin's side is the **core's panel** (`/zt/admin`), the same in every tool, filtered by `edgefolio`.
- **Where it comes from:** walked in a browser on 2026-11-25, with the code of `_ztool_dev` (5fe0ef4a, core 0.35.0), fresh data and the test account `admin@pruebas.test` in `ZLECITOOL_ADMINS`. Until that day no document described it (the core's DOCS.md §2: Edgefolio, «sin él»).
- **Sibling documents:** the buyer's side, `FLUJO_USUARIO.md` (screens 1–9); what is stored, `DATOS.md`. The panel's screens belong to the core: they have no number in `PANTALLAS.md`.
- **Not in the panel** (A8): publishing a new catalogue, the orders and the PayPal sales.

**Who gets in.** An account whose email is in `ZLECITOOL_ADMINS`, with the email **proven** (by signing in once with an email link or by resetting the password; the panel itself says so in «Sistema»). Without that, the panel doesn't open.

## A1 · Opening the panel

| Element | Click → result |
|---|---|
| The account menu (top right, the initial and the email) | Besides what every account has («Mi cuenta», «Créditos», «Historial de créditos», «Contacto», «Salir»), it brings **Métricas** and **Mensajes de contacto** |
| **Métricas** | `/zt/admin`, the panel's first tab |
| **← Volver a la app** | back to the shop |

The panel's tabs: «Métricas», «Calidad», «Tutorial», «Sistema», «Registro», «Mensajes de contacto» and «Clientes».

## A2 · Métricas

- The period (**7 días**, **30 días**, **90 días**) and the tool (**Todas las herramientas** or **edgefolio**).
- The cards: active accounts (new and in total), operations, credits spent, revenue, AI cost, per credit, margin and unanswered contact messages; below, operations and AI cost per day (with «Ver como tabla»), credits by type, background jobs and the tables by operation, by tool, by AI model and by top spender (with «Descargar CSV»).
- **For the shop, only the accounts and the messages say anything.** Edgefolio uses no credits and no AI (it charges with PayPal; `tool.json` has no `"prices"`), so its operations, credits, AI cost and margin show 0; and **its sales don't show in «Ingresos»**, which counts the core's credit purchases: the shop's orders are in its table `edgefolio_order` (`DATOS.md`). They will show once payments move to the core (`ESTADO.md`, «What is missing»).

## A3 · Calidad

The ratings of the AI's results, per prompt and version. For the shop, always empty: «Todavía no hay valoraciones en este periodo».

## A4 · Tutorial

The **core's** welcome tutorial: who finished it, and at which step those who left closed it. The shop doesn't use it (its three-step welcome tour is the design's, `FLUJO_USUARIO.md`, screen 1), so for `edgefolio` it shows «Nadie ha visto aún el tutorial».

## A5 · Sistema

What concerns the shop most:

- **Scheduled tasks:** the shop's three (`"schedule"` in `tool.json`), with when they are due, the next run and their status: `fx_update` (the FX rates, weekdays at 17:00 Madrid time), `send_alerts` (the favourite alerts, daily at 09:00) and `purge` (deleting what is no longer kept, at 04:00). Without `ZLECITOOL_PUBLIC_URL`, a notice on top says that work outside a request can't carry links (the favourite alerts wouldn't go out).
- **Administradores:** the accounts in `ZLECITOOL_ADMINS`, with «demostrado» and whether they have a second factor.
- **Privacidad:** «Borrar mi cuenta» shows; the shop's part (`edgefolio`, its core version, whether its queue works and its last heartbeat) and what the deletion doesn't reach.
- And the core's: the second factor, the activity log, the month's AI spend, the backups (with «Hacer una copia ahora»), the PDF cache, pending errors, notices (the shop has none) and the phone app (the shop doesn't install).

## A6 · Registro

Everything logged across all tools (sign-ins, passwords, deleted accounts, data downloads, core payments…), with a **Qué** filter. What shows here from the shop is what the core's accounts do: its orders and downloads go to its log (`tecnico/LOGS.md`), not to the register.

## A7 · Mensajes de contacto and Clientes

- **Mensajes de contacto:** those that arrive through «Contacto» (the footer and the account menu), with the period, the tool and «Sin atender» or «Atendido», and «Descargar CSV».
- **Clientes:** the companies. Edgefolio is public and isn't sold to companies: «Aún no hay empresas».

## A8 · Not in the panel

- **Publishing a new catalogue** from the generator: `flask --app app edgefolio import …` on the server (README, «Publishing a new catalogue», and `catalogue-updates.md`).
- **The orders and the PayPal sales**, the download links and the free strategies: in the database (`edgefolio_*`) and in the shop's log. No screen shows them; once payments are in the core, sales will move to «Métricas» and «Ingresos».
- **The tasks by hand:** `flask --app app edgefolio fx-update`, `send-alerts`, `levels`, `subscribers` and `restore-scripts` (README, «Commands»).
