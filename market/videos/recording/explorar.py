# -*- coding: utf-8 -*-
"""Fuera de cámara: recorre lo que va a salir en los vídeos de Edgefolio y saca capturas a
../capturas/ para escribir las escenas (los selectores, los textos de verdad). Sale del
explorar.py de md_pdf. Chromium sin ventana.

    python -X utf8 explorar.py admin | usuario
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5205"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "capturas"
OUT.mkdir(exist_ok=True)
VIEW = {"width": 1366, "height": 768}
S = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))


def cookies(which):
    c = S[f"{which}_cookie"]
    return [{**c, "domain": "127.0.0.1", "path": "/", "httpOnly": True, "sameSite": "Lax"},
            {"name": "zt_consent", "value": "none", "domain": "127.0.0.1", "path": "/", "sameSite": "Lax"}]


def admin(page):
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(1500)
    page.click(".app-account-btn")
    page.wait_for_timeout(500)
    print("MENU", page.evaluate("() => [...document.querySelectorAll('a.menu-item, .menu-item')].map(a => (a.getAttribute('href')||'') + ' | ' + a.innerText.trim())"))
    page.screenshot(path=str(OUT / "a0-menu.png"))
    page.goto(BASE + "/zt/admin", wait_until="networkidle")
    page.screenshot(path=str(OUT / "a1-metricas.png"), full_page=True)
    print("TABS", page.evaluate("() => [...document.querySelectorAll('a.account-tab')].map(a => a.getAttribute('href') + ' | ' + a.innerText.trim())"))
    print("METRICAS", page.evaluate("() => document.querySelector('main').innerText.slice(0, 1800)"))
    hrefs = page.evaluate("() => [...document.querySelectorAll('a.account-tab')].map(a => a.getAttribute('href'))")
    for n, href in enumerate([h for h in hrefs if h.startswith('/zt/admin/')], 2):
        page.goto(BASE + href, wait_until="networkidle")
        page.screenshot(path=str(OUT / f"a{n}-{href.rsplit('/', 1)[1]}.png"), full_page=True)
        print("====", href, "\n", page.evaluate("() => document.querySelector('main').innerText.slice(0, 900)"))


def user(page):
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(2500)
    page.screenshot(path=str(OUT / "u1-lite.png"))
    print("DIALOG", page.evaluate("() => [...document.querySelectorAll('[role=dialog], dialog')].map(d => d.innerText.slice(0, 300))"))
    print("BUTTONS", page.evaluate("() => [...document.querySelectorAll('button, a')].filter(e => e.offsetParent).map(e => (e.getAttribute('data-sf')||'') + ' | ' + (e.getAttribute('aria-label')||'') + ' | ' + e.innerText.trim().slice(0,40)).slice(0, 80)"))


if __name__ == "__main__":
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport=VIEW, locale="es-ES")
        which = sys.argv[1] if len(sys.argv) > 1 else "usuario"
        ctx.add_cookies(cookies("admin" if which == "admin" else "user"))
        if which == "admin":
            ctx.add_init_script("try { localStorage.setItem('edgefolio-tour-v1', '1'); } catch (e) {}")
        (admin if which == "admin" else user)(ctx.new_page())
        b.close()
