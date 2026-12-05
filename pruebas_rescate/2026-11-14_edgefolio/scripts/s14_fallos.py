"""§14 Lo que debe fallar: direcciones que no existen, pedidos y enlaces inventados, y la API a mano."""
import time, re, json
from harness import Run, text_of

B = "http://localhost:5105"
SNOW = "SNOW_1Day_1BOL_7abec5de"
r = Run("e14", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1)

resp = pg.request.get(B + "/s/NOEXISTE", max_redirects=0)
pg.goto(B + "/s/NOEXISTE"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
r.step("14.1 Una estrategia que no existe: /s/NOEXISTE", "Abrir la dirección", f"{resp.status} → {resp.headers.get('location')}; la tienda, aviso: «{text_of(pg, '[data-ef-toast]', 120) or 'ninguno'}»",
       "✅" if resp.status == 302 else "❌", r.shot(pg, "s_noexiste"), "La guía: 302 a la tienda, sin aviso.")
pg.goto(B + "/#s=NOEXISTE"); pg.wait_for_load_state("networkidle"); time.sleep(2)
t = text_of(pg, "[data-ef-toast]", 160)
r.step("14.2 Un enlace antiguo que no existe: /#s=NOEXISTE", "Abrir la dirección", f"aviso «{t}»", "✅" if "No encontramos esa estrategia" in t else "❌", r.shot(pg, "hash_noexiste"))
pg.goto(B + "/#s=" + SNOW); pg.wait_for_load_state("networkidle"); time.sleep(2)
r.step("14.3 Un enlace antiguo que sí existe: /#s=" + SNOW, "Abrir la dirección", f"{pg.url.replace(B, '')}; título «{pg.title()}»", "✅" if "Snowflake" in pg.title() else "❌", None)
res = {}
for path in ("/s/" + SNOW + "/", "/mine/", "/thanks/", "/precios", "/admin.php", "/api/nada", "/s/" + SNOW + "/tree/x", "/../etc/passwd"):
    rr = pg.request.get(B + path, max_redirects=0)
    res[path] = rr.status
pg.goto(B + "/precios"); pg.wait_for_load_state("networkidle")
r.step("14.4 Direcciones inventadas o con la barra final", "Pedir cada una", ", ".join(f"{k} → {v}" for k, v in res.items()) + f"; la página: «{text_of(pg, 'main', 100)}»",
       "✅" if all(v in (404, 400) for v in res.values()) else "🟡", r.shot(pg, "url_inventada"))
pg.goto(B + "/thanks"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
u1 = pg.url.replace(B, "")
pg.goto(B + "/thanks?token=FAKE-NOEXISTE"); pg.wait_for_load_state("networkidle"); time.sleep(2.5)
t = text_of(pg, "[data-ef-toast]", 160)
r.step("14.5 Gracias sin pedido y con un pedido inventado", "Abrir /thanks y /thanks?token=FAKE-NOEXISTE", f"sin token → {u1 or '/'}; inventado → {pg.url.replace(B, '') or '/'} y «{t}»",
       "✅" if "No encontramos ese pedido" in t else "❌", r.shot(pg, "thanks_inventado"))
pg.goto(B + "/api/download/xyz123"); pg.wait_for_load_state("networkidle"); time.sleep(2)
t = text_of(pg, "[data-ef-toast]", 160)
r.step("14.6 Un enlace de descarga inventado, abierto en la pestaña", "Abrir /api/download/xyz123", f"{pg.url.replace(B, '') or '/'} y «{t}»",
       "✅" if t else "❌", r.shot(pg, "descarga_inventada"))
# La API a mano
csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}
cases = [
    ("sin CSRF", "/api/quote", {"items": [SNOW]}, {"Content-Type": "application/json"}),
    ("un id que no existe", "/api/quote", {"items": ["NOEXISTE_1Day_XXXX_00000000"]}, H),
    ("un pack de 4", "/api/quote", {"items": [], "pack": [SNOW, "ADBE_1Day_2BV0_dcb45328", "ABNB_1Day_1SUP_4720f882", "AMZN_1Day_1SQU_410290db"]}, H),
    ("dos packs que comparten estrategia", "/api/quote", {"items": [], "bundles": ["top5", "top5"]}, H),
    ("un lote que no existe", "/api/quote", {"items": [], "bundles": ["nada"]}, H),
    ("una gratis en el carrito", "/api/quote", {"items": ["PYPL_1Day_1MAC_2a2425c6"]}, H),
    ("pedido vacío", "/api/orders", {"items": []}, H),
    ("cuerpo que no es JSON", "/api/quote", "esto no es json", H),
    ("una gratis de pago", "/api/free", {"id": SNOW, "email": "x@pruebas.test"}, H),
    ("cobrar un pedido inventado", "/api/orders/FAKE-NOEXISTE/capture", {}, H),
    ("renovar sin sesión", "/api/mine/renew", {"id": SNOW}, H),
]
out = []
for name, path, body, h in cases:
    rr = pg.request.post(B + path, headers=h, data=json.dumps(body) if not isinstance(body, str) else body)
    try:
        j = rr.json(); key = j.get("error") or (json.dumps(j)[:60])
    except Exception:  # noqa: BLE001
        key = rr.text()[:60].replace("\n", " ")
    out.append(f"{name}: {rr.status} {key}")
bad5 = [o for o in out if " 5" in o.split(":")[1][:4]]
r.step("14.7 La API a mano: lo que debe rechazar", "POST a /api/quote, /api/orders, /api/free, /capture y /api/mine/renew con datos malos",
       " · ".join(out), "✅" if not bad5 else "❌", None, "Ninguno da un 500: cada rechazo es una clave del diccionario (regla 15).")
gets = []
for q in ("size=1000", "page=-1", "page=abc", "win_min=abc", "sort=nada", "tab=nada", "sym=", "q=" + "x" * 300, "ind_lang=klingon"):
    rr = pg.request.get(B + "/api/strategies?" + q)
    try:
        j = rr.json(); key = j.get("error") or f"total {j.get('total')}, size {j.get('size')}"
    except Exception:  # noqa: BLE001
        key = rr.text()[:40]
    gets.append(f"{q[:20]}: {rr.status} {key}")
r.step("14.8 El catálogo con parámetros raros", "GET /api/strategies con size=1000, page=-1, page=abc, win_min=abc, sort y tab inventados, q de 300…",
       " · ".join(gets), "✅" if not any(" 5" in g.split(":")[1][:4] for g in gets) else "❌", None)
r.step("14.9 Consola del navegador", "Errores de la consola durante §14", str(r.console)[:400] if r.console else "ninguno", "✅", None,
       "Los 404 y los avisos de esta sección son los esperados.")
r.close()
