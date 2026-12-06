# -*- coding: utf-8 -*-
"""Edgefolio's own brand (the owner, 6-12-2026; docs/MARCA.md): a lowercase «e» with two candles and the
tuisku wind, inside the tuisku blob, with «Edgefolio» in the bar, in the footer, on «Entrar», as the favicon
and in the share image, with no tuisku in view. The core draws it (0.36: "wordmark", "mark", "favicon",
"favicon_ico" and "og_image" in tool.json; a company tool's "brand" in tool.bag.json); and, since core 0.37
(the owner: "the new logos have to appear everywhere"), the phone icon and the installed app's and phone
notices' icons ("touch_icon", "icon_192", "icon_512", "icon_maskable"), the drawing on top of the core's mails
and beside the shop's name in every tool's admin panel. This checks that both tool cards ask for it, that the
kit in static/ is complete and comes from one drawing, and that it shows."""

import base64
import importlib.util
import io
import json
import re

from flask import render_template_string, url_for
from PIL import Image, ImageChops, ImageStat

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
#: Core 0.37, a public tool with its mark: the phone icon, and the installed app's and phone notices' icons (all
#: three or none). tool.json only: the bag card is a company tool, its phone icon goes in its "brand".
ICONS = {"touch_icon": "brand/apple-touch-icon.png", "icon_192": "brand/mark-192.png",
         "icon_512": "brand/mark-512.png", "icon_maskable": "brand/maskable-512.png"}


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
        return {key: url_for("static", filename=name) for key, name in {**KIT, **ICONS}.items()}


def test_the_tool_card_asks_for_edgefolios_mark_and_its_files_are_there():
    raw = _card()
    assert raw["wordmark"] == ["Edge", "folio"]
    assert {key: raw[key] for key in KIT} == KIT
    assert {key: raw[key] for key in ICONS} == ICONS
    ficha = load_ficha(ROOT)
    assert {key: getattr(ficha, key) for key in ICONS} == ICONS
    for name in (*KIT.values(), *ICONS.values()):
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
    # The phone icon (core 0.37): a phone that adds the page to its home screen shows ours, not tuisku's.
    assert f'<link rel="apple-touch-icon" href="{urls["touch_icon"]}">' in head
    assert "/zt/static/brand/" not in head      # where tuisku's icons live


def test_entrar_carries_the_mark_too(app, client):
    with app.test_request_context():
        login = url_for("zlecitool_accounts.login")
    html = client.get(login).get_data(as_text=True)
    brand = _between(html, '<div class="auth-brand', "</div>")
    assert "auth-brand-own" in brand and f'src="{_urls(app)["mark"]}"' in brand
    assert _text(brand) == "Edgefolio" and "tuisku" not in brand.lower()
    assert f'<link rel="apple-touch-icon" href="{_urls(app)["touch_icon"]}">' in html.split("</head>", 1)[0]


def test_the_cores_mails_carry_the_mark_on_top(app, client, monkeypatch):
    """Core 0.37: its HTML mails (here the sign-in link) carry the shop's drawing, attached inline
    (``cid:zt-mark``: it shows without «load images»), and «Edgefolio» beside it. The shop's own mails (receipt,
    free strategy, alerts, email proof) are plain text, with the name in words."""
    monkeypatch.setenv("ZLECITOOL_PUBLIC_URL", "https://shop.example")
    with app.test_request_context():
        ask = url_for("zlecitool_accounts.link_request")
    assert client.post(ask, data={"email": "someone@example.com"}).status_code in (200, 302)
    message = testing.mail_outbox()[-1]
    html = message.get_body(("html",)).get_content()
    assert '<img src="cid:zt-mark"' in html
    top = _text(html[html.index('<img src="cid:zt-mark"'):].split("</table>", 1)[0])
    assert top.startswith("Edgefolio") and "tuisku" not in top.split(" ", 1)[0].lower(), top[:80]
    marks = [part for part in message.walk() if part.get("Content-ID") == "<zt-mark>"]
    assert len(marks) == 1 and marks[0].get_content_type() == "image/png"
    assert marks[0].get_payload(decode=True) == (STATIC / MARK).read_bytes()


def test_every_admin_panel_paints_the_shops_drawing_beside_its_name(app):
    """Core 0.37: at start-up the shop records its drawing (``core_tool.icon``) and every tool's admin panel and
    statistics paint it with ``zt_tool_icon(slug)``; a tool without one gets tuisku's blob."""
    with app.test_request_context():
        ours = str(render_template_string("{{ zt_tool_icon('edgefolio') }}"))
        other = str(render_template_string("{{ zt_tool_icon('no-such-tool') }}"))
    src = re.search(r'src="data:image/png;base64,([^"]+)"', ours)
    assert src and 'class="zt-tool-icon"' in ours, ours[:120]
    with Image.open(io.BytesIO(base64.b64decode(src.group(1)))) as icon, Image.open(STATIC / MARK) as mark:
        assert icon.size == (64, 64)
        # The same drawing (up to resampling): every pixel of ours against the mark at 64 px.
        diff = ImageChops.difference(icon.convert("RGBA"), mark.convert("RGBA").resize((64, 64), Image.LANCZOS))
        assert max(ImageStat.Stat(diff).mean) < 3
    assert "data:" not in other and "tuisku" in other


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
