import json, time
from playwright.sync_api import sync_playwright
B = "http://localhost:5105"
bad = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(locale="es-ES", viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
    pg = ctx.new_page(); errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    ids = [r["id"] for r in pg.request.get(B + "/api/strategies?size=100").json()["rows"]]
    for sid in ids:
        for tail in ("", "/tree"):
            errs.clear()
            pg.goto(B + "/s/" + sid + tail); pg.wait_for_load_state("networkidle"); time.sleep(0.3)
            over = pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            wide = pg.evaluate("() => [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > window.innerWidth + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('[style*=overflow]') }).slice(0,2).map(e => e.tagName + ':' + (e.innerText||'').slice(0,30))")
            if over > 0 or errs:
                bad.append({"url": sid + tail, "over": over, "wide": wide, "errs": errs[:2]})
    b.close()
print(json.dumps({"paginas": len(ids) * 2, "mal": bad}, ensure_ascii=False, indent=1))
