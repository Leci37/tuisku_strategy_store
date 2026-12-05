"""Auditoría: sondas de caja negra contra la tienda en marcha (http://localhost:5105). No toca el repo."""
import json, time, re
from decimal import Decimal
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

    # 1. miniaturas: rutas raras
    for path in ("/thumbs/..%2F..%2Fapp.webp", "/thumbs/..%5C..%5Capp.webp", "/thumbs/%2e%2e.webp", "/thumbs/NOEXISTE.webp",
                 "/thumbs/SNOW_1Day_1BOL_7abec5de_profit.webp", "/thumbs/" + "A" * 400 + ".webp", "/static/../app.py",
                 "/static/assets/previews/../../../app.py", "/static/assets/previews/%2e%2e/%2e%2e/%2e%2e/app.py"):
        r = rq.get(B + path, max_redirects=0)
        out.setdefault("thumbs", []).append((path[:60], r.status, r.headers.get("content-type", "")[:20], len(r.body())))

    # 2. el catálogo entero de pago en un carrito, con demo20: ¿cuadran las líneas con el total?
    rows = rq.get(B + "/api/strategies?paid=1&size=100").json()["rows"]
    ids = [x["id"] for x in rows]
    q = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": ids, "code": "demo20"})).json()
    out["quote_all_keys"] = sorted(q.keys())
    out["quote_all"] = {k: q.get(k) for k in ("subtotal", "discount", "total", "tier_rate", "code_rate", "rate", "code_status")}
    lines = q.get("lines") or q.get("items") or []
    if isinstance(lines, list) and lines and isinstance(lines[0], dict):
        keys = lines[0].keys()
        out["quote_line_keys"] = sorted(keys)
        pk = next((k for k in ("price", "net", "amount", "paid") if k in keys), None)
        if pk:
            out["sum_lines"] = str(sum(Decimal(str(x[pk])) for x in lines))
    out["n_paid"] = len(ids)

    # 3. carritos raros
    tests = {
        "repetida": {"items": [ids[0], ids[0], ids[0]]},
        "pack_repetido": {"items": [], "pack": [ids[0]] * 5},
        "pack_y_suelta": {"items": [ids[0]], "pack": ids[:5]},
        "lote_y_suelta": {"items": ["SNOW_1Day_1BOL_7abec5de"], "bundles": ["top5"]},
        "lote_y_pack": {"items": [], "bundles": ["top5"], "pack": ids[:5]},
        "codigo_unicode": {"items": [ids[0]], "code": "ＤＥＭＯ２０"},
        "codigo_minus_espacios": {"items": [ids[0]], "code": " demo20\t"},
        "items_no_lista": {"items": "SNOW_1Day_1BOL_7abec5de"},
        "items_null": {"items": None},
        "10000_items": {"items": [ids[0]] * 10000},
        "item_numero": {"items": [123]},
    }
    for name, body in tests.items():
        t0 = time.time()
        r = rq.post(B + "/api/quote", headers=H, data=json.dumps(body))
        jj = j(r)
        out.setdefault("quotes", []).append((name, r.status, (jj.get("error") if isinstance(jj, dict) and jj.get("error") else {k: jj.get(k) for k in ("subtotal", "total", "code_status")} if isinstance(jj, dict) else jj), round(time.time() - t0, 2)))

    # 4. ?link=, ?news= y ?proof= raros: ¿qué enseña la página?
    for url in ("/?link=errInventado", "/?link=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E", "/?link=dialogClose", "/?news=raro", "/?checkout=raro",
                "/mine?proof=basura"):
        pg2 = ctx.new_page(); pg2.goto(B + url); pg2.wait_for_load_state("networkidle"); time.sleep(1.5)
        toast = pg2.evaluate("() => (document.querySelector('[data-ef-toast]')||{}).innerText || ''")
        imgs = pg2.evaluate("() => document.querySelectorAll('img[src=\"x\"]').length")
        out.setdefault("params", []).append((url, pg2.url.replace(B, ""), re.sub(r"\s+", " ", toast)[:120], imgs))
        pg2.close()

    # 5. cambios de moneda: ¿de qué día?
    fx = rq.get(B + "/api/fx").json()
    out["fx"] = {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in list(v.items())[:4]}) for k, v in fx.items()}

    # 6. correo de una gratis: mayúsculas, espacios, +etiqueta, unicode
    for e in ("Ana.Lim@Pruebas.Test", " ana.lim@pruebas.test ", "ana.lim+1@pruebas.test", "añá@pruebas.test", "a" * 250 + "@pruebas.test"):
        r = rq.post(B + "/api/free", headers=H, data=json.dumps({"id": "PYPL_1Day_1MAC_2a2425c6", "email": e}))
        out.setdefault("free_emails", []).append((e[:40], r.status, j(r)))
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
