"""Auditoría, sondas 2: el límite diario de gratis, «Descargar todo» con enlaces repetidos y un enlace renovado."""
import json, time, re
from playwright.sync_api import sync_playwright

B = "http://localhost:5105"
out = {}


def j(r):
    try:
        return r.json()
    except Exception:  # noqa: BLE001
        return r.text()[:120]


with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(locale="es-ES"); pg = ctx.new_page()
    pg.goto(B + "/"); time.sleep(1)
    csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
    H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
    rq = pg.request

    # A. Una compra simulada por la API, como la página: crear el pedido y cobrarlo
    o = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": ["PINS_1Day_2BB0_9297bf53", "U_1Day_2BB0_9b0ea91f"]}))
    oj = j(o); out["order"] = (o.status, {k: oj.get(k) for k in ("id", "total", "approve_url")} if isinstance(oj, dict) else oj)
    oid = oj.get("id") if isinstance(oj, dict) else None
    if oid:
        c = rq.post(B + f"/api/orders/{oid}/capture", headers=H, data="{}")
        cj = j(c)
        toks = [re.search(r"/api/download/([^?]+)", d["url"]).group(1) for d in cj.get("downloads", []) if d.get("url")] if isinstance(cj, dict) else []
        out["capture"] = (c.status, cj.get("status") if isinstance(cj, dict) else cj, len(toks))
        if len(toks) >= 2:
            t1, t2 = toks[:2]
            r = rq.get(B + f"/api/download/all?t={t1}&t={t1}&t={t1}&t={t2}")
            out["all_repeated"] = (r.status, r.headers.get("content-type"), len(r.body()))
            # ¿cuántas descargas gastó cada enlace? Las que quedan: pedir hasta que diga que no
            left = {}
            for t in (t1, t2):
                n = 0
                while n < 15:
                    rr = rq.get(B + f"/api/download/{t}", headers={"Accept": "application/json"})
                    if rr.status != 200:
                        left[t[:6]] = (n, rr.status, j(rr))
                        break
                    n += 1
            out["left_after_all"] = left
            # un enlace gastado: «Pedir un enlace nuevo» sin sesión
            r = rq.post(B + "/api/mine/renew", headers=H, data=json.dumps({"id": "PINS_1Day_2BB0_9297bf53"}))
            out["renew_without_session"] = (r.status, j(r))
        # capturar otra vez
        c2 = rq.post(B + f"/api/orders/{oid}/capture", headers=H, data="{}")
        out["capture_again"] = (c2.status, j(c2).get("paid_now") if isinstance(j(c2), dict) else j(c2))
        # el mismo pedido desde otro navegador (sin la cookie de quien compró)
        ctx2 = b.new_context(); p2 = ctx2.new_page(); p2.goto(B + "/"); time.sleep(0.5)
        csrf2 = p2.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
        c3 = p2.request.post(B + f"/api/orders/{oid}/capture", headers={"X-CSRFToken": csrf2, "Content-Type": "application/json"}, data="{}")
        c3j = j(c3)
        out["capture_other_browser"] = (c3.status, {k: c3j.get(k) for k in ("status", "total", "email", "payer", "downloads", "links_hidden")} if isinstance(c3j, dict) else c3j)

    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
