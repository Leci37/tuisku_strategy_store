# artifacts/ · Edgefolio

The design rounds of what the shop sells. With Artifacts, each one will go here, in `<date>/`, with its
`CHANGES.md`; the brief for the next one, in [BRIEF.md](BRIEF.md). It never rules: it tells where each thing came
from.

## The shop's rounds, which stay in `docs/`

The earlier ones are from Claude Design (2026-10-06) and **are not moved here** (the core's MARKET.md §7 asked to
move them; decided with the 0.36 cycle coordinator on 2026-11-25): `docs/design/` is the base of the three-way
merge through which each new export enters (`tools/design_update.py`, checked by `tests/test_design_update.py`),
and `tests/test_site.py` reads the zip of `docs/handoff/2026-10-06/` (no full paid preview). They are not taken
out of the zip either: duplicating them in git adds nothing. They are here:

| Round | What | Where |
|---|---|---|
| Storefront v7 (2026-10-06) | the shop that exists: Lite, Pro, the strategy page, Thanks, Mis estrategias and the dialogs | [`docs/design/Storefront v7.dc.html`](../../docs/design/) (`python docs/design/serve.py` opens it), with its notes in `docs/design/` and `docs/design/handoff/` |
| Storefront v2 to v6 and «Storefront Redesign» | the earlier rounds | inside the zip [`docs/handoff/2026-10-06/edgefolio-design-2026-10-06.zip`](../../docs/handoff/2026-10-06/), in `versions/` |
| «Improvements Lab» | the 10 ideas tried before moving them into the shop | in the same zip, `versions/Improvements Lab.dc.html`; their status, in [../IDEAS.md](../IDEAS.md) |
| «Tree Styles» | the styles of «Cómo decide» | in the same zip, `versions/Tree Styles.dc.html` |
| The shop in one file | the v7 mock-up without a server | in the same zip, `offline/storefront-offline.html` |

What the shop does differently from the design, on purpose, and what was decided in each round: in
[`docs/handoff/2026-10-06/CAMBIOS.md`](../../docs/handoff/2026-10-06/CAMBIOS.md).
