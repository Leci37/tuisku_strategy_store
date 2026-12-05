"""INFORME.md → INFORME.pdf con la propia md_pdf (http://127.0.0.1:5102).

Como lo haría una persona: entra con una cuenta, sube las capturas como
imágenes del documento («Añadir imágenes», POST /upload_image), pega el
markdown con sus rutas img/…, espera a la vista previa y pulsa «Descargar PDF».
"""

import base64
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import accept_cookies, close_tour, register  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:5102"
ROOT = Path(__file__).resolve().parent.parent


def main():
    source = next((a for a in sys.argv[1:] if a.endswith(".md")), "INFORME.md")
    title = ("Auditoría de Edgefolio — 2026-11-14" if "AUDITORIA" in source else
             "Correcciones de Edgefolio — 2026-11-15" if "CORRECCIONES" in source else
             "Mejoras de Edgefolio — 2026-11-15" if "MEJORAS" in source else "Prueba de Edgefolio — 2026-11-14")
    text = (ROOT / source).read_text(encoding="utf-8")
    shots = sorted(set(re.findall(r"\]\(capturas/([^)]+\.png)\)", text)))
    print(len(shots), "capturas")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        ctx.set_default_timeout(60000)
        page = ctx.new_page()
        page.goto(BASE + "/")
        accept_cookies(page)
        register(page, BASE, f"informe.{time.strftime('%H%M%S')}@pruebas.test")
        close_tour(page)
        time.sleep(2)
        paths = {}
        for n, name in enumerate(shots, 1):
            data = base64.b64encode((ROOT / "capturas" / name).read_bytes()).decode()
            answer = page.evaluate("""async ([name, data]) => {
                const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
                const form = new FormData();
                form.append("image", new Blob([bytes], {type: "image/png"}), name.split("/").pop());
                return await zt.fetchJSON("/upload_image", {method: "POST", body: form});
            }""", [name, data])
            paths[name] = answer["path"]
            if n % 25 == 0:
                print(n, "subidas")
        for name, path in paths.items():
            text = text.replace(f"](capturas/{name})", f"]({path})")
        # El idioma, declarado: md_pdf lo deduciría «chino» por los nombres chinos
        # que cita el informe (ver «Pendiente»).
        if not text.startswith("---"):  # el informe ya trae su cabecera con lang: es
            text = "---\nlang: es\n---\n\n" + text
        # Sin índice: con un título por paso, serían diez páginas de índice.
        if page.locator("#include-toc").is_checked():
            page.locator("#include-toc").evaluate("e => e.click()")
        page.fill("#doc-title", title)
        page.locator("#md-editor").evaluate(
            "(e, v) => { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", text)
        end = time.time() + 600
        time.sleep(3)
        while time.time() < end:
            if "Generado" in page.locator("#status-bar").inner_text():
                break
            time.sleep(2)
        print("vista previa:", page.locator("#status-bar").inner_text(), f"{time.time() - end + 600:.0f} s")
        # Hasta que el borrador es el de ahora: «Guardar como PDF» apunta a su versión.
        url = ""
        for _ in range(300):
            url = page.get_attribute("#btn-save-pdf", "data-zt-print") or ""
            if title[:12] in page.locator("#status-bar").inner_text() and url.startswith("/documento/"):
                break
            time.sleep(1)
        print("documento:", url)
        # «Guardar como PDF», como el navegador: el documento, paginado por paged.js
        # hasta el final (data-pagedjs-done), impreso por Chromium.
        doc = ctx.new_page()
        t0 = time.time()
        doc.goto(BASE + url)
        doc.wait_for_selector("body[data-pagedjs-done]", state="attached", timeout=900000)
        pages = doc.locator(".pagedjs_page").count()
        print("paged.js:", pages, "páginas en", round(time.time() - t0), "s")
        out = ROOT / source.replace(".md", ".pdf")
        doc.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        print("PDF (Guardar como PDF):", out, out.stat().st_size // 1024, "KB")
        if "--servidor" in sys.argv:
            page.evaluate("() => document.querySelectorAll('.zt-toast').forEach(e => e.remove())")
            with page.expect_download(timeout=900000) as down:
                page.locator("#btn-download-pdf").click()
            server = ROOT / "resultados" / "INFORME_descargar_pdf_del_servidor.pdf"
            down.value.save_as(str(server))
            import pymupdf
            print("«Descargar PDF» del servidor:", pymupdf.open(server).page_count, "páginas")
        browser.close()


if __name__ == "__main__":
    main()
