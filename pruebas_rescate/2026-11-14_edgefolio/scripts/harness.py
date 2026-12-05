"""Lo común de los recorridos: el navegador, las capturas y el registro de pasos.

Cada paso apunta qué se hizo, qué salió, su marca (✅ ❌ 🟡) y su captura en
``resultados/<herramienta>.json``; el informe se escribe a partir de ahí.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "capturas"
RESULTS = ROOT / "resultados"
FIXTURES = ROOT / "fixtures"
DESKTOP = {"width": 1280, "height": 860}
MOBILE = {"width": 390, "height": 844}


class Run:
    def __init__(self, tool, base):
        self.tool, self.base = tool, base.rstrip("/")
        self.steps = []
        self.n = 0
        SHOTS.mkdir(parents=True, exist_ok=True)
        RESULTS.mkdir(parents=True, exist_ok=True)
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch()
        self.console = []

    def context(self, mobile=False, dark=False, locale="es-ES", **kw):
        options = dict(viewport=MOBILE if mobile else DESKTOP, locale=locale, accept_downloads=True,
                       color_scheme="dark" if dark else "light", **kw)
        if mobile:
            options.update(device_scale_factor=2, is_mobile=True, has_touch=True)
        ctx = self.browser.new_context(**options)
        ctx.set_default_timeout(20000)
        return ctx

    def page(self, ctx):
        page = ctx.new_page()
        page.on("console", lambda m: self.console.append((m.type, m.text)) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.console.append(("pageerror", str(e))))
        return page

    def url(self, path):
        return self.base + path

    def shot(self, page, name, full=False):
        self.n += 1
        file = f"{self.tool}_{self.n:02d}_{name}.png"
        try:
            page.screenshot(path=str(SHOTS / file), full_page=full)
        except Exception as exc:  # noqa: BLE001
            print("  (captura falló:", exc, ")")
            return None
        return file

    def step(self, title, did, got, mark, shot=None, note=""):
        self.steps.append({"title": title, "did": did, "got": got, "mark": mark, "shot": shot, "note": note})
        print(f"[{mark}] {title} — {got}" + (f"  ({shot})" if shot else ""))
        self.save()

    def save(self):
        (RESULTS / f"{self.tool}.json").write_text(json.dumps(self.steps, ensure_ascii=False, indent=1),
                                                   encoding="utf-8")

    def close(self):
        self.save()
        self.browser.close()
        self.pw.stop()


def text_of(page, selector="body", limit=400):
    try:
        value = page.locator(selector).first.inner_text(timeout=4000)
    except Exception:  # noqa: BLE001
        return ""
    return re.sub(r"\s+", " ", value).strip()[:limit]


def visible_text(page, needle):
    try:
        return page.get_by_text(needle, exact=False).first.is_visible()
    except Exception:  # noqa: BLE001
        return False


def flask(repo, *args, env=None):
    """Un comando del núcleo en la herramienta: ``flask --app app zt credits grant …``."""
    base = Path(r"C:\Users\leci\Documents\tuisku") / repo
    full_env = dict(os.environ, **(env or {}))
    # app.py carga el .env sólo con python app.py: aquí, a mano.
    for line in (base / ".env").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            full_env.setdefault(key.strip(), value.strip())
    out = subprocess.run([str(base / ".venv" / "Scripts" / "flask.exe"), "--app", "app", *args], cwd=base,
                         capture_output=True, text=True, encoding="utf-8", errors="replace", env=full_env)
    return (out.stdout + out.stderr).strip()


def register(page, base, email, password="CAMBIAR-clave-de-prueba", next_path=None):
    """Darse de alta con el formulario del núcleo."""
    page.goto(base + "/register" + (f"?next={next_path}" if next_path else ""))
    page.fill("input[name=email]", email)
    for name in ("password", "password2", "confirm", "password_confirm"):
        loc = page.locator(f"input[name={name}]")
        if loc.count():
            loc.first.fill(password)
    boxes = page.locator("form input[type=checkbox]")
    for i in range(boxes.count()):
        if boxes.nth(i).is_visible():
            boxes.nth(i).check()
    page.locator("form[action$='/register'] button[type=submit], form[action*='/register?'] button[type=submit]").first.click()
    page.wait_for_load_state("networkidle")


def login(page, base, email, password="CAMBIAR-clave-de-prueba"):
    page.goto(base + "/login")
    page.fill("input[name=email]", email)
    page.fill("input[name=password]", password)
    page.locator("form[action$='/login'] button[type=submit], form[action*='/login?'] button[type=submit]").first.click()
    page.wait_for_load_state("networkidle")


def close_tour(page):
    """Cierra el tutorial del núcleo si está abierto (Esc)."""
    for _ in range(2):
        try:
            dialog = page.locator("[data-zt-tour], .zt-tour, dialog[open]")
            if dialog.count() and dialog.first.is_visible():
                page.keyboard.press("Escape")
                time.sleep(0.4)
        except Exception:  # noqa: BLE001
            pass


def accept_cookies(page):
    """El aviso de cookies: la opción que menos guarda (sólo las necesarias)."""
    for label in ("Solo necesarias", "Sólo necesarias", "Rechazar", "Solo las necesarias", "Necesarias"):
        btn = page.get_by_role("button", name=re.compile(label, re.I))
        if btn.count() and btn.first.is_visible():
            btn.first.click()
            return True
    return False
