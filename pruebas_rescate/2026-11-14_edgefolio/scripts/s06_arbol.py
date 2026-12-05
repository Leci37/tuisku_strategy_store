"""§6 Cómo decide, como visitante. Uso: s06_arbol.py antes|despues (sin o con catalogue/levels.json)."""
import sys, time, re
from harness import Run, text_of

B = "http://localhost:5105"
SNOW = "SNOW_1Day_1BOL_7abec5de"
fase = sys.argv[1] if len(sys.argv) > 1 else "antes"
r = Run("e06" if fase == "antes" else "e06b", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/s/" + SNOW); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.get_by_role("tab", name=re.compile("Cómo decide")).first.click() if pg.get_by_role("tab", name=re.compile("Cómo decide")).count() else pg.get_by_text("Cómo decide").first.click()
time.sleep(2.5)
url = pg.url.replace(B, "")
body = text_of(pg, "main", 30000)
labels = pg.evaluate("() => [...document.querySelectorAll('main [aria-label]')].map(e=>e.getAttribute('aria-label')).filter(t=>/Puntuación|Comprar|Vender|Esperar/.test(t)).slice(0,12)")
one_tree = re.search(r"La estrategia (tiene un solo árbol|combina)[^.]*\.", body)
P = "6." if fase == "antes" else "6b."
if fase == "antes":
    r.step(P + "1 Cómo decide, visitante, sin niveles publicados", "En la ficha de SNOW 1BOL, pestaña «Cómo decide» (sin catalogue/levels.json)",
           f"dirección {url}; «{one_tree.group(0) if one_tree else '—'}»; resultados: {labels[:6]}",
           "✅" if url.endswith("/tree") and labels and all(l.startswith("Puntuación") for l in labels) else "🟡", r.shot(pg, "arbol_visitante"),
           "Sin niveles, cada resultado enseña su puntuación, sin Comprar, Vender ni Esperar (lo que dice la guía).")
else:
    r.step(P + "1 Cómo decide, visitante, con los niveles del import", "La misma pestaña después de importar (catalogue/levels.json escrito por el import)",
           f"dirección {url}; «{one_tree.group(0) if one_tree else '—'}»; resultados: {labels[:6]}",
           "✅" if labels and any(re.match(r"(Comprar|Vender|Esperar)", l) for l in labels) else "🟡", r.shot(pg, "arbol_visitante_niveles"),
           "Con niveles, cada resultado dice Comprar, Vender o Esperar, con su fuerza (decisión del dueño E9: publicarlos).")
# Bloques
pg.get_by_role("tab", name="Bloques").click(); time.sleep(1.2)
bl = text_of(pg, "main", 30000)
m = re.search(r"Las puntuaciones con las que este script compra y cierra[^.]*\.", bl)
r.step(P + "2 Vista Bloques", "Pulsar «Bloques»", (m.group(0) if m else "sin la frase de los niveles") + f"; «Comprar para desbloquear»: {'sí' if 'Comprar para desbloquear' in bl else 'no'}",
       "✅" if ("Comprar para desbloquear" in bl) else "🟡", r.shot(pg, "arbol_bloques"))
pg.get_by_role("tab", name="Árbol").click(); time.sleep(1)
if fase == "despues":
    r.close(); sys.exit()
# Propietario sin sesión
pg.get_by_role("button", name="Propietario").click(); time.sleep(1)
ow = text_of(pg, "main", 30000)
s = r.shot(pg, "arbol_propietario_sin_sesion")
r.step(P + "3 «Propietario» sin sesión", "Pulsar «Propietario»", f"«Entrar»: {'sí' if 'Entrar' in ow else 'no'}; «Comprar para desbloquear»: {'sí' if 'Comprar para desbloquear' in ow else 'no'}",
       "✅" if "Comprar para desbloquear" in ow else "🟡", s)
pg.get_by_role("button", name="Visitante").click(); time.sleep(0.8)
# Deslizadores
res0 = re.search(r"Resultado del árbol[^\n]{0,80}", pg.locator("main").inner_text())
sliders = pg.locator("main input[type=range]")
n = sliders.count()
moved = []
for i in range(min(n, 3)):
    sl = sliders.nth(i)
    bb = sl.bounding_box()
    if not bb:
        continue
    pg.mouse.click(bb["x"] + bb["width"] * 0.05, bb["y"] + bb["height"] / 2); time.sleep(0.5)
    moved.append(sl.input_value())
res1 = re.search(r"Resultado del árbol[^\n]{0,80}", pg.locator("main").inner_text())
s = r.shot(pg, "arbol_deslizadores")
r.step(P + "4 Los deslizadores de los indicadores", f"Llevar al mínimo los tres primeros ({n} deslizadores)",
       f"valores {moved}; resultado antes «{res0.group(0)[:70] if res0 else '?'}», después «{res1.group(0)[:70] if res1 else '?'}»",
       "✅" if n and moved else "🟡", s)
# Ejemplos
ex = {}
for name in ("Puntuación más alta", "Puntuación más baja"):
    b = pg.get_by_role("button", name=re.compile(name))
    if b.count():
        b.first.click(); time.sleep(0.8)
        mm = re.search(r"Puntuación [+−-]\d+,\d+", pg.locator("main").inner_text())
        ex[name] = mm.group(0) if mm else "?"
s = r.shot(pg, "arbol_ejemplo_bajo")
r.step(P + "5 Los ejemplos «Puntuación más alta» y «más baja»", "Pulsar los dos ejemplos", str(ex), "✅" if len(ex) == 2 else "🟡", s)
# Reglas en frases
b = pg.get_by_role("button", name=re.compile("Ver todas las reglas en frases"))
rules = ""
if b.count():
    b.first.click(); time.sleep(1)
    rules = text_of(pg, "main", 30000)
    mm = re.search(r"Da esta puntuación cuando[^:]*:", rules)
    rules = mm.group(0) if mm else rules[:120]
r.step(P + "6 «Ver todas las reglas en frases»", "Pulsar el botón", rules or "no está el botón", "✅" if "puntuación" in rules.lower() else "🟡", r.shot(pg, "arbol_reglas"))
# Comprar para desbloquear
pg.goto(B + "/s/" + SNOW + "/tree"); pg.wait_for_load_state("networkidle"); time.sleep(2.5)
pg.get_by_role("button", name=re.compile("Comprar para desbloquear")).first.click(); time.sleep(1)
after = pg.get_by_role("button", name=re.compile("Añadida al carrito")).count()
cart = pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')")
r.step(P + "7 «Comprar para desbloquear»", "Pulsarlo en el aviso de las ramas de pago", f"«Añadida al carrito»: {'sí' if after else 'no'}; carrito {cart}",
       "✅" if after and SNOW in (cart or "") else "❌", r.shot(pg, "arbol_anadida"))
r.step(P + "8 Consola del navegador", "Errores de la consola durante §6", str(r.console) if r.console else "ninguno",
       "✅" if not r.console else "❌", None)
r.close()
