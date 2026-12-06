# Brief · Edgefolio Artifacts round

**What is wanted:** … (one sentence; the owner gives it).

**First of all, read, in this order:**

1. From `market/`: README.md, PITCH.md, AUDIENCE.md, MESSAGES.md, PRICING.md, PROOF.md, IDEAS.md, web/PAGES.md
   and the scripts in `videos/scripts/` (what the current version already says aloud).
2. From the shop: `docs/VISION.md`; `docs/PANTALLAS.md` and `docs/FLUJO_USUARIO.md` with their screenshots in
   `docs/img/`; `docs/COSTES.md`; `tool.json`; `i18n/ui.json`; and the current shop,
   `templates/edgefolio/shop.html` with its views (`static/js/views/`) and its reference design
   (`docs/design/`, `python docs/design/serve.py`); and its own logo, `docs/MARCA.md` with the kit in `brand/`
   (since 2026-12-06: Edgefolio's mark, never tuisku's, wherever the shop shows a logo).
3. From the core: `docs/familia/MARCA.md` (the family's, for what stays tuisku's), CONTRATO §17 («Portada y buscadores») and §19 (the security headers)
   and its `market/`.

**The rules**, so that it goes into the shop without redoing it:

- no inline JavaScript and no fonts, libraries or images from elsewhere (the core's CSP);
- each text as an `i18n/ui.json` key, in the 8 languages;
- only what the shop really does (`docs/PANTALLAS.md`); no price by hand; **no strategy figure that is not its
  backtest**, and no promises of winning (PROOF.md);
- no advertising;
- mobile first (the bottom bar is the shop's, with the core's hook).

**What comes back**, in `artifacts/<date>/`: the HTML as it is and a `CHANGES.md` (what changed, what the owner
decided, what is left). With the owner's yes, into the shop **like any design change** (rule 17 of `CLAUDE.md`):
the views of `static/js/views/` are the design's templates, so the change is made the same way in the view and in
the mock-up of `docs/design/`, with its texts in `i18n/ui.json` and its tests; and STATUS.md records it. If the
round is a Claude Design export, it enters with `tools/design_update.py` and its zip goes to
`docs/handoff/<date>/`.
