"""§4 Pro: filtros, deslizadores, orden y vistas (escritorio)."""
import time, re
from harness import Run, text_of

B = "http://localhost:5105"
r = Run("e04", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
pg.locator("[aria-checked]", has_text="Pro").first.click(); time.sleep(1.5)


def shown():
    m = re.search(r"(\d+)\s*estrategias? mostradas?", text_of(pg, "main", 6000))
    return int(m.group(1)) if m else -1


def first_rows(n=3):
    t = pg.locator("main").inner_text()
    t = t[t.find("nunca vieron"):] if "nunca vieron" in t else t
    out = []
    lines = [x.strip() for x in t.splitlines()]
    for i, x in enumerate(lines):
        if re.fullmatch(r"[A-Z0-9.]{2,10}", x) and x not in ("1Day", "1Hour"):
            out.append(x)
        if len(out) >= n:
            break
    return out


body = text_of(pg, "main", 3000)
r.step("4.1 Pasar a Pro", "Pulsar «Pro» en la barra", f"{shown()} estrategias mostradas; escalera: «{re.search(r'Añade [^.]*?para llegar al \d+ %', body).group(0) if re.search(r'Añade [^.]*?para llegar al \d+ %', body) else '—'}»",
       "✅" if shown() == 94 else "❌", r.shot(pg, "pro"))
# 4.2 orden
orders = {}
for name in ("Tasa de acierto", "Precio", "Operaciones cerradas", "Beneficio neto"):
    pg.locator("main button, main [role=tab]").filter(has_text=re.compile("^" + name + "$")).first.click(); time.sleep(1.2)
    orders[name] = first_rows(3)
s = r.shot(pg, "orden_beneficio")
r.step("4.2 Las pestañas de orden", "Pulsar Tasa de acierto, Precio, Operaciones cerradas y Beneficio neto",
       "; ".join(f"{k}: {', '.join(v)}" for k, v in orders.items()), "✅" if all(orders.values()) else "🟡", s)
# 4.3 arrastrar el asa izquierda de Beneficio neto ($)
track = pg.locator("div[style*='touch-action']").first
bb = track.bounding_box()
before = shown()
pg.mouse.move(bb["x"] + 9, bb["y"] + 11); pg.mouse.down()
pg.mouse.move(bb["x"] + bb["width"] * 0.3, bb["y"] + 11, steps=8); pg.mouse.up(); time.sleep(1.5)
lo = pg.locator("input[aria-label]").first.input_value()
after = shown()
r.step("4.3 Arrastrar el asa del deslizador «Beneficio neto ($)»", "Con el ratón, el asa izquierda hasta un 30 % de la barra",
       f"mínimo «{lo}»; de {before} a {after} estrategias", "✅" if after < before else "❌", r.shot(pg, "deslizador_arrastrado"))
# 4.4 casillas: «70,5 $», «abc», min > max
pg.get_by_role("button", name=re.compile("Restablecer filtros")).click(); time.sleep(1.2)
price_lo = pg.locator("input[aria-label]").nth(2)
price_hi = pg.locator("input[aria-label]").nth(3)
labels = [pg.locator("input[aria-label]").nth(i).get_attribute("aria-label") for i in range(4)]
price_lo.fill("70,5 $"); price_lo.press("Enter"); time.sleep(1.2)
v1 = price_lo.input_value(); n1 = shown()
price_lo.fill("abc"); price_lo.press("Enter"); time.sleep(0.8)
v2 = price_lo.input_value()
price_hi.fill("60"); price_hi.press("Enter"); time.sleep(1.2)
v3 = price_lo.input_value(); v3h = price_hi.input_value(); n3 = shown()
s = r.shot(pg, "casillas_min_max")
r.step("4.4 Casillas mín. y máx. de «Precio»", "Escribir «70,5 $» + Intro; «abc» + Intro; máximo «60» (por debajo del mínimo)",
       f"casillas: {labels[2:]}; «70,5 $» → «{v1}» ({n1} estrategias); «abc» → vuelve «{v2}»; máx. 60 → mín. «{v3}», máx. «{v3h}» ({n3})",
       "✅" if v1.startswith("71") and v2 == v1 else "🟡", s)
pg.get_by_role("button", name=re.compile("Restablecer filtros")).click(); time.sleep(1.2)
# 4.5 Tasa de acierto ≥ 60 y Símbolo ADAUSDT + AVAXUSDT (el caso de la guía)
win = pg.locator("button[aria-expanded]", has_text="Tasa de acierto").first
win.click(); time.sleep(0.5)
w_lo = pg.locator("input[aria-label*='acierto']").first
w_lo.fill("60"); w_lo.press("Enter"); time.sleep(1.2)
sym = pg.locator("button[aria-expanded]", has_text="Símbolo").first
sym.click(); time.sleep(0.6)
pg.get_by_role("button", name=re.compile("Quitar todo")).click(); time.sleep(1.2)
n_none = shown(); empty_txt = "Ninguna estrategia coincide" in text_of(pg, "main", 20000)
s_none = r.shot(pg, "simbolo_quitar_todo")
for t in ("ADAUSDT", "AVAXUSDT"):
    pg.locator("main button.sf-hover1", has_text=t).first.click(); time.sleep(0.8)
time.sleep(1)
pg.keyboard.press("Escape"); time.sleep(0.6)
n_two = shown()
s = r.shot(pg, "acierto60_ada_avax")
chips = pg.evaluate(r"""() => [...document.querySelectorAll('main button[aria-label^="Quitar"]')].map(b=>b.getAttribute('aria-label'))""")
r.step("4.5 Desplegable «Símbolo»: «Quitar todo» (no da nada)", "Abrir «Símbolo» y pulsar «Quitar todo»",
       f"{n_none} estrategias mostradas; «Ninguna estrategia coincide»: {'sí' if empty_txt else 'no'}", "✅" if n_none == 0 and empty_txt else "❌", s_none)
r.step("4.6 Tasa de acierto ≥ 60 % y ADAUSDT + AVAXUSDT", "Rango de acierto desde 60; marcar ADAUSDT y AVAXUSDT; Esc",
       f"{n_two} estrategias mostradas; etiquetas: {chips}", "✅" if n_two == 4 else "🟡", s,
       "La guía, con este mismo filtro, dice «4 estrategias mostradas».")
# 4.7 etiquetas y Borrar filtros
pg.locator("main button[aria-label^='Quitar Símbolo']").first.click(); time.sleep(1.2)
n_after_chip = shown()
pg.get_by_role("button", name=re.compile("^Borrar filtros$")).first.click(); time.sleep(1.2)
r.step("4.7 Quitar una etiqueta y «Borrar filtros»", "× de la etiqueta del símbolo; después «Borrar filtros»",
       f"sin el símbolo: {n_after_chip}; con «Borrar filtros»: {shown()}", "✅" if shown() == 94 else "❌", None)
# 4.8 abrir un plegable pliega el anterior
pls = pg.locator("button[aria-expanded]")
names = [pls.nth(i).inner_text().splitlines()[0] for i in range(pls.count())]
a1 = pg.locator("button[aria-expanded]", has_text="Beneficio neto (%)").first
a2 = pg.locator("button[aria-expanded]", has_text="Factor de beneficio").first
a1.click(); time.sleep(0.4); a2.click(); time.sleep(0.4)
st = (a1.get_attribute("aria-expanded"), a2.get_attribute("aria-expanded"))
s48 = r.shot(pg, "plegable_factor")
a2.click(); time.sleep(0.3)
r.step("4.8 Rangos plegables", "Abrir «Beneficio neto (%)» y después «Factor de beneficio»",
       f"{len(names)} filas que se despliegan ({', '.join(names)}); tras abrir el segundo: primero {st[0]}, segundo {st[1]}",
       "✅" if st == ("false", "true") else "❌", s48)
# 4.9 Solo GRATIS
pg.get_by_role("switch").first.click(); time.sleep(1.2)
nf = shown(); s = r.shot(pg, "solo_gratis")
pg.get_by_role("switch").first.click(); time.sleep(1)
r.step("4.9 «Solo GRATIS»", "Encender el interruptor", f"{nf} estrategias mostradas", "✅" if nf == 10 else "❌", s)
# 4.10 un filtro imposible combinado
win = pg.locator("button[aria-expanded]", has_text="Tasa de acierto").first
win.click(); time.sleep(0.4)
w_lo = pg.locator("input[aria-label*='acierto']").first
w_lo.fill("99"); w_lo.press("Enter"); time.sleep(1.2)
n99 = shown(); one = first_rows(1)
price_lo = pg.locator("input[aria-label='Precio ($)']").first
price_lo.fill("1"); price_lo.press("Enter"); time.sleep(1.2)
mt = text_of(pg, "main", 30000)
pag = re.search(r"\d+–\d+ de \d+", mt)
r.step("4.10 Filtros que no dan nada", "Tasa de acierto desde 99 % (queda 1: SPOT 1FIB, gratis, 5 de 5 ganadas) y, además, precio desde 1 US$",
       f"con acierto ≥ 99: {n99} ({', '.join(one)}); con el precio: {shown()} estrategias, «{'Ninguna estrategia coincide' if 'Ninguna estrategia coincide' in mt else '?'}», «{pag.group(0) if pag else '?'}»",
       "✅" if shown() == 0 else "❌", r.shot(pg, "acierto99_precio1_vacio"))
pg.get_by_role("button", name=re.compile("Restablecer filtros")).click(); time.sleep(1.2)
# 4.11 vistas
views = {}
for name in ("Tarjetas", "Tabla", "Filas"):
    pg.locator("[role=group] button", has_text=name).first.click(); time.sleep(1)
    views[name] = r.shot(pg, "vista_" + name.lower())
pg.locator("[role=group] button", has_text="Tabla").first.click(); time.sleep(1)
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
remembered = pg.evaluate("() => localStorage.getItem('tuisku-sf-pview5')")
mode = pg.evaluate("() => localStorage.getItem('tuisku-sf-mode')")
r.step("4.11 Filas / Tarjetas / Tabla, y recargar", "Pulsar cada vista; Tabla; recargar", f"tras recargar: modo «{mode}», vista «{remembered}»",
       "✅" if remembered and "able" in (remembered or "").lower() or remembered == "2" else "🟡", views["Tabla"])
# 4.12 tabla: cabecera que ordena, paginador, fila desplegada
th = pg.locator("th button, th[aria-sort]").all_inner_texts()
pg.locator("th button", has_text=re.compile("Meses")).first.click(); time.sleep(1.2)
sorted_by = pg.evaluate("() => [...document.querySelectorAll('th[aria-sort]')].filter(t=>t.getAttribute('aria-sort')!='none').map(t=>t.innerText.trim()+':'+t.getAttribute('aria-sort'))")
pager = re.search(r"\d+–\d+ de \d+", text_of(pg, "main", 30000))
pg.locator("tbody button[aria-expanded]").first.click(); time.sleep(1.2)
exp = text_of(pg, "tbody tr:has(img)", 400) or "?"
s = r.shot(pg, "tabla_fila_desplegada")
r.step("4.12 La Tabla: ordenar por «Meses de entrenamiento», paginador y desplegar una fila",
       "Pulsar la cabecera «Meses…»; desplegar la primera fila", f"cabeceras: {len(th)}; orden: {sorted_by}; paginador «{pager.group(0) if pager else '?'}»; fila: «{exp[:160]}»",
       "✅" if sorted_by and "TradingView" in exp else "🟡", s)
# 4.13 filtros, ficha, Atrás
pg.locator("[role=group] button", has_text="Filas").first.click(); time.sleep(0.8)
pg.get_by_role("switch").first.click(); time.sleep(1.2)
pg.locator("main").get_by_text(re.compile(r"^Ficha técnica$")).first.click(); time.sleep(1.5)
u = pg.url
pg.go_back(); time.sleep(1.5)
r.step("4.13 Filtrar, abrir una ficha y volver con Atrás", "«Solo GRATIS», «Ficha técnica» de la primera, Atrás del navegador",
       f"ficha {u.replace(B, '')}; al volver, {shown()} estrategias mostradas", "✅" if shown() == 10 else "❌", r.shot(pg, "atras_conserva_filtros"))
r.step("4.14 Consola del navegador", "Errores de la consola durante §4", str(r.console) if r.console else "ninguno",
       "✅" if not r.console else "❌", None)
r.close()
