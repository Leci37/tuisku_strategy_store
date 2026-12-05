import time, re
from playwright.sync_api import sync_playwright
B="http://localhost:5105"
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(locale="es-ES", viewport={"width":1280,"height":860})
    ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
    pg=ctx.new_page(); pg.goto(B+"/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
    pg.locator("input[data-search=lite]").fill("2BB0"); time.sleep(1.5)
    c=pg.locator("div.sf-hover2").filter(has_text="AMD")
    print(c.count())
    print(re.sub(r"\s+"," ",c.first.inner_text())[:300])
    b.close()
