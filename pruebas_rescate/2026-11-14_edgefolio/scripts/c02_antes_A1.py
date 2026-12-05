"""Correcciones, A1 antes: la vuelta de PayPal a «Gracias» cuando el cobro falla de una forma que la tienda no sabe si
cobró. Con el PayPal simulado, un pedido creado antes de que el servidor se recargue es «desconocido» para él: la
tienda contesta errPayPal («No se te ha cobrado nada») y la página vuelve a la tienda sin el número de pedido."""
import json, time
from harness import RESULTS, Run, text_of

B = "http://localhost:5105"
order = (RESULTS / "c01_pedido_A1.txt").read_text(encoding="utf-8").strip()
r = Run("c02", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
seen = []
pg.on("response", lambda resp: seen.append((resp.status, resp.url.replace(B, ""))) if "/capture" in resp.url else None)
pg.goto(B + f"/thanks?token={order}"); pg.wait_for_load_state("networkidle"); time.sleep(2)
out = {"order": order, "capture": seen, "toast": text_of(pg, "[data-ef-toast]", 220), "url_after": pg.url.replace(B, "")}
r.shot(pg, "A1_gracias_dice_no_se_te_ha_cobrado_nada")
r.close()
(RESULTS / "c02_antes_A1.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1).encode("ascii", "backslashreplace").decode())
