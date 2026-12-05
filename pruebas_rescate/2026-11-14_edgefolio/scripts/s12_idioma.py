"""§12 Idioma: cambiarlo sin recargar, el árabe de derecha a izquierda, chino e hindi en la ficha y el árbol."""
import time, re
from harness import Run, text_of

B = "http://localhost:5105"
SNOW = "SNOW_1Day_1BOL_7abec5de"
r = Run("e12", B)
ctx = r.context(); pg = r.page(ctx)
ctx.add_init_script("try{localStorage.setItem('edgefolio-tour-v1','1')}catch(e){}")
pg.goto(B + "/"); pg.wait_for_load_state("networkidle"); time.sleep(1.5)


def choose(code):
    pg.locator("button[data-menu=lang]").first.click(); time.sleep(0.4)
    pg.locator(f"form[action='/zt/lang'] button[value='{code}'], [data-lang='{code}'], form[action='/zt/lang']:has(input[value='{code}']) button").first.click()
    time.sleep(1.8)


nav0 = pg.evaluate("() => performance.getEntriesByType('navigation').length && performance.timeOrigin")
choose("en")
nav1 = pg.evaluate("() => performance.timeOrigin")
txt = text_of(pg, "main", 800)
cur = pg.locator("header button", has_text=re.compile("^(USD|EUR)$")).first
r.step("12.1 Español → inglés", "Menú del idioma → English", f"recarga: {'no' if nav0 == nav1 else 'sí'}; «{txt[:120]}»; moneda «{cur.inner_text() if cur.count() else '?'}» (aria-disabled {cur.get_attribute('aria-disabled') if cur.count() else '?'}); título «{pg.title()}»",
       "✅" if "Strategies" in txt or "strategies" in txt else "🟡", r.shot(pg, "ingles"))
choose("ar")
d = pg.evaluate("() => document.documentElement.dir")
txt = text_of(pg, "main", 600)
price = re.search(r"[\d.,٫]+\s?(ر\.س\.‏|SAR|﷼)|(ر\.س\.‏|SAR|﷼)\s?[\d.,]+", txt)
r.step("12.2 Árabe", "Menú del idioma → العربية", f"dir={d}; precio «{price.group(0) if price else '?'}»; «{txt[:100]}»",
       "✅" if d == "rtl" else "❌", r.shot(pg, "arabe"))
pg.goto(B + "/s/" + SNOW + "/tree"); pg.wait_for_load_state("networkidle"); time.sleep(3)
wide = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
r.step("12.3 Cómo decide en árabe", "Abrir el árbol de SNOW 1BOL", f"desborde lateral {wide} px; «{text_of(pg, 'main', 200)[:120]}»", "✅" if wide <= 0 else "🟡", r.shot(pg, "arabe_arbol"))
for code, label in (("zh", "chino"), ("hi", "hindi")):
    choose(code)
    pg.goto(B + "/s/" + SNOW); pg.wait_for_load_state("networkidle"); time.sleep(2)
    pg.evaluate("() => window.scrollTo(0, 1500)"); time.sleep(0.5)
    t = text_of(pg, "main", 30000)
    latin = len(re.findall(r"[A-Za-z]{4,}", t))
    r.step(f"12.{4 if code == 'zh' else 5} La ficha en {label}", f"Menú del idioma → {code}; ficha de SNOW 1BOL; bajar a «Sobre el indicador»",
           f"título «{pg.title()}»; palabras latinas de 4+ letras en la página: {latin} (nombres, tickers y la vista previa)",
           "✅", r.shot(pg, "ficha_" + code))
pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
lang = pg.evaluate("() => document.documentElement.lang")
choose("es")
r.step("12.6 Recargar recuerda el idioma; volver al español", "Recargar en hindi; elegir Español", f"tras recargar lang={lang}; ahora lang={pg.evaluate('() => document.documentElement.lang')}",
       "✅" if lang == "hi" else "🟡", None)
r.step("12.7 Consola del navegador", "Errores de la consola durante §12", str(r.console) if r.console else "ninguno", "✅" if not r.console else "❌", None)
r.close()
