# -*- coding: utf-8 -*-
"""What the necio test of 2026-12-24 found in the shop: a clumsy first-time visitor, blind, on a local copy
(``pruebas/2026-12-24_edgefolio_necio-local`` of the workspace). One test per finding, each in a real Chromium (the
core's kit) over the real catalogue. The rows are EF-18 to EF-32 of docs/ESTADO.md; EF-25 and
those after it were seen, or seen again, by a second visitor the same day (``…necio-local_2``)."""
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
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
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
            assert empty.inner_text().split("\n")[0] == es("noMatch")
            assert empty.bounding_box()["y"] < bundles.bounding_box()["y"]
            assert mobile.contrast_problems(tab, "[data-ef-empty]") == []
            if screen == "laptop":                       # in sight, clear of the cart bar, without scrolling
                box, bar = empty.bounding_box(), page.locator("[data-sf-cart]").bounding_box()
                assert box["y"] + box["height"] <= bar["y"], (box, bar)
            search.fill("")                               # still in «Gratis»: its strategies first (EF-40)
            card.wait_for()
            assert card.bounding_box()["y"] < bundles.bounding_box()["y"]
            page.get_by_role("tab", name="Destacadas", exact=True).click()
            page.wait_for_function("t => document.querySelector('#app [role=tab][aria-selected=true]').innerText === t",
                                   arg="Destacadas")
            card.wait_for()
            assert bundles.bounding_box()["y"] < card.bounding_box()["y"]
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-19 ─────────────────────────────────────────────────────────────────────

# Every result of every published preview, reached by its example: which boxes are not reached, and which values that
# come from the same indicator disagree. The tree is the page's own module, without drawing it.
EVERY_RESULT = """async previews => {
  const { StrategyTree } = await import('/static/js/tree.js');
  const bad = []; let results = 0, tied = 0;
  await Promise.all(previews.map(async url => {
    const t = new StrategyTree({}); t.setState = p => Object.assign(t.state, p);
    t.state = { ...t.state, trees: t.forest(await (await fetch(url)).text(), {}).slice(0, 1) };
    const tr = t.list()[0];
    for (const n of t.nodesOf(tr.root).filter(n => n.leaf)) {
      t.state.vals = {}; t.jump(n.id); results++;
      const v = t.state.vals, has = (...f) => f.every(x => v[x] != null), off = (a, b) => Math.abs(a - b) > 1e-6;
      if (t.walk(tr.root, v).leaf.id !== n.id) bad.push([url, n.id, 'not reached']);
      const pairs = [['MFI', 'MFI_High', 80], ['MFI', 'MFI_Low', 20], ['k', 'smoothK_k', 3], ['d', 'smoothD_d', 3]];
      for (const [a, b, d] of pairs) if (has(a, b)) { tied++; if (off(v[a] - d, v[b])) bad.push([url, a, v[a], b, v[b]]); }
      if (has('MFI_High', 'MFI_Low')) { tied++; if (off(v.MFI_Low - v.MFI_High, 60)) bad.push([url, 'MFI_Low', v.MFI_Low, 'MFI_High', v.MFI_High]); }
      if (has('MFI', 'Money_Flow_Ratio')) { tied++; if (off(100 - 100 / (1 + v.Money_Flow_Ratio), v.MFI)) bad.push([url, 'MFI', v.MFI, 'ratio', v.Money_Flow_Ratio]); }
      if (has('Money_Flow_Ratio') && v.Money_Flow_Ratio < 0) bad.push([url, 'ratio below 0', v.Money_Flow_Ratio]);
      for (const f of ['MFI', 'k', 'd']) if (has(f) && (v[f] < 0 || v[f] > 100)) bad.push([url, f, v[f]]);
    }
  }));
  return { bad: bad.slice(0, 12), n: bad.length, results, tied };
}"""


