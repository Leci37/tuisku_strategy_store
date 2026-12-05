"""Correcciones: el «antes» de cada fallo que se va a arreglar, contra la tienda en marcha (5105), con el código de
8c961a1e (sólo con el cambio de clave de la CI, que no toca nada de esto). Deja también un pedido sin cobrar para ver
A1 después de que el servidor se recargue (el PayPal simulado lo olvida)."""
import base64, email, html, json, re, time
from email import policy
from pathlib import Path
from harness import RESULTS, Run, text_of

B = "http://localhost:5105"
MAIL = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\mail")
PREV = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_store\static\assets\previews")
out = {}
r = Run("c01", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1)
csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
rq = pg.request


def name_of(f):
    s = f.stem.replace("_", "/").replace("-", "+")
    return base64.b64decode(s + "=" * (-len(s) % 4)).decode()


# A3: cuántos árboles trae cada vista previa pública
trees = {}
for f in sorted(PREV.glob("*.pine")):
    t = f.read_text(encoding="utf-8")
    trees[name_of(f)] = len(re.findall(r"^decision_tree_", t, re.M))
out["A3_previews_with_more_than_one_tree"] = {k: v for k, v in trees.items() if v > 1}
adbe = next(f for f in PREV.glob("*.pine") if name_of(f).startswith("ADBE - 1Day - 1S00"))
p = ctx.new_page(); p.set_viewport_size({"width": 1280, "height": 1400})
url = "/static/assets/previews/" + adbe.name
resp = rq.get(B + url); body = resp.text()
out["A3_adbe_url"] = url
out["A3_adbe_trees"] = len(re.findall(r"^decision_tree_", body, re.M))
shown = html.escape(body).replace("decision_tree_", "<mark>decision_tree_</mark>")
p.set_content(f"<p style='font:14px sans-serif'>GET {url} (sin sesión) → {resp.status}, ADBE 1Day 1S00, de pago (69 US$)</p>"
              f"<pre style='font:11px monospace;white-space:pre-wrap'>{shown}</pre>")
r.shot(p, "A3_vista_previa_ADBE_1S00_tres_arboles"); p.close()

# A1: un pedido creado ahora, para cobrarlo después de que el servidor se recargue
o = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["SNAP_1Day_1V00_9d2b1ff1"]})).json()
(RESULTS / "c01_pedido_A1.txt").write_text(o["id"], encoding="utf-8")
out["A1_order_for_later"] = o["id"]

# M4: tres HEAD y las descargas que quedan
o2 = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["SNAP_1Day_1V00_9d2b1ff1"]})).json()
c = rq.post(B + f"/api/orders/{o2['id']}/capture", headers=H, data="{}").json()
tok = re.search(r"/api/download/([^?]+)", c["downloads"][0]["url"]).group(1)
heads = [rq.head(B + f"/api/download/{tok}").status for _ in range(3)]
left = 0
while left < 15 and rq.get(B + f"/api/download/{tok}", headers={"Accept": "application/json"}).status == 200:
    left += 1
out["M4_head"] = {"heads": heads, "gets_left_after_3_heads": left}

# B4: el cobro desde otro navegador, con el id del pedido
other = r.context(); po = r.page(other)
po.goto(B + "/"); po.wait_for_load_state("networkidle")
csrf2 = po.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
c2 = po.request.post(B + f"/api/orders/{o2['id']}/capture", headers={"X-CSRFToken": csrf2, "Content-Type": "application/json"}, data="{}").json()
out["B4_other_browser"] = {"payer": c2.get("payer"), "links_hidden": c2.get("links_hidden")}
other.close()

# M10: la caché de las miniaturas
out["M10_thumb_cache"] = rq.get(B + "/thumbs/SNOW_1Day_1BOL_7abec5de_profit.webp").headers.get("cache-control")
row = rq.get(B + "/api/strategies?size=1").json()["rows"][0]
out["M10_thumb_url_in_api"] = {k: v for k, v in row.items() if "thumb" in k}

