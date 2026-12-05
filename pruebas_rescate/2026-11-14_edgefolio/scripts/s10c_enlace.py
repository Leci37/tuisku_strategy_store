"""§10 Entrar con un enlace por correo (núcleo 0.26), desde «Mis estrategias»."""
import time, re, email
from email import policy
from pathlib import Path
from harness import Run, text_of
from anadir import add

B = "http://localhost:5105"
MAIL = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\mail")
r = Run("e10c", B)
ctx = r.context(); pg = r.page(ctx)
pg.goto(B + "/login?next=/mine"); pg.wait_for_load_state("networkidle")
pg.get_by_role("link", name=re.compile("enlace por correo")).first.click(); pg.wait_for_load_state("networkidle"); time.sleep(0.8)
u = pg.url.replace(B, "")
t0 = time.time() - 1
pg.fill("input[name=email]", "marta.movil@pruebas.test")
pg.locator("main form button[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
asked = text_of(pg, "main", 400)
s1 = r.shot(pg, "enlace_pedido")
mails = []
for f in sorted(MAIL.glob("*.eml")):
    if f.stat().st_mtime >= t0:
        m = email.message_from_bytes(f.read_bytes(), policy=policy.default)
        mails.append((m["To"], m["Subject"], m.get_body(preferencelist=("plain",)).get_content()))
body = mails[-1][2] if mails else ""
link = re.search(r"http://localhost:5105/cuenta/entrar/\S+", body)
code = re.search(r"\b\d{4} ?\d{4}\b", body)
other = r.context(); po = r.page(other)
po.goto(link.group(0) if link else B + "/"); po.wait_for_load_state("networkidle"); time.sleep(1)
s2 = r.shot(po, "enlace_abierto")
po.locator("main form button[type=submit], main button", has_text=re.compile("Entrar")).first.click(); po.wait_for_load_state("networkidle"); time.sleep(2)
add("e10", {"title": "10.12b Entrar con un enlace por correo (núcleo 0.26)",
            "did": f"En /login?next=/mine, «Entrar con un enlace por correo» ({u}); el correo de marta.movil@pruebas.test; abrir el enlace del .eml en otro navegador y pulsar «Entrar»",
            "got": f"«{asked[:120]}»; correo «{mails[-1][1] if mails else '—'}» con enlace {'sí' if link else 'no'} y código de 8 cifras {'sí' if code else 'no'}; después: {po.url.replace(B, '')} «{text_of(po, 'main', 120)}»",
            "mark": "✅" if link and po.url.endswith("/mine") else "🟡", "shot": s2,
            "note": "Entrar con el enlace demuestra el correo para el núcleo, no para la tienda: «¿Compraste sin cuenta?» sigue saliendo (lo dice la guía)."},
    before="10.13")
print(asked[:100], "|", mails[-1][1] if mails else None, "|", po.url)
r.close()
