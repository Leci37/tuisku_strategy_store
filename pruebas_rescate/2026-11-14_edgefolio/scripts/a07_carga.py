import time, collections
from playwright.sync_api import sync_playwright
B = "http://localhost:5105"
with sync_playwright() as p:
    b = p.chromium.launch()
    for mobile in (False, True):
        ctx = b.new_context(viewport={"width": 390, "height": 844} if mobile else {"width": 1280, "height": 860}, is_mobile=mobile, has_touch=mobile)
        pg = ctx.new_page(); reqs = []; sizes = collections.Counter()
        pg.on("requestfinished", lambda r: reqs.append(r))
        t0 = time.time(); pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); t = time.time() - t0
        kinds = collections.Counter(); total = 0
        for r in reqs:
            try:
                n = len(r.response().body())
            except Exception:  # noqa: BLE001
                n = 0
            total += n
            u = r.url.replace(B, "")
            k = "api/strategies/<id>" if u.startswith("/api/strategies/") else u.split("?")[0] if u.startswith("/api/") else u.split("/")[1] if u.count("/") > 1 else u
            kinds[k] += 1; sizes[k] += n
        print("móvil" if mobile else "escritorio", f"{len(reqs)} peticiones, {total // 1024} KB, {t:.1f} s")
        for k, v in kinds.most_common(12): print("   ", v, k, sizes[k] // 1024, "KB")
        ctx.close()
    b.close()