def test_the_values_of_the_tree_that_come_from_one_indicator_agree(real_app, chromium):
    """«Cómo decide» of NVDA showed MFI 33 and «MFI menos 80» −65.93 at once (33 − 80 = −47), and a money flow ratio
    below 0. The values the script takes from the MFI (or from %K and %D) now move together, in the examples and by
    hand, and every result is still reached."""
    previews = sorted("/static/assets/previews/" + p.name for p in (ROOT / "static/assets/previews").glob("*.pine"))
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{PAID}/tree")
            page.locator("input[type=range]").first.wait_for()
            out = page.evaluate(EVERY_RESULT, previews)
            assert out["results"] > 500 and out["tied"] > 50, out
            assert out["n"] == 0, out

            slider = lambda name: page.locator(f"input[type=range][aria-label={name}]").filter(visible=True)

            def value(name):
                row = slider(name).evaluate("e => { let r = e; while (!/\\d/.test(r.innerText)) r = r.parentElement;"
                                            " return r.innerText; }")
                return float(re.findall(r"[−-]?[\d.]+(?:,\d+)?(?=\s*(?:\n|$))", row)[0]
                             .replace("−", "-").replace(".", "").replace(",", "."))

            def agree():
                mfi = value("MFI")
                assert value("MFI_High") == pytest.approx(mfi - 80, abs=0.06)
                assert value("MFI_Low") == pytest.approx(mfi - 20, abs=0.06)
                assert value("Money_Flow_Ratio") == pytest.approx(mfi / (100 - mfi), abs=0.01)
                for name in ("MFI", "MFI_High", "MFI_Low"):          # and each knob is where its number says
                    assert float(slider(name).input_value()) == pytest.approx(value(name), abs=0.06), name
                return mfi

            before = agree()
            slider("MFI_High").press("End")               # «MFI menos 80», by hand: the MFI goes with it
            page.wait_for_function("was => +document.querySelector('input[aria-label=MFI]').value !== was", arg=before)
            assert agree() > before
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-20 ─────────────────────────────────────────────────────────────────────


