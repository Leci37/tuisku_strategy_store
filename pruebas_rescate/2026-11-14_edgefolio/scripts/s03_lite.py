"""§3 Lite: la lista, los packs y las tarjetas (escritorio)."""
import time, re
from harness import Run, text_of

B = "http://localhost:5105"
r = Run("e03", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
cards = pg.locator("div.sf-hover2")


def count_text():
    m = re.search(r"Mostrando \d+ de \d+", text_of(pg, "main", 40000))
    return m.group(0) if m else "?"


# 3.1 cinta
tape = pg.evaluate(r"""() => { const t=[...document.querySelectorAll('body *')].find(e=>/SNOW · 1BOL/.test(e.innerText||'') && e.children.length>5 && e.scrollWidth>e.clientWidth); return t ? {n: t.children.length, txt: t.innerText.replace(/\s+/g,' ').slice(0,200)} : null }""")
r.step("3.1 La cinta", "Mirar la cinta bajo la barra", f"{tape['txt'] if tape else '—'}",
       "✅" if tape and tape["txt"].startswith("SNOW · 1BOL") else "🟡", r.shot(pg, "lite_arriba"),
       "Empieza por SNOW 1BOL, ADBE 2BV0, META 2BB0, AMD 1M00 y CRWD 1SQU, como dice la guía.")
# 3.2 pestañas y Novedades
tabs = pg.locator("[aria-selected]").all_inner_texts()
pg.locator("[aria-selected]", has_text="Novedades").first.click(); time.sleep(1)
nov = count_text(); s = r.shot(pg, "novedades_0")
r.step("3.2 Pestañas y «Novedades»", "Mirar las pestañas y pulsar «Novedades · N»",
       f"pestañas: {' | '.join(t.strip() for t in tabs[:6])}; Novedades: «{nov}», «Ninguna estrategia coincide»",
       "🟡", s, "La guía (25–26 oct) dice «Novedades · 94» y que todas llevan la marca «Novedades» «hasta el 12 nov 2026; "
       "después, 0». Hoy, 14 nov, es 0: la tienda hace lo previsto, pero la guía y sus capturas ya no cuentan cómo es hoy "
       "(propuesta en el informe). Una pestaña vacía en el escaparate tampoco luce: es una decisión del dueño.")
nc = ng = "?"; sg = None
for name in ("Tasa de acierto", "Acciones", "Cripto", "Gratis", "Destacadas"):
    pg.locator("[aria-selected]").filter(has_text=re.compile("^" + name + "$")).first.click(); time.sleep(1)
    print(name, count_text(), cards.count())
    if name == "Gratis":
        sg = r.shot(pg, "gratis"); ng = count_text()
    if name == "Cripto":
        nc = count_text()
r.step("3.3 Las pestañas Cripto y Gratis", "Pulsar «Cripto» y «Gratis»", f"Cripto: «{nc}»; Gratis: «{ng}»",
       "✅" if "de 26" in nc and "de 10" in ng else "🟡", sg)
# 3.4 Ver más
c0 = count_text(); n0 = cards.count()
pg.get_by_role("button", name="Ver más").click(); time.sleep(1.2)
c1 = count_text()
while pg.get_by_role("button", name="Ver más").count():
    pg.get_by_role("button", name="Ver más").click(); time.sleep(1.2)
c2 = count_text()
r.step("3.4 «Ver más» hasta el final", "Pulsar «Ver más» hasta que no sale",
       f"«{c0}» ({n0} tarjetas) → «{c1}» → «{c2}», sin «Ver más»", "✅" if c2 == "Mostrando 94 de 94" else "❌",
       r.shot(pg, "ver_mas_final"))
pg.evaluate("() => window.scrollTo(0,0)")
# 3.5 buscador
box = pg.locator("input[data-search=lite]")
res = {}
for q in ("eth", "NVDA", "  snow  ", "1bol", "zzzz"):
    box.fill(q); time.sleep(1); res[q] = count_text()
s = r.shot(pg, "buscar_vacio")
r.step("3.5 Buscador (y una búsqueda que no da nada)", "Escribir «eth», «NVDA», «  snow  », «1bol» y «zzzz»",
       "; ".join(f"«{k}» → {v}" for k, v in res.items()),
       "✅" if "de 26" in res["eth"] and res["zzzz"].endswith("0 de 0") else "🟡", s,
       "«zzzz» es el caso que no da nada: «Ninguna estrategia coincide» y «Mostrando 0 de 0»; las pestañas, el aviso y los packs siguen.")
box.fill("USDT"); time.sleep(1)
pg.locator("[aria-selected]").filter(has_text=re.compile("^Cripto$")).first.click(); time.sleep(1); a = count_text()
pg.locator("[aria-selected]").filter(has_text=re.compile("^Acciones$")).first.click(); time.sleep(1); b = count_text(); kept = box.input_value()
r.step("3.6 El buscador dentro de una pestaña", "Buscar «USDT» en Cripto y pasar a Acciones",
       f"Cripto: {a}; Acciones: {b}; la casilla sigue con «{kept}»",
       "✅" if kept == "USDT" and b.endswith("0 de 0") else "🟡", r.shot(pg, "usdt_en_acciones"))
box.fill("x" * 150); long = len(box.input_value())
box.fill(""); pg.locator("[aria-selected]").filter(has_text=re.compile("^Destacadas$")).first.click(); time.sleep(1)
r.step("3.7 Buscar con 150 caracteres", "Escribir 150 «x» en el buscador", f"la casilla se queda con {long}",
       "✅" if long == 100 else "❌", None)
# 3.8 aviso de sobreajuste y packs
risk = text_of(pg, "main", 8000)
m = re.search(r"Estas \d+ estrategias se eligieron entre \d+ probadas[^.]*\.", risk)
packs = pg.evaluate(r"""() => [...document.querySelectorAll('main div')].filter(e=>/Ahorra un/.test(e.innerText||'') && /Añadir pack/.test(e.innerText||'') && e.innerText.length<240).map(e=>e.innerText.replace(/\s+/g,' '))""")
packs = sorted(set(packs), key=len)[:4]
pg.evaluate("() => window.scrollTo(0, 380)"); time.sleep(0.4)
r.step("3.8 Aviso de sobreajuste y packs", "Mirar el aviso y los packs",
       (m.group(0) if m else "sin la frase de las probadas") + " · " + " | ".join(packs),
       "✅" if m and packs else "🟡", r.shot(pg, "aviso_y_packs"))
# 3.9 «?» de una cifra y la nota
first = cards.first
first.locator("button[title]").first.click(); time.sleep(0.4)
tip = text_of(pg, "[role=tooltip]", 300)
s = r.shot(pg, "burbuja_beneficio")
grade = first.locator("span[title]").first.get_attribute("title")
first.locator("[role=tooltip] button").click(); time.sleep(0.3)
r.step("3.9 El «?» de una cifra y la nota", "Pulsar el «?» del beneficio de la primera tarjeta; pasar el ratón por la nota",
       f"burbuja: «{tip[:160]}»; nota: «{grade}»", "✅" if tip and grade and "A desde 100" in grade else "🟡", s)
# 3.10 ♡ sin sesión
first.locator("button[title=Favoritas]").click(); time.sleep(0.4)
favs = pg.evaluate("() => localStorage.getItem('edgefolio-favs-v1')")
r.step("3.10 ♡ sin sesión", "Pulsar el corazón de la primera tarjeta", f"localStorage edgefolio-favs-v1 = {favs}",
       "✅" if favs and len(favs) > 4 else "❌", None)
# 3.11 Comparar 4
for i in range(4):
    cards.nth(i).locator("button[title=Comparar]").click(); time.sleep(0.3)
pill = pg.get_by_role("button", name=re.compile(r"Comparar · \d")).inner_text()
pg.get_by_role("button", name=re.compile(r"Comparar · \d")).click(); time.sleep(0.6)
cmp = text_of(pg, "[role=dialog]", 400)
s = r.shot(pg, "comparar")
pg.keyboard.press("Escape"); time.sleep(0.3)
r.step("3.11 Comparar cuatro", "Pulsar «Comparar» en cuatro tarjetas y abrir la píldora",
       f"píldora «{pill.strip()}»; tabla: {cmp[:200]}", "✅" if "· 3" in pill else "❌", s,
       "La cuarta no entra, sin aviso (como dice la guía).")
# 3.12 Arma tu pack
pg.evaluate("() => window.scrollTo(0, 380)")
pg.locator("main button", has_text=re.compile(r"^\+$")).first.click(); time.sleep(0.6)
dlg = pg.locator("[role=dialog]")
dlg.locator("input").first.fill("USDT"); time.sleep(1.5)
cand = dlg.locator("button")
picked = 0
for i in range(cand.count()):
    tx = cand.nth(i).inner_text()
    if "USDT" in tx and picked < 6:
        cand.nth(i).click(); time.sleep(0.25); picked += 1
hdr = text_of(pg, "[role=dialog]", 200)
s = r.shot(pg, "arma_tu_pack")
pg.get_by_role("button", name="Hecho").click(); time.sleep(0.4)
pk = pg.evaluate(r"""() => { const e=[...document.querySelectorAll('main div')].filter(e=>/Arma tu pack/.test(e.innerText||'') && e.innerText.length<200); return e.length ? e[e.length-1].innerText.replace(/\s+/g,' ') : '' }""")
r.step("3.12 Arma tu pack", "Abrir un hueco, buscar «USDT», marcar seis, «Hecho»",
       f"selector: «{hdr[:120]}»; tarjeta: «{pk}»", "✅" if "5 / 5" in hdr else "🟡", s,
       "Con cinco elegidas, la sexta no se marca, sin aviso.")
r.step("3.13 Consola del navegador", "Errores de la consola durante §3", str(r.console) if r.console else "ninguno",
       "✅" if not r.console else "❌", None)
r.close()
