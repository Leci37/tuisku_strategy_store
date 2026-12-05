# -*- coding: utf-8 -*-
"""Fuera de cámara, la segunda parte: de la ficha al carrito, «Pagar» (PayPal de prueba), Gracias
y Mis estrategias. Compra: después, servir.py otra vez."""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5205"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "capturas"
VIEW = {"width": 1366, "height": 768}
S = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))
SID = "NVDA_1Day_1M00_7ade4419"


def shot(page, name):
    page.screenshot(path=str(OUT / f"u-{name}.png"))


def visible(page, sel="button, a, input"):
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
    ctx.add_init_script("try { localStorage.setItem('edgefolio-tour-v1', '1'); } catch (e) {}")
    page = ctx.new_page()
    page.goto(BASE + f"/s/{SID}", wait_until="networkidle")
    page.wait_for_timeout(1500)
    btn(page, "Añadir al carrito").first.click()
    page.wait_for_timeout(1000)
    shot(page, "6-en-carrito")
    print("FICHA TRAS AÑADIR", "\n".join(visible(page)[9:20]))
    btn(page, "Volver a la tienda").first.click()
    page.wait_for_timeout(1800)
    shot(page, "7-tienda-carrito")
    print("TIENDA", "\n".join(v for v in visible(page) if "Pagar" in v or "carrito" in v.lower() or "código" in v.lower()))
    print("CART", page.evaluate("() => (document.querySelector('[data-sf-cart]')||{}).outerHTML?.slice(0, 2500)"))
    pay = btn(page, "Pagar")
    print("PAGAR n", pay.count())
    pay.first.click()
    page.wait_for_url("**/thanks**", timeout=20000)
    page.wait_for_timeout(2000)
    shot(page, "8-gracias")
    print("GRACIAS dialogs", page.evaluate("() => [...document.querySelectorAll('[role=dialog]')].map(d => d.innerText.slice(0, 400))"))
    print("GRACIAS", "\n".join(visible(page)[9:40]))
    for i in range(6):
        nb = page.locator("[role=dialog] button", has_text=re.compile(r"^(Siguiente|Continuar|Hecho|Listo|Empezar|Entendido)$"))
        if not nb.count():
            break
        print("INST", i, page.evaluate("() => [...document.querySelectorAll('[role=dialog] button')].map(b => b.innerText.trim())"))
        nb.last.click()
        page.wait_for_timeout(600)
        shot(page, f"8-inst{i + 1}")
    page.keyboard.press("Escape")
    page.wait_for_timeout(600)
    shot(page, "8b-gracias-sin-dialogo")
    page.mouse.wheel(0, 500)
    page.wait_for_timeout(700)
    shot(page, "8c-gracias-abajo")
    page.goto(BASE + "/mine", wait_until="networkidle")
    page.wait_for_timeout(2000)
    shot(page, "9-mine")
    print("MINE dialogs", page.evaluate("() => [...document.querySelectorAll('[role=dialog]')].map(d => d.innerText.slice(0, 200))"))
    print("MINE", "\n".join(visible(page)[9:40]))
    b.close()
