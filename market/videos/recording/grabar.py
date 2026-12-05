# -*- coding: utf-8 -*-
"""Graba en vídeo los dos recorridos de Edgefolio: el de quien compra (docs/FLUJO_USUARIO.md:
el recorrido de bienvenida, Lite, la búsqueda, la ficha, Cómo decide, el carrito, «Pagar»,
Gracias y Mis estrategias) y el de quien administra (docs/FLUJO_ADMINISTRADOR.md: el panel
del núcleo). Sigue docs/estandar/VIDEO.md del núcleo; sale del grabar.py de md_pdf
(pruebas/2026-11-24_md_pdf_video/scripts/), con el arreglo de exam_c1 en press() (un clic que
cambia de página).

    ..\\..\\..\\tuisku_strategy_store\\.venv\\Scripts\\python -X utf8 grabar.py [usuario] [admin]

Necesita servir.py en marcha (http://127.0.0.1:5205: datos nuevos, el PayPal de prueba y las
cuentas usuario@pruebas.test y admin@pruebas.test con su sesión). Un Chromium sin ventana para
los dos y un contexto por recorrido, a 1366 × 768. Deja en ../video/, por recorrido:

- <nombre>.raw.webm      lo que graba Playwright, sin recortar;
- <nombre>.tiempos.json  cada frase de la voz con su segundo de inicio y de fin
  (montar.py los pasa al vídeo recortado).

Sólo el recorrido de la guía, despacio. Cada escena es una frase de la voz: apunta su hora,
hace lo suyo (el cursor dibujado va hasta lo que se pulsa y lo pulsa de verdad) y, si a su
frase le falta tiempo, espera (sus palabras ÷ 2,5 segundos y un respiro).
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5205"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video"
OUT.mkdir(exist_ok=True)
SESSIONS = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))
VIEW = {"width": 1366, "height": 768}
WORDS_PER_S, BREATH = 2.5, 0.9
SLOW = 250
TOUR_SEEN = "try { localStorage.setItem('edgefolio-tour-v1', '1'); } catch (e) {}"

CURSOR = ('<svg width="26" height="26" viewBox="0 0 24 24"><path d="M3 2 L3 19 L7.5 14.8 L10.6 21.6 L13.6 20.3 '
          'L10.6 13.6 L16.8 13.6 Z" fill="#16263a" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>')
#: El cursor va en la capa de arriba (popover): también encima de un diálogo.
STAGE_CSS = """
#rec-cursor { position: fixed; inset: 0 auto auto 0; margin: 0; padding: 0; border: 0; background: none;
  overflow: visible; pointer-events: none; width: 26px; height: 26px;
  transition: transform .8s cubic-bezier(.3, .7, .3, 1); }
#rec-cursor svg { display: block; filter: drop-shadow(0 2px 3px rgba(0, 0, 0, .35)); }
#rec-cursor::after { content: ""; position: absolute; left: -10px; top: -10px; width: 20px; height: 20px;
  border-radius: 50%; background: rgba(37, 99, 235, .45); opacity: 0; transform: scale(.4); }
