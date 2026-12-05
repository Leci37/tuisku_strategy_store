# -*- coding: utf-8 -*-
"""Fuera de cámara, la segunda parte: Comparar, Gratis, el idioma, la ficha, Cómo decide, el carrito,
«Pagar» (PayPal de prueba), Gracias y Mis estrategias. Compra: después, servir.py otra vez.

    ../../../../tuisku_strategy_store/.venv/Scripts/python -X utf8 explorar2.py
"""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5206"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "capturas"
VIEW = {"width": 1366, "height": 768}
S = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))
SID = "NVDA_1Day_1M00_7ade4419"


def shot(page, name):
    page.screenshot(path=str(OUT / f"{name}.png"))


def texts(page, sel="button, a, input, h1, h2, h3, label, [role=dialog] *"):
    return page.evaluate("""(sel) => [...new Set([...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect();
        return e.offsetParent && r.top < 768 && r.bottom > 0 && e.children.length === 0; })
      .map(e => e.tagName + ' | ' + (e.getAttribute('title')||e.getAttribute('aria-label')||'') + ' | ' + (e.innerText||e.placeholder||'').trim().replace(/\\s+/g,' ').slice(0,90)))]""", sel)


def btn(page, text):
    return page.locator("#app button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport=VIEW, locale="es-ES")
    c = S["user_cookie"]
    ctx.add_cookies([{**c, "domain": "127.0.0.1", "path": "/", "httpOnly": True, "sameSite": "Lax"},
                     {"name": "zt_consent", "value": "none", "domain": "127.0.0.1", "path": "/", "sameSite": "Lax"}])
    ctx.add_init_script("try { localStorage.setItem('edgefolio-tour-v1', '1'); } catch (e) {}")
    page = ctx.new_page()
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(1200)
    # Comparar: tres tarjetas de Lite
    cmp = page.locator("#app button[title='Comparar']")
    print("COMPARAR botones", cmp.count())
    for i in range(3):
        cmp.nth(i).click()
        page.wait_for_timeout(300)
    page.wait_for_timeout(600)
    shot(page, "f1-comparar-pildora")
    pill = page.locator("#app button", has_text=re.compile(r"Comparar\s*·\s*3"))
    print("PILDORA", pill.count())
    pill.first.click()
    page.wait_for_timeout(1200)
    shot(page, "f2-comparar")
    print("COMPARAR", *texts(page, "[role=dialog] *")[:80], sep="\n  ")
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    # quitar las tres de Comparar
    for i in range(3):
        cmp.nth(i).click()
        page.wait_for_timeout(200)
    # Gratis
    btn(page, "Gratis").first.click()
    page.wait_for_timeout(1200)
    shot(page, "f3-gratis")
    # el menú del idioma
    page.locator("button", has_text=re.compile("Idioma")).first.click()
    page.wait_for_timeout(700)
    shot(page, "f4-idioma")
    print("IDIOMA", *texts(page, "[role=menu] *, [role=listbox] *, .menu-item, li a, li button")[:40], sep="\n  ")
    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    # la ficha
    page.goto(BASE + f"/s/{SID}", wait_until="networkidle")
    page.wait_for_timeout(1500)
    shot(page, "f5-ficha")
    print("FICHA", *texts(page)[:60], sep="\n  ")
    for k in range(1, 6):
        page.mouse.wheel(0, 650)
        page.wait_for_timeout(800)
        shot(page, f"f5-ficha-{k}")
        print(f"FICHA {k}", *[t for t in texts(page, "h2, h3, h4, button, a, dt, dd, th, td")][:50], sep="\n  ")
    page.mouse.wheel(0, -5000)
    page.wait_for_timeout(500)
    btn(page, "Cómo decide").first.click()
    page.wait_for_url("**/tree")
    page.wait_for_timeout(2000)
    shot(page, "f6-arbol")
    print("ARBOL", *texts(page)[:80], sep="\n  ")
    for k in range(1, 4):
        page.mouse.wheel(0, 600)
        page.wait_for_timeout(800)
        shot(page, f"f6-arbol-{k}")
        print(f"ARBOL {k}", *texts(page, "h2, h3, h4, button, label, input[type=range]")[:50], sep="\n  ")
    print("RANGOS", page.locator("input[type=range]").count())
    b.close()
