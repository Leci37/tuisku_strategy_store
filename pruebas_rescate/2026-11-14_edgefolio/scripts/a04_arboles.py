"""Auditoría: la ficha y «Cómo decide» de las 94 estrategias, en escritorio, con los errores de la consola."""
import json, time, re
from playwright.sync_api import sync_playwright

B = "http://localhost:5105"
ids = None
bad = []
stats = {"ok": 0}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(locale="es-ES", viewport={"width": 1280, "height": 860})
    ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    ids = [r["id"] for r in pg.request.get(B + "/api/strategies?size=100").json()["rows"]]
    for sid in ids:
        errs.clear()
        pg.goto(B + "/s/" + sid + "/tree"); pg.wait_for_load_state("networkidle")
        try:
            pg.wait_for_selector("main [aria-label^='Puntuación'], main [aria-label^='Comprar'], main [aria-label^='Vender'], main [aria-label^='Esperar']", timeout=8000)
            n = pg.locator("main [aria-label^='Puntuación']").count()
            forest = re.search(r"La estrategia (tiene un solo árbol|combina \d+ árboles|combina muchos árboles)", pg.locator("main").inner_text())
            unnamed = pg.evaluate("() => (document.querySelector('main').innerText.match(/Valor de este indicador tal como se usó/g) || []).length")
            if errs or not forest or n == 0 or unnamed:
                bad.append({"id": sid, "errs": errs[:3], "results": n, "forest": forest.group(0) if forest else None, "unnamed": unnamed})
            else:
                stats["ok"] += 1
        except Exception as e:  # noqa: BLE001
            bad.append({"id": sid, "errs": errs[:3], "exc": str(e)[:120]})
    b.close()
print(json.dumps({"total": len(ids), **stats, "mal": bad}, ensure_ascii=False, indent=1))