def test_the_cart_does_not_say_zero_while_its_price_arrives(real_app, chromium):
    """For half a second after the first «Comprar», the cart said «≈ 0 €» and «Pagas 0,00 US$ con PayPal»: until the
    server's quote is in, the amount is «…»."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        held = []
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto("/")
            page.route("**/api/quote", lambda route: held.append(route))
            page.locator("#app button", has_text=re.compile(r"^\s*Comprar\s*$")).first.click()
            cart = page.locator("[data-sf-cart]")
            cart.wait_for()
            while not held:
                page.wait_for_timeout(20)
            waiting = cart.inner_text().replace("\xa0", " ")
            assert "…" in waiting and not re.search(r"(^|\D)0(,00)? (€|US\$)", waiting), waiting
            held[0].continue_()
            page.wait_for_function("() => /Pagas \\d/.test(document.querySelector('[data-sf-cart]').innerText)")
            assert "…" not in cart.inner_text()
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-21 ─────────────────────────────────────────────────────────────────────


def test_what_is_pressed_is_24_px_and_reads_well(real_app, chromium):
    """The links of a card and of the strategy page measured 13–20 px high («Favoritas» 14, right under «Abrir en otra
    pestaña»): 24 px at least, WCAG 2.2's minimum. «Cómo decide» read at 4.26:1; at least 4.5:1."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN + with_cart(PAID))
            for path in ("/", f"/s/{PAID}"):
                tab.goto(path)
                decides = page.locator("#app button", has_text=es("howItDecides"))
                decides.first.wait_for()
                small = mobile.target_problems(tab, "#app", 24)
                assert [x for x in small if "(input)" not in x] == [], path    # the search box is its whole label
                decides.evaluate_all("els => els.forEach(e => e.setAttribute('data-decides', ''))")
                assert mobile.contrast_problems(tab, "[data-decides]") == [], path
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-22 ─────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("screen", ["laptop", "phone"])
def test_the_cross_of_the_tutorial_covers_no_button_of_its_pictures(real_app, chromium, screen):
    """Steps 4 and 5 of «Cómo instalarla en TradingView» show which button to press («Save», «Add to chart»), and the
    dialog's × was on top of it («Add to ch…»)."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, screen)
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{PAID}")
            page.locator("button", has_text="Cómo instalarla en TradingView").filter(visible=True).first.click()
            dialog = page.locator("[role=dialog]")
            dialog.wait_for()
            for _ in range(2):
                page.keyboard.press("ArrowRight")
            for step, name in ((4, "Save"), (5, "Add to chart")):
                page.keyboard.press("ArrowRight")
                button = dialog.locator("span", has_text=re.compile("^" + name)).last
                button.wait_for()
                a = button.bounding_box()
                b = dialog.locator("button", has_text="×").bounding_box()
                apart = a["x"] + a["width"] <= b["x"] or a["y"] >= b["y"] + b["height"]
                assert apart, (step, a, b)
                picture = button.evaluate("e => { const r = e.closest('[style*=\"container-type\"]')"
                                          ".getBoundingClientRect(); return [r.left, r.right]; }")
                assert picture[0] <= a["x"] and a["x"] + a["width"] <= picture[1], (step, a, picture)
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-23 ─────────────────────────────────────────────────────────────────────


def test_a_double_click_on_favourites_keeps_it(real_app, chromium):
    """A double click marked the strategy and unmarked it at once, without a word: the second click of a double click
    does not count. Two separate clicks still mark and unmark."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{PAID}")
            fav = page.locator("#app button", has_text=re.compile(r"^\s*" + es("favourites") + r"\s*$")).first
            fav.wait_for()
            on = fav.locator("i.fa-solid")
            assert on.count() == 0
            fav.dblclick()
            on.wait_for(timeout=3000)
            page.wait_for_timeout(300)
            assert on.count() == 1
            fav.click()
            on.wait_for(state="detached", timeout=3000)
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-25 ─────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("mode", ["lite", "pro"])
def test_a_search_with_a_typo_offers_the_nearest_word(real_app, chromium, mode):
    """«nvida» said «Ninguna estrategia coincide» and nothing else: now it asks «¿Querías decir NVIDIA?», and that
    button searches for it. A word that is well written and finds nothing here («nvidia» in Gratis) offers nothing."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN + f"try {{ localStorage.setItem('tuisku-sf-mode', '{mode}'); }} catch (e) {{}}")
            tab.goto("/")
            search = page.locator(f"input[data-search={mode}]")
            search.fill("nvida")
            offer = page.locator("[data-ef-empty] button:not([data-ef-all])")
            offer.wait_for()
            assert offer.inner_text() == es("didYouMean").replace("{q}", "NVIDIA")
            assert mobile.contrast_problems(tab, "[data-ef-empty]") == []
            offer.click()
            page.locator("[data-ef-empty]").wait_for(state="detached")
            assert search.input_value() == "NVIDIA"
            assert "NVDA" in page.locator("#app").inner_text()
            if mode == "lite":
                page.get_by_role("tab", name="Gratis", exact=True).click()
                page.locator("[data-ef-empty]").wait_for()
                assert offer.count() == 0
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-26 ─────────────────────────────────────────────────────────────────────


def test_a_reload_keeps_the_search_and_its_tab(real_app, chromium):
    """Reloading the shop lost what was typed and the tab. They stay in that entry of the browser's history: a reload
    keeps them, and Back to the shop after reloading a strategy too; a new visit to the shop starts clean."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        kept = "q => history.state && history.state.search && history.state.search.q === q"
        shows = ("q => document.querySelector('input[data-search=lite]')?.value === q && "
                 "document.querySelector('#app [role=tab][aria-selected=true]').innerText")
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto("/")
            page.get_by_role("tab", name="Acciones", exact=True).click()
            page.locator("input[data-search=lite]").fill("nvidia")
            page.wait_for_function(kept, arg="nvidia")
            page.reload()
            assert page.wait_for_function(shows, arg="nvidia").json_value() == "Acciones"
            page.get_by_text(re.compile(r"^Mostrando (\d+) de \1$")).wait_for()
            page.locator(f"#app [title='{es('openPage')}']").first.click()
            page.wait_for_url("**/s/NVDA*")
            page.reload()
            page.locator("#app h1").wait_for()
            page.go_back()
            assert page.wait_for_function(shows, arg="nvidia").json_value() == "Acciones"
            tab.goto("/legal/terminos")
            tab.goto("/")
            assert page.wait_for_function(shows, arg="").json_value() == "Destacadas"
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-41 ──────────────────────────────────────────────────────────────────


