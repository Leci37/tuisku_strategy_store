"""Ajustes a mano de resultados/e10.json, mirando las capturas, y los pasos de e10b dentro de e10."""
import json
from anadir import RESULTS, patch

patch("e10", "7c.4", mark="✅",
      got="«Vista de propietario: este es el árbol completo. Descarga el script para usarlo en TradingView.», con «Descargar .pine»; "
          "«Árbol 1 del bosque» y los botones 2, 3, 4 y 5; «La estrategia combina 5 árboles como este…»; el resultado del árbol dice "
          "«Comprar +1,00» con los niveles del script completo")
patch("e10", "10.4", got="Vacío: no se manda; «hola@»: «Eso no parece un correo electrónico.» bajo el campo, con el borde rojo")
patch("e10", "10.13", got="El tutorial de instalación (paso 1 de 5, con ADBE 2CM0); «Salir» lleva a la tienda y la barra vuelve a «Entrar»")
patch("e10", "10.14", mark="✅",
      got="Dos errores de recursos, los dos esperados: un 409 (el carrito con ADBE 2CM0 ya comprada, `errAlreadyOwned`, 7c.3) y un "
          "401 (la sesión cerrada en otra pestaña, 10.11)")
e10 = json.loads((RESULTS / "e10.json").read_text(encoding="utf-8"))
e10b = json.loads((RESULTS / "e10b.json").read_text(encoding="utf-8"))
out = []
for s in e10:
    if s["title"].startswith("10.10"):
        out.extend(x for x in e10b if x["title"].startswith("10.10"))
    elif s["title"].startswith("10.11"):
        out.extend(x for x in e10b if x["title"].startswith("10.11"))
    else:
        out.append(s)
(RESULTS / "e10.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "pasos en e10")
