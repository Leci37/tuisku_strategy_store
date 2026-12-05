"""Mejoras: lo que se ve en la tienda en marcha (5105), antes y después de aplicarlas.

    m01_vivo.py antes | despues

Deja resultados/m01_<fase>.json y las capturas m01_<fase>_NN_*.png."""
import email, json, re, sys, time
from email import policy
from pathlib import Path
from harness import RESULTS, Run, text_of

B = "http://localhost:5105"
MAIL = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\mail")
TOP5 = ["SNOW_1Day_1BOL_7abec5de", "ADBE_1Day_2BV0_dcb45328", "META_1Day_2BB0_2e69d656", "AMD_1Day_1M00_c7520cc7", "CRWD_1Day_1SQU_411cb608"]
phase = sys.argv[1]
out = {}
r = Run(f"m01_{phase}", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
rq = pg.request
csrf = pg.evaluate("() => document.querySelector('meta[name=csrf-token]').content")
H = {"X-CSRFToken": csrf, "Content-Type": "application/json"}


def mails_since(t0, to=None):
    found = []
    for f in sorted(MAIL.glob("*.eml")):
        if f.stat().st_mtime >= t0 - 1:
            m = email.message_from_bytes(f.read_bytes(), policy=policy.default)
            if to is None or to in (m["To"] or ""):
                found.append((m["Subject"], m.get_body(preferencelist=("plain",)).get_content(), dict(m.items())))
    return found


# 1 · las pestañas de Lite («Novedades · 0»)
tabs = pg.locator("[role=tab], [aria-selected]").all_inner_texts()
out["tabs"] = [re.sub(r"\s+", " ", t).strip() for t in tabs if t.strip()][:10]
pg.evaluate("() => window.scrollTo(0, 260)"); time.sleep(0.5)
r.shot(pg, "pestanas")

# 2 · el «≈» con el cambio de ejemplo
fx = rq.get(B + "/api/fx").json()
out["fx"] = {"source": fx.get("source"), "date": fx.get("date")}
out["first_card_price"] = text_of(pg, "div.sf-hover2", 400)[-120:]
out["cart_price"] = ""

# 3 · el pack en un carrito grande
rows = rq.get(B + "/api/strategies?paid=1&size=100").json()["rows"]
at69 = [x["id"] for x in rows if x["price"] == 69 and x["id"] not in TOP5][:10]
q1 = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": TOP5 + at69})).json()
q2 = rq.post(B + "/api/quote", headers=H, data=json.dumps({"items": at69, "bundles": ["top5"]})).json()
out["pack"] = {"sueltas_15": {"total": q1["total"], "rate": q1["discount_rate"]},
               "10_sueltas_y_top5": {"total": q2["total"], "rate": q2["discount_rate"]}}
c2 = r.context(); p2 = r.page(c2)
cart = {"cart": TOP5 + at69, "bundles": [], "packIds": [], "code": "", "applied": ""}
c2.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1');localStorage.setItem('edgefolio-cart-v1'," + json.dumps(json.dumps(cart)) + ")}catch(e){}")
p2.goto(B + "/"); p2.wait_for_load_state("networkidle"); time.sleep(2)
out["pack"]["pagina_antes"] = text_of(p2, "[data-sf-cart]", 200)[:110]
out["cart_price"] = out["pack"]["pagina_antes"]
r.shot(p2, "carrito_15_sueltas")
p2.evaluate("() => window.scrollTo(0, 380)")
p2.locator("main button", has_text="Añadir pack").first.click(); time.sleep(2)
out["pack"]["pagina_despues"] = text_of(p2, "[data-sf-cart]", 200)[:110]
r.shot(p2, "carrito_con_top5")
c2.close()

# 4 · los niveles en «Cómo decide»: una de tres árboles y una de uno
one = next(x for x in rq.get(B + "/api/strategies?q=PYPL&size=50").json()["rows"] if x["key"] == "1MAD")["id"]
for sid, label in (("ADBE_1Day_1S00_6c6818a7", "tres_arboles"), (one, "un_arbol")):
    p3 = ctx.new_page()
    p3.goto(B + f"/s/{sid}/tree"); p3.wait_for_load_state("networkidle"); time.sleep(2.5)
    txt = text_of(p3, "main", 6000)
    out[f"levels_{label}"] = {"id": sid, "comprar": "Comprar" in txt, "vender": "Vender" in txt,
                              "esperar": "Esperar" in txt, "api_levels": rq.get(B + f"/api/strategies/{sid}").json().get("levels")}
    p3.evaluate("() => window.scrollTo(0, 420)"); time.sleep(0.5)
    r.shot(p3, f"como_decide_{label}"); p3.close()

# 5 · el recibo por correo (sin cuenta)
t0 = time.time()
o = rq.post(B + "/api/orders", headers=H, data=json.dumps({"items": [at69[0]]})).json()
rq.post(B + f"/api/orders/{o['id']}/capture", headers=H, data="{}")
time.sleep(1.5)
got = [m for m in mails_since(t0) if o["id"] in (m[0] or "")]
body = got[-1][1] if got else ""
out["receipt"] = {"subject": got[-1][0] if got else "", "mine_line": next((l for l in body.splitlines() if "/mine" in l), "")}

# 6 · el correo de una gratis con «Avísame de las nuevas»
t0 = time.time()
who = f"novedades.{phase}.{int(t0)}@pruebas.test"
rq.post(B + "/api/free", headers=H, data=json.dumps({"id": "PYPL_1Day_1MAC_2a2425c6", "email": who, "news": True}))
time.sleep(1.5)
got = mails_since(t0, who)
body = got[-1][1] if got else ""
out["free_mail"] = {"links": [l.split("?")[0].replace(B, "") for l in re.findall(r"https?://\S+", body)],
                    "baja": [l for l in body.splitlines() if "baja" in l.lower() or "unsubscribe" in l.lower()],
                    "list_unsubscribe": (got[-1][2].get("List-Unsubscribe") if got else None)}
r.close()
(RESULTS / f"m01_{phase}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1).encode("ascii", "backslashreplace").decode())
