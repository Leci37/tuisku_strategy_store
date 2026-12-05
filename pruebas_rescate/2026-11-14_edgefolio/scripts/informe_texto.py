"""Los textos del informe que no salen de los recorridos: introducción, secciones y cierre."""

INTRO = """
---
lang: es
---

# Prueba de punta a punta · Edgefolio · 14-11-2026

La tienda de estrategias de TradingView (`tuisku_strategy_store`, slug `edgefolio`), montada en este Windows 11 y
recorrida según su guía (`docs/FLUJO_USUARIO.md`), ampliada con lo que la guía no cuenta y con los casos que deben
fallar. El guion, escrito antes de probar, está en [GUION.md](GUION.md). Cada paso dice qué se hizo, qué salió y su
captura: ✅ bien · ❌ mal · 🟡 a medias, distinto de la guía o por confirmar.

**Segunda pasada:** [AUDITORIA.md](AUDITORIA.md) (y su PDF), con 28 posibles fallos confirmados en el código y en la
tienda en marcha. Los más graves: el cobro de PayPal que no se apunta (A1, A2) y las vistas previas que enseñan modelos
enteros de pago (A3).

**En una frase:** la tienda funciona de punta a punta, en escritorio y en móvil, sin cuenta y con ella, en los
idiomas probados y con todos los rechazos esperados (ningún 500). Lo que no va está **fuera** de la página: el import
del catálogo que manda la guía devuelve a la tienda el dominio viejo (tuisku.eu), y `pytest` fallaba en Windows.

**Lo más importante:**

1. ❌ **El import de la guía devuelve «Tuisku.eu»** (§1.4). El paquete del generador (`d_result`, ejecución
   `2d00ddc`, 18 oct) es anterior al cambio de dominio del 25 oct. Importarlo como dice `CLAUDE.md` reescribe la
   primera línea de las 94 vistas previas públicas (de Tuisku.ai a Tuisku.eu) y copia los scripts de pago con
   tuisku.eu. Los del producto (`tuisku_strategy_scripts`, con tuisku.ai) el import los rechaza, porque su sha256 ya
   no es el del manifiesto. No se subió nada: es una decisión (ver «Pendiente», 1).
2. ✅ **Quien compra recibe los scripts del producto**, byte a byte, si `STRATEGIES_DIR` apunta a
   `tuisku_strategy_scripts/strategies` (§8.4, §9.5): .pine, .zip con .md, .py y .js, «Descargar todo», 10
   descargas por enlace y uno nuevo desde Mis estrategias.
3. ✅ **Compra simulada completa** (`PAYPAL_MODE=fake`): carrito, código, packs, escalera, pago, Gracias, recibo
   por correo, «Ya es tuya», lo ya comprado fuera del carrito, la prueba del correo de un pedido sin cuenta, «Mis
   datos» y el borrado de la cuenta (los pedidos se quedan sin correo). PayPal `sandbox` no se probó: no hay claves.
4. 🟡 **«Novedades · 0»** (§3.2): el catálogo es del 13 oct y `NEW_DAYS` es 30; desde el 12 nov la pestaña sale
   vacía. Lo prevé la guía, pero sus textos y capturas siguen diciendo 94.
5. ✅ **Arreglado y subido** (§15): `tools/design_update.py` en Windows (se caía al escribir «↗» y veía cambios donde
   sólo había `\\r\\n`) y dos pruebas que suponían Linux. `pytest` aquí pasa de 7 fallos a 0.
6. ❌ **La CI de `_ztool_dev` está en rojo, y no por estos commits** (§15.4): prueba contra el núcleo de `_ztool_dev`,
   que ya es la 0.35, y la tienda no arranca con él (una clave de textos repetida) y tiene dos cosas más que adaptar.
   Es subir el núcleo: decisión del dueño («Pendiente», 0, con el arreglo de la clave ya preparado).
"""

