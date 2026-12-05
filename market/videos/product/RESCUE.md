# Rescue: Edgefolio's product video of 2026-11-29 (text only)

Copied on 2026-12-05 from the old computer's `tuisku\pruebas\2026-11-29_videos_producto\edgefolio\`, which
was never in git. Only code and text are here; the documents are in Spanish, as they were written, and
nothing was edited except this file.

The video is on YouTube, unlisted on the LuisL channel: «Tuisku / Edgefolio: estrategias para TradingView
que puedes ver por dentro antes de comprarlas», <https://youtu.be/wBKHPu9ErEc> (2:41, Spanish, Gabriel
Blanco's voice, music bed `09-mercados`). It was recorded from `_ztool_dev` 060be4ac (core 0.35.0) with a
test account, the shop's test PayPal and the core's fake AI.

| Path | What |
|---|---|
| `README.md` | How it was made, what was checked, what was left out and what did not match the user guide |
| `texto_voz_es.md` | The script: seconds · what is said · what is seen, pronunciation, and the review |
| `SUBIR.md`, `YOUTUBE.md` | Title, description and data for the upload |
| `edgefolio.es.srt` | The subtitles uploaded to YouTube |
| `scripts/` | `servir.py` (test server on port 5206), `rodar.sh` (restart it and record), `grabar.py` (the recording, scene by scene, checking that what the voice names is on screen), `guion.py`, `voz_edgefolio.py` (the voice, `.srt` and voiced video; copied from `voz_mutualia.py` with a better per-sentence cut), `hoja_frases.py`, `transcribir.py`, `explorar*.py`, `creditos.py`, `gasto.py` |
| `checks/` | `cuadre.txt` (where each sentence plays), the scene times with what was checked on screen, the transcripts and the credits spent |

`voz_edgefolio.py` cuts each sentence 0.22 s after its last letter, not at the end of the period: in a
continuous take the period lasts the pause and already carries the next sentence's onset (README.md,
«Lo que cambió por el camino»).

**Before using them again:** the paths at the top (`REPO` in `servir.py`, the shared voice tooling in
`pruebas/2026-11-24_solar_video/scripts/`, ffmpeg from WinGet) point to the old computer's folders, and the
scripts expect `datos/`, `video/`, `salida/` and `comprobar/` next to `scripts/`, outside git. The ElevenLabs
key is read from `ELEVENLABS_API_KEY` or `%USERPROFILE%\.elevenlabs\api_key`, never from the code.

**Not in git** (media and test data, on the old computer only, 172 MB): the recording (`.raw.webm`), the
silent and voiced videos, the final `.musica.mp4`, the voice take (`toma.mp3`, `toma.json`), the frame
sheets and screenshots, and the test server's data folder (`datos/`, with test session cookies).