# M7: 300 códigos seguidos
t0 = time.time(); st = {}
for i in range(300):
    q = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": ["SNAP_1Day_1V00_9d2b1ff1"], "code": f"guess{i}"}))
    st[q.status] = st.get(q.status, 0) + 1
out["M7_codes"] = {"statuses": st, "seconds": round(time.time() - t0, 1)}

# M3: la gratis con «Avísame de las nuevas» y su enlace de confirmar, abierto como lo abriría un escáner
t_mail = time.time()
f = rq.post(B + "/api/free", headers=H, data=json.dumps({"id": "PYPL_1Day_1MAC_2a2425c6", "email": "escaner.c01@pruebas.test", "news": True}))
time.sleep(1.5)
links = []
for m in sorted(MAIL.glob("*.eml")):
    if m.stat().st_mtime >= t_mail - 1:
        msg = email.message_from_bytes(m.read_bytes(), policy=policy.default)
        links += re.findall(r"https?://\S+", msg.get_body(preferencelist=("plain",)).get_content())
news = [l for l in links if "news" in l]
out["M3_free"] = f.status
if news:
    scan = r.context(); ps = r.page(scan)
    resp = ps.request.get(news[0], max_redirects=0)
    out["M3_scanner_get"] = {"status": resp.status, "location": resp.headers.get("location")}
    ps.goto(news[0]); ps.wait_for_load_state("networkidle"); time.sleep(1.5)
    out["M3_page"] = text_of(ps, "[data-ef-toast]", 160)
    r.shot(ps, "M3_novedades_confirmadas_con_un_GET"); scan.close()

# B1: un enlace #s= mal formado
p2 = ctx.new_page(); errs = []
p2.on("pageerror", lambda e: errs.append(str(e)))
p2.goto(B + "/#s=%E0%A4"); p2.wait_for_load_state("networkidle"); time.sleep(2)
out["B1"] = {"main": text_of(p2, "main", 120)[:80], "pageerror": errs[:1]}
r.shot(p2, "B1_hash_mal_formado"); p2.close()

# B2: un código de 70 caracteres guardado en el navegador
p3 = ctx.new_page()
p3.add_init_script("try{localStorage.setItem('edgefolio-cart-v1', JSON.stringify({cart:['SNAP_1Day_1V00_9d2b1ff1'],bundles:[],packIds:[],code:'" + "x" * 70 + "',applied:'" + "x" * 70 + "'}))}catch(e){}")
p3.goto(B + "/"); p3.wait_for_load_state("networkidle"); time.sleep(2)
p3.reload(); p3.wait_for_load_state("networkidle"); time.sleep(2)
out["B2"] = {"aviso": text_of(p3, "[data-ef-toast]", 160), "carrito": text_of(p3, "[data-sf-cart]", 160)[:100]}
r.shot(p3, "B2_codigo_largo_atascado"); p3.close()

# B3: el presupuesto caído (como a09: una en el carrito, se cae /api/quote, se añade otra)
p4 = ctx.new_page()
p4.goto(B + "/"); p4.wait_for_load_state("networkidle"); time.sleep(1.5)
cards = p4.locator("div.sf-hover2")
buy = [i for i in range(12) if cards.nth(i).locator("button", has_text=re.compile("^Comprar$")).count()]
cards.nth(buy[0]).locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(1.2)
p4.route("**/api/quote", lambda route: route.fulfill(status=500, body='{"error":"errLater"}', content_type="application/json"))
cards.nth(buy[1]).locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(1.5)
out["B3"] = {"carrito": text_of(p4, "[data-sf-cart]", 200)[:140], "aviso": text_of(p4, "[data-ef-toast]", 160)}
r.shot(p4, "B3_presupuesto_caido"); p4.close()

r.close()
(RESULTS / "c01_antes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
