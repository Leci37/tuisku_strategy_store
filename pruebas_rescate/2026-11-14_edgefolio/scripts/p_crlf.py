"""«\\r\\n» entre comillas invertidas: suelto, md_pdf (pandoc) se lo come al pasar a PDF."""
from pathlib import Path
from anadir import patch

src = Path(__file__).with_name("informe_texto.py")
text = src.read_text(encoding="utf-8")
literal = "\\\\r\\\\n"            # tal como está escrito en el fuente: \\r\\n
if "`" + literal + "`" not in text:
    text = text.replace(literal, "`" + literal + "`")
    src.write_text(text, encoding="utf-8")
patch("e15", "15.1",
      got=r"7 mal, 330 bien, 1 saltada (los scripts de pago del catálogo no estaban en `STRATEGIES_DIR` de la prueba). "
          r"Las 7 son de Windows: 5 de `test_design_update.py` (`tools/design_update.py` se cae al escribir «↗» en la "
          r"consola cp1252 y, arreglado eso, cree que cambian 8 ficheros que sólo tienen `\r\n`), `test_free.py` (la "
          r"prueba escribe el script con `\r\n`) y `test_publish.py` (crear un enlace simbólico pide un privilegio de "
          r"Windows)")
print(text.count("`" + literal + "`"))
