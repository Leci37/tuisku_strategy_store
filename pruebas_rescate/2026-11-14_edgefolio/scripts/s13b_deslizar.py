"""§13.1 otra vez: deslizar el recorrido con toques de verdad (Input.dispatchTouchEvent de Chromium)."""
import time
from harness import Run, text_of
from anadir import patch

B = "http://localhost:5105"
r = Run("e13b", B)
ctx = r.context(mobile=True); pg = r.page(ctx)
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
cdp = ctx.new_cdp_session(pg)
dlg = pg.locator("[role=dialog]").first.bounding_box()
y = dlg["y"] + 120
t1 = text_of(pg, "[role=dialog]", 60)


def swipe(x0, x1):
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y}]})
    for k in range(1, 9):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * k / 8, "y": y}]})
        time.sleep(0.02)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    time.sleep(0.8)


swipe(300, 100)
t2 = text_of(pg, "[role=dialog]", 60)
s = r.shot(pg, "movil_tour_deslizado")
swipe(100, 300)
t3 = text_of(pg, "[role=dialog]", 60)
patch("e13", "13.1", got=f"«{t1[:20]}» → deslizar a la izquierda → «{t2[:20]}» → a la derecha → «{t3[:20]}»",
      mark="✅" if "Paso 2 de 3" in t2 and "Paso 1 de 3" in t3 else "❌", shot=s,
      did="Abrir / en un teléfono; deslizar la imagen con el dedo a la izquierda y después a la derecha (toques de Chromium por CDP)")
print(t1[:20], "|", t2[:20], "|", t3[:20])
r.close()
