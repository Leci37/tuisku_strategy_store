# -*- coding: utf-8 -*-
"""Edgefolio's brand kit: every size, from one drawing.

    pip install fonttools brotli        # on top of Pillow and Playwright (requirements-dev.txt)
    python brand/generar.py

The master is ``brand/edgefolio-mark.svg`` (512 × 512): a lowercase «e» with two candles (one white,
one yellow) and the tuisku wind, inside the tuisku blob, with the family gradient (#47f9e5 → #0950e3).
The owner chose it on 6-12-2026. ``brand/edgefolio-mark-small.svg`` is the same drawing for 16, 24
and 32 px (thicker lines, one candle): those sizes and the three inside ``favicon.ico`` come from it.
In ``brand/``:

- ``edgefolio-mark-{16…1024}.png``: the mark alone, transparent;
- ``edgefolio-logo.svg`` and ``edgefolio-logo-white.svg``: the mark with «Edgefolio» beside it
  («folio» in --pri), the letters as outlines (Ubuntu 700, the core's): no need to have the font;
- ``edgefolio-logo-{48,96,192,384}.png`` and ``edgefolio-logo-white-*.png``: the whole logo (height in px);
- ``favicon.ico`` (16, 32 and 48 px), ``favicon-32.png``, ``apple-touch-icon.png`` (180 px on
  white), ``edgefolio-app-maskable-512.png`` (the mark inside the 80 % circle, on white) and
  ``og.png`` (1200 × 630, for sharing).

And in ``static/``, what the web serves: ``favicon.svg`` (the small drawing, which the server's
panel picks up) and, in ``static/brand/``, ``mark-128.png`` (``"mark"`` in the tool card),
``favicon-32.png`` and ``favicon.ico`` (``"favicon"`` and ``"favicon_ico"``), ``og.png``
(``"og_image"``), and the icons of the phone and the installed app: ``apple-touch-icon.png``,
``mark-192.png``, ``mark-512.png`` and ``maskable-512.png``. The bag mode's card
(``tool.bag.json``, a company tool) names the same files in its ``"brand"``.

If the logo changes, change the master (and the small one) and run this again: no size is retouched
by hand. The guidelines (what is allowed and what is not) are in ``docs/MARCA.md``.
"""

import io
import re
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SLUG = "edgefolio"
MASTER = HERE / f"{SLUG}-mark.svg"
#: The drawing for 16, 24 and 32 px, and for the favicon.
SMALL = HERE / f"{SLUG}-mark-small.svg"
#: The word beside the mark: each part with its colour, as the bar shows it ("wordmark" in tool.json:
#: the second part in --pri).
WORD = ("Edge", "folio")
INK, PRI = "#16263a", "#0950e3"            # on light: the core's text colour and --pri (static/css/theme.css)
INK_DARK, PRI_DARK = "#ffffff", "#86a8ff"  # in the white version, for dark backgrounds (the core's dark --pri)

#: What the web serves: its name in static/brand/ and the kit file it comes from.
WEB = HERE.parent / "static" / "brand"
WEB_FILES = {
    "mark-128.png": f"{SLUG}-mark-128.png",
    "mark-192.png": f"{SLUG}-mark-192.png",
    "mark-512.png": f"{SLUG}-mark-512.png",
    "favicon-32.png": "favicon-32.png",
    "favicon.ico": "favicon.ico",
    "apple-touch-icon.png": "apple-touch-icon.png",
    "maskable-512.png": f"{SLUG}-app-maskable-512.png",
    "og.png": "og.png",
}
#: And the small drawing as the site's SVG favicon (the server's panel shows it).
FAVICON_SVG = HERE.parent / "static" / "favicon.svg"