def test_a_phone_shows_the_tab_that_is_on_and_a_search_can_leave_it(shipped_app, chromium):
    """Back on a phone with «Gratis» kept by the reload, that tab was out of the screen: a visitor searched «bitcoin» and
    was told there was none, with one on sale (the necio test of 2026-12-31). The tab that is on is in sight, and a
    search that finds nothing in it offers the whole shop when the shop has it."""
    with mobile.serve(shipped_app) as live:
        tab = mobile.open_page(chromium, live, "phone")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        in_sight = ("() => { const e = document.querySelector('#app [role=tab][aria-selected=true]'); if (!e) return false;"
                    " const r = e.getBoundingClientRect(); return e.innerText === 'Gratis' && r.left >= 0 && r.right <= innerWidth; }")
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto("/")
            page.get_by_role("tab", name="Gratis", exact=True).click()
            page.wait_for_function("() => history.state && history.state.search && history.state.search.tab === 'free'")
            page.reload()
            page.wait_for_function(in_sight)
            # (the reload brings back 2 px of its own, also without showTab)
            assert page.evaluate("() => scrollY") < 10, "only the row of tabs moves"
            page.locator("input[data-search=lite]").fill("bitcoin")
            everywhere = page.locator("[data-ef-empty] [data-ef-all]")
            assert everywhere.inner_text().strip() == "Buscar en toda la tienda"
            everywhere.click()
            page.get_by_text(re.compile("^Mostrando 1 de 1$")).wait_for()
            assert page.locator("#app [role=tab][aria-selected=true]").inner_text() == "Destacadas"
            assert page.locator("[data-ef-empty]").count() == 0
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-27 ─────────────────────────────────────────────────────────────────────


CODE = "on #0f1b2d"            # the preview of the script: line numbers, and a fade into what is paid


