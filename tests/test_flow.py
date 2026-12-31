# -*- coding: utf-8 -*-
"""The main road of docs/FLUJO_USUARIO.md, end to end, by clicks in a real Chromium (the core's kit) over the real
catalogue: someone with an account and no wish to pay finds a strategy, looks at its backtest and at how it decides,
and takes a free one home; another day, takes it again (screens 1, 3, 4, 6 and 8). The paid road is
tests/test_walkthrough.py's."""
import json
import re

import pytest
from zlecitool_core.testing import mobile

from edgefolio.settings import ROOT
from edgefolio.shop import of
from tests.conftest import outbox
from tests.test_formats import ONE_TREE

UI = json.loads((ROOT / "i18n" / "ui.json").read_text(encoding="utf-8"))


def es(key: str) -> str:
    return UI[key]["es"]


def button(page, text: str):
    return page.locator("#app button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


@pytest.fixture
def free_scripts(shipped_app):
    """A script for each free strategy in the private folder, as on a server that has them; gone afterwards."""
    shop = of(shipped_app)
    folder = shop.settings.strategies_dir
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for s in shop.catalogue:
        path = folder / s.private_file
        if s.price == 0 and not path.exists():
            path.write_bytes(ONE_TREE.encode("utf-8"))
            made.append(path)
    yield
    for path in made:
        path.unlink()


def take_home(page, name: str) -> None:
    """Presses .pine in My strategies: the whole script comes down, under its TradingView name."""
    with page.expect_download() as download:
        page.locator("#app a", has_text=re.compile(r"^\s*\.pine\s*$")).first.click()
    assert download.value.suggested_filename == name
    assert download.value.path().read_bytes() == ONE_TREE.encode("utf-8")


def test_find_a_strategy_see_its_backtest_and_take_a_free_one_home_twice(shipped_app, chromium, free_scripts):
    looked_at = shipped_app.test_client().get("/api/strategies?tab=hot&size=24&q=bitcoin").json["rows"][0]
    free = shipped_app.test_client().get("/api/strategies?tab=free&size=24").json["rows"]
    with mobile.serve(shipped_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        try:
            account = mobile.sign_in(tab)

            # 1 · the shop: the welcome tour, closed for good; a search with a typo says so, the right one finds it
            tab.goto("/?lang=es")
            page.locator("[role=dialog]").wait_for()
            page.keyboard.press("Escape")
            search = page.locator("input[data-search=lite]")
            search.fill("bitcon")
            page.get_by_text(es("noMatch")).wait_for()
            search.fill("bitcoin")
            page.get_by_text(re.compile(r"^Mostrando 1 de 1$")).wait_for()

            # 3 · its page: the price, the two charts, the results and what the script gives
            page.locator(f"#app [title='{es('openPage')}']").first.click()
            page.wait_for_url(f"**/s/{looked_at['id']}")
            button(page, es("addToCart")).first.wait_for()
            for text in ("npPct", "scriptRest", "tfNote"):
                page.get_by_text(re.compile(re.escape(es(text).split("{")[0].strip()))).first.wait_for()
            # the two charts are backgrounds: each file is loaded for real, at its full size
            charts = page.locator("#app section [role=img][style*='aspect-ratio']")
            charts.nth(1).wait_for()
            assert charts.count() == 2
            widths = charts.evaluate_all("""els => Promise.all(els.map(async e => {
                const img = new Image();
                img.src = getComputedStyle(e).backgroundImage.slice(5, -2);
                await img.decode();
                return img.naturalWidth; }))""")
            assert min(widths) > 300, widths

            # 4 · Cómo decide, at its own address; Back returns to the page, and the shop does not show the tour again
            button(page, es("howItDecides")).first.click()
            page.wait_for_url(f"**/s/{looked_at['id']}/tree")
            page.get_by_text(re.compile("^La estrategia (combina|tiene) ")).first.wait_for()
            page.go_back()
            page.wait_for_url(f"**/s/{looked_at['id']}")
            button(page, es("backShop")).first.click()
            page.wait_for_url(re.compile(r"/(\?.*)?$"))

            # 6 · a free one, sent to the account's own email: it is already in My strategies, and the dialog goes there
            page.locator("input[data-search=lite]").fill("")
            page.get_by_role("tab", name="Gratis", exact=True).click()
            page.get_by_text(re.compile(rf"^Mostrando {len(free)} de {len(free)}$")).wait_for()
            button(page, es("download")).first.click()
            dialog = page.locator("[role=dialog]")
            dialog.get_by_text(es("freeTitle")).wait_for()
            dialog.locator("input[type=email]").fill(account.email)
            dialog.get_by_role("button", name=es("sendLink"), exact=True).click()
            dialog.get_by_role("button", name=es("goMine"), exact=True).click()
            page.wait_for_url("**/mine")
            assert "/api/download/" in outbox(account.email)[-1]["body"]

            # 8 · My strategies: the .pine; another day (a fresh load of the shop), «Mis estrategias» in the bar has it
            name = f"{free[0]['file']}.pine"
            take_home(page, name)
            tab.goto("/")
            page.locator("[data-ef-bar] button", has_text=es("myStrategies")).first.click()
            page.wait_for_url("**/mine")
            take_home(page, name)
            assert tab.problems() == [], tab.problems()
        finally:
            tab.close()
