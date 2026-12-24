# -*- coding: utf-8 -*-
"""What the necio test of 2026-12-24 found in the shop: a clumsy first-time visitor, blind, on a local copy
(``pruebas/2026-12-24_edgefolio_necio-local`` of the workspace). One test per finding, each in a real Chromium (the
core's kit) over the real catalogue. The rows are EF-18 to EF-24 of docs/ESTADO.md."""
import json
import re

import pytest
from zlecitool_core.testing import mobile

from edgefolio.settings import ROOT

UI = json.loads((ROOT / "i18n" / "ui.json").read_text(encoding="utf-8"))
TOUR_SEEN = "try { localStorage.setItem('edgefolio-tour-v1', '1'); } catch (e) {}"
PAID = "NVDA_1Day_1M00_7ade4419"


def es(key: str) -> str:
    return UI[key]["es"]


def with_cart(*ids: str) -> str:
    cart = json.dumps({"cart": list(ids)})
    return f"try {{ localStorage.setItem('edgefolio-cart-v1', JSON.stringify({cart})); }} catch (e) {{}}"


# ── EF-18 ─────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("screen", ["laptop", "phone"])
def test_a_search_shows_its_answer_first_and_the_bundles_after(real_app, chromium, screen):
    """With a word in the search box, the bundles stayed between the box and the answer: «Gratis» with «nvidia» still
    typed looked empty (its «Ninguna estrategia coincide», in pale grey, was under the cart bar), and on a phone the
    first result was two screens down, with nothing moving on Enter. While someone searches, the answer goes first; without a search, the bundles."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, screen)
        page = tab.page
        page.set_default_timeout(10000)
        try:
            page.add_init_script(TOUR_SEEN + with_cart(PAID))
            tab.goto("/")
            search, bundles = page.locator("input[data-search=lite]"), page.get_by_text(es("bundles"), exact=True)
            card = page.locator(f"#app [title='{es('openPage')}']").first
            card.wait_for(), bundles.wait_for()
            assert bundles.bounding_box()["y"] < card.bounding_box()["y"], "with no search, as in the design"

            search.fill("nvidia")
            page.get_by_text(re.compile(r"^Mostrando (\d+) de \1$")).wait_for()
            assert card.bounding_box()["y"] < bundles.bounding_box()["y"]
            search.press("Enter")                         # the phone keyboard's «Search»: the answer comes into sight
            page.wait_for_function("() => document.activeElement.tagName !== 'INPUT'")
            page.wait_for_timeout(300)
            box, bar = card.bounding_box(), page.locator("[data-sf-cart]").bounding_box()
            top = page.locator("header").first.bounding_box()
            assert top["y"] + top["height"] <= box["y"] < bar["y"] - 100, (top, box, bar)
            page.evaluate("() => window.scrollTo(0, 0)")
            page.get_by_role("tab", name="Gratis", exact=True).click()
            empty = page.locator("[data-ef-empty]")
            empty.wait_for()
            assert empty.inner_text() == es("noMatch")
            assert empty.bounding_box()["y"] < bundles.bounding_box()["y"]
            assert mobile.contrast_problems(tab, "[data-ef-empty]") == []
            if screen == "laptop":                       # in sight, clear of the cart bar, without scrolling
                box, bar = empty.bounding_box(), page.locator("[data-sf-cart]").bounding_box()
                assert box["y"] + box["height"] <= bar["y"], (box, bar)
            search.fill("")
            card.wait_for()
            assert bundles.bounding_box()["y"] < card.bounding_box()["y"]
            assert tab.problems() == []
        finally:
            tab.close()
