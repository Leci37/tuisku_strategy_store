"""Correcciones: el «después», contra la tienda en marcha (5105, que se recarga con el árbol de trabajo).

    c03_despues.py A3 A1pedido      (antes de una recarga: crea el pedido de A1)
    c03_despues.py A1 M4 B4 ...      (lo que se quiera comprobar)
"""
import base64, html, json, re, sys, time
from harness import RESULTS, Run, text_of

B = "http://localhost:5105"
PREV = r"C:\Users\leci\Documents\tuisku\tuisku_strategy_store\static\assets\previews"
want = set(sys.argv[1:])
path = RESULTS / "c03_despues.json"
out = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
r = Run("c03", B)
r.n = len(list((RESULTS.parent / "capturas").glob("c03_*.png")))
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1)
csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
rq = pg.request
SNAP = "SNAP_1Day_1V00_9d2b1ff1"


def bought():
    o = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": [SNAP]})).json()
    c = rq.post(B + f"/api/orders/{o['id']}/capture", headers=H, data="{}").json()
    return o["id"], c


if "A3" in want:
    from pathlib import Path
    trees = {}
    for f in sorted(Path(PREV).glob("*.pine")):
        s = f.stem.replace("_", "/").replace("-", "+")
        name = base64.b64decode(s + "=" * (-len(s) % 4)).decode()
        body = rq.get(B + "/static/assets/previews/" + f.name).text()
        trees[name] = len(re.findall(r"^decision_tree_", body, re.M))
    out["A3"] = {"previews": len(trees), "more_than_one_tree": {k: v for k, v in trees.items() if v > 1},
                 "ADBE - 1Day - 1S00": next(v for k, v in trees.items() if k.startswith("ADBE - 1Day - 1S00"))}
    adbe = next(f for f in Path(PREV).glob("*.pine") if base64.b64decode(f.stem.replace("_", "/").replace("-", "+") + "==").decode().startswith("ADBE - 1Day - 1S00"))
    url = "/static/assets/previews/" + adbe.name
    resp = rq.get(B + url); body = resp.text()
    p = ctx.new_page(); p.set_viewport_size({"width": 1280, "height": 1400})
    shown = html.escape(body).replace("decision_tree_", "<mark>decision_tree_</mark>")
    p.set_content(f"<p style='font:14px sans-serif'>GET {url} (sin sesión) → {resp.status}, ADBE 1Day 1S00, de pago (69 US$)</p>"
                  f"<pre style='font:11px monospace;white-space:pre-wrap'>{shown}</pre>")
    r.shot(p, "A3_vista_previa_ADBE_1S00_un_arbol"); p.close()
    # y «Cómo decide» de esa estrategia sigue pintando su primer árbol
    p = ctx.new_page(); errs = []
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.goto(B + "/s/ADBE_1Day_1S00_6c6818a7/tree"); p.wait_for_load_state("networkidle"); time.sleep(2.5)
    out["A3"]["tree_page"] = {"text": text_of(p, "main", 300)[:200], "pageerror": errs[:1]}
    r.shot(p, "A3_como_decide_ADBE_1S00"); p.close()

if "A1pedido" in want:
    o = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": [SNAP]})).json()
    (RESULTS / "c03_pedido_A1.txt").write_text(o["id"], encoding="utf-8")
    out["A1_order_for_later"] = o["id"]

if "A1" in want:
    order = (RESULTS / "c03_pedido_A1.txt").read_text(encoding="utf-8").strip()
    seen = []
    pg.on("response", lambda resp: seen.append((resp.status, resp.url.replace(B, ""))) if "/capture" in resp.url else None)
    pg.goto(B + f"/thanks?token={order}"); pg.wait_for_load_state("networkidle"); time.sleep(2)
    out["A1"] = {"order": order, "capture": seen, "toast": text_of(pg, "[data-ef-toast]", 260),
                 "url_after": pg.url.replace(B, "")}
    r.shot(pg, "A1_gracias_pide_recargar_y_no_volver_a_pagar")

