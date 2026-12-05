# -*- coding: utf-8 -*-
"""Transcribe un audio o un vídeo con ElevenLabs (speech-to-text, scribe_v1, español) para leer lo que dice de verdad
(pruebas/PAUTA_VIDEO.md §6). La clave no se escribe nunca.

    python transcribir.py <archivo .mp3|.mp4> <salida .txt>

Deja el texto y, debajo, cada palabra con su segundo.
"""

import json
import subprocess
import sys
import tempfile
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "2026-11-24_solar_video" / "scripts"))
from voz_eleven import API, BIN, key  # noqa: E402


def stt(mp3: Path) -> dict:
    b = "----" + uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"model_id\"\r\n\r\nscribe_v1\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"language_code\"\r\n\r\nspa\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\n"
            "Content-Type: audio/mpeg\r\n\r\n").encode() + mp3.read_bytes() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(API + "/speech-to-text", data=body, method="POST",
                                 headers={"xi-api-key": key(), "Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def main(src: str, out: str):
    src = Path(src)
    with tempfile.TemporaryDirectory() as tmp:
        mp3 = src
        if src.suffix.lower() != ".mp3":
            mp3 = Path(tmp) / "a.mp3"
            subprocess.run([str(BIN / "ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-vn",
                            "-ac", "1", "-b:a", "96k", str(mp3)], check=True)
        r = stt(mp3)
    words = [w for w in r.get("words", []) if w.get("type") == "word"]
    lines = [r["text"], "", *(f"{w['start']:7.2f}  {w['text']}" for w in words)]
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(r["text"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
