# -*- coding: utf-8 -*-
"""catalogue/listed.json (the owner, 2026-12-30): only the strategies it names are on sale. The others stay in the
catalogue for whoever already has them: not listed, not sold, not given, and their page, links and updates still work.
And «What exactly you buy» on the strategy page (EF-33, EF-34)."""
import json
import re
from datetime import date

import pytest
from zlecitool_core.testing import mobile

from edgefolio import alerts
from edgefolio.catalogue import Catalogue
from edgefolio.settings import ROOT
from edgefolio.shop import install
from tests.conftest import ROWS, signed, strategy_id

AAPL, MSFT, NVDA, TSLA = (strategy_id(r) for r in ROWS)
RULE = {"min_trades": 30, "min_profit_factor": 1.3, "beats_random_pct": 95}


@pytest.fixture
def only(app, settings, paypal):
    """The shop started again with only those strategies on sale."""
    def start(*ids):
        settings.listed = settings.catalogue.parent / "listed.json"
        settings.listed.write_text(json.dumps({"rule": RULE, "ids": list(ids)}))
        return install(app, settings, paypal)
    return start


def listed(client, query=""):
    return {r["id"] for r in client.get("/api/strategies?size=100" + query).json["rows"]}


def test_without_the_list_the_whole_catalogue_is_on_sale(client):
    assert listed(client) == {AAPL, MSFT, NVDA, TSLA}
    config = client.get("/api/config").json
    assert config["strategies"] == 4 and config["rule"] is None


def test_what_is_off_sale_is_not_listed_and_its_page_says_so(client, only):
    only(AAPL, TSLA)
    assert listed(client) == {AAPL, TSLA} == listed(client, "&paid=1&sort=hot")
    assert listed(client, "&q=nvidia") == set() and listed(client, "&free=1") == set()
    facets = client.get("/api/strategies?facets=1").json
    assert {o["v"] for o in facets["options"]["sym"]} == {"AAPL", "TSLA"}, "nor in Pro's options"
    config = client.get("/api/config").json
    assert config["strategies"] == 2 and config["rule"] == RULE
    assert client.get(f"/s/{MSFT}").status_code == 200
    assert client.get(f"/api/strategies/{MSFT}").json["for_sale"] is False
    assert client.get(f"/api/strategies/{AAPL}").json["for_sale"] is True


def test_what_is_off_sale_is_neither_sold_nor_given(client, only, caplog):
    only(AAPL, TSLA)
    with caplog.at_level("INFO"):
        for cart in ({"items": [MSFT, AAPL]}, {"pack": [MSFT]}):
            r = client.post("/api/quote", json=cart)
            assert r.status_code == 400 and r.json["error"] == "errUnknownItems" and r.json["items"] == [MSFT]
        r = client.post("/api/free", json={"id": NVDA, "email": "a@example.com"})
        assert r.status_code == 400 and r.json["error"] == "errUnknownStrategy"
    assert client.get("/api/bundles").json["bundles"] == [], "the duo holds MSFT: the whole bundle goes"
    assert f"A strategy taken off sale is not sold | strategy={MSFT}" in caplog.text
    assert f"A free strategy taken off sale is not given | strategy={NVDA}" in caplog.text
    assert "Bundle dropped" in caplog.text


def test_whoever_bought_it_before_keeps_it(app, only):
    buyer = signed(app, "ana@example.com")
    order = buyer.post("/api/orders", json={"items": [MSFT]}).json["id"]
    assert buyer.post(f"/api/orders/{order}/capture").status_code == 200
    only(AAPL, TSLA)
    mine = buyer.get("/api/mine").json["items"]
    assert [m["id"] for m in mine] == [MSFT] and mine[0]["valid"], "still in My strategies"
    assert buyer.get(mine[0]["url"]).status_code == 200, "and its link still gives the script"
    assert buyer.post("/api/mine/renew", json={"id": MSFT}).status_code == 200, "and it can be renewed"


