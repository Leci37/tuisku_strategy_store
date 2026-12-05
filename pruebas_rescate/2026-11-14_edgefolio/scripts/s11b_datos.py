"""§11 (continuación): el zip de «Mis documentos» y «Borrar mi cuenta» de verdad, con su casilla."""
import time, re, zipfile, json, sqlite3
from pathlib import Path
from harness import Run, text_of, login, flask, RESULTS
from anadir import add, patch

B = "http://localhost:5105"
EMAIL = "lucia.compras@pruebas.test"
PWD = "CAMBIAR-clave-de-prueba"
DB = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\zlecitool.db")
r = Run("e11b", B)
ctx = r.context(); pg = r.page(ctx)
login(pg, B, EMAIL)
pg.goto(B + "/cuenta/documentos"); pg.wait_for_load_state("networkidle"); time.sleep(1)
docs = text_of(pg, "main", 1200)
s_docs = r.shot(pg, "mis_documentos")
zpath = None; edge = []; leaks = []; listing = ""
links = pg.locator("main a")
for i in range(links.count()):
    href = links.nth(i).get_attribute("href") or ""
    if re.match(r"^/cuenta/documentos/\d+", href):
        with pg.expect_download() as d:
            pg.goto(B + href) if False else links.nth(i).click()
        zpath = RESULTS / "descargas" / d.value.suggested_filename
        d.value.save_as(str(zpath)); break
if zpath:
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        edge = [n for n in names if n.startswith("edgefolio/")]
        sample = {}
        for n in edge:
            raw = z.read(n).decode("utf-8", "replace")
            try:
                sample[n] = json.loads(raw)
            except Exception:  # noqa: BLE001
                sample[n] = raw[:400]
        text = json.dumps(sample, ensure_ascii=False)
        leaks = [k for k in ('"token"', "buyer_hash", "token_hash", "/api/download/") if k in text]
        listing = json.dumps(sample, ensure_ascii=False, indent=1)
        listing = "\n".join(listing.splitlines()[:70])
add("e11", {"title": "11.3 «Descargar mis datos»: el zip, en «Mis documentos»",
            "did": "«Pedir mis datos»; servir la cola del núcleo (`flask --app app zt privacy run`, sin esperar sus 5 minutos); «Mis documentos» → el zip",
            "got": f"«Listos: en «Mis documentos» hasta el 21/11/2026»; {zpath.name if zpath else 'sin zip'}: {len(names) if zpath else 0} ficheros, de la tienda {edge}; enlaces, tokens o hashes dentro: {leaks or 'ninguno'}",
            "mark": "✅" if zpath and edge and not leaks else "🟡", "shot": s_docs, "block": listing,
            "note": "Lleva lo comprado con la sesión y lo de buyer@example.com, el correo que la cuenta demostró."}, before="11.4")
# Borrar la cuenta
con = sqlite3.connect(DB)
uid = con.execute("select id from core_user where email=?", (EMAIL,)).fetchone()[0]
Q = {"pedidos de la cuenta": "select count(*) from edgefolio_order where user_id=?",
     "pedidos con correo": "select count(*) from edgefolio_order where user_id=? and email is not null",
     "favoritas": "select count(*) from edgefolio_favourite where user_id=?",
     "gratis": "select count(*) from edgefolio_free_claim where user_id=?",
     "pruebas de correo": "select count(*) from edgefolio_email_proof where user_id=?"}
before = {k: con.execute(q, (uid,)).fetchone()[0] for k, q in Q.items()}
con.close()
pg.goto(B + "/cuenta/borrar"); pg.wait_for_load_state("networkidle"); time.sleep(1)
s1 = r.shot(pg, "borrar_contrasena")
pg.locator("main input[type=password]").first.fill(PWD)
pg.locator("main input[type=password]").first.press("Enter"); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
fin = pg.locator("main button", has_text="Borrar mi cuenta para siempre").first
fin.click(); time.sleep(0.8)
blocked = pg.url
pg.locator("main input[type=checkbox]").first.check(); time.sleep(0.3)
s2 = r.shot(pg, "borrar_casilla")
fin.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
done = text_of(pg, "main", 600)
s3 = r.shot(pg, "borrar_hecho")
patch("e11", "11.4", title="11.4 «Borrar mi cuenta»", did="«Borrar mi cuenta…», la contraseña, «Borrar mi cuenta para siempre» sin marcar la casilla y, después, con «Entiendo que no se puede deshacer»",
      got=f"Sin la casilla no sigue (se queda en la confirmación); con ella: {pg.url.replace(B, '') or '/'} «{done[:200]}»", mark="✅" if "/cuenta/borrar" not in pg.url else "🟡", shot=s3)
out = flask("tuisku_strategy_store", "zt", "privacy", "run")
time.sleep(1)
con = sqlite3.connect(DB)
after = {k: con.execute(q, (uid,)).fetchone()[0] for k, q in Q.items()}
nc = con.execute("select count(*), sum(email is not null), sum(payer is not null and payer != ''), sum(buyer_hash is not null) from edgefolio_order where paypal_id like 'FAKE-9DBFF%'").fetchone()
user_row = con.execute("select email from core_user where id=?", (uid,)).fetchone()
con.close()
patch("e11", "11.5", got=f"Antes {before}; después {after}. El pedido sin cuenta de buyer@example.com (el correo que la cuenta demostró): sigue, con correo {nc[1]}, con payer {nc[2]}, con el hash de la cookie {nc[3]}. La fila de la cuenta en el núcleo: {user_row}",
      mark="✅" if after["pedidos de la cuenta"] == before["pedidos de la cuenta"] and after["pedidos con correo"] == 0 and after["favoritas"] == 0 and after["gratis"] == 0 and after["pruebas de correo"] == 0 else "🟡",
      block=out[-800:])
pg2 = r.page(r.context())
login(pg2, B, EMAIL)
patch("e11", "11.6", got=f"{pg2.url.replace(B, '')}: «{text_of(pg2, 'main', 160)}»", mark="✅" if "/login" in pg2.url else "❌", shot=r.shot(pg2, "entrar_borrada"))
r.close()
print(before, after, nc, user_row)
