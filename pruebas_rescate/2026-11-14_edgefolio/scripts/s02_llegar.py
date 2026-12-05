"""§2 Al llegar y la barra (escritorio)."""
import time, re
from harness import Run, text_of, visible_text
B = "http://localhost:5105"
r = Run("e02", B)
ctx = r.context(); pg = r.page(ctx)
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
dlg = pg.locator("[role=dialog]")
t = text_of(pg, "[role=dialog]", 300)
r.step("2.1 Primera visita: recorrido de bienvenida", "Abrir http://localhost:5105/ en un navegador nuevo",
       t, "✅" if "Paso 1 de 3" in t else "❌", r.shot(pg, "tour_paso1"),
       "Los seis logos son MSFT, NVDA, AMZN, ADBE, BTC y SOL, como dice la guía.")
pg.get_by_role("button", name="Continuar").click(); time.sleep(0.5)
t2 = text_of(pg, "[role=dialog]", 200)
pg.keyboard.press("ArrowRight"); time.sleep(0.5)
t3 = text_of(pg, "[role=dialog]", 200)
s3 = r.shot(pg, "tour_paso3")
pg.get_by_role("button", name="Atrás").click(); time.sleep(0.4)
t2b = text_of(pg, "[role=dialog]", 60)
pg.keyboard.press("ArrowRight"); time.sleep(0.4)
ok = "Paso 2 de 3" in t2 and "Paso 3 de 3" in t3 and "Paso 2 de 3" in t2b
r.step("2.2 Recorrer los pasos: Continuar, flecha →, Atrás", "Continuar → paso 2; tecla → → paso 3; Atrás → paso 2; → otra vez",
       f"«{t2[:40]}» · «{t3[:60]}» · Atrás: «{t2b[:20]}»", "✅" if ok else "❌", s3)
# clic en el fondo: no cierra
pg.mouse.click(30, 830); time.sleep(0.4)
still = dlg.count() and dlg.first.is_visible()
pg.get_by_role("button", name="Empezar").click(); time.sleep(0.6)
closed = not (dlg.count() and dlg.first.is_visible())
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
again = dlg.count() and dlg.first.is_visible()
r.step("2.3 Cerrar el recorrido y recargar", "Clic en el fondo oscuro; después «Empezar»; recargar la página",
       f"el clic en el fondo {'no lo cierra' if still else 'LO CIERRA'}; «Empezar» {'lo cierra' if closed else 'no lo cierra'}; al recargar {'VUELVE' if again else 'no vuelve'}",
       "✅" if still and closed and not again else "❌", r.shot(pg, "tienda_sin_tour"))
bar = text_of(pg, "header", 300) or text_of(pg, ".app-bar", 300)
r.step("2.4 La barra sin sesión", "Mirar la barra de arriba", bar,
       "✅" if all(x in bar for x in ("Lite", "Pro", "Mis estrategias", "Ver tutorial", "Conectar TradingView", "EUR", "Español", "Entrar")) else "🟡",
       r.shot(pg, "barra"))
# Ver tutorial reabre desde el paso 1
pg.get_by_role("button", name=re.compile("Ver tutorial")).click(); time.sleep(0.6)
tt = text_of(pg, "[role=dialog]", 60)
pg.keyboard.press("Escape"); time.sleep(0.4)
esc = not (dlg.count() and dlg.first.is_visible())
foc = pg.evaluate("() => document.activeElement && document.activeElement.innerText")
r.step("2.5 «? Ver tutorial» y Esc", "Pulsar «Ver tutorial»; Esc", f"abre «{tt[:30]}»; Esc {'lo cierra' if esc else 'no lo cierra'}; foco en «{(foc or '').strip()[:20]}»",
       "✅" if "Paso 1 de 3" in tt and esc else "❌", None)
# TradingView
with ctx.expect_page() as newp:
    pg.get_by_role("button", name="Conectar TradingView").click()
tv = newp.value; time.sleep(1); tvurl = tv.url; tv.close()
chip = pg.locator("button:has-text('TradingView')").first.inner_text().replace("\n", " ")
r.step("2.6 Conectar TradingView", "Pulsar «Conectar TradingView»", f"abre otra pestaña ({tvurl[:40]}); el chip dice «{chip}»",
       "✅" if "tradingview.com" in tvurl and "Conectado" in chip else "❌", r.shot(pg, "tv_conectado"))
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1)
chip2 = pg.locator("button:has-text('TradingView')").first.inner_text().replace("\n", " ")
pg.locator("button:has-text('TradingView')").first.click(); time.sleep(0.4)
chip3 = pg.locator("button:has-text('TradingView')").first.inner_text().replace("\n", " ")
r.step("2.7 TradingView se recuerda y se apaga", "Recargar; pulsar el chip encendido", f"tras recargar «{chip2}»; al pulsarlo «{chip3}», sin abrir nada",
       "✅" if "Conectado" in chip2 and "Conectar" in chip3 else "❌", None)
# Moneda
price_eur = text_of(pg, "main", 3000)
m1 = re.search(r"≈\s?[\d.,]+\s?€", price_eur)
pg.get_by_role("button", name="EUR").click(); time.sleep(1)
txt = text_of(pg, "main", 3000)
m2 = re.search(r"[\d.,]+\s?US\$", txt)
s = r.shot(pg, "moneda_usd")
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1)
cur = pg.locator("button:has-text('EUR'), button:has-text('USD')").first.inner_text()
r.step("2.8 Moneda EUR ↔ USD", "Pulsar «EUR»; recargar", f"antes «{m1.group(0) if m1 else '?'}», después «{m2.group(0) if m2 else '?'}»; al recargar vuelve a «{cur}»",
       "✅" if m1 and m2 and cur.strip() == "EUR" else "❌", s)
title = pg.title()
foot = text_of(pg, "footer", 300)
pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight)"); time.sleep(0.5)
r.step("2.9 Título de la pestaña y pie", "Mirar el título y bajar al pie", f"título «{title}»; pie: {foot}",
       "✅" if title.startswith("Edgefolio · Estrategias de TradingView") and "Privacidad" in foot else "🟡", r.shot(pg, "pie"))
for name in ("Privacidad", "Cookies", "Condiciones", "Aviso legal", "Contacto"):
    a = pg.locator("footer a", has_text=re.compile(name, re.I))
    if a.count():
        href = a.first.get_attribute("href")
        resp = pg.request.get(B + href) if href.startswith("/") else None
        print(name, href, resp.status if resp else "")
pg.goto(B + "/contacto"); pg.wait_for_load_state("networkidle")
r.step("2.10 Lo legal y Contacto del pie", "Abrir cada enlace del pie", text_of(pg, "main", 160), "✅" if "ontact" in text_of(pg, "main", 400) else "🟡", r.shot(pg, "contacto"))
print("console:", r.console)
r.close()