AFTER_SUMMARY = """
## Cómo se hizo

- **Repo:** `tuisku_strategy_store`, de `main` (la web estática vieja) a `_ztool_dev` con `git switch _ztool_dev`
  y `git pull`: commit `03d7be12`.
- **Núcleo:** `zlecitool-core` **0.31.2**, instalado por pip desde su etiqueta (`requirements.txt`), no el clon de al
  lado (está en `main`, 0.23.0, y no se tocó). El venv (`.venv`, `py -3.12`) lleva además `pytest`, `pandas` y
  `playwright`, lo de `requirements-dev.txt` sin su `-e ../zlecitool-core[dev]`.
- **`.env`** desde `.env.example`: una clave nueva de 48 caracteres, los datos en una carpeta temporal de la sesión,
  `ZLECITOOL_PUBLIC_URL=http://localhost:5105` (sin ella no salen los enlaces de los correos), `PAYPAL_MODE=fake` y
  `DISCOUNT_CODES=demo20=0.20`, como venían. Sin SMTP: cada correo queda en `<datos>/mail/*.eml`.
- **Servidor:** `python app.py` en **http://localhost:5105**. Los de 5101–5103 y los de las otras herramientas no se
  tocaron.
- **Capturas:** Playwright con su Chromium, en español, a 1280×860 (escritorio) y 390×844 con pantalla táctil
  (móvil). Los guiones están en `scripts/` (`s02_…` a `s14_…`) y los pasos, en `resultados/*.json`.
- **Datos inventados:** cuentas `@pruebas.test`; el pago es el simulado de la tienda (`FAKE-…`), que no habla con
  PayPal. Ningún dato de pago, de verdad o de prueba, se escribió en ningún sitio.
"""

