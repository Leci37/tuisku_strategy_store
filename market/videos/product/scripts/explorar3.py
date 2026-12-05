# -*- coding: utf-8 -*-
"""Fuera de cámara, la tercera parte: una favorita, el carrito de Pro con dos, «Pagar» (PayPal de
prueba), Gracias y su tutorial, y Mis estrategias. Compra: después, servir.py otra vez.

    ../../../../tuisku_strategy_store/.venv/Scripts/python -X utf8 explorar3.py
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
    page.locator("#app button[title='Favoritas']").nth(5).click()
    page.wait_for_timeout(600)
    page.get_by_role("radio", name=re.compile("Pro")).first.click()
    page.wait_for_timeout(1500)
    adds = btn(page, "Añadir al carrito")
    print("AÑADIR", adds.count())
    adds.nth(0).click()
    page.wait_for_timeout(800)
    adds = btn(page, "Añadir al carrito")
    adds.nth(0).click()
    page.wait_for_timeout(800)
    adds = btn(page, "Añadir al carrito")
    adds.nth(0).click()
    page.wait_for_timeout(1500)
    page.mouse.wheel(0, -3000)
    page.wait_for_timeout(500)
    shot(page, "g1-pro-carrito")
    print("CARRITO", *texts(page)[:40], sep="\n  ")
    btn(page, "Pagar").first.click()
    page.wait_for_url("**/thanks**", timeout=20000)
    page.wait_for_timeout(2000)
    shot(page, "g2-gracias")
    print("GRACIAS", *texts(page, "[role=dialog] *")[:40], sep="\n  ")
    for i in range(5):
        nb = page.locator("[role=dialog] button", has_text=re.compile(r"^\s*(Continuar|Listo)\s*$"))
        if not nb.count():
            break
        nb.last.click()
        page.wait_for_timeout(700)
        shot(page, f"g2-inst{i + 2}")
        print("INST", i + 2, page.evaluate("() => [...document.querySelectorAll('[role=dialog] h2, [role=dialog] h3, [role=dialog] button')].map(b => b.innerText.trim())"))
    page.wait_for_timeout(600)
    shot(page, "g3-gracias-sin")
    print("GRACIAS SIN", *texts(page)[:50], sep="\n  ")
    btn(page, "Ir a Mis estrategias").first.click()
    page.wait_for_url("**/mine**")
    page.wait_for_timeout(2000)
    shot(page, "g4-mine")
    print("MINE", *texts(page)[:60], sep="\n  ")
    page.mouse.wheel(0, 600)
    page.wait_for_timeout(800)
    shot(page, "g5-mine-abajo")
    print("MINE ABAJO", *texts(page)[:60], sep="\n  ")
    page.mouse.wheel(0, 600)
    page.wait_for_timeout(800)
    shot(page, "g6-mine-abajo2")
    b.close()
