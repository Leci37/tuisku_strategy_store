"""§7 El carrito y el pago simulado, y §8 Gracias y lo que recibe quien compra (sin cuenta)."""
import time, re, json, hashlib, zipfile, io
from pathlib import Path
from harness import Run, text_of, RESULTS

B = "http://localhost:5105"
SCRIPTS = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_scripts\strategies")
PINE_B = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_generator\d_result\pine_TW_b")
DL = RESULTS / "descargas"; DL.mkdir(exist_ok=True)
r = Run("e07", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
cards = pg.locator("div.sf-hover2")
cart = pg.locator("[data-sf-cart]")


def cart_text():
    return re.sub(r"\s+", " ", cart.first.inner_text()) if cart.count() else ""


# 7.1 Comprar tres (de pago) en Lite
bought = 0
for i in range(12):
    b = cards.nth(i).locator("button", has_text=re.compile("^Comprar$"))
    if b.count() and bought < 3:
        b.first.click(); time.sleep(0.6); bought += 1
time.sleep(1)
ct = cart_text()
r.step("7.1 «Comprar» en tres tarjetas de Lite", "Pulsar «Comprar» en las tres primeras de pago", ct[:220],
       "✅" if "Carrito · 3" in ct else "❌", r.shot(pg, "carrito_flotante_3"))
# 7.2 código
pg.locator("[data-sf-cart] button", has_text="¿Tienes un código?").first.click(); time.sleep(0.3)
code = pg.locator("[data-sf-cart] input").first
code.fill("nada99"); code.press("Enter"); time.sleep(1.2)
bad = cart_text(); sbad = r.shot(pg, "codigo_malo")
code.fill("  DEMO20 "); pg.locator("[data-sf-cart] button", has_text="Aplicar").first.click(); time.sleep(1.2)
good = cart_text(); sgood = r.shot(pg, "codigo_demo20")
r.step("7.2 Un código malo", "«¿Tienes un código?», «nada99» + Intro", bad[:200], "✅" if "no válido" in bad else "❌", sbad)
r.step("7.3 El código «demo20», con mayúsculas y espacios", "«  DEMO20 » + Aplicar", good[:220],
       "✅" if "aplicado" in good and "%" in good else "❌", sgood, "Un 15 % del tramo (más de 160 US$) y un 20 % del código: −35 %.")
# 7.4 un pack con sus estrategias sueltas
pg.evaluate("() => window.scrollTo(0, 380)")
pk = pg.locator("main div").filter(has_text=re.compile("^Top 5 por beneficio")).last
pg.locator("main button", has_text="Añadir pack").first.click(); time.sleep(1.5)
ct = cart_text()
store = json.loads(pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')"))
r.step("7.4 Añadir el pack «Top 5 por beneficio»", "Pulsar «Añadir pack» del primero, con SNOW 1BOL (de ese pack) ya suelto en el carrito",
       f"carrito: {ct[:160]}; sueltas {store['cart']}; packs {store['bundles']}",
       "✅" if store["bundles"] and "SNOW_1Day_1BOL_7abec5de" not in store["cart"] else "🟡", r.shot(pg, "carrito_con_pack"),
       "Las sueltas que van en el pack salen del carrito (la guía).")
# 7.5 fila de confianza y moneda
trust = re.search(r"PayPal: nunca vemos tu tarjeta.*?sales@tuisku\.ai", ct)
pay = re.search(r"Pagas [\d.,]+ US\$ con PayPal", ct)
r.step("7.5 Total en euros, «Pagas … US$» y la fila de confianza", "Mirar el carrito flotante",
       f"«{pay.group(0) if pay else '—'}»; «{trust.group(0) if trust else '—'}»", "✅" if pay and trust else "🟡", None)
# 7.6 Pro: la franja y la escalera
pg.locator("[aria-checked]", has_text="Pro").first.click(); time.sleep(1.5)
strip = text_of(pg, "[data-sf-cart]", 600)
r.step("7.6 La franja del carrito en Pro", "Pasar a Pro con el mismo carrito", strip[:300],
       "✅" if "Carrito ·" in strip else "🟡", r.shot(pg, "franja_pro"))
# 7.7 Vaciar carrito
pg.locator("[data-sf-cart] button", has_text="Vaciar carrito").first.click(); time.sleep(1.2)
store = json.loads(pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')"))
strip2 = text_of(pg, "[data-sf-cart]", 400)
r.step("7.7 «Vaciar carrito»", "Pulsarlo en la franja", f"carrito {store}; franja: {strip2[:160]}",
       "✅" if not store["cart"] and not store["bundles"] and store.get("applied") else "🟡", r.shot(pg, "vaciado"),
       "El código se queda, como dice la guía.")
# 7.8 Pagar con el carrito vacío
u0 = pg.url
pg.locator("[data-sf-cart] button", has_text="Pagar").first.click(); time.sleep(1.5)
r.step("7.8 «Pagar» con el carrito vacío (debe no hacer nada)", "Pulsar «Pagar» en Pro con «Carrito · 0»",
       f"la dirección sigue en {pg.url.replace(B, '') or '/'}; avisos: «{text_of(pg, '[data-ef-toast]', 120) or 'ninguno'}»",
       "✅" if pg.url == u0 else "❌", None)
# 7.9 Pago cancelado
pg.locator("[aria-checked]", has_text="Lite").first.click(); time.sleep(1)
pg.locator("input[data-search=lite]").fill("1SUP"); time.sleep(1.2)
pg.locator("div.sf-hover2").filter(has_text="ABNB").first.locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(0.6)
pg.locator("input[data-search=lite]").fill("1SQU"); time.sleep(1.2)
pg.locator("div.sf-hover2").filter(has_text="AMZN").first.locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(1.2)
before = pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')")
pg.goto(B + "/?checkout=cancel"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
after = pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')")
r.step("7.9 Volver de PayPal sin pagar (`/?checkout=cancel`)", "Con ABNB 1SUP y AMZN 1SQU en el carrito y «demo20», abrir /?checkout=cancel",
       f"dirección {pg.url.replace(B, '')}; carrito igual: {'sí' if before == after else 'NO'}; avisos: «{text_of(pg, '[data-ef-toast]', 120) or 'ninguno'}»",
       "✅" if before == after else "❌", r.shot(pg, "pago_cancelado"),
       "En fake no hay pantalla de PayPal donde cancelar: se abre la dirección de vuelta que PayPal usaría.")
# 7.10 Pagar sin cuenta (fake)
total = re.search(r"Pagas ([\d.,]+) US\$", cart_text())
pg.locator("[data-sf-cart] button", has_text="Pagar").first.click()
pg.wait_for_url(re.compile(r"/thanks"), timeout=20000); time.sleep(2.5)
thanks_url = pg.url.replace(B, "")
tdlg = text_of(pg, "[role=dialog]", 300)
s_inst = r.shot(pg, "gracias_tutorial")
store = json.loads(pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')"))
r.step("7.10 «Pagar» sin cuenta (PayPal simulado)", f"Pulsar «Pagar» ({total.group(0) if total else '?'} US$)",
       f"va a {thanks_url.split('&')[0]}; el carrito queda {store['cart']} {store['bundles']}, con el código «{store.get('applied')}»",
       "✅" if "/thanks?token=FAKE-" in thanks_url and not store["cart"] else "❌", None)
r.step("8.1 El tutorial de instalación se abre solo", "Llegar a Gracias por primera vez", tdlg[:200],
       "✅" if "1 de 5" in tdlg or "Paso 1" in tdlg else "🟡", s_inst)
for i in range(4):
    pg.keyboard.press("ArrowRight"); time.sleep(0.4)
t5 = text_of(pg, "[role=dialog]", 200)
s5 = r.shot(pg, "gracias_tutorial_paso5")
pg.keyboard.press("Escape"); time.sleep(0.6)
th = text_of(pg, "main", 3000)
r.step("8.2 El tutorial hasta el paso 5 y Esc", "→ cuatro veces; Esc", f"paso 5: «{t5[:120]}»; Esc lo cierra", "✅" if "5 de 5" in t5 else "🟡", s5)
r.step("8.3 La página de gracias", "Mirar el pedido", th[:400], "✅" if "Pagado con PayPal" in th and ".pine" in th else "🟡", r.shot(pg, "gracias"))
# 8.4 .pine
links = pg.evaluate("() => [...document.querySelectorAll('main a[href*=\"/api/download/\"]')].map(a=>({href:a.getAttribute('href'), t:a.innerText.trim()}))")
pine_links = [l["href"] for l in links if "format=zip" not in l["href"] and "/all" not in l["href"]]
results = []
for href in pine_links[:2]:
    with pg.expect_download() as d:
        pg.locator(f"main a[href='{href}']").first.click()
    dl = d.value; name = dl.suggested_filename; path = DL / name; dl.save_as(str(path))
    data = path.read_bytes()
    ref = SCRIPTS / name.replace("Tuisku_", "")  # el nombre de la tienda no es el del fichero privado
    match = [f.name for f in SCRIPTS.iterdir() if hashlib.sha256(f.read_bytes()).hexdigest() == hashlib.sha256(data).hexdigest()]
    old = [f.name for f in PINE_B.iterdir() if hashlib.sha256(f.read_bytes()).hexdigest() == hashlib.sha256(data).hexdigest()]
    dom = re.search(rb"team at (Tuisku\.\w+)", data)
    results.append(f"{name} ({len(data)} bytes, {data.count(b'decision_tree_')} árboles, {dom.group(1).decode() if dom else '?'}): igual a tuisku_strategy_scripts/{match[0] if match else 'NINGUNO'}; igual a pine_TW_b: {'sí' if old else 'no'}")
r.step("8.4 Descargar el .pine: lo que recibe quien compra", "Pulsar «.pine» en las dos filas y comparar cada fichero, byte a byte, con `tuisku_strategy_scripts/strategies`",
       " · ".join(results), "✅" if results and all("NINGUNO" not in x for x in results) else "❌", None,
       "Con STRATEGIES_DIR apuntando a `tuisku_strategy_scripts/strategies` (como dice su README para el servidor), se entrega el script del producto, con tuisku.ai.")
# 8.5 .zip
zips = [l["href"] for l in links if "format=zip" in l["href"]]
with pg.expect_download() as d:
    pg.locator(f"main a[href='{zips[0]}']").first.click()
dl = d.value; zpath = DL / dl.suggested_filename; dl.save_as(str(zpath))
with zipfile.ZipFile(zpath) as z:
    names = z.namelist(); md = z.read([n for n in names if n.endswith(".md")][0]).decode("utf-8")[:300]
r.step("8.5 El .zip", "Pulsar «.zip» de la primera fila", f"{zpath.name}: {names}; el .md empieza «{md[:160]}»",
       "✅" if any(n.endswith(".pine") for n in names) and any(n.endswith(".md") for n in names) and any(n.endswith(".py") for n in names) and any(n.endswith(".js") for n in names) else "🟡", None)
# 8.6 Descargar todo
with pg.expect_download() as d:
    pg.locator("main a, main button", has_text="Descargar todo").first.click()
dl = d.value; apath = DL / dl.suggested_filename; dl.save_as(str(apath))
with zipfile.ZipFile(apath) as z:
    an = z.namelist()
r.step("8.6 «Descargar todo»", "Pulsar «Descargar todo»", f"{apath.name}: {an}", "✅" if len(an) == 2 else "🟡", None)
# 8.7 recargar Gracias: no cobra otra vez
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(2)
again = text_of(pg, "main", 400)
r.step("8.7 Recargar la página de gracias", "Recargar", again[:160], "✅" if "Pagado con PayPal" in again else "🟡", None,
       "El recibo por correo sale una vez: se cuenta en §8.9 con los .eml.")
# 8.8 gastar las 10 descargas de un enlace y la 11.ª
href = pine_links[0]
codes = []
for i in range(12):
    resp = pg.request.get(B + href, headers={"Accept": "application/json"})
    codes.append(resp.status)
last = pg.request.get(B + href, headers={"Accept": "application/json"}).json()
pg.goto(B + href); time.sleep(2)
r.step("8.8 Gastar las 10 descargas de un enlace", "Pedir el mismo .pine 12 veces más (ya se bajó una vez) y después abrirlo en la pestaña",
       f"respuestas {codes}; después {last}; en la pestaña: {pg.url.replace(B, '')} y el aviso «{text_of(pg, '[data-ef-toast]', 160)}»",
       "✅" if codes.count(200) == 9 and "errDownloadLimit" in json.dumps(last) else "🟡", r.shot(pg, "enlace_gastado"))
# 8.9 en otro navegador
other = r.context(); po = r.page(other)
po.goto(B + thanks_url); po.wait_for_load_state("networkidle"); time.sleep(2.5)
ot = text_of(po, "main", 600)
r.step("8.9 La misma página de gracias en otro navegador", "Abrir la dirección de gracias en un navegador sin la cookie de quien compró",
       ot[:260], "✅" if "Tus enlaces están en Mis estrategias" in ot and "Entrar para descargar" in ot else "❌", r.shot(po, "gracias_otro_navegador"))
(RESULTS / "pedido_sin_cuenta.txt").write_text(thanks_url, encoding="utf-8")
r.step("8.10 Consola del navegador", "Errores de la consola durante §7–§8", str(r.console) if r.console else "ninguno",
       "✅" if not r.console else "❌", None)
r.close()