SECTIONS = [
    ("e01", "1 · Antes de importar el catálogo", """
La tienda arranca con el catálogo publicado en el repo (94 estrategias) y sin ningún script de pago en su carpeta
privada (`STRATEGIES_DIR`).
"""),
    ("e01i", "1 · Importar el catálogo del generador", """
`flask --app app edgefolio import`, con el paquete de `..\\tuisku_strategy_generator\\d_result\\package` (143 filas de
la ejecución `2d00ddc`, 18 oct 2026) y los scripts de pago. **`d_result` sólo se leyó**: su huella es la misma antes y
después. Lo que había: `package/`, `pine_TW_b/` (150 scripts), `pine_TW/`, `pine_TW_hide/`, `pine_TW_img/`, `icons/`,
`mosaico/`… Importar no pidió nada que faltara.
"""),
    ("e02", "2 · Al llegar y la barra", """
La primera visita a `/` en un navegador nuevo, el recorrido de bienvenida, la barra de la tienda (Lite | Pro,
Mis estrategias, Ver tutorial, TradingView, la moneda) y el pie del núcleo.
"""),
    ("e03", "3 · Lite: la lista, los packs y las tarjetas", """
La vista sencilla, la que sale por defecto: la cinta, el buscador, las pestañas, «Ver más», los packs, «Arma tu pack»,
las burbujas de las cifras, las favoritas sin cuenta y Comparar.
"""),
    ("e04", "4 · Pro: filtros, deslizadores, orden y vistas", """
El panel de filtros (21: «Solo GRATIS», 16 rangos con su histograma y 5 desplegables), las pestañas de orden, las
tres vistas y lo que se recuerda al recargar. Incluye dos combinaciones que no dan nada.
"""),
    ("e05", "5 · La ficha de una estrategia", """
`/s/<id>`: SNOW 1BOL (de pago), PYPL 1MAC (gratis) y BTCUSDT 1SMA (cripto, de 1Hour).
"""),
    ("e06", "6 · Cómo decide, antes de importar (sin niveles)", """
`/s/<id>/tree` como visitante, con el catálogo del repo, que no trae `catalogue/levels.json`: la tienda no sabe con
qué puntuación compra y cierra cada script.
"""),
    ("e06b", "6b · Cómo decide, después de importar (con niveles)", """
El import escribió `catalogue/levels.json` (94 de 94) a partir de los scripts de pago. Tras reiniciar la tienda, el
visitante ve Comprar, Vender o Esperar en cada resultado. Ese fichero no se subió (ver «Pendiente»).
"""),
    ("e07", "7–8 · Carrito, pago simulado y lo que recibe quien compra (sin cuenta)", """
Con `PAYPAL_MODE=fake`, «Pagar» crea el pedido en el PayPal simulado de la tienda (`FakePayPal`), que lo aprueba al
momento y vuelve a `/thanks?token=FAKE-…`: es el mismo camino que con PayPal, sin la pantalla de PayPal. Sin claves de
PayPal no hay modo `sandbox`: no se probó (ver «Pendiente»). La tienda sirve los scripts de
`..\\tuisku_strategy_scripts\\strategies` (`STRATEGIES_DIR` en el `.env`, como dice el README de ese repo).
"""),
    ("e09", "9 · Una gratis por correo", """
El diálogo de las 10 gratis, sus errores, el correo (en `<datos>/mail/*.eml`), sus enlaces abiertos en otro navegador
y las novedades con doble confirmación. Y una gratis pedida con la sesión abierta.
"""),
    ("e10", "10 · Cuenta, Mis estrategias y «¿Compraste sin cuenta?»", """
Una cuenta inventada (lucia.compras@pruebas.test): alta desde «Mis estrategias», compra con la sesión abierta, «Ya es
tuya», un carrito con algo que ya es suyo, la vista de propietario de una estrategia de 5 árboles, la prueba del
correo del pedido sin cuenta (buyer@example.com, el que pone el PayPal simulado), un enlace nuevo, las favoritas y sus
avisos, una sesión que caduca en otra pestaña y una contraseña mala.
"""),
    ("e11", "11 · Mis datos: descargar y borrar la cuenta", """
Lo del núcleo (0.30) con la parte de la tienda (`edgefolio/your_data.py`). La cola del núcleo pasa cada 5 minutos;
aquí se sirvió a mano con `flask --app app zt privacy run`.
"""),
    ("e12", "12 · Idioma", """
El menú del núcleo, sin recargar: inglés, árabe (de derecha a izquierda), chino e hindi.
"""),
    ("e13", "13 · Móvil (390×844, táctil)", """
Chromium emulando un teléfono (`is_mobile`, `has_touch`, escala 2). Los toques, con `tap()`; el deslizamiento del
recorrido, con toques de verdad de Chromium (CDP `Input.dispatchTouchEvent`).
"""),
    ("e14", "14 · Lo que debe fallar", """
Además de los casos que ya salieron arriba (una búsqueda sin resultados, 3.5; filtros que no dan nada, 4.5 y 4.10; un
código malo, 7.2; «Pagar» con el carrito vacío, 7.8; el pago cancelado, 7.9; un enlace gastado, 8.8; correos mal
escritos, 9.2 y 10.4; una prueba de correo usada, 10.8; la sesión caducada, 10.11; la contraseña mala, 10.12; entrar
con una cuenta borrada, 11.6): direcciones que no existen, pedidos y enlaces inventados, y la API a mano.
"""),
    ("e15", "15 · Las pruebas del repo, su recorrido y la CI", """
`pytest` en este Windows, antes y después de los arreglos; `tools/screenshots.py`, el recorrido de punta a punta del
propio repo (con `OUT` en la carpeta del informe, para no tocar `docs/img`); y la CI de GitHub.
"""),
]

