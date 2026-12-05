import sys, time, json
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5105/"
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(locale="es-ES", viewport={"width":1280,"height":860})
    pg = ctx.new_page(); errs=[]
    pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
    pg.goto(url); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
    out = pg.evaluate("""() => [...document.querySelectorAll('button,a,input,[role=tab],[role=dialog],dialog')].filter(e=>e.offsetParent!==null||e.tagName=='DIALOG').slice(0,%s).map(e=>e.tagName+'|'+(e.getAttribute('class')||'').slice(0,40)+'|'+[...e.attributes].filter(a=>a.name.startsWith('data-')||a.name.startsWith('aria-')||a.name=='href'||a.name=='name'||a.name=='placeholder').map(a=>a.name+'='+a.value.slice(0,40)).join(',')+'|'+(e.innerText||e.value||'').replace(/\s+/g,' ').slice(0,50))""" % (sys.argv[2] if len(sys.argv)>2 else 80))
    print("\n".join(out)); print("ERR", errs)
    b.close()
