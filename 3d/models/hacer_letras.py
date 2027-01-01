"""Writes ``_letras.js``: the letters of the shop (Ubuntu 700) as outlines, so that no model waits for a font.

    python 3d/models/hacer_letras.py <Ubuntu-700-latin.woff2>

The font is the one the web already serves (Ubuntu Font Licence, which allows it). Needs fonttools and brotli.
"""
import json, pathlib, sys

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

CHARS = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚÜabcdefghijklmnñopqrstuvwxyzáéíóúü0123456789.,:;·-+=/<>?¿!¡#{}()_%&"


class Path(BasePen):
    def __init__(self, glyphs, k):
        super().__init__(glyphs); self.k, self.d = k, []

    def n(self, *pts):
        return " ".join(f"{round(x * self.k)} {round(-y * self.k)}" for x, y in pts)

    def _moveTo(self, p): self.d.append("M" + self.n(p))
    def _lineTo(self, p): self.d.append("L" + self.n(p))
    def _curveToOne(self, a, b, c): self.d.append("C" + self.n(a, b, c))
    def _qCurveToOne(self, a, b): self.d.append("Q" + self.n(a, b))
    def _closePath(self): self.d.append("Z")


font = TTFont(sys.argv[1])
glyphs, cmap, k, out = font.getGlyphSet(), font.getBestCmap(), 1000 / font["head"].unitsPerEm, {}
for c in CHARS:
    if ord(c) not in cmap:
        print("not in the font:", c); continue
    g = glyphs[cmap[ord(c)]]; pen = Path(glyphs, k); g.draw(pen)
    out[c] = [round(g.width * k), "".join(pen.d)]
here = pathlib.Path(__file__).resolve().parent / "_letras.js"
here.write_text("/* The letters of the shop (Ubuntu 700) as outlines: {letter: [width, path]}, 1000 to the em. Written by hacer_letras.py. */\n"
                "(function () { if (window.m3d) window.m3d.letras = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "; })();\n", encoding="utf-8")
print(here, here.stat().st_size // 1024, "KB,", len(out), "letters")
