"""§11 Mis datos (núcleo 0.30): descargar lo de la cuenta y borrarla."""
import time, re, zipfile, json, sqlite3
from pathlib import Path
from harness import Run, text_of, login, flask, RESULTS

B = "http://localhost:5105"
EMAIL = "lucia.compras@pruebas.test"
PWD = "CAMBIAR-clave-de-prueba"
DB = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\zlecitool.db")
r = Run("e11", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
login(pg, B, EMAIL)
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
pg.locator("header button, header [aria-haspopup]").filter(has_text=EMAIL).first.click(); time.sleep(0.6)
menu = text_of(pg, "[role=menu]", 300) or text_of(pg, "header", 400)
s = r.shot(pg, "menu_cuenta")
pg.get_by_role("menuitem", name=re.compile("Mi cuenta")).first.click() if pg.get_by_role("menuitem", name=re.compile("Mi cuenta")).count() else pg.goto(B + "/cuenta")
pg.wait_for_load_state("networkidle"); time.sleep(1)
acc = text_of(pg, "main", 1500)
r.step("11.1 El menú de la cuenta y «Mi cuenta»", "Pulsar el correo de la barra; «Mi cuenta»", f"menú: «{menu[:160]}»; Mi cuenta: «{acc[:200]}»",
       "✅" if "Mis datos" in acc or "datos" in acc.lower() else "🟡", s)
pg.goto(B + "/cuenta/datos"); pg.wait_for_load_state("networkidle"); time.sleep(1)
dt = text_of(pg, "main", 1500)
s = r.shot(pg, "mis_datos")
r.step("11.2 «Mis datos»", "Abrir /cuenta/datos (desde «Mi cuenta» → «Mis datos»)", dt[:300], "✅" if "Descargar" in dt and "Borrar" in dt else "🟡", s)
pg.locator("main button, main input[type=submit]", has_text=re.compile("Descargar mis datos|Pedir|Preparar")).first.click()
pg.wait_for_load_state("networkidle"); time.sleep(1.5)
asked = text_of(pg, "main", 800)
out = flask("tuisku_strategy_store", "zt", "privacy", "run")
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
ready = text_of(pg, "main", 1200)
s = r.shot(pg, "mis_datos_listo")
zpath = None
link = pg.locator("main a[href*='datos'], main a[download], main a", has_text=re.compile("Descargar|zip", re.I))
for i in range(link.count()):
    href = link.nth(i).get_attribute("href") or ""
    if href.startswith("/") and "datos" in href and href != "/cuenta/datos":
        with pg.expect_download() as d:
            link.nth(i).click()
        zpath = RESULTS / "descargas" / d.value.suggested_filename
        d.value.save_as(str(zpath)); break
listing = ""
if zpath:
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        edge = [n for n in names if n.startswith("edgefolio/")]
        sample = {}
        for n in edge:
            try:
                sample[n] = json.loads(z.read(n).decode("utf-8"))
            except Exception:  # noqa: BLE001
                sample[n] = z.read(n)[:200].decode("utf-8", "replace")
        listing = json.dumps(sample, ensure_ascii=False, indent=1)[:3500]
        leaks = [k for k in ("token", "buyer_hash", "token_hash") if k in json.dumps(sample)]
r.step("11.3 «Descargar mis datos»", "Pedirlo; servir la cola del núcleo (`flask --app app zt privacy run`, en vez de esperar sus 5 minutos); descargar el zip",
       f"al pedirlo: «{asked[:120]}»; el zip {zpath.name if zpath else '—'}: {', '.join(edge) if zpath else ''}; claves que no deberían salir: {leaks if zpath else '—'}",
       "✅" if zpath and edge and not leaks else "🟡", s, "", ) if False else None
r.steps.append({"title": "11.3 «Descargar mis datos»", "did": "Pedirlo; servir la cola del núcleo (`flask --app app zt privacy run`, en vez de esperar sus 5 minutos); descargar el zip",
                "got": f"al pedirlo: «{asked[:120]}»; el zip {zpath.name if zpath else '—'} lleva {', '.join(edge) if zpath else 'nada'}; tokens o hashes dentro: {leaks if zpath else '—'}",
                "mark": "✅" if zpath and edge and not leaks else "🟡", "shot": s, "note": "", "block": listing})
r.save()
print("11.3", zpath, (edge if zpath else None))
# 11.4 borrar la cuenta
before = {}
con = sqlite3.connect(DB)
uid = con.execute("select id from core_user where email=?", (EMAIL,)).fetchone()[0]
for t, q in (("pedidos de la cuenta", "select count(*) from edgefolio_order where user_id=?"),
             ("favoritas", "select count(*) from edgefolio_favourite where user_id=?"),
             ("gratis", "select count(*) from edgefolio_free_claim where user_id=?"),
             ("pruebas de correo", "select count(*) from edgefolio_email_proof where user_id=?")):
    before[t] = con.execute(q, (uid,)).fetchone()[0]
nocount = con.execute("select count(*), sum(email is not null) from edgefolio_order where user_id is null and email='buyer@example.com'").fetchone()
con.close()
pg.goto(B + "/cuenta/datos"); pg.wait_for_load_state("networkidle"); time.sleep(1)
pg.locator("main a, main button", has_text=re.compile("Borrar mi cuenta")).first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
b1 = text_of(pg, "main", 1000)
s1 = r.shot(pg, "borrar_paso1")
pwd = pg.locator("main input[type=password]")
if pwd.count():
    pwd.first.fill(PWD)
    pg.locator("main form button[type=submit], main form button").filter(has_text=re.compile("Continuar|Seguir|Borrar|Confirmar")).first.click()
    pg.wait_for_load_state("networkidle"); time.sleep(1.2)
b2 = text_of(pg, "main", 1000)
s2 = r.shot(pg, "borrar_paso2")
fin = pg.locator("main form button, main button").filter(has_text=re.compile("Borrar")).first
if fin.count():
    fin.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
b3 = text_of(pg, "main", 800)
s3 = r.shot(pg, "borrar_hecho")
r.step("11.4 «Borrar mi cuenta»", "«Borrar mi cuenta», la contraseña, la confirmación",
       f"1: «{b1[:120]}» · 2: «{b2[:120]}» · 3: «{b3[:160]}»", "✅" if "borr" in b3.lower() else "🟡", s1)
r.steps[-1]["shot"] = s3
r.save()
out2 = flask("tuisku_strategy_store", "zt", "privacy", "run")
con = sqlite3.connect(DB)
after = {}
for t, q in (("pedidos de la cuenta", "select count(*) from edgefolio_order where user_id=?"),
             ("pedidos con correo", "select count(*) from edgefolio_order where user_id=? and email is not null"),
             ("favoritas", "select count(*) from edgefolio_favourite where user_id=?"),
             ("gratis", "select count(*) from edgefolio_free_claim where user_id=?"),
             ("pruebas de correo", "select count(*) from edgefolio_email_proof where user_id=?")):
    after[t] = con.execute(q, (uid,)).fetchone()[0]
nocount2 = con.execute("select count(*), sum(email is not null), sum(buyer_hash is not null) from edgefolio_order where paypal_id like 'FAKE-9DBFF%'").fetchone()
con.close()
r.step("11.5 Lo que queda en la base de datos", "Contar las filas de la cuenta antes y después (y servir la cola otra vez)",
       f"antes {before}; después {after}; el pedido sin cuenta de buyer@example.com (demostrado por Lucía): filas {nocount2[0]}, con correo {nocount2[1]}, con hash de la cookie {nocount2[2]}",
       "✅" if after["pedidos de la cuenta"] == before["pedidos de la cuenta"] and after["pedidos con correo"] == 0 and after["favoritas"] == 0 and after["gratis"] == 0 else "🟡",
       None, "Los pedidos se quedan (los pide la ley fiscal) sin correo; lo demás se va (CLAUDE.md, regla 23).")
pg2 = r.page(r.context())
login(pg2, B, EMAIL)
r.step("11.6 Entrar con la cuenta borrada (debe fallar)", "Correo y contraseña de la cuenta borrada", text_of(pg2, "main", 200),
       "✅" if "/login" in pg2.url else "❌", r.shot(pg2, "entrar_borrada"))
r.close()
