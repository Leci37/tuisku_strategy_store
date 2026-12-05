# -*- coding: utf-8 -*-
"""Escribe ../texto_voz_es.md con los segundos de la última grabación (../video/edgefolio_producto.tiempos.json):
la cabecera y el pie se quedan; la tabla y la duración del título se rehacen.

    python -X utf8 guion.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
md = (HERE / "texto_voz_es.md").read_text(encoding="utf-8")
head, rest = md.split("| Segundos |", 1)
tail = rest[rest.index("\nPronunciación"):]
m = json.loads((HERE / "video" / "edgefolio_producto.tiempos.json").read_text(encoding="utf-8"))
lead, total, lines = m["lead"], m["total"], m["lines"]


def f(x):
    return f"{x:.1f}".replace(".", ",")


rows = []
for i, line in enumerate(lines):
    a = line["start"] - lead
    b = (lines[i + 1]["start"] if i + 1 < len(lines) else total) - lead
    rows.append(f"| {f(a)} – {f(b)} | {line['says']} | {line['sees']} |")
head = re.sub(r"vídeo de producto \([\d,]+ s\)", f"vídeo de producto ({f(total - lead)} s)", head)
table = "| Segundos | Lo que se dice | Lo que se ve |\n|---|---|---|\n" + "\n".join(rows) + "\n"
(HERE / "texto_voz_es.md").write_text(head + table + tail, encoding="utf-8")
print(f"{len(rows)} frases, {f(total - lead)} s")
