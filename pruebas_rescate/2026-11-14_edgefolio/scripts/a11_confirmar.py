"""Auditoría: confirmar en la tienda en marcha hallazgos de las revisiones de catálogo y de acceso."""
import json, re, time
from harness import Run, text_of

B = "http://localhost:5105"
out = {}
r = Run("a11", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1)
csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
rq = pg.request
# C2: caché de las miniaturas
t = rq.get(B + "/thumbs/SNOW_1Day_1BOL_7abec5de_profit.webp")
out["thumb_cache"] = t.headers.get("cache-control")
# B4: HEAD gasta descargas
o = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["SNAP_1Day_1V00_9d2b1ff1"]})).json()
c = rq.post(B + f"/api/orders/{o['id']}/capture", headers=H, data="{}").json()
tok = re.search(r"/api/download/([^?]+)", c["downloads"][0]["url"]).group(1)
heads = [rq.head(B + f"/api/download/{tok}").status for _ in range(3)]
left = 0
while left < 15:
    rr = rq.get(B + f"/api/download/{tok}", headers={"Accept": "application/json"})
    if rr.status != 200:
        break
    left += 1
out["head_spends"] = {"heads": heads, "gets_left_after_3_heads": left}
# C4: un enlace #s= mal formado
p2 = ctx.new_page(); errs = []
p2.on("pageerror", lambda e: errs.append(str(e)))
p2.goto(B + "/#s=%E0%A4"); p2.wait_for_load_state("networkidle"); time.sleep(2)
main_txt = text_of(p2, "main", 200)
s = r.shot(p2, "hash_mal_formado")
out["hash_malformed"] = {"main": main_txt[:80], "pageerror": errs[:1]}
p2.close()
# C10: un código guardado de 70 caracteres
p3 = ctx.new_page()
p3.add_init_script("try{localStorage.setItem('edgefolio-cart-v1', JSON.stringify({cart:['SNAP_1Day_1V00_9d2b1ff1'],bundles:[],packIds:[],code:'" + "x" * 70 + "',applied:'" + "x" * 70 + "'}))}catch(e){}")
p3.goto(B + "/"); p3.wait_for_load_state("networkidle"); time.sleep(2)
t1 = text_of(p3, "[data-ef-toast]", 160); cart1 = text_of(p3, "[data-sf-cart]", 160)
p3.reload(); p3.wait_for_load_state("networkidle"); time.sleep(2)
t2 = text_of(p3, "[data-ef-toast]", 160)
s2 = r.shot(p3, "codigo_largo_atascado")
out["long_code"] = {"aviso": t1, "carrito": cart1[:100], "tras_recargar": t2}
p3.close()
r.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
