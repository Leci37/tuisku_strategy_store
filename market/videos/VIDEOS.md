# Videos · Edgefolio

Each guide has its video, on tuisku's YouTube channel: **never in the repo** (only its script and its link go
here; images do, on GitHub). The standard: the core's `docs/estandar/MARKET.md` §5; how they are recorded,
`docs/estandar/VIDEO.md`.

| Video | Type | Comes from | Script | Language | YouTube | Length | Status |
|---|---|---|---|---|---|---|---|
| Cómo se compra en Edgefolio | user guide | `docs/FLUJO_USUARIO.md` | [scripts/user-guide.md](scripts/user-guide.md) | es | | 1:49 | to re-record from 9f5099dc (below) |
| Cómo se administra Edgefolio | admin guide | `docs/FLUJO_ADMINISTRADOR.md` | [scripts/admin-guide.md](scripts/admin-guide.md) | es | | 0:56 | to re-record with the logo (below) |
| Edgefolio en un minuto | commercial | `PITCH.md`, `MESSAGES.md` | — | es | | | to write |

**The latest recording** (2026-11-25, branch `claude/ciclo-036` at commit d920601, with `_ztool_dev` code 5fe0ef4a
and core 0.35.0, on desktop, 1366 × 768, with headless Chromium): each guide with its script (`.md`), its
subtitles (`.srt`) and its phrases for the voice API (`.voz.json`) here, in `scripts/`. The silent videos (`.mp4`
and `.webm`) and a demo with Windows' provisional voice and the subtitles (`.demo.mp4`) are outside git, in
`pruebas/2026-11-24_edgefolio_video/video/` of the owner's working folder, with the scripts that record and mount
them (`scripts/servir.py`, `grabar.py` and `montar.py`). The real voice is missing: the service is not chosen yet.

- **The user guide** is recorded with a test account's session already open (signing in is the core's and does not
  appear) and with the shop's test PayPal: «Pagar» goes straight to Thanks. With the real PayPal, the PayPal page
  appears between the two: the voice already says «paga con PayPal». **To re-record** since 2026-11-25, with
  `_ztool_dev` code 9f5099dc or newer (the 2026-11-29 check: 416 tests green):
  - in its scene U11 (1:11) the trust row still says «Factura por correo», and the shop already says «Recibo por
    correo» (`docs/DECISIONES.md`);
  - step 3 of the welcome tour (U3, 0:16) now says the days of `DOWNLOAD_DAYS` («Los enlaces de descarga valen 7
    días.»); before, the 7 was hard-coded in the text. With today's value it reads the same.
  - **the logo** (2026-12-06, `docs/MARCA.md`): in the recording the bar and the footer show the word Edgefolio
    with no drawing and the tab tuisku's icon; now they carry Edgefolio's mark (record it on the core the shop is
    pinned to, 0.37 once it is tagged).

  The script changes only in what is seen (U3 and U11, here and in `user-guide.voz.json`): the voice names neither
  the invoice nor the days. Before YouTube (the real voice and the owner's yes), it is recorded again with the same
  scripts.
- **The admin guide** is the core's panel (`docs/FLUJO_ADMINISTRADOR.md`): only what concerns the shop (Métricas,
  Sistema, Registro, Mensajes de contacto). **To re-record with the logo** (2026-12-06): recorded on core 0.35.0, its
  shop has no mark in the bar and the panel names «edgefolio» with no drawing; on core 0.37 the panel paints
  Edgefolio's mark beside its name (metrics, «Sistema», the audit log). The script does not change: the voice
  names no logo.

One more language is another row, with the translated script (`scripts/user-guide.en.md`). If the flow changes, its
script changes in the same change and the video goes to «to re-record».
