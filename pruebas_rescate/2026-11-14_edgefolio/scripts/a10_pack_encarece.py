"""Auditoría: en la página, «Añadir pack» de «Top 5» sube el total de un carrito grande (baja de tramo)."""
import json, re, time
from harness import Run, text_of

B = "http://localhost:5105"
TOP5 = ["SNOW_1Day_1BOL_7abec5de", "ADBE_1Day_2BV0_dcb45328", "META_1Day_2BB0_2e69d656", "AMD_1Day_1M00_c7520cc7", "CRWD_1Day_1SQU_411cb608"]
r = Run("a10", B)
ctx = r.context(); pg = r.page(ctx)
rows = pg.request.get(B + "/api/strategies?paid=1&size=100").json()["rows"]
at69 = [x["id"] for x in rows if x["price"] == 69 and x["id"] not in TOP5][:10]
cart = {"cart": TOP5 + at69, "bundles": [], "packIds": [], "code": "", "applied": ""}
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1');localStorage.setItem('edgefolio-cart-v1'," + json.dumps(json.dumps(cart)) + ")}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(2)
before = text_of(pg, "[data-sf-cart]", 200)
s1 = r.shot(pg, "antes_del_pack")
pg.evaluate("() => window.scrollTo(0, 380)")
pg.locator("main button", has_text="Añadir pack").first.click(); time.sleep(2)
after = text_of(pg, "[data-sf-cart]", 200)
s2 = r.shot(pg, "despues_del_pack")
print("ANTES  ", before[:120]); print("DESPUÉS", after[:120]); print(s1, s2)
r.close()
