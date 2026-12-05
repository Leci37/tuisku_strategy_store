"""Los pasos de §15 con los resultados de pytest y de la CI. Uso: p15.py "<resumen 0.31.2>" "<resumen 0.35.0>" "<ci>" "<ci_mark>"."""
import sys
from anadir import add

r031, r035, ci, ci_mark = sys.argv[1:5]
add("e15", {"title": "15.2 `pytest` después de los arreglos",
            "did": "La suite entera, con el clon limpio (sin `levels.json`), contra el núcleo fijado (0.31.2) y, en un venv aparte, contra el `_ztool_dev` del núcleo (0.35.0), que es lo que usa la CI",
            "got": f"Núcleo 0.31.2: {r031}. Núcleo 0.35.0: {r035}",
            "mark": "✅" if "failed" not in r031 and "failed" not in r035 and "error" not in r035 else "❌",
            "note": "Con `catalogue/levels.json` en el clon (lo deja el import) falla `test_tree.py::test_the_tree_tab_its_names_languages_cart_and_owner_views`, que da por hecho que el visitante no tiene niveles (ver «Pendiente», 2)."},
    before="15.3")
add("e15", {"title": "15.4 La CI de GitHub",
            "did": "`gh run list --branch _ztool_dev` tras cada push",
            "got": ci, "mark": ci_mark,
            "note": "El primer push (ed56698f y 8c961a1e) dio rojo, y no por ellos: la CI de `_ztool_dev` instala el `_ztool_dev` del núcleo, que desde la 0.35 tiene una clave `mailReceiptSubject` igual que la de la tienda (la app no arrancaba: 1 fallo y 209 errores). Desde el 27 oct no había subido nada a la tienda, así que nadie lo había visto. Arreglado con el tercer commit."})
