# `edgefolio` documentation

What the shop needs explained that reading the code does not show, in the four blocks of the core's
`docs/estandar/DOCS.md` (§1). How it works inside, the database, purchases and deployment:
[../README.md](../README.md). How it is sold: [../market/](../market/README.md). The core's matters are not repeated
here: they are in `zlecitool-core` (`CONTRATO.md`, `CHANGELOG.md` and its `docs/`, starting with
`docs/estandar/CICLO.md`, the order of work).

**If two disagree**, each one rules its own ground: what a screen shows, `PANTALLAS.md`; how it behaves, the two
flows; what goes to the server, `API_ENDPOINTS.md` and its reference; what is stored, `DATOS.md`. Above them all, the
code. `historico/`, `handoff/` and `design/` never rule: they tell where each thing came from.

**Language** (the owner, 2026-12-04; the core's `docs/estandar/LANGUAGE.md`): the docs are in English. Quoted UI
texts stay in Spanish with their «» quotes (the screenshots are of the Spanish UI). These stay in Spanish on
purpose:

- `design/handoff/` and the export's files in `design/`: the base of the three-way merge of
  `tools/design_update.py`, kept as Claude Design delivered them (`design/handoff/FLUJO_USUARIO.md` came in Spanish;
  the shop's copy, `design/FLUJO_USUARIO.md`, is in English since 2026-12-04);
- `handoff/2026-10-06/CAMBIOS.md`: the dated record of that export;
- `historico/`: history;
- the video scripts in `../market/videos/scripts/`: published text (`lang: es`).

## Product: what it is

| File | What |
|---|---|
| [VISION.md](VISION.md) | What the shop is, for whom (Lite and Pro), its principles and the glossary |
| [DECISIONES.md](DECISIONES.md) | What the owner has decided, with its date and where it is told in full |
| [COSTES.md](COSTES.md) | What is charged (with PayPal, in USD) and where each price comes from |

There is no `REGLAS.md`: the cart and pricing rules are in the code (`edgefolio/pricing.py`,
`edgefolio/settings.py`), and `COSTES.md` and `USER-FLOW-v7.md` §7 describe them. Nor a `FUTURO.md`: what is missing
is in `ESTADO.md`, and ideas for selling it in `../market/IDEAS.md`.

## Interface: how it is used

Taken from the `_ztool_dev` code on 2026-10-12, walked through in a browser and corrected on 2026-10-25 and
2026-10-26 (core 0.31.2, the 94-strategy catalogue). They share one numbering: screens 1–9 and calls #1–#22.

| File | What |
|---|---|
| [PANTALLAS.md](PANTALLAS.md) | What is on each screen |
| [FLUJO_USUARIO.md](FLUJO_USUARIO.md) | What the buyer does, click by click, and each screen's states; with what differs from the design |
| [FLUJO_ADMINISTRADOR.md](FLUJO_ADMINISTRADOR.md) | The admin's side: the core's panel with the shop (2026-11-25) |
| [USER-FLOW-v7.md](USER-FLOW-v7.md) | The v7 design's flow, with what each action is expected to do. It belongs to the design: `tools/design_update.py` updates it (below, Process) |
| [GUIA_USO.md](GUIA_USO.md) | The manual for shop users, written on the published site (https://edgefolio.tuisku.ai, 2026-12-04): browsing, buying, installing in TradingView, free strategies, the account and My strategies |

Inside the page, the manual is the five-step install tutorial of the Thanks screen and of My strategies
(`FLUJO_USUARIO.md`, screens 7 and 8). The videos of the two flows are in
[../market/videos/VIDEOS.md](../market/videos/VIDEOS.md).

## Technical: how it is built

| File | What |
|---|---|
| [API_ENDPOINTS.md](API_ENDPOINTS.md) | What each screen sends and receives |
| [API_ENDPOINTS_referencia.md](API_ENDPOINTS_referencia.md) | The 22 calls in detail: rules, limits, configuration and tables |
| [DATOS.md](DATOS.md) | What is stored, who sees what and for how long; its "Tables", generated with 0.36 |
| [tecnico/LOGS.md](tecnico/LOGS.md) | What the shop writes to the log, layer by layer: each `except` and `catch` with its decision, and what waits for core 0.36 |
| [IMPLEMENTATION-v7.md](IMPLEMENTATION-v7.md) | The v7 design's technical guide. Its "Status" block is the design hand-off's and has fallen behind: it is not corrected here, because `tools/design_update.py` merges the file with each export. How the shop stands today is told by the Interface files |
| [catalogue-updates.md](catalogue-updates.md) | How the catalogue is kept up to date, and what it costs. `tools/design_update.py` merges it too |
| [BAG_MODE.md](BAG_MODE.md) | Bag mode: one buyer's sealed bag of bots on a private instance of its own (`EDGEFOLIO_BAG_DIR`, `tool.bag.json`): the package and its seal, `edgefolio bag-import`, who gets in, the pages, and what the second instance's install file needs |

## Process: where it comes from

| File | What |
|---|---|
| [ESTADO.md](ESTADO.md) | What is done, what is missing, what waits for 0.36 and what is asked of the core ("For the core") |
| [design/](design/) | The reference design (`python docs/design/serve.py` opens it), its notes (`HANDOFF.md`, `STATUS.md`, `PR_DESCRIPTION.md`) and its flow (`FLUJO_USUARIO.md`, in English; its base in `handoff/` stays in Spanish, as delivered). It is the base of the three-way merge of `tools/design_update.py`: it stays here, where the tool looks for it |
| `handoff/<date>/` | Each Claude Design export as it came and its `CAMBIOS.md`: what the shop does differently on purpose, what is asked of the core and the owner's questions. Today, the one of [2026-10-06](handoff/2026-10-06/CAMBIOS.md) |
| `historico/` | What was replaced: the index before this one ([README_2026-11-15.md](historico/README_2026-11-15.md)) and the old shop's notes, from 2024 (`notes_2024-10-29/`: the prompts its first page was made with and what each column of its catalogue was) |
| `img/` | The README's screenshots and, in Spanish, those of `FLUJO_USUARIO.md` and `PANTALLAS.md` (`edgefolio_es_*.png`); `tools/screenshots.py` makes them all. The flows' ones go in `img/flujo/`, with 0.36 |

There is no `diseno/`: the brief to Claude Design for the v7 shop was not kept; what came back is in `handoff/` and
`design/`. The shop's rounds (the storefront versions) stay there, because the code reads them; `market/` links to
them (`../market/README.md`).

**Why `design/`, `IMPLEMENTATION-v7.md`, `USER-FLOW-v7.md` and `catalogue-updates.md` do not move:**
`tools/design_update.py` updates them with each Claude Design export (a three-way merge, with `docs/design/` and
`docs/design/handoff/` as the base), and `tests/test_design_update.py` checks it. The zip in `handoff/2026-10-06/` is
read by `tests/test_site.py` (no full paid preview).