MARK_SIZES = (16, 24, 32, 48, 64, 96, 128, 192, 256, 512, 1024)
SMALL_UP_TO = 32
ICO_SIZES = (16, 32, 48)
LOGO_HEIGHTS = (48, 96, 192, 384)
#: The whole logo in units: the mark, 100 × 100; the gap between the mark and the letters, and their
#: size, as in the bar (32 px of mark, 10 of gap and 21 of letters, to scale).
MARK_BOX, GAP, FONT_SIZE, TRACKING = 100.0, 24.0, 64.0, -0.024
#: How much bigger small sizes are painted before scaling down (smoother at 16 and 32 px).
SUPERSAMPLE = 4
#: The share image: its size, the logo's height and the margin it keeps at the sides.
OG_SIZE, OG_LOGO_HEIGHT, OG_MARGIN = (1200, 630), 150, 90


def _font_path() -> Path:
    """The installed core's Ubuntu 700 (the same one the web serves): read, not copied."""
    import zlecitool_core

    return Path(zlecitool_core.__file__).resolve().parent / "ui" / "static" / "fonts" / "Ubuntu-700-latin.woff2"


def _kerning(font) -> dict:
    """The font's kerning pairs (GPOS, format 1), the ones the browser applies."""
    pairs = {}
    if "GPOS" not in font:
        return pairs
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        for sub in lookup.SubTable:
            if getattr(sub, "Format", None) != 1:
                continue
            for first, pairset in zip(sub.Coverage.glyphs, sub.PairSet):
                for record in pairset.PairValueRecord:
                    value = getattr(record.Value1, "XAdvance", 0) if record.Value1 else 0
                    if value:
                        pairs.setdefault((first, record.SecondGlyph), value)
    return pairs


def _text_paths(parts, font_size, x0, baseline):
    """Each part of ``parts`` (text, colour) as a ``<path>`` with its letters' outlines.
    Returns the SVG and the total width."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont

    font = TTFont(_font_path())
    cmap, glyphs, hmtx = font.getBestCmap(), font.getGlyphSet(), font["hmtx"]
    scale = font_size / font["head"].unitsPerEm
    kern = _kerning(font)
    x, out, previous = x0, [], None
    for text, color in parts:
        pen = SVGPathPen(glyphs)
        for char in text:
            name = cmap[ord(char)]
            if previous is not None:
                x += kern.get((previous, name), 0) * scale
            glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
            x += hmtx[name][0] * scale + TRACKING * font_size
            previous = name
        out.append(f'<path fill="{color}" d="{pen.getCommands()}"/>')
    return "".join(out), x - x0 - TRACKING * font_size


def _inner(path: Path) -> str:
    """A drawing without its <svg>: to put it inside another one."""
    svg = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    return svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")].strip()


def gradient() -> tuple:
    """The two ends of the master's gradient (its first and last stop)."""
    stops = re.findall(r'stop-color="(#[0-9A-Fa-f]{6})"', MASTER.read_text(encoding="utf-8"))
    return stops[0], stops[-1]


def logo_svg(ink: str, pri: str) -> str:
    """The mark with the word beside it, the letters as outlines."""
    from fontTools.ttLib import TTFont

    cap = TTFont(_font_path())["OS/2"].sCapHeight / 1000 * FONT_SIZE
    baseline = MARK_BOX / 2 + cap / 2
    colors = (ink, pri) if len(WORD) == 2 else (ink,)
    letters, width = _text_paths(tuple(zip(WORD, colors)), FONT_SIZE, MARK_BOX + GAP, baseline)
    total = MARK_BOX + GAP + width
    label = "".join(WORD)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total:.1f} {MARK_BOX:.0f}" role="img" '
            f'aria-label="{label}">\n  <svg x="0" y="0" width="{MARK_BOX:.0f}" height="{MARK_BOX:.0f}" '
            f'viewBox="0 0 512 512">{_inner(MASTER)}</svg>\n  {letters}\n</svg>\n')


def _ratio(svg: str) -> float:
    """Width over height of an SVG from this kit."""
    width, height = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()
    return float(width) / float(height)


