# -*- coding: utf-8 -*-
"""Fuera de cámara: el recorrido de quien compra (con la sesión de usuario@pruebas.test), con
capturas y lo que hay en cada paso, para escribir las escenas de grabar.py. Compra de verdad
(con el PayPal de prueba): después hay que arrancar servir.py otra vez (datos nuevos)."""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5205"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "capturas"
VIEW = {"width": 1366, "height": 768}
S = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))


def shot(page, name):
    page.screenshot(path=str(OUT / f"u-{name}.png"))


def visible(page, sel="button, a, [role=tab], input"):
    return page.evaluate("""(sel) => [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect();
        return e.offsetParent && r.top < 768 && r.bottom > 0; })
      .map(e => e.tagName + ' | ' + (e.getAttribute('title')||'') + ' | ' + (e.getAttribute('href')||'') + ' | ' + e.innerText.trim().replace(/\\s+/g,' ').slice(0,50))""", sel)


def btn(page, text):
    return page.locator("#app button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport=VIEW, locale="es-ES")
    c = S["user_cookie"]
    ctx.add_cookies([{**c, "domain": "127.0.0.1", "path": "/", "httpOnly": True, "sameSite": "Lax"}])
    page = ctx.new_page()
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(2000)
    for i in range(3):
        page.locator("[role=dialog] button", has_text=re.compile(r"^(Continuar|Empezar)$")).last.click()
        page.wait_for_timeout(700)
        shot(page, f"1-tour{i + 2}")
        print("TOUR", i, page.evaluate("() => [...document.querySelectorAll('[role=dialog] button')].map(b => b.innerText.trim())"))
    print("DIALOGS", page.evaluate("() => document.querySelectorAll('[role=dialog]').length"))
    # la búsqueda
    page.locator("input[data-search=lite]").press_sequentially("NVDA", delay=60)
    page.wait_for_timeout(1500)
    shot(page, "3-busca")
    print("SHOWN", page.get_by_text(re.compile(r"^Mostrando \d+ de \d+")).first.inner_text())
    page.locator("#app [title='Ficha de la estrategia']").first.scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "3b-tarjeta")
    print("VISIBLE", "\n".join(visible(page)[9:60]))
    page.locator("#app [title='Ficha de la estrategia']").first.click()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1500)
    print("URL", page.url)
    shot(page, "4-ficha")
    print("FICHA", "\n".join(visible(page)[9:60]))
    page.mouse.wheel(0, 600)
    page.wait_for_timeout(800)
    shot(page, "4b-ficha-abajo")
    tree = page.locator("#app button, #app a, #app [role=tab]", has_text=re.compile(r"^\s*Cómo decide\s*$"))
    print("TREE n", tree.count())
    tree.first.click()
    page.wait_for_timeout(2000)
    print("URL", page.url)
    shot(page, "5-arbol")
    print("ARBOL", "\n".join(visible(page)[9:50]))
    b.close()