def test_an_order_waiting_when_it_left_the_shop_is_still_delivered(app, only):
    buyer = signed(app, "ana@example.com")
    order = buyer.post("/api/orders", json={"items": [MSFT]}).json["id"]
    only(AAPL, TSLA)
    assert buyer.post(f"/api/orders/{order}/capture").status_code == 200
    assert [m["id"] for m in buyer.get("/api/mine").json["items"]] == [MSFT]


def test_the_list_says_when_the_catalogue_changed_under_it(only, caplog):
    with caplog.at_level("INFO"):
        shop = only(AAPL, "GONE_1Day_X_0")
    assert [s.id for s in shop.catalogue.on_sale] == [AAPL]
    assert "listed.json names strategies the catalogue lacks | missing=GONE_1Day_X_0" in caplog.text
    with caplog.at_level("ERROR"):
        only("GONE_1Day_X_0")
    assert "Nothing is on sale" in caplog.text


def test_a_price_drop_off_sale_is_no_news(app, client, only):
    """Its favourite alerts: a new version, yes (whoever has it gets it); a price nobody can pay, no."""
    only(AAPL, TSLA)
    from edgefolio.shop import of
    s = of(app).catalogue.resolve(MSFT)
    assert not s.for_sale and alerts.picture(of(app).catalogue)[s.key]["price"] == "93.00", "still followed"


# ── the published list ───────────────────────────────────────────────────────

def test_the_published_list_passes_its_own_rule():
    """Each strategy on sale, with the figures the shop shows. The third part of the rule (beating its random copies)
    is the generator's: the catalogue does not carry it."""
    cat = Catalogue(ROOT / "catalogue" / "catalogue.csv")
    data = json.loads((ROOT / "catalogue" / "listed.json").read_text(encoding="utf-8"))
    assert {s.id for s in cat.on_sale} == set(data["ids"]) and len(data["ids"]) == 11 and cat.rule == RULE
    for s in cat.on_sale:
        assert s.numbers["tr"] >= RULE["min_trades"] and s.numbers["pf"] >= RULE["min_profit_factor"], s.id
    assert len(cat) == 100, "the others stay, for whoever has them"
    assert all(b.items and all(s.for_sale for s in b.items) for b in cat.bundles.values())


def test_the_strategy_page_knows_what_is_bought(shipped_client):
    d = shipped_client.get("/api/strategies/META_1Day_2BB0_2e69d656").json
    assert d["expiry"] == "2027-06-13" and d["trade_usd"] == 10_000 and d["account_usd"] == 1_000_000
    assert date(2024, 1, 1) < date.fromisoformat(d["tested_from"]) < date(2026, 10, 13)
    assert d["np"] / d["account_usd"] * 100 == pytest.approx(d["npp"], abs=0.006), "the % is over the account"
    private = next(s for s in Catalogue(ROOT / "catalogue" / "catalogue.csv") if s.summary["collection"])
    d = shipped_client.get(f"/api/strategies/{private.id}").json
    assert d["trade_usd"] is None and d["for_sale"] is False, "a collection's were tested with other amounts"


def test_no_buyer_is_named_in_what_the_shop_publishes(shipped_client):
    """The collection said its buyer's first name, in Pro's filters and in /api/config."""
    assert shipped_client.get("/api/config").json["collections"] == ["private"]
    ui = json.loads((ROOT / "i18n" / "ui.json").read_text(encoding="utf-8"))
    assert ui["collectionPrivate"]["es"] == "Colección privada"


# ── the page, in a real Chromium ─────────────────────────────────────────────

UI = json.loads((ROOT / "i18n" / "ui.json").read_text(encoding="utf-8"))
META, SNOW, PYPL = "META_1Day_2BB0_2e69d656", "SNOW_1Day_1BOL_7abec5de", "PYPL_1Day_1MAC_2a2425c6"
TOUR_SEEN = "try { localStorage.setItem('edgefolio-tour-v1', '1'); } catch (e) {}"
WIDER = "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
# the card's texts, and whether any of its lines is wider than the card
CARD = """() => { const c = document.querySelector('[data-ef-get]'); return c && { text: c.innerText,
  cut: [...c.querySelectorAll('*')].some(e => e.getBoundingClientRect().right > c.getBoundingClientRect().right + 1
    || e.getBoundingClientRect().left < c.getBoundingClientRect().left - 1) }; }"""


