import json, time, email, glob, os
from email import policy
from pathlib import Path
from playwright.sync_api import sync_playwright
B = "http://localhost:5105"
MAIL = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\mail")
res = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in ("ar", "en", "hi"):
        ctx = b.new_context(); ctx.add_cookies([{"name": "zt_lang", "value": lang, "url": B}])
        pg = ctx.new_page(); pg.goto(B + "/"); time.sleep(0.8)
        csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
        H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
        t0 = time.time() - 1
        pg.request.post(B + "/api/free", headers=H, data=json.dumps({"id": "AMD_1Day_2BB0_eba9ee23", "email": f"idioma.{lang}@pruebas.test"}))
        o = pg.request.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["SHOP_1Day_1V00_0b996044"], "code": "demo20"})).json()
        pg.request.post(B + f"/api/orders/{o['id']}/capture", headers=H, data="{}")
        time.sleep(1)
        for f in sorted(MAIL.glob("*.eml")):
            if f.stat().st_mtime >= t0:
                m = email.message_from_bytes(f.read_bytes(), policy=policy.default)
                body = m.get_body(preferencelist=("plain",)).get_content()
                res.append((lang, f.name.split("-", 3)[-1], m["Subject"], body.strip().splitlines()[0][:70], [l for l in body.splitlines() if "USD" in l or "$" in l][:2]))
        ctx.close()
    b.close()
for r in res: print(r)
