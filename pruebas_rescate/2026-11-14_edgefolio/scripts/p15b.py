"""Los pasos 15.2 y 15.4 con lo que dieron pytest y la CI (escrito a mano tras mirarlos)."""
import sys
from anadir import add

sys.argv = ["p15.py",
            "338 bien, 1 saltada y 1 mal, `test_tree.py::test_the_tree_tab_its_names_languages_cart_and_owner_views`, sólo "
            "porque estaba `catalogue/levels.json` del import; quitado, `test_tree.py` da 5 de 5. Otra vuelta entera (con el "
            "renombre de «Pendiente», 0): 338 bien y 1 mal por azar (`net::ERR_UNSAFE_PORT`, el puerto 1720), que repetida "
            "pasa 3 de 3",
            "con la clave renombrada, 337 bien, 1 saltada y 2 mal (`test_site.py`, la cabecera `Referrer-Policy`; "
            "`test_texts.py`, `?lang=` en JSON); sin el renombre, la app no arranca",
            "Run 43634740559 (ed56698f y 8c961a1e): rojo en 1 min 16 s, «1 failed, 129 passed, 1 skipped, 209 errors»: "
            "`DictionaryError: … repite claves del núcleo: mailReceiptSubject`. La anterior en verde era del 27 oct "
            "(03d7be12), con el núcleo de entonces",
            "❌"]
exec(open(__file__.replace("p15b.py", "p15.py"), encoding="utf-8").read())