def plain(text):
    """Without the marks that keep a date in one piece inside a right-to-left text, and with ordinary spaces."""
    return text.replace("\u2068", "").replace("\u2069", "").replace("\u00a0", " ")


def test_the_page_says_what_is_bought(shipped_app, chromium):
    """EF-33, EF-34: until when it works, with how much money it was tested and since when, and the dollars charged."""
    with mobile.serve(shipped_app) as live:
        tab = mobile.open_page(chromium, live, "phone")
        page = tab.page
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{META}?lang=es")
            page.locator("[data-ef-get]").wait_for()
            text = plain(page.evaluate(CARD)["text"])
            for said in ("Qué compras exactamente", "Caduca el 13 jun 2027", "10.000 US$ en cada operación",
                         "1.000.000 US$", "El modelo no los había visto", "Nota ", "Versiones nuevas, gratis"):
                assert said in text, (said, text)
            assert "evol" not in text, "refunds are the owner's to decide: not a word"
            assert plain(page.locator("[data-ef-charged]").inner_text()) == "Se cobran 73,00 US$"

            tab.goto(f"/s/{PYPL}?lang=es")     # a free one
            page.get_by_text(UI["getTitleFree"]["es"]).wait_for()
            assert page.locator("[data-ef-charged]").count() == 0
            assert tab.problems() == [], tab.problems()
        finally:
            tab.close()


@pytest.mark.parametrize("langs", [("en", "pt", "fr", "de"), ("zh", "ar", "hi")])
def test_the_card_fits_a_phone_in_every_language(shipped_app, chromium, langs):
    with mobile.serve(shipped_app) as live:
        tab = mobile.open_page(chromium, live, "phone")
        page = tab.page
        try:
            page.add_init_script(TOUR_SEEN)
            for lang in langs:
                tab.goto(f"/s/{META}?lang={lang}")
                page.get_by_text(UI["getTitle"][lang]).wait_for()
                card = page.evaluate(CARD)
                assert not card["cut"] and page.evaluate(WIDER) <= 0, lang
                assert "{" not in card["text"] and "undefined" not in card["text"], card
        finally:
            tab.close()


def test_one_off_sale_opens_and_offers_nothing(shipped_app, chromium):
    """An old link to one of the 83: its page and its tree, without a price, a button to buy or one to unlock."""
    with mobile.serve(shipped_app) as live:
        tab = mobile.open_page(chromium, live, "phone")
        page = tab.page
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{SNOW}?lang=es")
            page.get_by_text(UI["offSaleTitle"]["es"]).wait_for()
            buttons = "() => [...document.querySelectorAll('#app button')].map(b => b.textContent.trim())"
            assert UI["addToCart"]["es"] not in page.evaluate(buttons)
            assert page.locator("[data-ef-charged]").count() == 0
            assert UI["getTitleOff"]["es"] in page.locator("[data-ef-get]").inner_text(), "nothing to buy: nor its title"
            assert UI["getNew"]["es"] not in page.locator("[data-ef-get]").inner_text()
            tab.goto(f"/s/{SNOW}/tree?lang=es")
            page.get_by_text(re.compile("^La estrategia (combina|tiene) ")).first.wait_for()
            assert not [b for b in page.evaluate(buttons) if "desbloquear" in b.lower()]
            assert tab.problems() == [], tab.problems()
        finally:
            tab.close()


def test_the_notice_says_the_filter_and_promises_nothing(shipped_app, chromium):
    with mobile.serve(shipped_app) as live:
        tab = mobile.open_page(chromium, live, "phone")
        page = tab.page
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto("/?lang=es")
            page.get_by_text(re.compile("^Mostrando 11 de 11$")).wait_for()
            text = plain(page.locator("#app").inner_text())
            assert "Estas 11 estrategias se eligieron entre 1531 probadas" in text
            assert ("30 operaciones o más, ganar al menos 1,3 por cada 1 que pierden y superar al 95 % de sus copias "
                    "al azar. Pasarlo no promete nada.") in text
            assert page.evaluate(WIDER) <= 0
        finally:
            tab.close()
