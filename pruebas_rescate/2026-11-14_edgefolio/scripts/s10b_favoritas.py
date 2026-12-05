"""§10 (otra vez, con los selectores buenos): los avisos de las favoritas y una sesión caducada."""
import time, re
from harness import Run, text_of, login

B = "http://localhost:5105"
EMAIL = "lucia.compras@pruebas.test"
r = Run("e10b", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
login(pg, B, EMAIL)
pg.goto(B + "/mine"); pg.wait_for_load_state("networkidle"); time.sleep(2)
fav = pg.locator("main button", has_text="Versión nueva").first
fav.scroll_into_view_if_needed(); time.sleep(0.3)
fav.click(); time.sleep(1.2)
pd = pg.locator("main button", has_text="Bajada de precio").first
pd.click(); time.sleep(1.2)
api = pg.request.get(B + "/api/mine").json()
f = (api.get("favourites") or [{}])[0]
r.step("10.10 Favoritas: encender los avisos", "En Mis estrategias, pulsar «Versión nueva» y «Bajada de precio» de la favorita (SNOW 1BOL, que pasó del navegador a la cuenta al entrar)",
       f"la cuenta guarda {f.get('id') or f.get('item')}: {f.get('alerts')}", "✅" if (f.get("alerts") or {}).get("nv") and (f.get("alerts") or {}).get("pd") else "❌",
       r.shot(pg, "favoritas_avisos"),
       "Los correos de los avisos sólo van a un correo demostrado en la tienda: la cuenta no ha demostrado el suyo (sólo buyer@example.com).")
# sesión caducada: salir en otra pestaña
other = ctx.new_page(); other.goto(B + "/"); other.wait_for_load_state("networkidle")
st = other.evaluate("""async () => { const t = document.querySelector('meta[name=csrf-token]').content; const r = await fetch('/logout', {method: 'POST', headers: {'X-CSRFToken': t}, redirect: 'manual'}); return r.status; }""")
other.close(); time.sleep(0.5)
pg.locator("main button", has_text="En un pack").first.click(); time.sleep(1.5)
toast = text_of(pg, "[data-ef-toast]", 300)
s = r.shot(pg, "sesion_caducada")
r.step("10.11 Sesión caducada (salir en otra pestaña) y tocar un aviso", "En otra pestaña, «Salir» (POST /logout); en esta, pulsar «En un pack»",
       f"logout {st}; aviso «{toast}»; la página sigue en {pg.url.replace(B, '')}",
       "✅" if "sesión ha caducado" in toast and pg.url.endswith("/mine") else "❌", s)
pg.locator("main button[title=Favoritas]").first.click(); time.sleep(1.5)
toast2 = text_of(pg, "[data-ef-toast]", 300)
r.step("10.11b El ♥ con la sesión caducada", "Pulsar el corazón de la favorita", f"aviso «{toast2}»; la favorita sigue en la lista: {'sí' if 'SNOW' in text_of(pg, 'main', 6000) else 'no'}",
       "✅" if "sesión ha caducado" in toast2 else "❌", None)
r.close()
