"""Auditoría: si /api/quote falla (red o 500), ¿qué total enseña el carrito? Con una captura."""
import re, time
from harness import Run, text_of

B = "http://localhost:5105"
r = Run("a09", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
cards = pg.locator("div.sf-hover2")
buy = [i for i in range(12) if cards.nth(i).locator("button", has_text=re.compile("^Comprar$")).count()]
cards.nth(buy[0]).locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(1.2)
before = text_of(pg, "[data-sf-cart]", 200)
pg.route("**/api/quote", lambda route: route.fulfill(status=500, body='{"error":"errLater"}', content_type="application/json"))
cards.nth(buy[1]).locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(1.5)
after = text_of(pg, "[data-sf-cart]", 200)
toast = text_of(pg, "[data-ef-toast]", 160)
s = r.shot(pg, "presupuesto_caido")
pg.unroute("**/api/quote")
cards.nth(buy[2]).locator("button", has_text=re.compile("^Comprar$")).click(); time.sleep(1.5)
again = text_of(pg, "[data-sf-cart]", 200)
print("ANTES  ", before)
print("FALLA  ", after, "| aviso:", toast)
print("LUEGO  ", again)
r.close()
