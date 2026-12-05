"""Auditoría: confirmar en la tienda en marcha los hallazgos de dinero que se pueden reproducir por la API."""
import json, time
from playwright.sync_api import sync_playwright

B = "http://localhost:5105"
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.goto(B + "/"); time.sleep(1)
    csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
    H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
    rq = pg.request

    def quote(body):
        r = rq.post(B + "/api/quote", headers=H, data=json.dumps(body))
        jj = r.json()
        return jj.get("error") or {k: jj.get(k) for k in ("subtotal", "tier_rate", "code_rate", "total", "code_status", "next_tier")}

    bundles = rq.get(B + "/api/bundles").json()
    top5 = next(x for x in (bundles.get("bundles") or bundles) if x.get("key") == "top5") if isinstance(bundles, (dict, list)) else None
    top5_ids = top5["ids"] if top5 and "ids" in top5 else top5.get("items") if top5 else None
    rows = rq.get(B + "/api/strategies?paid=1&size=100").json()["rows"]
    at69 = [x["id"] for x in rows if x["price"] == 69 and x["id"] not in (top5_ids or [])][:10]
    out["top5_ids"] = top5_ids
    # H3: el lote encarece el carrito al bajarlo de tramo
    a = quote({"items": top5_ids + at69})
    bq = quote({"items": at69, "bundles": ["top5"]})
    out["lote_vs_sueltas_1000"] = {"sueltas": a, "con_lote": bq}
    # H6/next_tier con demo20 entre 500 y 1000
    mid = [x["id"] for x in rows][:12]
    out["next_tier_demo20"] = quote({"items": mid, "code": "demo20"})
    # H7: 300 códigos seguidos, ¿algún límite?
    t0 = time.time(); statuses = {}
    for i in range(300):
        r = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": [at69[0]], "code": f"prueba{i:03d}"}))
        statuses[r.status] = statuses.get(r.status, 0) + 1
    r = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": [at69[0]], "code": "demo20"}))
    out["codigos_seguidos"] = {"respuestas": statuses, "segundos": round(time.time() - t0, 1), "despues_demo20": r.json().get("code_status")}
    b.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
