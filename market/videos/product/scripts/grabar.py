# -*- coding: utf-8 -*-
"""Graba el vídeo de producto de Edgefolio (pruebas/2026-11-29_videos_producto/BRIEF.md): el recorrido
de la guía de usuario (docs/FLUJO_USUARIO.md) contado para quien aún no la usa, una frase por escena.
Sale de pruebas/2026-11-24_edgefolio_video/scripts/grabar.py y del grabar_usuario.py de SolarVillage.

    ../../../../tuisku_strategy_store/.venv/Scripts/python -X utf8 grabar.py

Necesita servir.py en marcha (http://127.0.0.1:5206: datos nuevos, el PayPal de prueba y la cuenta
usuario@pruebas.test con su sesión). Un Chromium sin ventana y un contexto, a 1366 × 768. Deja en ../video/:

- edgefolio_producto.raw.webm      lo que graba Playwright, sin recortar;
- edgefolio_producto.tiempos.json  cada frase con su segundo de inicio y de fin, lo que se ve y lo que
  se comprobó que estaba en la página (montar.py lo pasa al vídeo recortado).

Cada escena apunta su hora, hace lo suyo (el cursor dibujado va hasta lo que se pulsa y lo pulsa de
verdad) y, si a su frase le falta tiempo, espera: sus palabras ÷ 2,9 s y un respiro. En cada escena se
comprueba que lo que nombra la voz está a la vista (``st.check``): si algo no está, se cambia el guion.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5206"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video"
OUT.mkdir(exist_ok=True)
SESSIONS = json.loads((ROOT / "datos" / "sesiones.json").read_text(encoding="utf-8"))
VIEW = {"width": 1366, "height": 768}
WORDS_PER_S, BREATH = 2.9, 0.9
SLOW = 0
#: Entre la cifra y el «%», la tienda pone un espacio duro.
VOLUME15 = re.compile(r"15\s*%\s*de descuento por volumen")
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
    """Los segundos que necesita una frase (una sigla, una palabra por letra)."""
    words = sum(len(w) if w.isupper() and len(w) > 1 else 1 for w in re.findall(r"\w+", text))
    return words / WORDS_PER_S + BREATH


class Stage:
    """El cursor dibujado, el reloj de la voz y lo comprobado de una página que se graba."""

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

    def arrived(self):
        self.page.wait_for_load_state("networkidle")
        if not self.page.evaluate("() => !!document.getElementById('rec-cursor')"):
            self.setup()

    # ── el reloj de la voz ──
    def scene(self, sid: str, sees: str, says: str, extra: float = 0):
        self.end()
        now = time.monotonic() - self.born
        self._scene = {"id": sid, "start": round(now, 2), "sees": sees, "says": says, "extra": extra, "checks": {}}
        print(f"{now:6.1f}s  {sid}: {says}", flush=True)

    def hold(self):
        """Espera a que la frase de la escena haya tenido su tiempo (lo de después va tras la voz)."""
        s = self._scene
        left = s["extra"] + s["start"] + need(s["says"]) - (time.monotonic() - self.born)
        if left > 0:
            self.page.wait_for_timeout(int(left * 1000))

    def end(self):
        if not self._scene:
            return
        self.hold()
        s = self._scene
        s.pop("extra")
        s["end"] = round(time.monotonic() - self.born, 2)
        self.lines.append(s)
        self._scene = None

    def check(self, *items):
        """Lo que nombra la voz, a la vista ahora: un texto (trozo, sin mayúsculas), ("exact", texto),
        ("title", texto), ("label", texto) o ("placeholder", texto)."""
        for item in items:
            kind, text = item if isinstance(item, tuple) else ("text", item)
            label = text.pattern if isinstance(text, re.Pattern) else text
            loc = (self.page.get_by_placeholder(text) if kind == "placeholder"
                   else self.page.get_by_title(text) if kind == "title"
                   else self.page.get_by_label(text) if kind == "label"
                   else self.page.get_by_text(text, exact=kind == "exact"))
            ok = False
            for i in range(min(loc.count(), 40)):
                el = loc.nth(i)
                try:
                    if not el.is_visible():
                        continue
                    box = el.bounding_box()
                except Exception:
                    continue
                if box and box["y"] + box["height"] > 0 and box["y"] < VIEW["height"] \
                        and box["x"] + box["width"] > 0 and box["x"] < VIEW["width"]:
                    ok = True
                    break
            self._scene["checks"][label] = ok
            if not ok:
                print(f"   ¡NO SE VE! «{label}»", flush=True)

    # ── el cursor ──
    def move(self, x, y, ms=None):
        self.x, self.y = x, y
        self.page.evaluate("""([x, y, ms]) => { const c = document.getElementById('rec-cursor');
          c.style.transitionDuration = ms == null ? '' : ms + 'ms';
          c.style.transform = `translate(${x}px, ${y}px)`; }""", [x, y, ms])
        self.page.mouse.move(x, y)

    def point(self, target, pause=900, at=(.55, .6), glow=True, scroll=True):
        loc = self.page.locator(target).first if isinstance(target, str) else target.first
        if scroll:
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

    def slide(self, target, frac: float, steps=18):
        """Arrastra un deslizador (input range) hasta ``frac`` de su recorrido."""
        loc = self.page.locator(target).first if isinstance(target, str) else target.first
        loc.scroll_into_view_if_needed()
        box = loc.bounding_box()
        now = loc.evaluate("e => (e.value - e.min) / (e.max - e.min)")
        x0, x1 = box["x"] + 8, box["x"] + box["width"] - 8
        y = box["y"] + box["height"] / 2
        self.move(x0 + (x1 - x0) * now, y)
        self.page.wait_for_timeout(700)
        self.page.mouse.down()
        for n in range(1, steps + 1):
            self.move(x0 + (x1 - x0) * (now + (frac - now) * n / steps), y, ms=60)
            self.page.wait_for_timeout(50)
        self.page.mouse.up()

    def scroll_to(self, selector, top=110, ms=1100):
        """Baja (o sube) la página poco a poco hasta que ``selector`` quede a ``top`` px de arriba."""
        self.page.evaluate("""([sel, top, ms]) => new Promise(done => {
          const box = document.scrollingElement, from = box.scrollTop;
          const to = Math.max(0, document.querySelector(sel).getBoundingClientRect().top + from - top);
          const t0 = performance.now();
          const step = now => { const k = Math.min(1, (now - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(2 - 2 * k, 2) / 2;
            box.scrollTop = from + (to - from) * e; if (k < 1) requestAnimationFrame(step); else done(); };
          requestAnimationFrame(step); })""", [selector, top, ms])

    def scroll_loc(self, loc, top=110, ms=1100):
        """Como scroll_to, con un localizador."""
        loc.first.evaluate("""(el, [top, ms]) => new Promise(done => {
          const box = document.scrollingElement, from = box.scrollTop;
          const to = Math.max(0, el.getBoundingClientRect().top + from - top);
          const t0 = performance.now();
          const step = now => { const k = Math.min(1, (now - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(2 - 2 * k, 2) / 2;
            box.scrollTop = from + (to - from) * e; if (k < 1) requestAnimationFrame(step); else done(); };
          requestAnimationFrame(step); })""", [top, ms])

    def scroll_by(self, dy, ms=1100):
        self.page.evaluate("""([dy, ms]) => new Promise(done => {
          const box = document.scrollingElement, from = box.scrollTop, to = Math.max(0, from + dy), t0 = performance.now();
          const step = now => { const k = Math.min(1, (now - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(2 - 2 * k, 2) / 2;
            box.scrollTop = from + (to - from) * e; if (k < 1) requestAnimationFrame(step); else done(); };
          requestAnimationFrame(step); })""", [dy, ms])


def button(page, text: str):
    return page.locator("#app button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


def count_is(page, n: int):
    """Espera a que el recuento del panel de Pro diga ``n``."""
    page.wait_for_function("""n => [...document.querySelectorAll('#app aside div')]
      .some(d => d.children.length === 0 && d.textContent.trim() === String(n))""", arg=n, timeout=15000)


def dialog_button(page, text: str):
    return page.locator("[role=dialog] button", has_text=re.compile(r"^\s*" + re.escape(text) + r"\s*$"))


def product_flow(st: Stage):
    """Con la sesión de usuario@pruebas.test: Lite, la ficha, Cómo decide, Pro, el carrito, Gracias y
    Mis estrategias; de vuelta a Lite."""
    page = st.page
    page.goto(BASE + "/", wait_until="networkidle")
    st.setup()
    page.get_by_text("Inicio en cripto").first.wait_for()
    page.wait_for_timeout(1200)
    lead = time.monotonic() - st.born

    # ── Lite ──
    st.scene("P01", "Lite: el titular «Estrategias para TradingView» y «Elige un mercado, mira la curva y descarga el Pine Script.»",
             "Una estrategia de TradingView suele venderse como una caja negra; Edgefolio te la abre antes de pagar.")
    st.check("Estrategias para TradingView")
    page.wait_for_timeout(1400)
    st.point("#app h1", pause=1500, at=(.5, .7), glow=False)

    st.scene("P02", "Escribe «NVDA» en el buscador; debajo, las pestañas Destacadas, Tasa de acierto, Acciones, Cripto y Gratis",
             "Busca una empresa, una cripto o un indicador, o tira de las pestañas: Destacadas, Acciones, Cripto, Gratis.")
    st.check(("placeholder", "Busca una empresa, cripto o indicador"), "Destacadas", "Acciones", "Cripto", "Gratis")
    search = "input[data-search=lite]"
    st.point(search, pause=600, at=(.3, .5))
    page.locator(search).click()
    page.locator(search).press_sequentially("NVDA", delay=170)
    page.get_by_text(re.compile(r"^Mostrando \d+ de \d+")).first.wait_for()
    st.unglow()
    page.wait_for_timeout(500)
    tabs = page.locator("#app button", has_text=re.compile(r"^\s*Destacadas\s*$")).first
    st.point(tabs, pause=700, at=(.5, .6), glow=False)
    st.point(button(page, "Gratis"), pause=700, at=(.5, .6), glow=False)

    st.scene("P03", "El aviso «Riesgo de sobreajuste»: «Estas 94 estrategias se eligieron entre 1531 probadas…»",
             "Sin esconder el riesgo: el aviso dice entre cuántas probadas se eligieron y que el pasado no garantiza el futuro.")
    st.point(page.get_by_text("Riesgo de sobreajuste").first, pause=1200, at=(.5, .5), glow=False)
    st.check("Riesgo de sobreajuste", "se eligieron entre 1531 probadas", "Los resultados pasados no garantizan")
    st.point(page.get_by_text(re.compile("1531 probadas")).first, pause=1600, at=(.6, .8), glow=False)

    st.scene("P04", "Los packs: «Top 5 por beneficio», «Inicio en cripto», «Pareja Amazon» y «Arma tu pack»",
             "¿Prefieres un lote? Hay packs, como Inicio en cripto o Pareja Amazon, y puedes armar el tuyo con cinco.")
    st.check("Inicio en cripto", "Pareja Amazon", "Arma tu pack")
    st.point(page.get_by_text("Inicio en cripto").first, pause=1300, at=(.5, .5), glow=False)
    st.point(page.get_by_text("Pareja Amazon").first, pause=1300, at=(.5, .5), glow=False)
    st.point(page.get_by_text("Arma tu pack").first, pause=1300, at=(.5, .5), glow=False)

    st.scene("P05", "Abre el menú del idioma: ocho idiomas (English, 中文, العربية…); los precios, «≈ … €»",
             "En ocho idiomas, del inglés al chino o al árabe, y con el precio aproximado en tu moneda.")
    lang = page.locator("button", has_text=re.compile("Idioma")).first
    st.point(lang, pause=700)
    st.press(lang)
    page.get_by_text("English (US)").first.wait_for()
    page.wait_for_timeout(500)
    st.check("English (US)", "中文", "العربية", "≈ 109 €")
    st.point(page.get_by_text("English (US)").first, pause=700, at=(.4, .5), glow=False)
    st.point(page.get_by_text("العربية").first, pause=900, at=(.4, .5), glow=False)
    st.hold()
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    st.scene("P06", "Baja a las dos tarjetas de NVDA: la curva del backtest, la tasa de acierto y las operaciones",
             "Cada tarjeta enseña su backtest: la curva, la tasa de acierto y cuántas operaciones hizo.")
    card = page.locator("#app [title='Ficha de la estrategia']").first
    st.scroll_loc(card, top=170, ms=1300)
    page.wait_for_timeout(500)
    st.check("Backtest", "Tasa de acierto", "operaciones")
    st.point(card, pause=1200, at=(.5, .6), glow=False)
    acc = page.locator("#app button", has_text=re.compile(r"^\s*Tasa de acierto")).first
    st.point(acc, pause=1100)
    ops = page.locator("#app button", has_text=re.compile(r"^\s*\d+ operaciones")).first
    st.point(ops, pause=1100)
    st.unglow()

    st.scene("P07", "La nota (la letra C) de la primera y su corazón, «Favoritas», que se marca",
             "Una letra, de la A a la D, dice cuánta prueba hay detrás, y el corazón la guarda en favoritas.")
    box = card.locator("xpath=ancestor::*[.//button[@title='Favoritas']][1]")
    grade = box.get_by_text(re.compile(r"^[ABCD]$")).first
    st.check(("exact", grade.inner_text().strip()), ("title", "Favoritas"))
    st.point(grade, pause=1500, at=(.5, .5))
    st.unglow()
    heart = box.locator("button[title='Favoritas']").first
    st.point(heart, pause=900)
    st.press(heart)
    page.wait_for_timeout(900)

    st.scene("P08", "Marca «Comparar» en las dos y abre «Comparar estrategias»: el mejor valor de cada fila, en verde; las quita con su ×",
             "Compara hasta tres, una junto a otra: lo mejor de cada fila sale en verde, y cada una se quita con su aspa.")
    cmps = page.locator("#app button[title='Comparar']")
    st.point(cmps.nth(0), pause=600)
    st.press(cmps.nth(0))
    page.wait_for_timeout(300)
    st.point(cmps.nth(1), pause=600)
    st.press(cmps.nth(1))
    pill = page.locator("#app button", has_text=re.compile(r"Comparar\s*·\s*2"))
    pill.first.wait_for()
    st.point(pill, pause=700)
    st.press(pill)
    page.get_by_role("dialog").wait_for()
    st.raise_cursor()
    page.wait_for_timeout(600)
    st.check("Comparar estrategias", "Hasta 3 estrategias", ("label", "Quitar"))
    st.point(page.locator("[role=dialog] td").nth(1), pause=1500, at=(.5, .5), glow=False)
    st.hold()
    # Se quitan las dos: el diálogo se cierra solo y la píldora se va.
    for _ in range(2):
        x = page.locator("[role=dialog] button[aria-label^='Quitar']").first
        st.point(x, pause=500, glow=False)
        st.press(x)
        page.wait_for_timeout(350)
    page.get_by_role("dialog").wait_for(state="detached")
    page.wait_for_timeout(400)

    # ── La ficha ──
    st.scene("P09", "Pulsa «Ficha técnica»: el precio, «Añadir al carrito», la nota del backtest, los gráficos y los 14 resultados, de «Pérdida máxima» a «Entrenamiento (meses)»",
             "La ficha técnica lo reúne todo: su precio, la nota, los gráficos y catorce resultados del backtest, de la pérdida máxima a los meses de entrenamiento.", extra=0.5)
    chip = box.locator("button", has_text=re.compile(r"^\s*Ficha técnica\s*$")).first
    st.point(chip, pause=800)
    st.press(chip)
    page.wait_for_url("**/s/**")
    st.arrived()
    page.wait_for_timeout(1000)
    st.check("Ficha técnica", "≈ 67 €")
    st.point(page.get_by_text("≈ 67 €").first, pause=900, at=(.5, .5), glow=False)
    st.scroll_by(430, ms=1300)
    page.wait_for_timeout(500)
    st.check(("exact", "Nota"))
    st.point(page.get_by_text("Nota", exact=True).first, pause=900, at=(.5, .5), glow=False)
    st.scroll_loc(page.get_by_text("Resultados del backtest"), top=80, ms=1300)
    page.wait_for_timeout(400)
    st.check("Resultados del backtest", "Gráfico de la estrategia", "Pérdida máxima ($)", "Entrenamiento (meses)")
    st.point(page.get_by_text("Resultados del backtest").first, pause=1200, at=(.5, .5), glow=False)

    st.scene("P10", "Más abajo, «Sobre el indicador», el principio del script y los formatos: Pine Script, Markdown para IA, Python y JavaScript",
             "Lee qué mide su indicador y las primeras líneas, y llévatelo en Pine Script, Markdown para IA, Python o JavaScript.")
    st.scroll_loc(page.get_by_text("Sobre el indicador"), top=90, ms=1300)
    page.wait_for_timeout(600)
    st.check("Sobre el indicador")
    st.point(page.get_by_text("Sobre el indicador").first, pause=1100, at=(.3, .5), glow=False)
    st.scroll_loc(page.get_by_text("Lo que compras: el script completo"), top=330, ms=1600)
    page.wait_for_timeout(400)
    st.check("Pine Script", "Markdown para IA", "Python", "JavaScript")
    for name in ("Pine Script", "Markdown para IA", "Python", "JavaScript"):
        st.point(page.get_by_text(name, exact=True).first, pause=650, at=(.5, .5), glow=False)

    # ── Cómo decide ──
    st.scene("P11", "Arriba, la pestaña «Cómo decide»: los tres pasos y el árbol de decisión",
             "Y lo que casi nadie enseña: Cómo decide, su árbol de decisión, pregunta a pregunta.", extra=0.3)
    st.scroll_to("body", top=0, ms=1000)
    tab = button(page, "Cómo decide")
    st.point(tab, pause=700)
    st.press(tab)
    page.wait_for_url("**/tree")
    page.wait_for_timeout(1300)
    st.check("Cómo decide", "Cada caja hace una pregunta sobre un indicador del gráfico.")
    st.point(page.get_by_text("Cada caja hace una pregunta").first, pause=900, at=(.5, .5), glow=False)
    st.scroll_loc(page.get_by_text("Valores de los indicadores"), top=330, ms=1500)
    page.wait_for_timeout(600)
    st.check("Paso 1", "Puntuación")

    st.scene("P12", "Arrastra el primer deslizador de «Valores de los indicadores»: el camino del árbol cambia",
             "Mueve un valor y sigue el camino, caja a caja, hasta la puntuación que da.", extra=0.5)
    st.check("Valores de los indicadores")
    rng = page.locator("input[type=range]").first
    st.slide(rng, 0.8)
    page.wait_for_timeout(1300)
    st.check("Puntuación")

    st.scene("P13", "Arriba, pulsa «Añadir al carrito»: pasa a «En el carrito»",
             "¿Te convence? Añádela al carrito y mira otras.")
    st.scroll_to("body", top=0, ms=1000)
    add = button(page, "Añadir al carrito")
    st.point(add, pause=800)
    st.press(add)
    button(page, "En el carrito").first.wait_for()
    st.check("En el carrito")
    page.wait_for_timeout(700)

    # ── Pro ──
    st.scene("P14", "Pulsa «Pro»: el panel de filtros con sus histogramas (Precio, Símbolo, Temporalidad, Indicadores) y la franja del carrito",
             "¿Ya operas? En Pro acotas con filtros que traen su histograma: precio, símbolo, temporalidad, indicadores…", extra=0.3)
    pro = page.get_by_role("radio", name=re.compile("Pro"))
    st.point(pro, pause=700)
    st.press(pro)
    page.get_by_text("estrategias mostradas").first.wait_for()
    st.arrived()
    page.wait_for_timeout(600)
    # La búsqueda «NVDA» de Lite sigue en Pro, como una etiqueta: se quita para ver el catálogo entero.
    tag = page.locator("#app button[aria-label^='Quitar']").first
    if tag.count():
        st.point(tag, pause=500, at=(.5, .5), glow=False)
        st.press(tag)
        count_is(page, 94)
        page.wait_for_timeout(500)
    st.check("Precio ($)", "Símbolo", "Temporalidad", "Indicadores")
    st.point(page.get_by_text("Precio ($)").first, pause=900, at=(.5, .5), glow=False)
    st.point(page.locator("#app button", has_text=re.compile(r"^\s*Símbolo")).first, pause=700, at=(.3, .5), glow=False)
    st.point(page.locator("#app button", has_text=re.compile(r"^\s*Temporalidad")).first, pause=700, at=(.3, .5), glow=False)
    st.point(page.locator("#app button", has_text=re.compile(r"^\s*Indicadores")).first, pause=700, at=(.3, .5), glow=False)

    st.scene("P15", "Enciende «Solo GRATIS»: «10 estrategias mostradas»; lo apaga y, callada la voz, añade dos más al carrito",
             "¿Quieres probar antes? Con Solo gratis quedan diez, y te llegan por correo sin pagar nada.")
    free = page.locator("#app button[role=switch]", has_text=re.compile(r"Solo GRATIS")).first
    st.point(free, pause=700, at=(.85, .5))
    st.press(free)
    count_is(page, 10)
    page.wait_for_timeout(600)
    st.check("Solo GRATIS", "estrategias mostradas")
    st.point(page.get_by_text("estrategias mostradas").first, pause=1300, at=(.4, .5), glow=False)
    st.point(free, pause=500, at=(.85, .5), glow=False)
    st.press(free)
    count_is(page, 94)
    st.hold()
    # Los dos de más, aquí y no en P16: la voz de P16 dice «el quince por ciento» a los 3,4 s de empezar, y la
    # franja que lo enseña tiene que estar ya a la vista (con los clics dentro de P16 salía a los 6 s).
    for _ in range(2):
        add = button(page, "Añadir al carrito").first
        st.scroll_loc(add, top=420, ms=600)
        st.point(add, pause=350, scroll=False)
        st.press(add)
        page.wait_for_timeout(450)

    st.scene("P16", "Sube a la franja del carrito: «Carrito · 3», «15 % de descuento por volumen», el total en euros y «Pagas … US$ con PayPal»",
             "Cuantas más llevas, más descuento por volumen: con tres, ya es el quince por ciento, y ves el total en euros y en dólares.", extra=0.3)
    st.scroll_to("body", top=0, ms=800)
    page.get_by_text(VOLUME15).first.wait_for()
    st._scene["franja"] = round(time.monotonic() - st.born - st._scene["start"], 2)
    page.wait_for_timeout(300)
    st.check(VOLUME15, re.compile(r"Pagas .*US\$ con PayPal"))
    st.point(page.get_by_text(VOLUME15).first, pause=1300, at=(.5, .5), glow=False)
    st.point(page.get_by_text(re.compile(r"Pagas .*US\$ con PayPal")).first, pause=1300, at=(.5, .5), glow=False)

    st.scene("P17", "La fila de confianza, «PayPal: nunca vemos tu tarjeta» y «Recibo por correo»; pulsa «Pagar» (el PayPal de prueba lleva directo a Gracias)",
             "Pulsa Pagar y paga con PayPal: la tienda nunca ve tu tarjeta, y el recibo te llega por correo.")
    st.check("PayPal: nunca vemos tu tarjeta", "Recibo por correo", re.compile(r"Carrito\s*·\s*3"))
    st.point(page.get_by_text("PayPal: nunca vemos tu tarjeta").first, pause=1300, at=(.5, .5), glow=False)
    pay = button(page, "Pagar")
    st.point(pay, pause=800)
    st.press(pay)
    page.wait_for_url("**/thanks**", timeout=20000)
    page.get_by_role("dialog").wait_for()
    st.arrived()
    st.raise_cursor()
    page.wait_for_timeout(300)

    st.scene("P17b", "Gracias: el tutorial «Cómo instalarla en TradingView», pasos 1 y 2",
             "Listo: un tutorial te guía, paso a paso, para cargarla en TradingView.")
    st.check("Cómo instalarla en TradingView")
    page.wait_for_timeout(1600)
    st.point(dialog_button(page, "Continuar"), pause=700)
    st.press(dialog_button(page, "Continuar"))
    page.wait_for_timeout(1300)

    st.scene("P18", "Cierra el tutorial: Gracias, con «.pine» y «.zip» de cada una y «Cada enlace vale 7 días y hasta 10 descargas»",
             "Ahí tienes el script y un zip con los demás formatos; cada enlace vale siete días.")
    close = page.locator("[role=dialog] button[aria-label='Cerrar el tutorial']")
    st.point(close, pause=600)
    st.press(close)
    page.get_by_role("dialog").wait_for(state="detached")
    page.wait_for_timeout(500)
    st.check(".pine", ".zip", "Cada enlace vale 7 días")
    st.point(page.locator("#app a, #app button", has_text=re.compile(r"^\s*\.pine\s*$")).first, pause=900)
    st.point(page.locator("#app a, #app button", has_text=re.compile(r"^\s*\.zip\s*$")).first, pause=900)
    st.unglow()
    st.point(page.get_by_text("Cada enlace vale 7 días").first, pause=900, at=(.3, .5), glow=False)

    st.scene("P19", "Pulsa «Ir a Mis estrategias»: lo comprado y, abajo, la favorita con sus avisos «Versión nueva», «Bajada de precio» y «En un pack»",
             "Todo queda en Mis estrategias, con tus favoritas y sus avisos: versión nueva, bajada de precio o un pack.", extra=0.3)
    mine = button(page, "Ir a Mis estrategias")
    st.point(mine, pause=700)
    st.press(mine)
    page.wait_for_url("**/mine**")
    st.arrived()
    page.get_by_text("Versión nueva").first.wait_for()
    page.wait_for_timeout(800)
    st.check("Mis estrategias")
    st.scroll_loc(page.get_by_text("Favoritas", exact=True), top=430, ms=1700)
    page.wait_for_timeout(400)
    st.check("Versión nueva", "Bajada de precio", "En un pack")
    for name in ("Versión nueva", "Bajada de precio", "En un pack"):
        st.point(page.get_by_text(name, exact=True).first, pause=600, at=(.5, .5), glow=False)

    st.scene("P20", "Pulsa «Lite»: otra vez la tienda, «Estrategias para TradingView · Elige un mercado, mira la curva y descarga el Pine Script.»",
             "Edgefolio: elige un mercado, mira la curva y cómo decide, y descarga el Pine Script.", extra=0.6)
    lite = page.get_by_role("radio", name=re.compile("Lite"))
    st.point(lite, pause=700)
    st.press(lite)
    page.get_by_text("Estrategias para TradingView").first.wait_for()
    st.arrived()
    page.wait_for_timeout(600)
    st.check("Estrategias para TradingView", "Elige un mercado, mira la curva y descarga el Pine Script.")
    st.point(page.get_by_text("Elige un mercado, mira la curva").first, pause=1500, at=(.5, .5), glow=False)
    st.end()
    page.wait_for_timeout(1500)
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
    try:
        lead = flow(st)
    except Exception:
        page.screenshot(path=str(OUT / f"{name}.fallo.png"))
        raise
    total = time.monotonic() - st.born
    video = page.video
    ctx.close()
    raw = OUT / f"{name}.raw.webm"
    Path(video.path()).replace(raw)
    tmp.rmdir()
    meta = {"lead": round(lead, 2), "total": round(total, 2), "lines": st.lines}
    (OUT / f"{name}.tiempos.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    bad = [(l["id"], t) for l in st.lines for t, ok in l["checks"].items() if not ok]
    print(f"listo: {raw.name}, {total:.1f} s, recorte {lead:.1f} s; " +
          (f"NO SE VE: {bad}" if bad else "todo lo que nombra la voz estaba a la vista"), flush=True)


def cookies(who: str):
    return [{**SESSIONS[f"{who}_cookie"], "domain": "127.0.0.1", "path": "/", "httpOnly": True, "sameSite": "Lax"},
            {"name": "zt_consent", "value": "none", "domain": "127.0.0.1", "path": "/", "sameSite": "Lax"}]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(slow_mo=SLOW)   # sin ventana: el escritorio es compartido
        record(browser, "edgefolio_producto", product_flow, cookies("user"), init=TOUR_SEEN)
        browser.close()


if __name__ == "__main__":
    main()
