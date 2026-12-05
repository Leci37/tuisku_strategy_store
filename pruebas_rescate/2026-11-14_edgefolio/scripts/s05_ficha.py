"""§5 La ficha de una estrategia (escritorio)."""
import time, re
from harness import Run, text_of

B = "http://localhost:5105"
SNOW = "SNOW_1Day_1BOL_7abec5de"
PYPL = "PYPL_1Day_1MAC_2a2425c6"
BTC = "BTCUSDT_1Hour_1SMA_4ea3800c"
r = Run("e05", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
pg.locator("input[data-search=lite]").fill("1bol"); time.sleep(1.2)
pg.locator("div.sf-hover2").filter(has_text="SNOW").first.get_by_text("Ficha técnica").click(); time.sleep(2)
url = pg.url.replace(B, ""); title = pg.title()
body = text_of(pg, "main", 20000)
r.step("5.1 Abrir la ficha de SNOW 1BOL desde su tarjeta", "Buscar «1bol» en Lite y pulsar «Ficha técnica»",
       f"dirección {url}; «{re.search(r'En TradingView, pon[^.]*\.', body).group(0) if re.search(r'En TradingView, pon[^.]*\.', body) else '—'}»",
       "✅" if url == "/s/" + SNOW else "❌", r.shot(pg, "ficha_snow"))
r.step("5.2 Título de la pestaña", "Mirar el título", f"«{title}»",
       "✅" if title == "Snowflake · SNOW · 1BOL · 1Day · Edgefolio" else "❌", None)
parts = {k: (k in body) for k in ("Backtest", "Versiones", "Primera publicación", "Sobre el indicador", "Ver el indicador en TradingView",
                                    "El resto del script se entrega tras la compra", ".pine", ".md", ".py", ".js", "Riesgo de sobreajuste")}
pg.evaluate("() => window.scrollTo(0, 900)"); time.sleep(0.5)
s1 = r.shot(pg, "ficha_resultados")
pg.evaluate("() => window.scrollTo(0, 1900)"); time.sleep(0.5)
s2 = r.shot(pg, "ficha_vista_previa")
r.step("5.3 Lo que enseña la ficha, de arriba abajo", "Bajar por la ficha",
       "; ".join(f"{k}: {'sí' if v else 'NO'}" for k, v in parts.items()), "✅" if all(parts.values()) else "🟡", s1)
editor = pg.evaluate(r"""() => { const e=[...document.querySelectorAll('pre, code, textarea, .cm-content')].map(x=>x.innerText||x.value||'').sort((a,b)=>b.length-a.length)[0]||''; return {lines: e.split('\n').length, head: e.slice(0,140), tail: e.slice(-160)} }""")
r.step("5.4 La vista previa, cortada", "Mirar el editor de la vista previa", f"{editor['lines']} líneas; empieza «{editor['head'][:90]}…»; acaba «…{editor['tail'][-100:]}»",
       "✅" if 10 < editor["lines"] <= 80 else "🟡", s2, "La guía: «las vistas previas públicas van cortadas a 50 líneas de su primer árbol».")
pg.evaluate("() => window.scrollTo(0, 0)"); time.sleep(0.3)
with ctx.expect_page() as newp:
    pg.get_by_role("link", name=re.compile("Abrir en TradingView")).first.click()
tv = newp.value; time.sleep(1); tvurl = tv.url; tv.close()
r.step("5.5 «Abrir en TradingView»", "Pulsar el botón de la cabecera", f"abre {tvurl}",
       "✅" if "tradingview.com/symbols/NYSE-SNOW" in tvurl else "❌", None)
# añadir al carrito desde la ficha
pg.get_by_role("button", name=re.compile("Añadir al carrito")).first.click(); time.sleep(1)
lbl = pg.locator("main button", has_text=re.compile("En el carrito")).count()
cart = pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')")
pg.locator("main button", has_text=re.compile("En el carrito")).first.click(); time.sleep(0.8)
cart2 = pg.evaluate("() => localStorage.getItem('edgefolio-cart-v1')")
r.step("5.6 «Añadir al carrito» y quitarlo desde la ficha", "Pulsar «Añadir al carrito»; después «✓ En el carrito»",
       f"botón «✓ En el carrito»: {'sí' if lbl else 'no'}; carrito {cart}; al quitarlo {cart2}", "✅" if lbl and SNOW in (cart or "") and SNOW not in (cart2 or "") else "❌", None)
# recargar, atrás, adelante
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
u1 = pg.url
pg.goto(B + "/"); time.sleep(1); pg.go_back(); time.sleep(1.5); u2 = pg.url
pg.go_forward(); time.sleep(1.2); u3 = pg.url
r.step("5.7 Recargar, Atrás y Adelante", "Recargar la ficha; ir a la tienda; Atrás; Adelante",
       f"{u1.replace(B, '')} → Atrás {u2.replace(B, '')} → Adelante {u3.replace(B, '') or '/'}",
       "✅" if u1.endswith(SNOW) and u2.endswith(SNOW) else "❌", None)
# una gratis
pg.goto(B + "/s/" + PYPL); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
fb = text_of(pg, "main", 20000)
free = {k: (k in fb) for k in ("Gratis", "Descargar", "El resto del script te llega gratis por correo", "Lo que recibes: el script completo", "Te llegan por correo")}
pg.evaluate("() => window.scrollTo(0, 1900)"); time.sleep(0.4)
r.step("5.8 Una gratis: PYPL 1MAC", "Abrir /s/" + PYPL, "; ".join(f"«{k}»: {'sí' if v else 'NO'}" for k, v in free.items()),
       "✅" if all(free.values()) else "🟡", r.shot(pg, "ficha_gratis"))
# una de cripto horaria
pg.goto(B + "/s/" + BTC); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
cb = text_of(pg, "main", 20000)
m = re.search(r"En TradingView, pon[^.]*\.", cb)
with ctx.expect_page() as newp:
    pg.get_by_role("link", name=re.compile("Abrir en TradingView")).first.click()
tv = newp.value; time.sleep(1); tvurl = tv.url; tv.close()
r.step("5.9 Una de cripto de 1Hour: BTCUSDT 1SMA", "Abrir su ficha y «Abrir en TradingView»",
       f"«{m.group(0) if m else '—'}»; TradingView: {tvurl}; título «{pg.title()}»",
       "✅" if m and "1h" in m.group(0) and "BINANCE" in tvurl.upper() else "🟡", r.shot(pg, "ficha_btc_1h"))
# ♡ y abrir en otra pestaña
with ctx.expect_page() as newp:
    pg.get_by_role("link", name=re.compile("Abrir en otra pestaña")).first.click()
other = newp.value; time.sleep(1.5); ou = other.url; other.close()
r.step("5.10 «Abrir en otra pestaña»", "Pulsar el enlace de la ficha", f"abre {ou.replace(B, '')}", "✅" if ou.endswith("/s/" + BTC) else "❌", None)
r.step("5.11 Consola del navegador", "Errores de la consola durante §5", str(r.console) if r.console else "ninguno",
       "✅" if not r.console else "❌", None)
r.close()
