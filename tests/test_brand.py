# -*- coding: utf-8 -*-
"""Edgefolio's own brand (the owner, 6-12-2026; docs/MARCA.md): a lowercase «e» with two candles and the
tuisku wind, inside the tuisku blob, with «Edgefolio» in the bar, in the footer, on «Entrar», as the favicon
and in the share image, with no tuisku in view. The core draws it (0.36: "wordmark", "mark", "favicon",
"favicon_ico" and "og_image" in tool.json; a company tool's "brand" in tool.bag.json); this checks that both
tool cards ask for it, that the kit in static/ is complete and comes from one drawing, and that it shows."""

import importlib.util
import io
import json
import re

from flask import url_for
from PIL import Image

from zlecitool_core import load_ficha, testing

from edgefolio.settings import BAG_FICHA, ROOT, STATIC

MARK = "brand/mark-128.png"
#: What static/brand/ serves, with its size in px (all square but the share image).
SERVED = {
    "mark-128.png": (128, 128), "mark-192.png": (192, 192), "mark-512.png": (512, 512),
    "favicon-32.png": (32, 32), "apple-touch-icon.png": (180, 180), "maskable-512.png": (512, 512),
    "og.png": (1200, 630),
}
#: What both tool cards name, each file in static/.
KIT = {"mark": MARK, "favicon": "brand/favicon-32.png", "favicon_ico": "brand/favicon.ico",
       "og_image": "brand/og.png"}


def _card(path=ROOT / "tool.json"):
    return json.loads(path.read_text(encoding="utf-8"))


def _between(html, start, end):
    """The piece of ``html`` from the first ``start`` to the next ``end``."""
    begin = html.index(start)
    return html[begin:html.index(end, begin)]


def _text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def _urls(app):
    with app.test_request_context():
        return {key: url_for("static", filename=name) for key, name in KIT.items()}


def test_the_tool_card_asks_for_edgefolios_mark_and_its_files_are_there():
    raw = _card()
    assert raw["wordmark"] == ["Edge", "folio"]
    assert {key: raw[key] for key in KIT} == KIT
    for name in KIT.values():
        assert (STATIC / name).stat().st_size > 0, name


def test_the_bag_card_carries_the_same_kit():
    """Bag mode (tool.bag.json) is a company tool: its "brand" names the kit's files, the phone icon too; no
    icon_* (they need "app")."""
    brand = _card(BAG_FICHA)["brand"]
    assert {key: brand[key] for key in KIT} == KIT
    assert brand["touch_icon"] == "brand/apple-touch-icon.png"
    assert not [key for key in brand if key.startswith("icon_")]
    ficha = load_ficha(BAG_FICHA).brand
    assert (ficha.mark, ficha.favicon, ficha.favicon_ico, ficha.og_image, ficha.touch_icon) == (
        MARK, KIT["favicon"], KIT["favicon_ico"], KIT["og_image"], "brand/apple-touch-icon.png")
    assert (STATIC / ficha.touch_icon).stat().st_size > 0


def test_the_kit_is_complete_and_comes_from_the_owners_drawing():
    """Every served file at its size; the icons a phone puts on a coloured background, opaque; the .ico with
    its three sizes; and the SVG favicon (the one the server's panel shows) is the small drawing, the same as
    in brand/."""
    spec = importlib.util.spec_from_file_location("edgefolio_brand_kit", ROOT / "brand" / "generar.py")
    generar = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generar)
    assert generar.WORD == tuple(_card()["wordmark"])
    assert set(generar.WEB_FILES) == set(SERVED) | {"favicon.ico"}
    for name, size in SERVED.items():
        with Image.open(STATIC / "brand" / name) as image:
            assert image.size == size, name
            if name in ("apple-touch-icon.png", "maskable-512.png", "og.png"):
                assert image.mode == "RGB", name
            else:
                assert image.mode == "RGBA" and image.getpixel((0, 0))[3] == 0, name
    with Image.open(STATIC / "brand" / "favicon.ico") as ico:
        assert sorted(ico.info["sizes"]) == [(16, 16), (32, 32), (48, 48)]
    small = (ROOT / "brand" / "edgefolio-mark-small.svg").read_bytes()
    assert (STATIC / "favicon.svg").read_bytes() == small
    for svg in ("edgefolio-mark.svg", "edgefolio-mark-small.svg"):
        text = (ROOT / "brand" / svg).read_text(encoding="utf-8")
        assert 'viewBox="0 0 512 512"' in text and "#47F9E5" in text and "#0950E3" in text, svg


def test_the_bar_and_the_footer_show_the_mark_and_edgefolio_without_tuisku(app, client):
    html = client.get("/").get_data(as_text=True)
    urls = _urls(app)
    bar = _between(html, '<a class="app-brand', "</a>")
    assert "app-brand-own" in bar and f'src="{urls["mark"]}"' in bar
    assert _text(_between(bar, '<span class="app-brand-word"', '<span class="app-brand-sep"')) == "Edgefolio"
    footer = _between(html, '<div class="app-footer-brand', "</footer>")
    assert "app-footer-brand-own" in footer and f'src="{urls["mark"]}"' in footer
    assert _text(_between(footer, '<a class="app-footer-word"', "</a>")) == "Edgefolio"
    for piece in (bar, footer):
        assert "tuisku" not in piece.lower()
    head = html.split("</head>", 1)[0]
    assert f'<link rel="icon" type="image/png" sizes="32x32" href="{urls["favicon"]}">' in head
    assert re.search(r'<meta property="og:image" content="[^"]*/static/brand/og\.png"', head)


def test_entrar_carries_the_mark_too(app, client):
    with app.test_request_context():
        login = url_for("zlecitool_accounts.login")
    html = client.get(login).get_data(as_text=True)
    brand = _between(html, '<div class="auth-brand', "</div>")
    assert "auth-brand-own" in brand and f'src="{_urls(app)["mark"]}"' in brand
    assert _text(brand) == "Edgefolio" and "tuisku" not in brand.lower()


def test_the_mark_and_the_favicons_are_served(app, client):
    urls = _urls(app)
    for key, mimetype in (("mark", "image/png"), ("favicon", "image/png"), ("og_image", "image/png")):
        response = client.get(urls[key])
        assert response.status_code == 200 and response.mimetype == mimetype, key
    ico = client.get("/favicon.ico")
    assert ico.status_code == 200 and ico.get_data() == (STATIC / KIT["favicon_ico"]).read_bytes()
    with Image.open(io.BytesIO(ico.get_data())) as image:
        assert image.format == "ICO"
    svg = client.get("/static/favicon.svg")
    assert svg.status_code == 200 and svg.mimetype == "image/svg+xml"


def test_in_bag_mode_the_pages_carry_the_same_mark(bag_app):
    urls = _urls(bag_app)
    html = testing.signed_in_client(bag_app).get("/").get_data(as_text=True)
    bar = _between(html, '<a class="app-brand', "</a>")
    assert f'src="{urls["mark"]}"' in bar and _text(bar) == "Edgefolio"
    head = html.split("</head>", 1)[0]
    assert f'href="{urls["favicon"]}"' in head
    assert '<link rel="apple-touch-icon" href="/static/brand/apple-touch-icon.png">' in head
    assert re.search(r'<meta property="og:image" content="[^"]*/static/brand/og\.png"', head)
    login = bag_app.test_client().get("/login").get_data(as_text=True)
    assert f'src="{urls["mark"]}"' in _between(login, '<div class="auth-brand', "</div>")
    assert bag_app.test_client().get("/favicon.ico").get_data() == (STATIC / KIT["favicon_ico"]).read_bytes()
