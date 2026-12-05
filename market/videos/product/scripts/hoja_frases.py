# -*- coding: utf-8 -*-
"""Un fotograma del vídeo final en mitad de cada frase (los segundos de ../salida/cuadre.txt), con su número y
el principio de la frase, en una hoja (../comprobar/hoja_frases.png): cada frase, sobre su escena.

    ../../../../tuisku_strategy_store/.venv/Scripts/python -X utf8 hoja_frases.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
FF = next((Path.home() / "AppData/Local/Microsoft/WinGet/Packages").glob("Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe"))
VIDEO = HERE / "edgefolio.es.musica.mp4"
rows = re.findall(r"^(\d\d) guion +[\d.]+s +suena +([\d.]+)- *([\d.]+)s +\S.*?(?:retraso|hora) +(.+)$",
                  (HERE / "salida" / "cuadre.txt").read_text(encoding="utf-8"), re.M)
W, H, COLS = 455, 256, 3
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
sheet = Image.new("RGB", (W * COLS, (H + 44) * ((len(rows) + COLS - 1) // COLS)), "white")
with tempfile.TemporaryDirectory() as tmp:
    for i, (n, a, b, text) in enumerate(rows):
        t = (float(a) + float(b)) / 2
        png = Path(tmp) / f"{n}.png"
        subprocess.run([str(FF), "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(VIDEO),
                        "-frames:v", "1", "-vf", f"scale={W}:{H}", str(png)], check=True)
        x, y = (i % COLS) * W, (i // COLS) * (H + 44)
        sheet.paste(Image.open(png), (x, y))
        d = ImageDraw.Draw(sheet)
        d.text((x + 6, y + H + 2), f"{n} · {t:.1f} s · {text[:58]}", fill="black", font=font)
        d.text((x + 6, y + H + 21), text[58:118], fill="black", font=font)
sheet.save(HERE / "comprobar" / "hoja_frases.png")
print(len(rows), "frases")
