"""Escribe INFORME.md a partir de resultados/<sección>.json y de informe_texto.py.

Cada recorrido (s02_…, s03_…) deja sus pasos en resultados/<slug>.json con su marca, lo que salió y su
captura; los textos de cada sección, el resumen y el cierre están en informe_texto.py.

Uso: python informe.py
"""
from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path

from PIL import Image

import informe_texto as T

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "capturas"
RESULTS = ROOT / "resultados"


def width_for(file):
    """El ancho de la imagen en la página: que quepa entera en una hoja A4."""
    try:
        with Image.open(SHOTS / file) as im:
            w, h = im.size
    except Exception:  # noqa: BLE001
        return 80
    ratio = h / w
    if ratio <= 1.25:
        return 80 if w >= 700 else 45
    return max(18, min(45, int(80 * 1.25 / ratio)))


def clean(text):
    text = re.sub(r"\s+", " ", str(text or "")).replace("×»", "»").strip()
    # Una etiqueta HTML citada, siempre como código (en md_pdf, un `<script>` suelto se come el resto).
    return re.sub(r"(?<!`)(<[A-Za-z/][^<>`]{0,40}>)(?!`)", lambda m: "`" + m.group(1) + "`", text)


def steps_of(slug):
    path = RESULTS / f"{slug}.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def counts(steps):
    out = {"✅": 0, "🟡": 0, "❌": 0}
    for s in steps:
        out[s["mark"]] = out.get(s["mark"], 0) + 1
    return out


def main():
    lines = [T.INTRO.strip(), ""]
    data = [(slug, title, intro, steps_of(slug)) for slug, title, intro in T.SECTIONS]
    lines += ["## Resumen por sección", "", "| Sección | Pasos | ✅ | 🟡 | ❌ |", "|---|---:|---:|---:|---:|"]
    total = {"✅": 0, "🟡": 0, "❌": 0}
    for slug, title, intro, steps in data:
        if not steps:
            continue
        c = counts(steps)
        for k in total:
            total[k] += c.get(k, 0)
        lines.append(f"| {title} | {len(steps)} | {c['✅']} | {c['🟡']} | {c['❌']} |")
    lines.append(f"| **Total** | **{sum(total.values())}** | **{total['✅']}** | **{total['🟡']}** | **{total['❌']}** |")
    lines += ["", T.AFTER_SUMMARY.strip(), ""]
    for slug, title, intro, steps in data:
        if not steps:
            continue
        lines += [f"## {title}", "", intro.strip(), ""]
        for step in steps:
            lines.append(f"### {clean(step['title'])} — {step['mark']}")
            lines.append("")
            lines.append(f"- **Qué se hace:** {clean(step['did'])}")
            lines.append(f"- **Qué sale:** {clean(step['got'])}")
            if step.get("note"):
                lines.append(f"- **Nota:** {clean(step['note'])}")
            lines.append("")
            if step.get("block"):
                wrapped = []
                for raw in step["block"].rstrip().splitlines():
                    wrapped += textwrap.wrap(raw, width=105, subsequent_indent="    ", break_on_hyphens=False) or [""]
                lines += ["```", *wrapped, "```", ""]
            if step.get("shot"):
                lines.append(f"![{clean(step['title'])}](capturas/{step['shot']}){{width={width_for(step['shot'])}%}}")
                lines.append("")
    lines.append(T.CLOSING.strip())
    lines.append("")
    (ROOT / "INFORME.md").write_text("\n".join(lines), encoding="utf-8")
    print("INFORME.md:", sum(len(s) for *_, s in data), "pasos")


if __name__ == "__main__":
    main()
