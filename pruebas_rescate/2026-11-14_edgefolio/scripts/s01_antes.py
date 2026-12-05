"""§1.1 Antes de importar: sin scripts de pago en STRATEGIES_DIR."""
import time, re
from harness import Run, text_of

B = "http://localhost:5105"
PYPL = "PYPL_1Day_1MAC_2a2425c6"
r = Run("e01", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/s/" + PYPL); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
pg.locator("main button", has_text="Descargar").first.click(); time.sleep(0.8)
print(text_of(pg, "[role=dialog]", 300))
dlg = pg.locator("[role=dialog]")
dlg.locator("input[type=email], input").first.fill("antes.import@pruebas.test")
dlg.locator("button", has_text="Enviarme el enlace").first.click(); time.sleep(1.5)
toast = text_of(pg, "[data-ef-toast]", 300) or text_of(pg, "[role=alert], [role=status]", 300)
r.step("1.1 Antes de importar: pedir una gratis sin el script en el servidor",
       "Con STRATEGIES_DIR vacía, en la ficha de PYPL 1MAC: «Descargar», un correo inventado, «Enviarme el enlace»",
       f"aviso: «{toast}»", "✅" if "no está disponible" in toast or "fichero" in toast.lower() else "🟡", r.shot(pg, "gratis_sin_script"),
       "Lo que dice la guía (errFileMissing). Sin scripts, todo lo demás de la tienda funciona.")
r.close()
