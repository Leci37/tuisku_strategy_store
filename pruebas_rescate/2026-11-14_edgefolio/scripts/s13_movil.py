"""§13 Móvil: 390×844, pantalla táctil (Chromium emulando un teléfono)."""
import time, re
from harness import Run, text_of, register

B = "http://localhost:5105"
SNOW = "SNOW_1Day_1BOL_7abec5de"
PYPL = "PYPL_1Day_1MAC_2a2425c6"
r = Run("e13", B)
ctx = r.context(mobile=True); pg = r.page(ctx)


def overflow():
    return pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")


def swipe(x0, x1, y):
    pg.evaluate("""([x0, x1, y]) => {
        const el = document.elementFromPoint(x0, y) || document.body;
        const mk = (x) => new Touch({identifier: 1, target: el, clientX: x, clientY: y});
        el.dispatchEvent(new TouchEvent('touchstart', {touches: [mk(x0)], changedTouches: [mk(x0)], bubbles: true, cancelable: true}));
        el.dispatchEvent(new TouchEvent('touchmove', {touches: [mk((x0 + x1) / 2)], changedTouches: [mk((x0 + x1) / 2)], bubbles: true, cancelable: true}));
        el.dispatchEvent(new TouchEvent('touchmove', {touches: [mk(x1)], changedTouches: [mk(x1)], bubbles: true, cancelable: true}));
        el.dispatchEvent(new TouchEvent('touchend', {touches: [], changedTouches: [mk(x1)], bubbles: true, cancelable: true}));
    }""", [x0, x1, y])


pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
t1 = text_of(pg, "[role=dialog]", 100)
s = r.shot(pg, "movil_tour")
box = pg.locator("[role=dialog] img, [role=dialog] [role=img], [role=dialog] svg").first.bounding_box() or {"y": 300}
swipe(300, 120, box["y"] + 30); time.sleep(0.8)
t2 = text_of(pg, "[role=dialog]", 100)
r.step("13.1 El recorrido en el móvil, deslizando con el dedo", "Abrir / en un teléfono; deslizar la imagen hacia la izquierda",
       f"«{t1[:40]}» → «{t2[:40]}»", "✅" if "Paso 2 de 3" in t2 else "🟡", s)
pg.locator("[role=dialog] button[aria-label]").first.tap(); time.sleep(0.6)
bar = pg.locator("[data-zt-bottom]")
btxt = text_of(pg, "[data-zt-bottom]", 200)
bb = bar.first.bounding_box() if bar.count() else None
hdr = pg.locator("header").first.bounding_box()
r.step("13.2 Lite en el móvil: barras de arriba y de abajo", "Cerrar el recorrido; mirar la página",
       f"barra de abajo «{btxt}» ({int(bb['height']) if bb else '?'} px); barra de arriba {int(hdr['height']) if hdr else '?'} px; desborde lateral {overflow()} px",
       "✅" if "Tienda" in btxt and "Mías" in btxt and overflow() <= 0 else "🟡", r.shot(pg, "movil_lite"))
cards = pg.locator("div.sf-hover2")
cards.nth(1).locator("button", has_text=re.compile("^Comprar$")).tap(); time.sleep(1)
cards.nth(0).locator("button[title=Comparar]").tap(); time.sleep(0.5)
s = r.shot(pg, "movil_carrito")
ctxt = text_of(pg, "[data-sf-cart]", 300)
r.step("13.3 El carrito flotante y Comparar sobre la barra de abajo", "Tocar «Comprar» en una tarjeta y «Comparar» en otra", ctxt[:200],
       "✅" if "Carrito · 1" in ctxt and "Comparar" in ctxt else "🟡", s)
pg.locator("[aria-checked]", has_text="Pro").first.tap(); time.sleep(1.5)
pg.locator("[data-zt-bottom] button, [data-zt-bottom] a", has_text="Buscar").first.tap(); time.sleep(1)
foc = pg.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-search')")
r.step("13.4 Pro en el móvil y «Buscar» de la barra de abajo", "Pasar a Pro; tocar «Buscar»",
       f"el foco va al buscador de {foc}; desborde lateral {overflow()} px", "✅" if foc == "pro" and overflow() <= 0 else "🟡", r.shot(pg, "movil_pro_buscar"))
pg.locator("[data-zt-bottom] button, [data-zt-bottom] a", has_text="Carrito").first.tap(); time.sleep(1)
r.step("13.5 «Carrito» de la barra de abajo en Pro", "Tocar «Carrito»", f"la franja del carrito a {int(pg.locator('[data-sf-cart]').first.bounding_box()['y'])} px de arriba",
       "✅", r.shot(pg, "movil_pro_carrito"))