if "M4" in want:
    _, c = bought()
    tok = re.search(r"/api/download/([^?]+)", c["downloads"][0]["url"]).group(1)
    heads = [rq.head(B + f"/api/download/{tok}").status for _ in range(3)]
    left = 0
    while left < 15 and rq.get(B + f"/api/download/{tok}", headers={"Accept": "application/json"}).status == 200:
        left += 1
    out["M4"] = {"heads": heads, "gets_left_after_3_heads": left}

if "B4" in want:
    order, _ = bought()
    other = r.context(); po = r.page(other)
    po.goto(B + "/"); po.wait_for_load_state("networkidle")
    csrf2 = po.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
    c2 = po.request.post(B + f"/api/orders/{order}/capture", headers={"X-CSRFToken": csrf2, "Content-Type": "application/json"}, data="{}").json()
    mine = rq.post(B + f"/api/orders/{order}/capture", headers=H, data="{}").json()
    out["B4"] = {"other_browser": {"payer": c2.get("payer"), "links_hidden": c2.get("links_hidden")},
                 "buyer_browser": {"payer": mine.get("payer"), "links_hidden": mine.get("links_hidden")}}
    other.close()

if "M10" in want:
    row = rq.get(B + "/api/strategies?size=1").json()["rows"][0]
    thumb = row["thumb_profit"]
    out["M10"] = {"thumb_url_in_api": thumb, "cache_control": rq.get(B + thumb).headers.get("cache-control"),
                  "cache_control_without_version": rq.get(B + thumb.split("?")[0]).headers.get("cache-control")}

if "M7" in want:
    t0 = time.time(); st = {}
    for i in range(300):
        q = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": [SNAP], "code": f"guess{i}"}))
        key = str(q.status) + ("" if q.status == 200 else " " + str(q.json().get("error")))
        st[key] = st.get(key, 0) + 1
    out["M7"] = {"statuses": st, "seconds": round(time.time() - t0, 1),
                 "quote_without_code_after": rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": [SNAP]})).status}

if "B1" in want:
    p2 = ctx.new_page(); errs = []
    p2.on("pageerror", lambda e: errs.append(str(e)))
    p2.goto(B + "/#s=%E0%A4"); p2.wait_for_load_state("networkidle"); time.sleep(2)
    out["B1"] = {"main": text_of(p2, "main", 120)[:80], "toast": text_of(p2, "[data-ef-toast]", 120), "pageerror": errs[:1]}
    r.shot(p2, "B1_hash_mal_formado"); p2.close()

if "B2" in want:
    c3 = r.context(); p3 = r.page(c3)
    c3.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
    c3.add_init_script("if(!sessionStorage.getItem('b2')){sessionStorage.setItem('b2','1');try{localStorage.setItem('edgefolio-cart-v1', JSON.stringify({cart:['" + SNAP + "'],bundles:[],packIds:[],code:'" + "x" * 70 + "',applied:'" + "x" * 70 + "'}))}catch(e){}}")
    p3.goto(B + "/"); p3.wait_for_load_state("networkidle"); time.sleep(2)
    t1 = text_of(p3, "[data-ef-toast]", 160)
    p3.reload(); p3.wait_for_load_state("networkidle"); time.sleep(2)
    out["B2"] = {"aviso": t1, "aviso_tras_recargar": text_of(p3, "[data-ef-toast]", 160),
                 "carrito": text_of(p3, "[data-sf-cart]", 160)[:100],
                 "maxlength": p3.evaluate("() => [...document.querySelectorAll('input')].filter(i => /c[oó]digo|code/i.test(i.placeholder || i.getAttribute('aria-label') || '')).map(i => i.maxLength)")}
    r.shot(p3, "B2_codigo_largo"); c3.close()

r.close()
path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in out if k in want or k.startswith(tuple(want))}, ensure_ascii=False, indent=1).encode("ascii", "backslashreplace").decode())
