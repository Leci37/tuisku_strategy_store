# -*- coding: utf-8 -*-
"""Fuera de cámara: capturas de Lite, Pro, Comparar, la ficha y Cómo decide, para escribir el guion
con los rótulos que de verdad se ven. No compra nada.

    ../../../../tuisku_strategy_store/.venv/Scripts/python -X utf8 explorar.py
"""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5206"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "capturas"
OUT.mkdir(exist_ok=True)
VIEW = {"width": 1366, "height": 768}
S = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))


def shot(page, name):
    page.screenshot(path=str(OUT / f"{name}.png"))


def texts(page, sel="button, a, input, h1, h2, h3, label"):
    return page.evaluate("""(sel) => [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect();
        return e.offsetParent && r.top < 768 && r.bottom > 0; })
      .map(e => e.tagName + ' | ' + (e.getAttribute('title')||e.getAttribute('aria-label')||'') + ' | ' + (e.innerText||e.placeholder||'').trim().replace(/\\s+/g,' ').slice(0,70))""", sel)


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
    page.wait_for_timeout(1500)
    shot(page, "e1-lite")
    print("LITE", *texts(page)[:60], sep="\n  ")
    page.mouse.wheel(0, 700)
    page.wait_for_timeout(900)
    shot(page, "e2-lite-abajo")
    print("LITE ABAJO", *texts(page)[:60], sep="\n  ")
    page.mouse.wheel(0, 700)
    page.wait_for_timeout(900)
    shot(page, "e3-lite-abajo2")
    # Pro
    page.mouse.wheel(0, -3000)
    page.wait_for_timeout(500)
    pro = page.get_by_role("radio", name=re.compile("Pro"))
    print("PRO radio", pro.count())
    if pro.count():
        pro.first.click()
    page.wait_for_timeout(1800)
    shot(page, "e4-pro")
    print("PRO", *texts(page)[:90], sep="\n  ")
    page.mouse.wheel(0, 600)
    page.wait_for_timeout(900)
    shot(page, "e5-pro-abajo")
    print("PRO ABAJO", *texts(page)[:60], sep="\n  ")
    # vista Tabla
    tabla = page.locator("#app button", has_text=re.compile(r"^\s*Tabla\s*$"))
    print("TABLA", tabla.count())
    if tabla.count():
        page.mouse.wheel(0, -3000)
        tabla.first.click()
        page.wait_for_timeout(1500)
        shot(page, "e6-pro-tabla")
        print("TABLA", *texts(page)[:80], sep="\n  ")
    b.close()
