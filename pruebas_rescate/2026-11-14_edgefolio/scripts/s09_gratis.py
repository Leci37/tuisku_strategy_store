"""§9 Una gratis por correo: el diálogo, sus errores, el correo, sus enlaces y las novedades (doble confirmación)."""
import time, re, email, hashlib
from email import policy
from pathlib import Path
from harness import Run, text_of, login, RESULTS

B = "http://localhost:5105"
MAIL = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\mail")
SCRIPTS = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_scripts\strategies")
PYPL = "PYPL_1Day_1MAC_2a2425c6"
AMD2BB0 = "AMD_1Day_2BB0_eba9ee23"
r = Run("e09", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")


def mails_since(t0):
    out = []
    for f in sorted(MAIL.glob("*.eml")):
        if f.stat().st_mtime >= t0:
            m = email.message_from_bytes(f.read_bytes(), policy=policy.default)
            out.append((f.name, m["To"], m["Subject"], m.get_body(preferencelist=("plain",)).get_content()))
    return out


pg.goto(B + "/s/" + PYPL); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("main button", has_text="Descargar").first.click(); time.sleep(0.8)
dlg = pg.locator("[role=dialog]")
focused = pg.evaluate("() => document.activeElement && (document.activeElement.type || document.activeElement.tagName)")
news = dlg.locator("button[aria-pressed], [role=checkbox], [role=switch]").first
news_state = news.get_attribute("aria-pressed") or news.get_attribute("aria-checked") if news.count() else "?"
r.step("9.1 «Descargar» en una gratis abre el diálogo", "En la ficha de PYPL 1MAC, pulsar «Descargar»",
       f"«{text_of(pg, '[role=dialog]', 160)}»; el foco en «{focused}»; casilla de novedades: {news_state}",
       "✅" if focused == "email" else "🟡", r.shot(pg, "gratis_dialogo"))
box = dlg.locator("input").first
send = dlg.locator("button", has_text="Enviarme el enlace").first
send.click(); time.sleep(0.6)
e1 = text_of(pg, "[role=dialog]", 400)
box.fill("hola@"); send.click(); time.sleep(0.6)
e2 = text_of(pg, "[role=dialog]", 400)
s = r.shot(pg, "gratis_correo_mal")
m1 = re.search(r"Escribe[^.]*\.", e1); m2 = re.search(r"Eso no parece[^.]*\.", e2)
r.step("9.2 Correo vacío y mal escrito (deben fallar)", "«Enviarme el enlace» vacío; «hola@»",
       f"vacío: «{m1.group(0) if m1 else '?'}»; mal: «{m2.group(0) if m2 else '?'}»", "✅" if m1 and m2 else "🟡", s)
t0 = time.time() - 1
box.fill("gratis.ana@pruebas.test")
if news.count():
    news.click(); time.sleep(0.2)
send.click(); time.sleep(2)
done = text_of(pg, "[role=dialog]", 300)
r.step("9.3 Un correo bueno y las novedades marcadas", "gratis.ana@pruebas.test, marcar «Avísame también de estrategias nuevas», «Enviarme el enlace»",
       re.search(r"Hecho[^.]*\.[^.]*\.", done).group(0) if re.search(r"Hecho[^.]*\.[^.]*\.", done) else done[:200],
       "✅" if "Hecho" in done else "❌", r.shot(pg, "gratis_hecho"))
mails = mails_since(t0)
body = mails[-1][3] if mails else ""
links = re.findall(r"http://localhost:5105/\S+", body)
r.step("9.4 El correo de la gratis", "Leer el .eml de `<datos>/mail/`",
       f"{len(mails)} correo(s): «{mails[-1][2] if mails else '—'}» a {mails[-1][1] if mails else '—'}; enlaces: {[l.split('?')[0].replace(B, '') + ('?format=zip' if 'zip' in l else '') for l in links]}",
       "✅" if any("/api/download/" in l for l in links) and any("news" in l for l in links) else "🟡", None, "",)
pine = [l for l in links if "/api/download/" in l and "zip" not in l]
news_link = [l for l in links if "news" in l]
fresh = r.context(); pf = r.page(fresh)
got = ""
if pine:
    resp = pf.request.get(pine[0])
    data = resp.body()
    match = [f.name for f in SCRIPTS.iterdir() if hashlib.sha256(f.read_bytes()).hexdigest() == hashlib.sha256(data).hexdigest()]
    got = f"{resp.status}, {len(data)} bytes, igual a tuisku_strategy_scripts/{match[0] if match else 'NINGUNO'}; trae «{'RANDOM FOREST AI' if b'RANDOM FOREST AI' in data else '?'}» entero ({data.count(b'decision_tree_')} menciones de árbol)"
r.step("9.5 El enlace .pine del correo, en otro navegador", "Abrir el enlace del correo sin sesión", got or "sin enlace",
       "✅" if "NINGUNO" not in got and got.startswith("200") else "❌", None)
if news_link:
    pf.goto(news_link[0]); pf.wait_for_load_state("networkidle"); time.sleep(1.5)
    t1 = text_of(pf, "[data-ef-toast]", 200); u1 = pf.url.replace(B, "")
    s1 = r.shot(pf, "novedades_confirmadas")
    pf.goto(news_link[0]); pf.wait_for_load_state("networkidle"); time.sleep(1.5)
    t2 = text_of(pf, "[data-ef-toast]", 200)
    r.step("9.6 Confirmar las novedades (doble confirmación) y el mismo enlace otra vez", "Abrir el enlace de confirmar del correo; otra vez",
           f"1.ª: {u1} y «{t1}»; 2.ª: «{t2}»", "✅" if "confirmada" in t1 and "caducado" in t2 else "🟡", s1)
# Con sesión: una gratis pasa a ser de la cuenta al momento
login(pg, B, "lucia.compras@pruebas.test")
pg.goto(B + "/s/" + AMD2BB0); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("main button", has_text="Descargar").first.click(); time.sleep(0.8)
dlg = pg.locator("[role=dialog]")
prefilled = dlg.locator("input").first.input_value()
dlg.locator("input").first.fill("lucia.compras@pruebas.test")
dlg.locator("button", has_text="Enviarme el enlace").first.click(); time.sleep(2)
pg.keyboard.press("Escape"); time.sleep(1.5)
hd = text_of(pg, "main", 600)
r.step("9.7 Con la sesión abierta, una gratis (AMD 2BB0)", "Entrar como lucia.compras@pruebas.test; «Descargar» en AMD 2BB0; su correo; Esc",
       f"el campo venía {'vacío' if not prefilled else 'con ' + prefilled}; la ficha dice «{'Ya es tuya · Descargar' if 'Ya es tuya' in hd else '?'}» sin recargar",
       "✅" if "Ya es tuya" in hd else "🟡", r.shot(pg, "gratis_con_sesion"))
pg.goto(B + "/mine"); pg.wait_for_load_state("networkidle"); time.sleep(2)
mt = text_of(pg, "main", 4000)
r.step("9.8 La gratis en Mis estrategias", "Abrir Mis estrategias", re.search(r"AMD[^\n]{0,40}2BB0[^.]*", mt).group(0)[:120] if re.search(r"AMD[^\n]{0,40}2BB0", mt) else mt[:200],
       "✅" if "Descarga gratuita" in mt else "🟡", r.shot(pg, "mine_con_gratis"))
r.close()
