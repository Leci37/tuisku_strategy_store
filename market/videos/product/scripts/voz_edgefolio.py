# -*- coding: utf-8 -*-
"""Voz en español (Gabriel Blanco, ElevenLabs v4) para el vídeo de producto de Edgefolio, según
../texto_voz_es.md. Sale de pruebas/2026-11-29_mutualia_video/voz_mutualia.py (VIDEO, TEXT, OUT, NAME,
SAY y FREEZES cambiados; si ElevenLabs dice 429, espera 20 s y repite).

    python -X utf8 voz_edgefolio.py

Una toma seguida de todo el texto, cortada por frases con los tiempos de cada letra
y colocada en el segundo que marca el guion. Deja en salida/:
- toma.mp3, toma.json, NN.wav y cuadre.txt;
- edgefolio.es.mp4  el vídeo con la voz, SIN subtítulos (para YouTube);
- edgefolio.es.srt  los subtítulos, para subirlos aparte a YouTube.
"""

from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "2026-11-24_solar_video" / "scripts"))
import time  # noqa: E402
import urllib.error  # noqa: E402

from voz_eleven import BIN, call, dur, key, ts  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
VIDEO = HERE / "video" / "edgefolio_060be4ac_producto_escritorio.mp4"
OUT = HERE / "salida"
NAME = "edgefolio.es"

VOICE = "RwzBDEn5f6FIgpAjH9YN"  # Gabriel Blanco – Energetic and Engaging (la voz elegida en español)
MODEL = "eleven_v4"
# Los ajustes de Mutualia (guías y vídeos serios): estable y sin teatro.
SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True, "speed": 1.08}
# Cómo se dice (lo pide el guion); los subtítulos llevan la escritura normal.
GAP = 0.3  # pausa mínima entre dos frases (con 0,12 la transcripción juntaba «…Gratis.» y «Sin esconder…»)
TEMPO = 1.1  # ritmo pedido por el dueño: la voz va un 10 % más rápida, mismo tono
TEXT = "texto_voz_es.md"
# Pausas del vídeo (segundo del original, segundos quieto), para que la voz no se solape con la escena siguiente:
FREEZES: list[tuple[float, float]] = []


def video_filter() -> str:
    """El vídeo partido en trozos; cada trozo, salvo el último, acaba con su imagen quieta."""
    cuts = [0.0] + [at for at, _ in FREEZES]
    parts = []
    for i, a in enumerate(cuts):
        b = cuts[i + 1] if i + 1 < len(cuts) else None
        trim = f"trim=start={a}:end={b}" if b is not None else f"trim=start={a}"
        pad = f",tpad=stop_mode=clone:stop_duration={FREEZES[i][1]}" if b is not None else ""
        parts.append(f"[0:v]{trim},setpts=PTS-STARTPTS{pad}[p{i}]")
    return ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(cuts))) + \
        f"concat=n={len(cuts)}:v=1:a=0[v]"


# Cómo se dice (lo pide el guion); los subtítulos llevan la escritura normal.
SAY = [(r"\bIA\b", "inteligencia artificial"), (r"\bPine Script\b", "Páin Script"), (r"\bPython\b", "Páiton"),
       (r"\bJavaScript\b", "Yavascript"), (r"\bMarkdown\b", "Markdáun"), (r"de la A a la D", "de la a a la de")]


def lines() -> list[dict]:
    rows = re.findall(r"^\| ([\d,]+) – ([\d,]+) \| (.+?) \|(?: .*? \|)?$",
                      (HERE / TEXT).read_text(encoding="utf-8"), re.M)
    out = []
    for a, b, text in rows:
        said = text
        for pat, rep in SAY:
            said = re.sub(pat, rep, said)
        out.append({"start": float(a.replace(",", ".")), "end": float(b.replace(",", ".")), "text": text, "say": said})
    return out


