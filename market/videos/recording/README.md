# Recording the guides · Edgefolio

The scripts that recorded and mounted the user and admin guides on 2026-11-25 ([../VIDEOS.md](../VIDEOS.md)),
rescued as they were from `pruebas/2026-11-24_edgefolio_video/scripts/` of the old working computer (2026-12-05).
Their comments are in Spanish, as they were written; they follow the core's `docs/estandar/VIDEO.md`.

| Script | What it does |
|---|---|
| `servir.py` | serves the shop on http://127.0.0.1:5205 with fresh test data (`testing.isolated`), the shop's test PayPal (`PAYPAL_MODE=fake`), sample exchange rates and two test accounts (`usuario@pruebas.test`, `admin@pruebas.test`) with their sessions open; it writes their cookies to `../datos/sesiones.json` |
| `grabar.py` | records both walks with headless Chromium at 1366 × 768, with a drawn cursor and the voice clock (one scene per phrase); leaves `<name>.raw.webm` and `<name>.tiempos.json` in `../video/` |
| `montar.py` | trims them, makes the silent `.mp4` and `.webm`, the script table, the `.srt`, the `.voz.json` and a `.demo.mp4` with Windows' provisional voice, and copies the three texts to `market/videos/scripts/` |
| `explorar.py`, `explorar_u.py`, `explorar_u2.py` | off-camera walks with screenshots, to write the scenes (the admin panel; the purchase, which buys with the test PayPal) |

**Before using them again:** the paths at the top (`REPO`, `MARKET`, the `.venv` in the docstrings) point to the
folders of the old computer (`C:\Users\leci\Documents\tuisku\…`), and they expect a `datos/` and a `video/` folder
next to `scripts/`, outside git. Run them with the shop's `.venv` and `-X utf8`; the server with Bash, never in a
foreground window. The texts on screen changed after the recording (`trustInvoice`, the tour's step 3): the
scenes may need their selectors and phrases checked against today's `docs/FLUJO_USUARIO.md`.