pg.goto(B + "/s/" + SNOW); pg.wait_for_load_state("networkidle"); time.sleep(2)
r.step("13.6 La ficha en el móvil", "Abrir la ficha de SNOW 1BOL", f"desborde lateral {overflow()} px; «{text_of(pg, 'main', 120)}»", "✅" if overflow() <= 0 else "❌", r.shot(pg, "movil_ficha"))
pg.goto(B + "/s/" + SNOW + "/tree"); pg.wait_for_load_state("networkidle"); time.sleep(3)
node = pg.locator("main [aria-label^='Comprar'], main [aria-label^='Vender'], main [aria-label^='Esperar']").first
if node.count():
    node.scroll_into_view_if_needed(); node.tap(); time.sleep(1.2)
tip = text_of(pg, "[role=tooltip], [role=dialog]", 200)
r.step("13.7 Cómo decide en el móvil: tocar un resultado", "Abrir el árbol; tocar una caja de resultado",
       f"«{tip[:140] or 'sin burbuja'}»; desborde lateral {overflow()} px", "✅" if tip and overflow() <= 0 else "🟡", r.shot(pg, "movil_arbol"))
pg.goto(B + "/s/" + PYPL); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("main button", has_text="Descargar").first.tap(); time.sleep(0.8)
send = pg.locator("[role=dialog] button", has_text="Enviarme el enlace").first
vis = send.is_visible()
r.step("13.8 La gratis en el móvil", "Tocar «Descargar» en PYPL 1MAC", f"el diálogo mide {int(pg.locator('[role=dialog]').first.bounding_box()['width'])} px; «Enviarme el enlace» a la vista: {vis}",
       "✅" if vis else "❌", r.shot(pg, "movil_gratis"))
pg.set_viewport_size({"width": 844, "height": 390}); time.sleep(1)
send.scroll_into_view_if_needed(); time.sleep(0.4)
r.step("13.9 Tumbado (844×390)", "Girar el teléfono con el diálogo abierto", f"«Enviarme el enlace» se alcanza: {send.is_visible()}", "✅" if send.is_visible() else "❌",
       r.shot(pg, "movil_tumbado"))
pg.set_viewport_size({"width": 390, "height": 844}); time.sleep(0.5)
pg.keyboard.press("Escape"); time.sleep(0.4)
# comprar en el móvil con una cuenta nueva
register(pg, B, "marta.movil@pruebas.test", next_path="/mine")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("[aria-checked]", has_text="Lite").first.tap(); time.sleep(1)
pg.locator("[data-sf-cart] button", has_text="Pagar").first.tap()
pg.wait_for_url(re.compile("/thanks"), timeout=20000); time.sleep(2.5)
s = r.shot(pg, "movil_gracias_tutorial")
pg.keyboard.press("Escape"); time.sleep(0.6)
r.step("13.10 Pagar en el móvil (con cuenta nueva) y Gracias", "Registrarse como marta.movil@pruebas.test; «Pagar» en el carrito flotante",
       f"{pg.url.replace(B, '').split('&')[0]}; desborde lateral {overflow()} px; barra de abajo: {'sí' if pg.locator('[data-zt-bottom]').count() else 'no'}",
       "✅" if "/thanks" in pg.url and overflow() <= 0 else "🟡", s)
pg.locator("[data-zt-bottom] button, [data-zt-bottom] a", has_text="Mías").first.tap(); time.sleep(2)
r.step("13.11 «Mías» en la barra de abajo", "Tocar «Mías»", f"{pg.url.replace(B, '')}; desborde lateral {overflow()} px; «{text_of(pg, 'main', 120)}»",
       "✅" if pg.url.endswith("/mine") and overflow() <= 0 else "🟡", r.shot(pg, "movil_mias"))
# árabe en el móvil: ninguna pantalla se desplaza de lado
pg.locator("button[data-menu=lang]").first.tap(); time.sleep(0.4)
pg.locator("button[data-lang='ar']").first.tap(); time.sleep(2)
res = {}
for path in ("/", "/s/" + SNOW, "/s/" + SNOW + "/tree", "/mine"):
    pg.goto(B + path); pg.wait_for_load_state("networkidle"); time.sleep(2)
    res[path] = overflow()
s = r.shot(pg, "movil_arabe_mine")
pg.locator("button[data-menu=lang]").first.tap(); time.sleep(0.4)
pg.locator("button[data-lang='es']").first.tap(); time.sleep(1)
r.step("13.12 En árabe, ninguna pantalla se desplaza de lado", "Cambiar a árabe y abrir tienda, ficha, árbol y Mis estrategias",
       f"desborde lateral por página: {res}", "✅" if all(v <= 0 for v in res.values()) else "❌", s)
r.step("13.13 Consola del navegador", "Errores de la consola durante §13", str(r.console) if r.console else "ninguno", "✅" if not r.console else "🟡", None)
r.close()