def main():
    OUT.mkdir(exist_ok=True)
    segs = lines()
    # En cada pausa (segundo del vídeo original, duración) el vídeo se queda quieto: lo de después se retrasa.
    for s in segs:
        s["start"] += sum(d for at, d in FREEZES if s["start"] >= at)
        s["end"] += sum(d for at, d in FREEZES if s["end"] > at)
    full = " ".join(s["say"] for s in segs)
    mp3, meta = OUT / "toma.mp3", OUT / "toma.json"
    if not mp3.exists():
        for attempt in range(6):
            try:
                r = json.loads(call(f"/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192", key(),
                                    {"text": full, "model_id": MODEL, "voice_settings": SETTINGS}))
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 5:
                    raise
                print("ElevenLabs dice 429: espero 20 s y repito", flush=True)
                time.sleep(20)
        mp3.write_bytes(base64.b64decode(r["audio_base64"]))
        meta.write_text(json.dumps({"settings": SETTINGS, "alignment": r["alignment"]}, ensure_ascii=False),
                        encoding="utf-8")
    al = json.loads(meta.read_text(encoding="utf-8"))["alignment"]
    t0s, t1s = al["character_start_times_seconds"], al["character_end_times_seconds"]
    assert "".join(al["characters"]) == full, "los tiempos no casan con el texto"

    length = float(subprocess.run([str(BIN / "ffprobe"), "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(VIDEO)], capture_output=True, text=True).stdout) \
        + sum(d for _, d in FREEZES)
    report = [f"Gabriel Blanco · {MODEL} · {SETTINGS} · toma {dur(mp3):.2f}s · vídeo {length:.2f}s · "
              f"audio x{TEMPO}"]
    inputs, delays, pos, free = [], [], 0, 0.0
    for n, s in enumerate(segs):
        a, b = pos, pos + len(s["say"]) - 1
        pos = b + 2
        # El corte, 0,22 s después de la última letra (no del punto: en la toma seguida el punto dura la pausa
        # y su final ya trae el arranque de la frase siguiente: se colaba medio «Listo» tras «correo»), y
        # siempre 0,1 s antes de la frase siguiente.
        last = max(i for i in range(a, b + 1) if al["characters"][i].isalnum())
        start, end = max(0.0, t0s[a] - 0.06), t1s[last] + 0.22
        if n + 1 < len(segs):
            end = min(end, t0s[pos] - 0.10)
        piece = OUT / f"{n:02}.wav"
        t = (end - start) / TEMPO
        subprocess.run([str(BIN / "ffmpeg"), "-hide_banner", "-loglevel", "error", "-y",
                        "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(mp3), "-af",
                        f"atempo={TEMPO},afade=t=out:st={t - 0.04:.3f}:d=0.04", str(piece)], check=True)
        # Empieza en su segundo del guion o, si la anterior aún no ha acabado, justo después.
        at = max(s["start"], free)
        free = at + t + GAP
        s["at"], s["voice_end"] = at, at + t
        report.append(f"{n:02} guion {s['start']:5.1f}s  suena {at:5.2f}-{at + t:5.2f}s  "
                      + (f"con {at - s['start']:.2f}s de retraso" if at > s["start"] + .01 else "a su hora")
                      + f"  {s['text']}")
        inputs += ["-i", str(piece)]
        delays.append(f"[{n + 1}:a]adelay={int(at * 1000)}:all=1[a{n}]")
    report.append(f"la voz acaba en {free - GAP:.2f}s de {length:.2f}s: " + ("CABE" if free - GAP <= length else "NO CABE"))
    (OUT / "cuadre.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))

    srt = "".join(f"{i}\n{ts(s['at'] + .05)} --> "
                  f"{ts(min(segs[i]['at'] - .05 if i < len(segs) else length, max(s['voice_end'] + .4, s['end'])))}\n"
                  f"{s['text']}\n\n" for i, s in enumerate(segs, 1))
    (OUT / f"{NAME}.srt").write_text(srt, encoding="utf-8")
    mix = ";".join(delays) + ";" + "".join(f"[a{n}]" for n in range(len(delays))) + \
        f"amix=inputs={len(delays)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad[voz]"
    subprocess.run([str(BIN / "ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", "-i", str(VIDEO), *inputs,
                    "-filter_complex",
                    video_filter() + f";{mix}",
                    "-map", "[v]", "-map", "[voz]", "-t", f"{length:.2f}",
                    "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    str(OUT / f"{NAME}.mp4")], check=True)
    print("listo:", OUT / f"{NAME}.mp4")


if __name__ == "__main__":
    main()
