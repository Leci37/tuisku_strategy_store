import json, time
from playwright.sync_api import sync_playwright
from anadir import patch
B = "http://localhost:5105"
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(); pg = ctx.new_page(); pg.goto(B + "/"); time.sleep(1)
    csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
    H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
    r1 = pg.request.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["PYPL_1Day_1MAC_2a2425c6"]}))
    r2 = pg.request.post(B + "/api/quote", headers=H, data=json.dumps({"items": ["SNOW_1Day_1BOL_7abec5de"], "code": "x" * 500}))
    out = f"pedido con sólo una gratis: {r1.status} {r1.json().get('error')}; un código de 500 caracteres: {r2.status} {(r2.json().get('error') or r2.json().get('code_status'))}"
    print(out)
    b.close()
patch("e14", "14.7", note="Ninguno da un 500: cada rechazo es una clave del diccionario (regla 15). Repetir un lote cuenta una vez (no hay dos lotes del catálogo que compartan estrategia para probar `errBundleOverlap`). Además: " + out + ".")