CLOSING = """
## Arreglos (en `_ztool_dev`, con `git pull --rebase` antes del push)

Sólo fallos puntuales; ninguno toca el núcleo, `docs/` ni `_ztool_main`, y no hay etiquetas.

| Commit | Qué | La prueba que fallaba sin él |
|---|---|---|
| `ed56698f` | `tools/design_update.py` en Windows: la consola cp1252 ya no lo tira al escribir «↗» (sale «?»; con `--apply` se caía después de escribir, a medio contar), y un fichero que sólo cambia en el fin de línea (`\\r\\n` de un clon con `core.autocrlf`) no cuenta como cambio | `test_a_console_that_is_not_utf8_gets_the_report_too` y `test_a_windows_checkout_with_crlf_is_not_a_change` (nuevas; fallan también en Linux sin el arreglo), y 5 de `test_design_update.py` que fallaban en Windows |
| `8c961a1e` | Dos pruebas que suponían Linux: el script de la gratis se escribe en bytes (con `write_text`, Windows le ponía `\\r\\n`) y el enlace simbólico de `test_publish` se prueba sólo donde el sistema deja crearlo | `test_claim_emails_a_link_to_the_script_and_its_zip` y `test_what_cannot_be_published_safely_is_refused`, en Windows |

**La CI está en rojo, y no por estos commits** (§15.4): en `_ztool_dev` instala el `_ztool_dev` del núcleo, que ya es
la 0.35.0, y la tienda no arranca con él. Desde el 27 oct no se había subido nada a la tienda, así que nadie lo vio.
Arreglarlo es subir el núcleo: ver «Pendiente», 0.

## Pendiente (lo que no es un arreglo puntual)

0. **La tienda con el núcleo 0.35 (la CI de `_ztool_dev`, en rojo).** La tienda fija v0.31.2, pero su CI en
   `_ztool_dev` prueba contra el `_ztool_dev` del núcleo (0.35.0). Probado aquí, en un venv aparte con ese núcleo, hay
   tres cosas, las tres cambios documentados del núcleo:
   - la clave `mailReceiptSubject` de la tienda (el asunto del recibo) es ya una clave del núcleo (0.35, pagos en el
     núcleo): la app no arranca (en la CI, 1 fallo y 209 errores). Arreglo propuesto, de dos líneas: llamarla
     `mailOrderSubject` (`resultados/propuesta_mailOrderSubject.diff`; ninguna otra clave choca). Con él, la suite
     contra 0.35.0 da 337 bien y 2 mal, y contra 0.31.2, todo bien. **No se subió**, porque sola no pone la CI en verde;
   - `tests/test_site.py::test_security_headers_on_every_response`: el núcleo manda ahora `Referrer-Policy:
     no-referrer` en los estáticos (su CHANGELOG, «Tracefold 29»), y la prueba espera `strict-origin-when-cross-origin`
     en todo;
   - `tests/test_texts.py::test_the_api_explains_each_indicator_in_the_language_asked`: `?lang=` ya no cambia el idioma
     de una petición JSON (CHANGELOG, «Tracefold 13»), y `/api/strategies?lang=fr` sale en español. Afecta a lo que la
     página manda (API #2 y #3 con `ind_lang=` siguen bien).

   Además, la 0.35 trae los pagos al núcleo (Stripe Checkout y PayPal Checkout) y la tienda tiene su propio PayPal
   (`edgefolio/paypal.py`). Subir el núcleo, y si la tienda pasa a cobrar con el del núcleo, es decisión del dueño
   (CLAUDE.md, regla 8): leer el CHANGELOG, cambiar la etiqueta y adaptar estas tres cosas a la vez.

1. **El catálogo y el dominio.** El paquete de `d_result` (ejecución `2d00ddc`) lleva tuisku.eu; el repo de la
   tienda y `tuisku_strategy_scripts` llevan tuisku.ai desde el 25 oct. Con el import de la guía, la tienda vuelve a
   tuisku.eu en lo público (94 vistas previas) y en lo que vende (los scripts de `STRATEGIES_DIR`). Caminos: volver a
   escribir el paquete con el generador de hoy (su `SHOP_URL` ya es tuisku.ai), o que el import acepte los scripts de
   `tuisku_strategy_scripts` (su `manifest.json` tiene los sha256 nuevos), o rehacer el manifiesto del paquete.
   **No importar ese paquete en producción tal cual.** Aquí se devolvieron las vistas previas a las del repo.
2. **`catalogue/levels.json`.** El import lo escribe (94 de 94) y con él el visitante ve Comprar, Vender o Esperar en
   «Cómo decide» (§6b). El README dice que se sube al repo con los scripts de verdad; aquí no se subió: los niveles
   salen de los scripts de `pine_TW_b` (iguales en lo que cuenta, pero de la ejecución con tuisku.eu) y publicarlos es
   la decisión E9 del dueño. Copia en `resultados/levels.json`. Ojo: con ese fichero en el clon, `pytest` da un
   fallo en `tests/test_tree.py::test_the_tree_tab_its_names_languages_cart_and_owner_views`, que da por hecho que el
   visitante no tiene niveles («sin los niveles del script, lo dice»): si se publica, esa prueba se cambia a la vez.
3. **«Novedades · 0».** Desde el 12 nov la pestaña sale con 0 y vacía (y ninguna tarjeta lleva la marca). ¿Se
   esconde con 0, se alarga `NEW_DAYS` o se espera al catálogo siguiente?
4. **PayPal `sandbox`.** Sin claves no se puede: hace falta que el dueño ponga `PAYPAL_MODE=sandbox`,
   `PAYPAL_CLIENT_ID` y `PAYPAL_CLIENT_SECRET` de una app de prueba en el `.env`, y una `ZLECITOOL_PUBLIC_URL` (sin
   ella no arranca en `sandbox`). Con eso se repite §7.10 con una cuenta de prueba de PayPal, y la cancelación de
   verdad (§7.9 sólo abrió la dirección de vuelta).
5. **El recibo dice «entra con este correo»** (§8.11), pero entrar no basta: hay que confirmar el correo en «¿Compraste
   sin cuenta?». Un cambio de texto del correo, a decidir.
6. **`errBundleOverlap`** no se pudo probar en la página: ningún par de lotes de `bundles.json` comparte estrategia.
7. **Para el núcleo** (no se tocó): los importes del recibo a la inglesa («110.40 USD», ya pedido); cada comando
   `flask` imprime «Sin ZLECITOOL_FACTOR_KEY: aquí no hay app de códigos» (ruido, también lo vio otra sesión); y el kit
   de pruebas elige un puerto al azar que puede ser uno que Chromium bloquea: una vuelta falló con
   `net::ERR_UNSAFE_PORT` en el puerto 1720 (`test_tree.py`, la del móvil; repetida tres veces, pasa).

## Propuestas para la guía (no se editó `docs/`)

- `docs/FLUJO_USUARIO.md` (§1 y tarjetas): «Novedades · 94» y la marca «Novedades» «hoy, en todas» ya no son ciertas
  desde el 12 nov; las capturas `edgefolio_es_lite.png` y `edgefolio_lite.png` tampoco.
- `CLAUDE.md` («La aplicación gemela») y README («Publicar un catálogo nuevo»): avisar de que el paquete de
  `2d00ddc` lleva tuisku.eu, y contar `tuisku_strategy_scripts` (hoy sólo lo cuenta su propio README) y cómo apuntar
  `STRATEGIES_DIR` a él.
- README («A mano»): `pip install -r requirements-dev.txt` instala el núcleo de `../zlecitool-core`, que puede estar en
  otra versión (aquí, 0.23.0 en `main`); mejor el de la etiqueta de `requirements.txt` y, aparte, `pytest`, `pandas` y
  `playwright`.
- README («Las descargas»): decir que el .zip y «Descargar todo» gastan del mismo enlace que el .pine (10 en total por
  estrategia, no por formato).
- `docs/FLUJO_USUARIO.md` §5, «Pagar» en `fake`: el recibo va a buyer@example.com, el correo que pone el PayPal
  simulado; para ver lo comprado sin cuenta hay que demostrar ese correo.

## Qué quedó instalado o en marcha

- **El clon** `tuisku_strategy_store`, en `_ztool_dev` (antes en `main`), con los dos commits de arriba y nada más
  sin subir. `catalogue/levels.json` se quitó del clon (copia en `resultados/`).
- **`.venv`** dentro del repo (Python 3.12): `zlecitool-core` 0.31.2 de su etiqueta, `pytest`, `pandas`, `playwright`
  1.65.2 (su Chromium ya estaba instalado). Nada global.
- **`.env`** (git lo ignora): clave nueva, `ZLECITOOL_DATA_DIR` en la carpeta temporal de la sesión,
  `ZLECITOOL_PUBLIC_URL=http://localhost:5105`, `ZLECITOOL_ADMINS=admin.edgefolio@pruebas.test`, `PAYPAL_MODE=fake`,
  `DISCOUNT_CODES=demo20=0.20` y `STRATEGIES_DIR=…\\tuisku_strategy_scripts\\strategies` (sólo se lee).
- **Un segundo venv**, sólo para probar contra el núcleo 0.35.0 (`_ztool_dev`, instalado por pip desde git, sin tocar el
  clon compartido de `zlecitool-core`, que sigue en `main`): `%TEMP%\\claude\\…\\scratchpad\\venv_core_dev`. Se puede
  borrar.
- **Los datos** de la prueba (SQLite, los `.eml`, las miniaturas y los 94 scripts con tuisku.eu que copió el import), en
  `%TEMP%\\claude\\…\\scratchpad\\edgefolio_datos`: se pueden borrar.
- **El servidor** `python app.py` en **http://localhost:5105**, en marcha, lanzado oculto con `Start-Process` (su
  salida, en `resultados/servidor_5105_final.log`). Para pararlo: `Stop-Process` de los `python.exe app.py` de
  `tuisku_strategy_store` (el del venv y su hijo, el del recargador). Sirve el clon tal cual: sin `levels.json` y con
  los scripts de `tuisku_strategy_scripts`. Los de 5101–5103 y los de las otras herramientas no se tocaron.
- **`..\\tuisku_strategy_generator\\d_result`** y **`..\\tuisku_strategy_scripts`**: sólo se leyeron (la huella de
  `d_result\\package` es la misma antes y después).

## Cómo repetirlo

```
cd C:\\Users\\leci\\Documents\\tuisku\\tuisku_strategy_store
git switch _ztool_dev && git pull
py -3.12 -m venv .venv
.venv\\Scripts\\python -m pip install -r requirements.txt pytest pandas playwright
copy .env.example .env      (y dentro: FLASK_SECRET_KEY, ZLECITOOL_DATA_DIR, ZLECITOOL_PUBLIC_URL=http://localhost:5105)
.venv\\Scripts\\python app.py                       (http://localhost:5105)
```

- **El catálogo:** `flask --app app edgefolio import ..\\tuisku_strategy_generator\\d_result\\package --scripts
  ..\\tuisku_strategy_generator\\d_result\\pine_TW_b`, y después `git restore static/assets/previews` (ver
  «Pendiente», 1) y reiniciar la tienda. Para servir los scripts del producto, `STRATEGIES_DIR` a
  `..\\tuisku_strategy_scripts\\strategies`.
- **Los recorridos:** `scripts\\s01_antes.py` y `s01_import.py`, después `s02_llegar.py` … `s14_fallos.py` (cada uno deja
  sus pasos en `resultados\\eNN.json` y sus capturas en `capturas\\`), con el venv de la tienda:
  `..\\..\\tuisku_strategy_store\\.venv\\Scripts\\python s02_llegar.py`. `s06_arbol.py antes|despues`; `s10_cuenta.py`
  antes que `s11b_datos.py` (que borra esa cuenta). Los `p*.py` apuntan lo revisado a mano en las capturas.
- **El informe:** `python scripts\\informe.py` escribe `INFORME.md`; `scripts\\exportar_pdf.py` lo pasa a PDF con md_pdf
  (5102), como en la prueba de cv_lin, md_pdf y exam_c1.
- **Las pruebas del repo:** `.venv\\Scripts\\python -m pytest -q` (unos 5 minutos) y, con el servidor en marcha,
  `set OUT=<carpeta> && .venv\\Scripts\\python tools\\screenshots.py`.
"""
