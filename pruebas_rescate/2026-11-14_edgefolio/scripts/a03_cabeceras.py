import json, time
from playwright.sync_api import sync_playwright
B = "http://localhost:5105"
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(); pg = ctx.new_page(); pg.goto(B + "/"); time.sleep(1)
    csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
    H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
    o = pg.request.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["SHOP_1Day_1V00_0b996044"]}))
    print("orders", o.status, o.json().get("error") or "", "| set-cookie:", [h["value"][:160] for h in o.headers_array if h["name"].lower() == "set-cookie"])
    print("orders cache-control:", o.headers.get("cache-control"))
    for path in ("/", "/thanks?token=FAKE-NOEXISTE", "/mine", "/api/config", "/api/strategies?size=1", "/api/me", "/s/SNOW_1Day_1BOL_7abec5de"):
        r = pg.request.get(B + path, max_redirects=0)
        print(path, r.status, "| cache:", r.headers.get("cache-control"), "| csp:", (r.headers.get("content-security-policy") or "")[:60])
    print([ (c["name"], c["httpOnly"], c["sameSite"], c["secure"]) for c in ctx.cookies()])
    b.close()
