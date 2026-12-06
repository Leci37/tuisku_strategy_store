# market/ · Edgefolio

How Edgefolio is sold: to whom, in what words, at what price and with what proof, plus its ideas and videos.
Separate from `docs/`, which says what the shop does. The standard: the core's `docs/estandar/MARKET.md`. What is
common to the family (tuisku.ai, the offer, everyone's figures) lives in the core's `market/`: linked here, not
repeated.

**The shop is the product and its own commercial website.** Edgefolio has no landing page
(`templates/landing.html`): whoever arrives at `/` goes straight into the shop, and what sells is inside it, in
Lite (the header, the overfitting notice, the packs), in the trust row under «Pagar» and in the welcome tour
([web/PAGES.md](web/PAGES.md)). What is approved here goes into its views and `i18n/ui.json`, like any shop
change (rule 17 of `CLAUDE.md`: the views are the design's).

| Document | What |
|---|---|
| [STATUS.md](STATUS.md) | what is published, what is missing and the current round |
| [PITCH.md](PITCH.md) | who it is for, what problem it solves and the promise |
| [AUDIENCE.md](AUDIENCE.md) | the two kinds of customer (Lite and Pro) and their objections |
| [MESSAGES.md](MESSAGES.md) | the texts that sell, with their `i18n/ui.json` key |
| [PRICING.md](PRICING.md) | the prices the page shows and where they come from (never by hand) |
| [PROOF.md](PROOF.md) | what the shop claims and its proof |
| [IDEAS.md](IDEAS.md) | the ideas, with date, origin and status |
| [web/PAGES.md](web/PAGES.md) | the selling part of the shop, section by section |
| [videos/VIDEOS.md](videos/VIDEOS.md) | each video (user guide, admin guide and commercial): its script and its YouTube link |
| [artifacts/README.md](artifacts/README.md) | the shop's design rounds and where each one is |
| [artifacts/BRIEF.md](artifacts/BRIEF.md) | the brief for an Artifacts round: what to read and which rules to follow |

Not needed (MARKET.md §1, «when they apply»): `OFFER.md` (no sales to companies or on-premise) and `stores/` (it
goes to no app store: its strategy page has no `"app"`).

## What is linked

Stays where it is, because the code reads it or it belongs to `docs/`:

- **The shop**, `templates/edgefolio/shop.html` (on the core's `zt/base.html`), with its views
  (`static/js/views/`) and its texts (`i18n/ui.json`).
- **Its logo and its kit** (for the web, the videos and social media): `brand/`, with its guidelines in
  [`docs/MARCA.md`](../docs/MARCA.md); the share image is `static/brand/og.png`.
- **Its screenshots**, `docs/img/edgefolio_*.png` (the README's and, in Spanish, `edgefolio_es_*.png`), made by
  `tools/screenshots.py` with the shop running. `web/img/`, still empty: the same script could leave the sales
  ones there (IDEAS.md).
- **What the shop does**: `docs/VISION.md`, `docs/PANTALLAS.md`, `docs/FLUJO_USUARIO.md` and `docs/COSTES.md`.
- **The shop's design rounds** (below).

## The shop's rounds

**They stay in `docs/`** and are linked from [artifacts/README.md](artifacts/README.md), with where each one is
(v7 in `docs/design/`; v2 to v6, «Storefront Redesign» and the «Improvements Lab», inside the zip of
`docs/handoff/2026-10-06/`). The core's MARKET.md §7 asked to move them to `artifacts/`, but they are the base of
the three-way merge of `tools/design_update.py` and `tests/test_design_update.py` and `tests/test_site.py` read
them; decided with the 0.36 cycle coordinator on 2026-11-25.

## Before writing here

Read `docs/VISION.md`, `docs/PANTALLAS.md` (nothing is promised that is not there), `docs/COSTES.md`, `tool.json`
and `i18n/ui.json`. And, for any strategy figure, what `docs/VISION.md` says under «Principios»: they are
backtests, and tested on data they did not see they lose on average after costs.

**Images on GitHub; videos on YouTube**: only the script and the link of each video go in the repo, never the
video (`.gitignore` leaves out the `.mp4`, `.mov`, `.webm` and `.mkv` here).

**Who rules:** the code, then `docs/` (what it does), then `tool.json`, then this. No price is written by hand.
`artifacts/<date>/` and `archive/` never rule.

A change only in `market/` spends no CI (`paths-ignore` in `.github/workflows/pruebas.yml`).