def _render(page, svg: str, width: int, height: int, background: str = "transparent") -> Image.Image:
    """The SVG painted by Chromium at ``width`` × ``height`` (with a background or transparent)."""
    sized = svg.replace("<svg ", f'<svg width="{width}" height="{height}" ', 1)
    html = (f'<html><body style="margin:0;background:{background}">'
            f'<div id="x" style="width:{width}px;height:{height}px;line-height:0">{sized}</div></body></html>')
    page.set_viewport_size({"width": max(width, 16), "height": max(height, 16)})
    page.set_content(html)
    data = page.locator("#x").screenshot(omit_background=background == "transparent")
    return Image.open(io.BytesIO(data)).convert("RGBA")


def _render_sharp(page, svg: str, width: int, height: int) -> Image.Image:
    big = _render(page, svg, width * SUPERSAMPLE, height * SUPERSAMPLE)
    return big.resize((width, height), Image.LANCZOS)


def _on(color: str, image: Image.Image, size, at) -> Image.Image:
    canvas = Image.new("RGBA", size, color)
    canvas.alpha_composite(image, at)
    return canvas


def _og(page, logo: str) -> Image.Image:
    """1200 × 630: the logo in the middle, on white with a light wash of the drawing's gradient."""
    width, height = OG_SIZE
    logo_height = min(OG_LOGO_HEIGHT, int((width - 2 * OG_MARGIN) / _ratio(logo)))
    image = _render(page, logo, round(logo_height * _ratio(logo)), logo_height)
    start, end = gradient()
    wash = _render(page, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><defs>'
                         f'<linearGradient id="w" x1="0" y1="1" x2="1" y2="0"><stop offset="0" '
                         f'stop-color="{start}" stop-opacity=".12"/><stop offset="1" stop-color="{end}" '
                         f'stop-opacity=".12"/></linearGradient></defs><rect width="{width}" height="{height}" '
                         f'fill="url(#w)"/></svg>', width, height)
    og = Image.new("RGBA", OG_SIZE, "#ffffff")
    og.alpha_composite(wash)
    og.alpha_composite(image, ((width - image.width) // 2, (height - image.height) // 2))
    return og.convert("RGB")


def main() -> None:
    from playwright.sync_api import sync_playwright

    mark, small = MASTER.read_text(encoding="utf-8"), SMALL.read_text(encoding="utf-8")
    logos = {f"{SLUG}-logo.svg": logo_svg(INK, PRI), f"{SLUG}-logo-white.svg": logo_svg(INK_DARK, PRI_DARK)}
    for name, svg in logos.items():
        (HERE / name).write_text(svg, encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        marks = {}
        for size in MARK_SIZES:
            drawing = small if size <= SMALL_UP_TO else mark
            marks[size] = _render_sharp(page, drawing, size, size) if size <= 256 else _render(page, drawing, size, size)
            marks[size].save(HERE / f"{SLUG}-mark-{size}.png", optimize=True)
        for name, svg in logos.items():
            for height in LOGO_HEIGHTS:
                width = round(height * _ratio(svg))
                image = _render_sharp(page, svg, width, height) if height <= 96 else _render(page, svg, width, height)
                image.save(HERE / f"{name[:-4]}-{height}.png", optimize=True)
        icons = {size: _render_sharp(page, small, size, size) for size in ICO_SIZES}
        icons[32].save(HERE / "favicon-32.png", optimize=True)
        icons[48].save(HERE / "favicon.ico", sizes=[(size, size) for size in ICO_SIZES],
                       append_images=[icons[16], icons[32]])
        touch = _render_sharp(page, mark, 148, 148)
        _on("#ffffff", touch, (180, 180), (16, 16)).convert("RGB").save(HERE / "apple-touch-icon.png", optimize=True)
        inner = _render(page, mark, 330, 330)
        _on("#ffffff", inner, (512, 512), (91, 91)).convert("RGB").save(
            HERE / f"{SLUG}-app-maskable-512.png", optimize=True)
        _og(page, logos[f"{SLUG}-logo.svg"]).save(HERE / "og.png", optimize=True)
        browser.close()
    WEB.mkdir(parents=True, exist_ok=True)
    for name, source in WEB_FILES.items():
        shutil.copyfile(HERE / source, WEB / name)
    shutil.copyfile(SMALL, FAVICON_SVG)


if __name__ == "__main__":
    main()
