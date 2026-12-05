# -*- coding: utf-8 -*-
"""Monta lo que deja grabar.py (docs/estandar/VIDEO.md del núcleo, §3); sale del montar.py
de pruebas/2026-11-24_md_pdf_video/scripts/ (y éste, del de Solar):

    python montar.py <usuario|admin> <commit>

Con <nombre> = edgefolio_<commit>_<usuario|admin>_escritorio, deja en ../video/:

- .mp4 y .webm       el vídeo recortado, mudo (para ponerle la voz de verdad);
- .guion.md          la tabla Tiempo · Lo que se ve · Lo que dice la voz, con su cabecera;
- .srt               los subtítulos (la misma voz, con sus tiempos);
- .voz.json          las frases para la API de voz: inicio, hueco y texto de cada una;
- .demo.mp4          con voz PROVISIONAL (la de Windows, «Microsoft Helena») y los
                     subtítulos en la imagen: para ver si cada frase cabe en su hueco.

Y copia los tres textos a market/videos/scripts/ del repo (user-guide.md, .srt y
.voz.json; admin-guide…), que es lo que va a git. Las frases provisionales y su cuadre,
en ../video/_voz_provisional/<papel>/cuadre.txt.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "video"
MARKET = Path(r"C:\Users\leci\Documents\tuisku\_wt_ciclo_edgefolio\market\videos\scripts")
FFMPEG = shutil.which("ffmpeg") or str(next(
    (Path.home() / "AppData/Local/Microsoft/WinGet/Packages").glob("Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe")))
VOICE = "Microsoft Helena Desktop"
WHO = {"usuario": ("user-guide", "Cómo se compra en Edgefolio (guía de usuario)", "docs/FLUJO_USUARIO.md",
                   "con la sesión de usuario@pruebas.test ya abierta (entrar es del núcleo: fuera de cámara) y el "
                   "PayPal de prueba (`PAYPAL_MODE=fake`: «Pagar» va directo a Gracias, sin la página de PayPal)"),
       "admin": ("admin-guide", "Cómo se administra Edgefolio (guía de administración)", "docs/FLUJO_ADMINISTRADOR.md",
                 "con la sesión de admin@pruebas.test ya abierta (`ZLECITOOL_ADMINS`, con el correo demostrado; sin "
                 "segundo factor), grabado justo después del de usuario: su compra de 73 US$ no sale en «Métricas»")}


def ts(sec: float, srt: bool = False) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}" if srt else f"{m}:{s:02}"


def ff(*args, cwd=None):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], check=True, cwd=cwd)


def speak(text: str, out: Path, rate: int = 0) -> float:
    """La frase con la voz de Windows, en un WAV; devuelve cuánto dura."""
    ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
          f"$s.SelectVoice('{VOICE}'); $s.Rate = {rate}; $s.SetOutputToWaveFile('{out}'); "
          "$s.Speak([Console]::In.ReadToEnd()); $s.Dispose()")
    # sin ventana: el escritorio es compartido (otras sesiones prueban ventanas de Windows)
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], input=text, text=True,
                   encoding="utf-8", check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


def main(role: str, commit: str):
    raw_name = f"edgefolio_{role}_escritorio"
    name = f"edgefolio_{commit}_{role}_escritorio"
    guide, title, source, how = WHO[role]
    meta = json.loads((VIDEO / f"{raw_name}.tiempos.json").read_text(encoding="utf-8"))
    lead, total = meta["lead"], meta["total"]
    lines = [dict(l, start=round(l["start"] - lead, 2), end=round(l["end"] - lead, 2)) for l in meta["lines"]]
    length = round(total - lead, 2)

    # 1. El vídeo recortado, mudo.
    raw = VIDEO / f"{raw_name}.raw.webm"
    ff("-ss", f"{lead:.2f}", "-i", str(raw), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
       "-preset", "slow", "-movflags", "+faststart", str(VIDEO / f"{name}.mp4"))
    ff("-ss", f"{lead:.2f}", "-i", str(raw), "-an", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "32",
       "-row-mt", "1", str(VIDEO / f"{name}.webm"))

    # 2. El guion, los subtítulos y las frases para la API de voz.
    head = (f"---\nlang: es\n---\n\n# Guion · {title}\n\n"
            f"**Grabado:** `{name}.mp4` · {ts(length)} · 1366 × 768 · Edgefolio, rama `claude/ciclo-036` "
            f"`{commit}` (el código de `_ztool_dev` 5fe0ef4a: la rama sólo cambia `docs/`, `market/` y comentarios), "
            f"núcleo 0.35.0, datos de prueba, {how} (2026-11-25).\n\n"
            f"Sale de `{source}`, paso a paso. El vídeo no está en git: está en "
            f"`pruebas/2026-11-24_edgefolio_video/video/` y, con su voz, irá al canal de YouTube de tuisku "
            f"([../VIDEOS.md](../VIDEOS.md)). Al lado, los subtítulos (`{guide}.srt`) y las frases para la voz "
            f"(`{guide}.voz.json`).\n\n"
            "Se lee de tú, con calma. Cada frase empieza en su tiempo y cabe hasta la siguiente.\n\n"
            "| Tiempo | Lo que se ve | Lo que dice la voz |\n|---|---|---|\n")
    rows = "".join(f"| {ts(l['start'])} | {l['sees']} | «{l['says']}» |\n" for l in lines)
    (VIDEO / f"{name}.guion.md").write_text(head + rows, encoding="utf-8")

    srt = "".join(f"{i}\n{ts(l['start'] + .15, True)} --> {ts(l['end'] - .1, True)}\n{l['says']}\n\n"
                  for i, l in enumerate(lines, 1))
    (VIDEO / f"{name}.srt").write_text(srt, encoding="utf-8")

    voz = {
        "video": f"{name}.mp4", "duration": length, "language": "es-ES",
        "how": "Una pista de audio por frase; cada una empieza en 'start' y no debe pasar de 'slot' "
               "segundos (hasta la frase siguiente). Si una pasa, se acorta el texto o se graba otra vez el "
               "vídeo con más pausa; el vídeo no se acelera.",
        "segments": [{"id": l["id"], "start": l["start"],
                      "slot": round((lines[i + 1]["start"] if i + 1 < len(lines) else length) - l["start"], 2),
                      "text": l["says"], "sees": l["sees"]} for i, l in enumerate(lines)],
    }
    (VIDEO / f"{name}.voz.json").write_text(json.dumps(voz, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 3. La demostración con la voz provisional de Windows y los subtítulos.
    tmp = VIDEO / "_voz_provisional" / role
    tmp.mkdir(parents=True, exist_ok=True)
    report, inputs, delays = [], [], []
    for n, seg in enumerate(voz["segments"]):
        wav = tmp / f"{n:02}_{seg['id']}.wav"
        dur = speak(seg["text"], wav)
        report.append(f"{seg['id']:5} empieza {seg['start']:6.2f}s  dura {dur:5.2f}s  hueco {seg['slot']:5.2f}s  "
                      + ("OK" if dur <= seg["slot"] else f"NO CABE (+{dur - seg['slot']:.2f}s)"))
        inputs += ["-i", str(wav)]
        delays.append(f"[{n + 1}:a]adelay={int(seg['start'] * 1000)}:all=1[a{n}]")
    (tmp / "cuadre.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    mix = ";".join(delays) + ";" + "".join(f"[a{n}]" for n in range(len(delays))) + \
        f"amix=inputs={len(delays)}:normalize=0,apad[voz]"
    style = "FontName=Segoe UI,FontSize=15,PrimaryColour=&H00FFFFFF,BackColour=&H99000000,BorderStyle=4,Outline=0,MarginV=22"
    ff("-i", f"{name}.mp4", *inputs, "-filter_complex",
       f"{mix};[0:v]subtitles={name}.srt:force_style='{style}'[v]",
       "-map", "[v]", "-map", "[voz]", "-t", f"{length:.2f}", "-c:v", "libx264", "-preset", "veryfast",
       "-pix_fmt", "yuv420p", "-crf", "23",
       "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{name}.demo.mp4", cwd=VIDEO)

    # 4. Los tres textos, a market/videos/scripts/ (lo que va a git).
    shutil.copyfile(VIDEO / f"{name}.guion.md", MARKET / f"{guide}.md")
    shutil.copyfile(VIDEO / f"{name}.srt", MARKET / f"{guide}.srt")
    shutil.copyfile(VIDEO / f"{name}.voz.json", MARKET / f"{guide}.voz.json")
    print("listo:", name, f"{ts(length)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