@pytest.mark.parametrize("path", [f"/s/{PAID}/tree", f"/s/{PAID}", "/?pro"])
def test_the_small_grey_print_reads(real_app, chromium, path):
    """The steps and notes of «Cómo decide», the formats of a strategy and Pro's «cualquiera» were written in a grey at
    2.6–2.8:1; every text of those pages reads at 4.5:1 at least (3:1 the large ones). Not counted: the icons,
    and the preview of the code, which fades out on purpose."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            mode = "pro" if path == "/?pro" else "lite"
            page.add_init_script(TOUR_SEEN + f"try {{ localStorage.setItem('tuisku-sf-mode', '{mode}'); }} catch (e) {{}}")
            tab.goto(path)
            ready = {"/?pro": "input[data-search=pro]", f"/s/{PAID}/tree": "input[type=range]"}.get(path, "#app section [role=img]")
            page.locator(ready).first.wait_for()
            page.wait_for_timeout(500)
            pale = [p for p in mobile.contrast_problems(tab, "#app") if "::before" not in p and CODE not in p]
            assert pale == []
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-28 ─────────────────────────────────────────────────────────────────────


def test_clearing_the_filters_and_lite_leave_the_buyers_collection(real_app, chromium):
    """Pro's switch for a buyer's collection outlived «Borrar filtros» and went on in Lite, where nothing shows it: the
    shop was left with its 6 strategies until the page was reloaded."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN + "try { localStorage.setItem('tuisku-sf-mode', 'pro'); } catch (e) {}")
            tab.goto("/")
            switch = page.locator("button[role=switch]").filter(has_text=es("collectionPrivate"))
            assert switch.get_attribute("aria-checked") == "false"
            switch.click()
            on = "b => [...document.querySelectorAll('button[role=switch]')].find(e => e.innerText.includes(b[0])).ariaChecked === b[1]"
            page.wait_for_function(on, arg=[es("collectionPrivate"), "true"])
            page.get_by_role("button", name=es("clearAll"), exact=True).click()
            page.wait_for_function(on, arg=[es("collectionPrivate"), "false"])
            switch.click()                       # on again, and to Lite with it
            page.wait_for_function(on, arg=[es("collectionPrivate"), "true"])
            with page.expect_response(lambda r: "/api/strategies?" in r.url and "tab=" in r.url) as lite:
                page.get_by_role("radio", name="Lite").click()
            assert "col=" not in lite.value.url
            page.locator("input[data-search=lite]").wait_for()
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-29 ─────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("screen", ["laptop", "phone"])
def test_the_controls_of_the_tree_and_the_bar_are_24_px(real_app, chromium, screen):
    """In «Cómo decide» the «i» was 18 px, the name of each indicator 15 and its slider 16; in the bar, «Mis
    estrategias» and «EUR» were 23."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, screen)
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{PAID}/tree")
            page.locator("input[type=range]").first.wait_for()
            small = [x for x in mobile.target_problems(tab, "#app", 24) if "(a)" not in x]
            assert small == []
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-30 ─────────────────────────────────────────────────────────────────────


def test_emptying_the_cart_can_be_undone_and_an_empty_one_has_nothing_to_pay(real_app, chromium):
    """Taking one strategy out of the cart offered «Deshacer»; «Vaciar carrito» took them all without a word, and
    «Pagar» stayed lit with nothing to pay."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        kept = "() => JSON.parse(localStorage.getItem('edgefolio-cart-v1') || '{}').cart || []"
        try:
            page.add_init_script(TOUR_SEEN + "try { localStorage.setItem('tuisku-sf-mode', 'pro'); } catch (e) {}")
            tab.goto("/")
            page.evaluate(with_cart(PAID))
            page.reload()
            strip = page.locator("[data-sf-cart]")
            pay = strip.get_by_role("button", name=es("checkout"))
            pay.wait_for()
            assert pay.is_enabled()
            strip.get_by_role("button", name=es("emptyCart")).click()
            page.get_by_text(es("cartEmptied"), exact=True).wait_for()
            page.wait_for_function("() => (JSON.parse(localStorage.getItem('edgefolio-cart-v1') || '{}').cart || []).length === 0")
            assert pay.is_disabled()
            page.get_by_role("button", name="Deshacer").click()
            page.wait_for_function("() => (JSON.parse(localStorage.getItem('edgefolio-cart-v1') || '{}').cart || []).length === 1")
            assert page.evaluate(kept) == [PAID]
            assert pay.is_enabled()
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-31 ─────────────────────────────────────────────────────────────────────


def test_the_tree_opens_on_its_first_question(real_app, chromium):
    """It opened scrolled to its result, with «Paso 1» cut off on the left. What is pressed still takes the view along."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN)
            tab.goto(f"/s/{PAID}/tree")
            page.locator("input[type=range]").first.wait_for()
            page.wait_for_timeout(700)                      # what the frame takes to follow the path
            frame = page.locator("[data-tree-scroll]")
            wide = frame.evaluate("e => [e.scrollLeft, e.scrollWidth - e.clientWidth]")
            assert wide[1] > 50, "this tree fits: it proves nothing"
            assert wide[0] == 0
            page.get_by_role("button", name="Puntuación más alta", exact=True).click()
            page.wait_for_function("() => document.querySelector('[data-tree-scroll]').scrollLeft > 0")
            assert tab.problems() == []
        finally:
            tab.close()


# ── EF-32 ─────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("mode", ["lite", "pro"])
def test_the_search_box_has_a_name(real_app, chromium, mode):
    """A screen reader found a box without a name: only its grey example said what it was for."""
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        page.set_default_timeout(10000)
        page.set_default_navigation_timeout(60000)   # a busy computer opens the page late
        try:
            page.add_init_script(TOUR_SEEN + f"try {{ localStorage.setItem('tuisku-sf-mode', '{mode}'); }} catch (e) {{}}")
            tab.goto("/")
            box = page.locator(f"input[data-search={mode}]")
            box.wait_for()
            assert box.get_attribute("aria-label") == box.get_attribute("placeholder")
            assert tab.problems() == []
        finally:
            tab.close()