#rec-cursor.is-press::after { animation: rec-press .5s ease-out; }
@keyframes rec-press { 0% { opacity: .9; transform: scale(.4); } 100% { opacity: 0; transform: scale(2.4); } }
.rec-glow { box-shadow: 0 0 0 4px rgba(37, 99, 235, .30), 0 8px 24px rgba(37, 99, 235, .25) !important; }
"""


def need(text: str) -> float:
    """Los segundos que necesita una frase leída con calma (una sigla, una palabra por letra)."""
    words = sum(len(w) if w.isupper() and len(w) > 1 else 1 for w in re.findall(r"\w+", text))
    return words / WORDS_PER_S + BREATH


class Stage:
    """El cursor dibujado y el reloj de la voz de una página que se graba."""

    def __init__(self, page, born: float):
        self.page, self.born = page, born
        self.lines: list[dict] = []
        self._scene = None
        self.x, self.y = 683, 384

    def setup(self):
        self.page.add_style_tag(content=STAGE_CSS)
        self.page.evaluate("""([svg, x, y]) => {
          const c = document.createElement('div'); c.id = 'rec-cursor'; c.popover = 'manual'; c.innerHTML = svg;
          c.style.transition = 'none'; c.style.transform = `translate(${x}px, ${y}px)`;
          document.documentElement.append(c); c.showPopover();
          requestAnimationFrame(() => { c.style.transition = ''; }); }""", [CURSOR, self.x, self.y])

    def raise_cursor(self):
        """Un diálogo modal nuevo se pone encima del cursor: el cursor vuelve arriba."""
        self.page.evaluate("() => { const c = document.getElementById('rec-cursor'); if (c) { c.hidePopover(); c.showPopover(); } }")

    def goto(self, path: str):
        self.page.goto(BASE + path, wait_until="networkidle")
        self.setup()

    def arrived(self):
        self.page.wait_for_load_state("networkidle")
        if not self.page.evaluate("() => !!document.getElementById('rec-cursor')"):
            self.setup()

    # ── el reloj de la voz ──
    def scene(self, sid: str, sees: str, says: str, extra: float = 0):
        self.end()
        now = time.monotonic() - self.born
        self._scene = {"id": sid, "start": round(now, 2), "sees": sees, "says": says, "extra": extra}
        print(f"{now:6.1f}s  {sid}: {says}", flush=True)

    def end(self):
        if not self._scene:
            return
        s = self._scene
        left = s.pop("extra") + s["start"] + need(s["says"]) - (time.monotonic() - self.born)
        if left > 0:
            self.page.wait_for_timeout(int(left * 1000))
        s["end"] = round(time.monotonic() - self.born, 2)
        self.lines.append(s)
        self._scene = None

    # ── el cursor ──
    def move(self, x, y, ms=None):
        self.x, self.y = x, y
        self.page.evaluate("""([x, y, ms]) => { const c = document.getElementById('rec-cursor');
          c.style.transitionDuration = ms == null ? '' : ms + 'ms';
          c.style.transform = `translate(${x}px, ${y}px)`; }""", [x, y, ms])
        self.page.mouse.move(x, y)

    def point(self, target, pause=900, at=(.55, .6), glow=True):
        loc = self.page.locator(target).first if isinstance(target, str) else target.first
        loc.scroll_into_view_if_needed()
        box = loc.bounding_box()
        if glow:
            loc.evaluate("e => { document.querySelectorAll('.rec-glow').forEach(g => g.classList.remove('rec-glow'));"
                         " e.classList.add('rec-glow'); }")
        self.move(box["x"] + box["width"] * at[0], box["y"] + box["height"] * at[1])
        self.page.wait_for_timeout(pause)

    def unglow(self):
        try:
            self.page.evaluate("() => document.querySelectorAll('.rec-glow').forEach(e => e.classList.remove('rec-glow'))")
        except Exception:   # el clic ya cambió de página: no queda nada encendido
            pass

    def ring(self):
        self.page.evaluate("""() => { const c = document.getElementById('rec-cursor');
          c.classList.remove('is-press'); void c.offsetWidth; c.classList.add('is-press'); }""")

    def press(self, target):
        self.ring()
        (self.page.locator(target).first if isinstance(target, str) else target.first).click()
        self.unglow()

    def scroll_to(self, selector, top=110, ms=1100):
        """Baja (o sube) la página poco a poco hasta que ``selector`` quede a ``top`` px de arriba."""
        self.page.evaluate("""([sel, top, ms]) => new Promise(done => {
          const box = document.scrollingElement, from = box.scrollTop;
          const to = Math.max(0, document.querySelector(sel).getBoundingClientRect().top + from - top);
          const t0 = performance.now();
          const step = now => { const k = Math.min(1, (now - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(2 - 2 * k, 2) / 2;
            box.scrollTop = from + (to - from) * e; if (k < 1) requestAnimationFrame(step); else done(); };
          requestAnimationFrame(step); })""", [selector, top, ms])

    def scroll_by(self, dy, ms=1100):
        self.page.evaluate("""([dy, ms]) => new Promise(done => {
          const box = document.scrollingElement, from = box.scrollTop, to = Math.max(0, from + dy), t0 = performance.now();
          const step = now => { const k = Math.min(1, (now - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(2 - 2 * k, 2) / 2;
            box.scrollTop = from + (to - from) * e; if (k < 1) requestAnimationFrame(step); else done(); };
          requestAnimationFrame(step); })""", [dy, ms])

    def menu(self, href: str):
        """Abre el menú de la cuenta y pulsa su entrada ``href``."""
        self.point(".app-account-btn", pause=700)
        self.press(".app-account-btn")
        item = f"a.menu-item[href='{href}']"
        self.page.wait_for_selector(item, state="visible")
        self.point(item, pause=700)
        self.press(item)
        self.arrived()


def button(page, text: str):
    return page.locator("#app button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


def dialog_button(page, text: str):
    return page.locator("[role=dialog] button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


def user_flow(st: Stage):
    """Con la sesión de usuario@pruebas.test: de la llegada a Mis estrategias, comprando una."""
    page = st.page
    st.goto("/")
    page.get_by_role("dialog").wait_for()
    page.wait_for_timeout(900)
    st.raise_cursor()
    lead = time.monotonic() - st.born

    st.scene("U1", "La tienda, la primera vez: el recorrido de bienvenida, paso 1, «Elige un mercado»",
             "Esto es Edgefolio: estrategias para TradingView, con su backtest, listas para descargar.", extra=0.6)
    page.wait_for_timeout(1500)
    st.point(dialog_button(page, "Continuar"), pause=900)
    st.end()
    st.press(dialog_button(page, "Continuar"))
    page.wait_for_timeout(600)

    st.scene("U2", "Paso 2, «Lee la curva»",
             "Cada curva es el backtest de la estrategia. Y ten presente el aviso: el pasado no promete el futuro.")
    page.wait_for_timeout(1200)
    st.point(dialog_button(page, "Continuar"), pause=900)
    st.end()
    st.press(dialog_button(page, "Continuar"))
    page.wait_for_timeout(600)

    st.scene("U3", "Paso 3, «Compra y cárgala en TradingView»; pulsa «Empezar»",
             "Pagas con PayPal, descargas el script y lo pegas en TradingView.")
    page.wait_for_timeout(1000)
    st.point(dialog_button(page, "Empezar"), pause=900)
    st.press(dialog_button(page, "Empezar"))
    page.wait_for_timeout(600)
    page.get_by_role("dialog").wait_for(state="detached")
    page.wait_for_timeout(1200)

    st.scene("U4", "Lite: la cabecera, las pestañas y el aviso de sobreajuste",
             "En Lite tienes las destacadas, los packs y un aviso claro de entre cuántas estrategias probadas se eligieron estas.")
    risk = page.locator("#app", has_text="Riesgo de sobreajuste").get_by_text("Riesgo de sobreajuste").first
    st.point(risk, pause=1200, at=(.5, .5))
    st.unglow()

    st.scene("U5", "Escribe «NVDA» en el buscador",
             "Busca un mercado que conozcas, por ejemplo NVIDIA.")
    st.scroll_to("input[data-search=lite]", top=240, ms=900)
    st.point("input[data-search=lite]", pause=600, at=(.3, .5))
    page.locator("input[data-search=lite]").click()
    page.locator("input[data-search=lite]").press_sequentially("NVDA", delay=140)
    page.get_by_text(re.compile(r"^Mostrando \d+ de \d+")).first.wait_for()
    st.unglow()
    page.wait_for_timeout(800)

    st.scene("U6", "Las dos estrategias de NVDA: su curva, su acierto, sus operaciones, su nota y su precio",
             "Cada tarjeta enseña su curva, su tasa de acierto, sus operaciones y una nota: cuánta prueba respalda el backtest.")
    card = page.locator("#app [title='Ficha de la estrategia']").first
    card.scroll_into_view_if_needed()
    st.scroll_by(260, ms=900)
    st.point(card, pause=1300, at=(.5, .45), glow=False)
    # la nota de la primera tarjeta (una letra sola); si no se encuentra, no se señala
    grade = card.locator("xpath=ancestor::*[.//button[normalize-space()='Comprar']][1]").get_by_text(
        re.compile(r"^[ABCD]$")).first
    if grade.count() and grade.is_visible():
        st.point(grade, pause=1000, at=(.5, .5))
    else:
        print("sin nota", flush=True)
    st.unglow()

    st.scene("U7", "Pulsa «Ficha técnica» en la primera",
             "Abre su ficha técnica para ver los resultados completos.", extra=0.8)
    chip = button(page, "Ficha técnica")
    st.point(chip, pause=900)
    st.press(chip)
    page.wait_for_url("**/s/**")
    st.arrived()
    page.wait_for_timeout(1000)

    st.scene("U8", "La ficha: el precio, «Añadir al carrito», el aviso y, más abajo, los gráficos y los resultados",
             "Aquí están su precio, los gráficos, los resultados del backtest y el principio del script.")
    page.wait_for_timeout(900)
    st.scroll_by(640, ms=1500)
    page.wait_for_timeout(1500)
    st.scroll_by(-640, ms=1200)

    st.scene("U9", "La pestaña «Cómo decide»: el árbol de decisión",
             "En Cómo decide ves su árbol de decisión: qué mira para comprar o vender. Al comprarla, lo ves entero.",
             extra=0.8)
    tab = button(page, "Cómo decide")
    st.point(tab, pause=800)
    st.press(tab)
    page.wait_for_url("**/tree")
    page.wait_for_timeout(1300)
    st.scroll_by(420, ms=1400)
    page.wait_for_timeout(1600)
    st.scroll_by(-420, ms=1000)

    st.scene("U10", "Pulsa «Añadir al carrito»",
             "¿Te convence? Añádela al carrito.", extra=1.2)
    add = button(page, "Añadir al carrito")
    st.point(add, pause=900)
    st.press(add)
    button(page, "En el carrito").first.wait_for()
    page.wait_for_timeout(700)

    st.scene("U11", "Vuelve a la tienda: el carrito, abajo, con lo que se paga con PayPal y la fila de confianza",
             "En el carrito ves el total, lo que pagas con PayPal y cuánto valen los enlaces de descarga.", extra=0.5)
    back = button(page, "Volver a la tienda")
    st.point(back, pause=700)
    st.press(back)
    page.wait_for_url(re.compile(r"/(\?.*)?$"))
    page.wait_for_timeout(1300)
    st.point("[data-sf-cart]", pause=1600, at=(.5, .55), glow=False)

    st.scene("U12", "Pulsa «Pagar» (el PayPal de prueba lleva directo a Gracias)",
             "Pulsa Pagar y paga con PayPal.")
    pay = button(page, "Pagar")
    st.point(pay, pause=900)
    st.press(pay)
    page.wait_for_url("**/thanks**", timeout=20000)
    page.get_by_role("dialog").wait_for()
    st.arrived()
    st.raise_cursor()
    page.wait_for_timeout(900)

    st.scene("U13", "Gracias: el pago hecho y el tutorial de instalación, paso 1 «Descarga y copia el script»",
             "Pagado. Tus descargas están listas, y este tutorial te enseña a instalarla en TradingView paso a paso.",
             extra=0.5)
    page.wait_for_timeout(1600)
    for _ in range(2):
        st.point(dialog_button(page, "Continuar"), pause=700)
        st.press(dialog_button(page, "Continuar"))
        page.wait_for_timeout(1300)

    st.scene("U14", "Cierra el tutorial: las descargas (.pine, .zip) y «Ir a Mis estrategias»",
             "Cuando quieras, cierra el tutorial: aquí tienes el script y un zip con sus reglas.")
    close = page.locator("[role=dialog] button[aria-label='Cerrar el tutorial']")
    st.point(close, pause=700)
    st.press(close)
    page.get_by_role("dialog").wait_for(state="detached")
    page.wait_for_timeout(600)
    st.point(page.locator("#app a", has_text=re.compile(r"^\s*\.pine\s*$")), pause=900)
    st.unglow()

    st.scene("U15", "Pulsa «Ir a Mis estrategias»: la estrategia comprada, con su .pine, su .zip y su enlace",
             "Y todo queda en Mis estrategias, con su enlace, por si lo vuelves a necesitar.", extra=1.0)
    mine = button(page, "Ir a Mis estrategias")
    st.point(mine, pause=800)
    st.press(mine)
    page.wait_for_url("**/mine**")
    st.arrived()
    page.wait_for_timeout(1200)
    bought = page.locator("#app a", has_text=re.compile(r"^\s*\.pine\s*$")).first
    bought.scroll_into_view_if_needed()
    st.point(bought, pause=1400, at=(.5, .5), glow=False)
    st.end()
    page.wait_for_timeout(1200)
    return lead


def admin_flow(st: Stage):
    """Quien administra tuisku, con su sesión abierta: el panel del núcleo con la tienda."""
    page = st.page
    st.goto("/")
    page.wait_for_timeout(1200)
    lead = time.monotonic() - st.born

    st.scene("A1", "La tienda con la sesión de quien administra; abre «Métricas» en el menú de la cuenta",
             "Si administras tuisku, el panel de Edgefolio está en el menú de tu cuenta: Métricas.", extra=1.1)
    page.wait_for_timeout(900)
    st.menu("/zt/admin")
    page.wait_for_timeout(900)

    st.scene("A2", "«Métricas»: elige la herramienta «edgefolio»; las cuentas y los mensajes de contacto",
             "Aquí ves las cuentas y los mensajes de cada herramienta. Las ventas con PayPal de la tienda todavía no salen aquí.",
             extra=0.5)
    tool = page.locator("main select").filter(has=page.locator("option", has_text=re.compile(r"^\s*edgefolio\s*$")))
    if tool.count():
        st.point(tool, pause=800)
        st.ring()
        with page.expect_navigation(wait_until="networkidle", timeout=8000):
            tool.first.select_option(label="edgefolio")
        st.arrived()
    else:
        print("sin el desplegable de la herramienta", flush=True)
    page.wait_for_timeout(1500)
    st.scroll_by(380, ms=1200)
    page.wait_for_timeout(1300)
    st.scroll_by(-380, ms=900)

    st.scene("A3", "«Sistema»: las tres tareas de la tienda, con su hora y su próxima vez",
             "En Sistema están las tareas de la tienda: los cambios de moneda, los avisos de las favoritas y la limpieza de cada noche.",
             extra=0.5)
    tab = "a.account-tab[href='/zt/admin/system']"
    st.point(tab, pause=700)
    st.press(tab)
    st.arrived()
    page.wait_for_timeout(900)
    st.point(page.locator("main").get_by_text("send_alerts").first, pause=1500, at=(.5, .5), glow=False)

    st.scene("A4", "«Sistema», más abajo: quién administra y lo que pasa al borrar una cuenta",
             "Más abajo, quién administra y qué pasa cuando alguien borra su cuenta.", extra=1.8)
    st.scroll_by(330, ms=1300)
    page.wait_for_timeout(1500)
    st.scroll_by(-330, ms=900)

    for sid, href, sees, says, more in [
        ("A5", "/zt/admin/audit", "«Registro»: lo sensible, con quién y cuándo",
         "En Registro, lo importante que ha pasado: quién y cuándo.", 1.5),
        ("A6", "/zt/admin/contact", "«Mensajes de contacto»",
         "Y aquí contestas los mensajes que llegan por Contacto.", 0.5),
    ]:
        st.scene(sid, sees, says, extra=more)
        tab = f"a.account-tab[href='{href}']"
        st.point(tab, pause=700)
        st.press(tab)
        st.arrived()
        page.wait_for_timeout(1400)

    st.scene("A7", "«Volver a la app»: otra vez la tienda",
             "Y con Volver a la app, estás otra vez en la tienda.")
    back = page.locator("a", has_text=re.compile(r"Volver a la app"))
    st.point(back, pause=800)
    st.press(back)
    st.arrived()
    page.wait_for_timeout(1500)
    st.end()
    page.wait_for_timeout(1000)
    return lead


def record(browser, name: str, flow, cookies=(), init=None):
    tmp = OUT / f"_tmp_{name}"
    ctx = browser.new_context(viewport=VIEW, device_scale_factor=1, locale="es-ES", accept_downloads=True,
                              record_video_dir=str(tmp), record_video_size=VIEW)
    if cookies:
        ctx.add_cookies(list(cookies))
    if init:
        ctx.add_init_script(init)
    page = ctx.new_page()
    st = Stage(page, time.monotonic())
    lead = flow(st)
    total = time.monotonic() - st.born
    video = page.video
    ctx.close()
    raw = OUT / f"{name}.raw.webm"
    Path(video.path()).replace(raw)
    tmp.rmdir()
    meta = {"lead": round(lead, 2), "total": round(total, 2), "lines": st.lines}
    (OUT / f"{name}.tiempos.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"listo: {raw.name}, {total:.1f} s, recorte {lead:.1f} s", flush=True)


def cookies(who: str):
    return [{**SESSIONS[f"{who}_cookie"], "domain": "127.0.0.1", "path": "/", "httpOnly": True, "sameSite": "Lax"},
            {"name": "zt_consent", "value": "none", "domain": "127.0.0.1", "path": "/", "sameSite": "Lax"}]


def main(which):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(slow_mo=SLOW)   # sin ventana: el escritorio es compartido
        if "usuario" in which:
            record(browser, "edgefolio_usuario_escritorio", user_flow, cookies("user"))
        if "admin" in which:
            record(browser, "edgefolio_admin_escritorio", admin_flow, cookies("admin"), init=TOUR_SEEN)
        browser.close()


if __name__ == "__main__":
    import sys
    main(sys.argv[1:] or ["usuario", "admin"])
