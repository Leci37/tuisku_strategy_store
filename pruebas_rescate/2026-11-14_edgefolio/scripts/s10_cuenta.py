"""§7 con cuenta y §10 Mis estrategias: registro, comprar con la sesión abierta, «Ya es tuya», lo que ya es
de la cuenta en el carrito, la vista de propietario, «¿Compraste sin cuenta?», un enlace nuevo, favoritas y una
sesión caducada."""
import time, re, json, glob, email
from email import policy
from pathlib import Path
from harness import Run, text_of, RESULTS

B = "http://localhost:5105"
MAIL = Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad\edgefolio_datos\mail")
ADBE5 = "ADBE_1Day_2CM0_4fc647a5"     # 5 árboles, de pago
SOL1H = "SOLUSDT_1Hour_2CV0_fdfaf7d7"  # cripto horaria, de pago
EMAIL = "lucia.compras@pruebas.test"
PWD = "CAMBIAR-clave-de-prueba"
r = Run("e10", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")


def mails_since(t0, kind=""):
    out = []
    for f in sorted(MAIL.glob("*.eml")):
        if f.stat().st_mtime >= t0 and kind in f.name:
            m = email.message_from_bytes(f.read_bytes(), policy=policy.default)
            out.append((f.name, m["To"], m["Subject"], m.get_body(preferencelist=("plain",)).get_content()))
    return out


# 10.1 Mis estrategias sin sesión
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
pg.locator("button", has_text="Mis estrategias").first.click(); time.sleep(2)
lg = text_of(pg, "main", 600)
r.step("10.1 «Mis estrategias» sin sesión", "Pulsar «Mis estrategias» en la barra",
       f"va a {pg.url.replace(B, '')}: {lg[:200]}", "✅" if "/login?next=/mine" in pg.url else "❌", r.shot(pg, "login_next_mine"))
# 10.2 registrarse desde ahí
pg.get_by_role("link", name=re.compile("Regístrate")).first.click(); time.sleep(1.5)
reg_url = pg.url.replace(B, "")
pg.fill("input[name=email]", EMAIL); pg.fill("input[name=password]", PWD)
s = r.shot(pg, "registro")
pg.locator("form[action^='/register'] button[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(2)
mine = text_of(pg, "main", 800)
r.step("10.2 «Regístrate aquí» y cuenta nueva", f"«Regístrate aquí» ({reg_url}), {EMAIL} y una contraseña inventada",
       f"llega a {pg.url.replace(B, '')}: {mine[:260]}", "✅" if pg.url.endswith("/mine") else "❌", s)
r.step("10.3 Mis estrategias de una cuenta nueva", "Mirar la página", mine[:300], "✅" if "Compraste sin cuenta" in mine else "🟡",
       r.shot(pg, "mine_vacia"), "Sin compras: ni lista ni «Añádela a TradingView»; sin favoritas, «Pulsa el corazón…».")
# 7c.1 comprar con la sesión abierta
for sid in (ADBE5, SOL1H):
    pg.goto(B + "/s/" + sid); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
    pg.get_by_role("button", name=re.compile("Añadir al carrito")).first.click(); time.sleep(0.8)
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("[data-sf-cart] button", has_text="Pagar").first.click()
pg.wait_for_url(re.compile(r"/thanks"), timeout=20000); time.sleep(2.5)
pg.keyboard.press("Escape"); time.sleep(0.5)
th = text_of(pg, "main", 1500)
r.step("7c.1 Comprar con la sesión abierta", "Añadir ADBE 2CM0 y SOLUSDT 2CV0 desde sus fichas; «Pagar» en la tienda",
       th[:300], "✅" if ".pine" in th and "Pagado con PayPal" in th else "❌", r.shot(pg, "gracias_con_cuenta"))
pg.get_by_role("link", name=re.compile("Volver a la tienda")).first.click() if pg.get_by_role("link", name=re.compile("Volver a la tienda")).count() else pg.goto(B + "/")
time.sleep(2)
pg.locator("input[data-search=lite]").fill("2CM0"); time.sleep(1.5)
card = pg.locator("div.sf-hover2").filter(has_text="ADBE").first
ct = re.sub(r"\s+", " ", card.inner_text())
r.step("7c.2 «Ya es tuya» en Lite", "Volver a la tienda y buscar «2CM0»", ct[-120:],
       "✅" if "Ya es tuya" in ct and "€" not in ct.split("Cómo decide")[-1] else "🟡", r.shot(pg, "ya_es_tuya_lite"))
# 7c.3 lo que ya es de la cuenta en el carrito (otra pestaña / un carrito de antes)
pg.evaluate("""(ids) => localStorage.setItem('edgefolio-cart-v1', JSON.stringify({cart: ids, bundles: [], packIds: [], code: '', applied: ''}))""",
            [ADBE5, "NVDA_1Day_1M00_7ade4419"])
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(2.5)
toast = text_of(pg, "[data-ef-toast]", 300)
cart_now = json.loads(pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')"))
r.step("7c.3 Un carrito que lleva algo que ya es de la cuenta", "Poner en el carrito (como otra pestaña) ADBE 2CM0, ya comprada, y NVDA 1M00; recargar",
       f"aviso «{toast}»; carrito {cart_now['cart']}", "✅" if "Carrito actualizado" in toast and ADBE5 not in cart_now["cart"] else "🟡",
       r.shot(pg, "carrito_actualizado"))
pg.evaluate("() => localStorage.setItem('edgefolio-cart-v1', JSON.stringify({cart: [], bundles: [], packIds: [], code: '', applied: ''}))")
# 6c propietario: 5 árboles
pg.goto(B + "/s/" + ADBE5 + "/tree"); pg.wait_for_load_state("networkidle"); time.sleep(3)
tr = text_of(pg, "main", 4000)
trees = pg.locator("main button", has_text=re.compile(r"^Árbol \d")).count()
s = r.shot(pg, "propietario_5_arboles")
if trees > 1:
    pg.locator("main button", has_text=re.compile(r"^Árbol 3")).first.click(); time.sleep(1)
r.step("7c.4 «Cómo decide» como propietario (ADBE 2CM0, 5 árboles)", "Abrir su árbol con la sesión de quien la compró; elegir el árbol 3",
       f"«{re.search(r'Vista de propietario[^.]*\.', tr).group(0) if re.search(r'Vista de propietario[^.]*\.', tr) else '—'}»; botones de árbol: {trees}; «{re.search(r'La estrategia combina[^.]*\.', tr).group(0) if re.search(r'La estrategia combina[^.]*\.', tr) else '—'}»",
       "✅" if trees == 5 else "🟡", s)
# 10.4 ¿Compraste sin cuenta? con el correo del pedido sin cuenta
pg.goto(B + "/mine"); pg.wait_for_load_state("networkidle"); time.sleep(2)
rows0 = text_of(pg, "main", 3000)
box = pg.locator("main input[type=email]").first
box.fill(""); box.press("Enter"); time.sleep(0.5)
empty_err = text_of(pg, "main", 3000)
box.fill("hola@"); box.press("Enter"); time.sleep(0.5)
bad_err = text_of(pg, "main", 3000)
s_bad = r.shot(pg, "prueba_correo_mal")
r.step("10.4 «¿Compraste sin cuenta?» con el correo vacío y mal escrito", "Vaciar el campo + Intro; «hola@» + Intro",
       f"vacío: {'«Escribe tu correo…»' if 'correo' in empty_err.lower() else '?'}; mal: «{re.search(r'[^.]*(válido|correcto)[^.]*', bad_err).group(0).strip() if re.search(r'[^.]*(válido|correcto)[^.]*', bad_err) else '?'}»",
       "✅" if re.search(r"(válido|correcto)", bad_err) else "🟡", s_bad)
t0 = time.time() - 1
box.fill("buyer@example.com"); pg.locator("main button", has_text="Enviarme el enlace").first.click(); time.sleep(2)
sent = text_of(pg, "main", 3000)
mails = mails_since(t0, "proof") or mails_since(t0)
link = re.search(r"http://localhost:5105/mine\?proof=\S+", mails[-1][3]).group(0) if mails else ""
r.step("10.5 Pedir el enlace para buyer@example.com (el correo del pedido sin cuenta)", "Escribir buyer@example.com y «Enviarme el enlace»",
       f"«{re.search(r'Hecho[^.]*\.[^.]*\.', sent).group(0) if re.search(r'Hecho[^.]*\.[^.]*\.', sent) else '?'}»; correo: {mails[-1][2] if mails else 'ninguno'} → {mails[-1][1] if mails else ''}",
       "✅" if link else "❌", r.shot(pg, "prueba_enviada"))
pg.goto(link); pg.wait_for_load_state("networkidle"); time.sleep(2)
ask = text_of(pg, "main", 1200)
s = r.shot(pg, "prueba_confirmar")
pg.locator("main button", has_text=re.compile("es mío")).first.click(); time.sleep(2.5)
rows1 = text_of(pg, "main", 3000)
r.step("10.6 Abrir el enlace y «Sí, … es mío»", "Abrir el enlace del .eml; pulsar el botón",
       f"pregunta: «{re.search(r'Sí, [^ ]+ es mío', ask).group(0) if re.search(r'Sí, [^ ]+ es mío', ask) else '?'}»; después, la lista: ABNB {'sí' if 'ABNB' in rows1 else 'no'}, AMZN {'sí' if 'AMZN' in rows1 else 'no'} (antes: ABNB {'sí' if 'ABNB' in rows0 else 'no'})",
       "✅" if "ABNB" in rows1 and "ABNB" not in rows0 else "❌", s)
r.step("10.7 Mis estrategias con lo comprado con y sin cuenta", "Mirar la lista", rows1[:500], "✅" if "ADBE" in rows1 and "SOLUSDT" in rows1 else "🟡",
       r.shot(pg, "mine_con_todo", full=True))
pg.goto(link); pg.wait_for_load_state("networkidle"); time.sleep(2)
again = text_of(pg, "main", 1500)
r.step("10.8 El mismo enlace otra vez (debe fallar)", "Abrir otra vez el enlace ya usado", re.search(r"[^.]*(caducado|ya no vale|usado)[^.]*\.", again).group(0) if re.search(r"(caducado|ya no vale|usado)", again) else again[:200],
       "✅" if re.search(r"(caducado|ya no vale|usado)", again) else "❌", r.shot(pg, "prueba_otra_vez"))
# 10.9 enlace nuevo (el de ABNB se gastó en 8.8)
pg.goto(B + "/mine"); pg.wait_for_load_state("networkidle"); time.sleep(2)
renew = pg.locator("main button", has_text="Pedir un enlace nuevo")
n_renew = renew.count()
if n_renew:
    renew.first.click(); time.sleep(2)
after = text_of(pg, "main", 3000)
r.step("10.9 «Pedir un enlace nuevo» para el enlace gastado", f"Pulsar «Pedir un enlace nuevo» ({n_renew} en la lista)",
       re.findall(r"(Enlace válido \d+ días más|El enlace caducó)", after)[:6].__str__(), "✅" if n_renew and "El enlace caducó" not in after else "🟡",
       r.shot(pg, "enlace_nuevo"))
# 10.10 favoritas: las del navegador pasan a la cuenta; alertas
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("div.sf-hover2").nth(1).locator("button[title=Favoritas]").click(); time.sleep(1)
pg.goto(B + "/mine"); pg.wait_for_load_state("networkidle"); time.sleep(2)
fav_btns = pg.locator("main button[aria-pressed]")
labels = [fav_btns.nth(i).inner_text().strip() for i in range(fav_btns.count())]
if fav_btns.count():
    fav_btns.first.click(); time.sleep(1)
pressed = [fav_btns.nth(i).get_attribute("aria-pressed") for i in range(fav_btns.count())]
api = pg.request.get(B + "/api/mine").json()
r.step("10.10 Favoritas y sus avisos", "Marcar ♡ en una tarjeta; en Mis estrategias, encender el primer aviso",
       f"botones {labels[:6]} → {pressed[:6]}; la cuenta: {[(f.get('id') or f.get('item')), f.get('alerts')] if (f := (api.get('favourites') or [{}])[0]) else '—'}",
       "✅" if api.get("favourites") else "🟡", r.shot(pg, "favoritas"))
# 10.11 sesión caducada: salir en otra pestaña y tocar una alerta
other = ctx.new_page(); other.goto(B + "/mine"); time.sleep(1.5)
other.evaluate("""async () => { const t = document.querySelector('meta[name=csrf-token]')?.content || ''; await fetch('/logout', {method: 'POST', headers: {'X-CSRFToken': t}}); }""")
other.close(); time.sleep(0.5)
if fav_btns.count():
    fav_btns.nth(1 if fav_btns.count() > 1 else 0).click(); time.sleep(1.5)
toast = text_of(pg, "[data-ef-toast]", 300)
r.step("10.11 Sesión caducada (salir en otra pestaña) y tocar un aviso", "En otra pestaña, «Salir»; en esta, pulsar un aviso de una favorita",
       f"aviso «{toast}»; la página sigue en {pg.url.replace(B, '')}", "✅" if "sesión ha caducado" in toast else "❌", r.shot(pg, "sesion_caducada"))
# volver a entrar y Salir desde Mis estrategias
pg.goto(B + "/login"); pg.fill("input[name=email]", EMAIL); pg.fill("input[name=password]", "mala-contraseña-1")
pg.locator("form[action^='/login'] button[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1)
bad_login = text_of(pg, "main", 400)
r.step("10.12 Entrar con una contraseña mala (debe fallar)", "Correo bueno, contraseña mala", bad_login[:160],
       "✅" if "/login" in pg.url else "❌", r.shot(pg, "login_malo"))
pg.fill("input[name=email]", EMAIL); pg.fill("input[name=password]", PWD)
pg.locator("form[action^='/login'] button[type=submit]").first.click(); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.goto(B + "/mine"); pg.wait_for_load_state("networkidle"); time.sleep(2)
pg.locator("main button", has_text="Añádela a TradingView").first.click(); time.sleep(1)
inst = text_of(pg, "[role=dialog]", 200)
pg.keyboard.press("Escape"); time.sleep(0.4)
pg.locator("main button, main a", has_text=re.compile("^Salir$")).first.click(); time.sleep(2)
r.step("10.13 «Añádela a TradingView» y «Salir»", "En Mis estrategias, «Añádela a TradingView»; Esc; «Salir»",
       f"tutorial «{inst[:90]}»; después de Salir: {pg.url.replace(B, '') or '/'} y la barra dice «{'Entrar' if 'Entrar' in text_of(pg, 'header', 300) else '?'}»",
       "✅" if "Paso 1 de 5" in inst and "Entrar" in text_of(pg, "header", 300) else "🟡", r.shot(pg, "salir"))
r.step("10.14 Consola del navegador", "Errores de la consola durante §10", str(r.console) if r.console else "ninguno",
       "✅" if not r.console else "🟡", None)
r.close()
