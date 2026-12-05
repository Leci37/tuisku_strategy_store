---
lang: es
---

# Correcciones · Edgefolio · 14 y 15-11-2026

Tercera pasada sobre la tienda, después de la prueba ([INFORME.md](INFORME.md)) y de la auditoría
([AUDITORIA.md](AUDITORIA.md)). El encargo, del dueño a través de la sesión que coordina:

1. listar todos los fallos vistos;
2. compararlos con GitHub;
3. corregir los que siguen, de más grave a menos;
4. validar cada corrección en vivo.

Antes de nada, poner en verde la CI de `_ztool_dev`.

Se trabajó en `_ztool_dev` de `tuisku_strategy_store`, con `git pull --rebase` antes de cada push y sin `--force`. No se
tocó `_ztool_main`, ni las etiquetas, ni el núcleo, ni `docs/`, ni la carpeta del generador.

Cada corrección cumple cuatro cosas:

- **una prueba que falla sin el cambio**: se corre en una copia del repo con los ficheros devueltos a como estaban
  (`scripts/sin_cambio.sh`), y su salida queda en `resultados/corr_*_sin_cambio.txt`;
- **la suite entera en verde aquí, con los dos núcleos**: el fijado (0.31.2) y el de la CI (0.35.0)
  (`resultados/corr_*_pytest_0.31.txt` y `_0.35.txt`);
- **la CI en verde** tras subirla (`resultados/corr_ci_run_*.txt`);
- **la comprobación en vivo** contra la tienda de 5105, con captura de antes y de después cuando se ve en la página.

## Resumen

**43 fallos en la lista:**

- 15 de la prueba ([INFORME.md](INFORME.md), con «Pendiente» y «Para el núcleo»);
- 28 de la auditoría.

| Estado | Cuántos | Cuáles |
|---|---:|---|
| Arreglados en esta pasada | **14** | I1, A1, A2, A3, M4, M6, M7, M10, B1, B2, B4, B5, B6, B7 |
| Arreglados en parte | **3** | B8, B11, B12: lo que se arregló y lo que queda, en la tabla |
| Ya arreglados arriba | **2** | I2 e I3 (`ed56698f` y `8c961a1e`, de esta misma sesión, antes de la auditoría) |
| Ya no aplica | **1** | I10 |
| Siguen | **23** | 18 son decisiones del dueño, 4 son del núcleo y 1 es técnico |

Por qué siguen:

- **Del dueño (18):** son decisiones de producto (precios, textos, qué se vende), piden un diseño que la tienda no
  tiene todavía, o necesitan claves o el generador. Están en «Para el dueño», cada una con mi recomendación.
- **Del núcleo (4):** son del núcleo, y el núcleo no se toca desde aquí.
- **Técnico (1):** B9, el fin de línea en Windows, en «Lo que queda y es técnico».

**Los commits en `_ztool_dev`**, 15 en total, uno por tema:

| Commit | Arregla |
|---|---|
| `c10bfa5a`, `7db6d949` | I1 (la CI) |
| `d348f711` | A3 |
| `c229e8de` | A1 y A2 |
| `cfb0d63e` | M4 |
| `b31031c4` | B4 |
| `39567bff` | M10 |
| `83deddef` | M7 y M6 |
| `b49a17b9` | B7 |
| `f4282154` | B1 y B2 |
| `3967436c` | B6 |
| `7c223eb4` | B12, en parte |
| `a2f2141d` | B8, en parte |
| `53d0cb23` | B5 |
| `58e36f41` | B11, en parte |

**La CI de `_ztool_dev`:** en verde desde `7db6d949` y en cada push después:

| Push | Run | Resultado |
|---|---|---|
| hasta `7db6d949` | 43648557900 | verde |
| `d348f711` | 43649317393 | verde |
| hasta `b31031c4` | 43650603031 | verde |
| hasta `53d0cb23` | 43651804570 | verde |
| `58e36f41` | 43652486325 | verde |

Antes de esta pasada estaba en rojo: run 43634740559, sobre `8c961a1e`.

## 1 · La CI, lo primero

**Qué había:**

- La CI de `_ztool_dev` instala el núcleo de la rama `_ztool_dev` de `zlecitool-core`. Hoy es la 0.35.0, en el commit
  `997e6c4`.
- `requirements.txt` sigue en `v0.31.2`.
- Nadie había empezado a pasar Edgefolio a 0.35 arriba. `origin/_ztool_dev` estaba en `8c961a1e`, igual que aquí, y
  ninguna otra rama (`_ztool_main`, las `claude/*` de octubre) toca esto.

**Qué fallaba con la 0.35:**

- **La app no arrancaba:** la clave `mailReceiptSubject` de la tienda ya es del núcleo (sus pagos) y salta un
  `DictionaryError`. En la CI eran 1 fallo y 209 errores. Ninguna otra clave choca: se comprobó contra las 1.397 del
  núcleo.
- **Dos pruebas que sólo valían con la 0.31:**
  - el núcleo manda ahora `Referrer-Policy: no-referrer` en los estáticos;
  - `?lang=` en una petición de JSON ya no cambia el idioma.

**El cambio más pequeño:**

- `c10bfa5a` renombra la clave a `mailOrderSubject` (`i18n/ui.json` y `edgefolio/orders.py`).
- `7db6d949` hace que las dos pruebas acepten los dos núcleos:
  - en un estático vale `no-referrer`;
  - el idioma de reserva se prueba con la cookie, que los dos núcleos leen. La página nunca manda `?lang=` a la API.

**Resultado:** 339 pruebas bien con los dos núcleos, y la CI en verde. No se subió el núcleo: `requirements.txt` sigue
en `v0.31.2`, porque subirlo es decisión del dueño («Para el dueño» 1).

## 2 · La lista, comparada con GitHub

`git fetch` antes de empezar: `origin/_ztool_dev` estaba en `8c961a1e`. Nada de la lista estaba arreglado arriba, salvo
I2 e I3, que eran de esta misma sesión. Ninguna otra rama (`_ztool_main`, las `claude/*`) arregla nada de esto.

Las líneas son las de `8c961a1e`, antes de esta pasada.

| Id | Qué pasa | Dónde | Gravedad | Estado |
|---|---|---|---|---|
| I1 | La CI en rojo con el núcleo 0.35: clave repetida y dos pruebas | `i18n/ui.json:2893`, `tests/test_site.py:44`, `tests/test_texts.py:106` | alta (bloquea) | **Arreglado** `c10bfa5a`, `7db6d949` |
| I2 | `tools/design_update.py` falla en Windows (consola cp1252, `\r\n`) | `tools/design_update.py` | baja | **Ya arriba** `ed56698f` |
| I3 | Dos pruebas suponían Linux (los bytes del script, el enlace simbólico) | `tests/test_free.py`, `tests/test_publish.py` | baja | **Ya arriba** `8c961a1e` |
| I4 | El paquete de `d_result` (ejecución `2d00ddc`) devuelve tuisku.eu a lo público y a lo que se vende | paquete del generador | alta si se importa | Sigue · dueño 2 |
| I5 | El import rechaza los scripts de `tuisku_strategy_scripts` (otro sha256) | `d_result/package/manifest.json` | media | Sigue · dueño 2 |
| I6 | `catalogue/levels.json` sin publicar: el visitante no ve Comprar, Vender o Esperar | `catalogue/levels.json` | decisión (E9) | Sigue · dueño 3 |
| I7 | «Novedades · 0» desde el 12-11 | `NEW_DAYS`, catálogo del 13-10 | decisión | Sigue · dueño 4 |
| I8 | PayPal `sandbox` sin probar: no hay claves | `.env` | — | Sigue · dueño 5 |
| I9 | El recibo dice «entra con este correo», y entrar no basta | `mailReceiptBody` en `i18n/ui.json` | baja (texto) | Sigue · dueño 6 |
| I10 | `errBundleOverlap` no se pudo probar en la página | `catalogue/bundles.json` | — | **Ya no aplica**: no es un fallo; ningún par de lotes comparte estrategia |
| I11 | Los importes del recibo, a la inglesa («110.40 USD») | núcleo | baja | Sigue · núcleo |
| I12 | «Sin ZLECITOOL_FACTOR_KEY…» en cada comando `flask` | núcleo | baja | Sigue · núcleo |
| I13 | El kit de pruebas elige un puerto que Chromium bloquea (1720) | núcleo | baja | Sigue · núcleo |
| I14 | `docs/` dice «Novedades · 94» y tiene capturas viejas; el README no cuenta `tuisku_strategy_scripts` | `docs/`, `README.md` | baja | Sigue · dueño 13 |
| I15 | `/zt/i18n.json` pesa 656 KB y va en cada página | núcleo | baja | Sigue · núcleo |
| A1 | Un cobro de PayPal hecho y no apuntado no se recupera, y dice «No se te ha cobrado nada» | `paypal.py:67-76`, `orders.py:137-140`, `app.js:508` | **alta** | **Arreglado** `c229e8de` |
| A2 | Un cobro `PENDING` queda `FAILED` para siempre | `orders.py:141-144` | **alta** | **Arreglado** `c229e8de` |
| A3 | Las vistas previas enseñan modelos enteros que se venden | `catalogue/previews.py:19` | **alta** | **Arreglado** `d348f711` |
| M1 | Un pack puede encarecer el carrito (633,00 → 704,25 US$) | `pricing.py:132` | media | Sigue · dueño 7 |
| M2 | Una gratis da el script para siempre, aunque pase a ser de pago | `catalogue.py:186` | media | Sigue · dueño 8 |
| M3 | Las novedades se confirman con un GET: un escáner de correo las confirma | `routes.py:328-334` | media | Sigue · dueño 9 (necesita diseño) |
| M4 | Un `HEAD` gasta descargas | `routes.py:290-305` | media | **Arreglado** `cfb0d63e` |
| M5 | Cualquiera deja a otra dirección sin sus 10 gratis del día | `free.py:78` | media | Sigue · dueño 10 |
| M6 | «Confirma tu correo» cada minuto a la misma dirección | `proofs.py:57` | media | **Arreglado** `83deddef` |
| M7 | Los códigos de descuento se adivinan | `routes.py:213-216` | media | **Arreglado** `83deddef` |
| M8 | Un código de precio fijo puede subir el total (latente) | `pricing.py:123-129` | media | Sigue · dueño 11 |
| M9 | La v2 de una estrategia caducada no se puede comprar suelta (latente) | `orders.py:84` | media | Sigue · dueño 11 |
| M10 | Las miniaturas, en caché un año aunque cambien | `routes.py:34`, `catalogue.py:204-205` | media | **Arreglado** `39567bff` |
| M11 | Sin baja de las novedades; lo no confirmado no se borra | `free.py:103-118` | media | Sigue · dueño 12 |
| B1 | Un enlace `#s=` mal formado deja la página en blanco | `route.js:6`, `:8` | baja | **Arreglado** `f4282154` |
| B2 | Un código de más de 64 caracteres atasca el carrito | `lite.js:85`, `pro.js:20`, `app.js:64` | baja | **Arreglado** `f4282154` |
| B3 | Con el presupuesto caído, el carrito enseña el total de antes | `app.js:447-454` | baja | Sigue · dueño 9 (necesita diseño) |
| B4 | El cobro da a cualquiera el dominio del correo de PayPal | `orders.py:230` | baja | **Arreglado** `b31031c4` |
| B5 | `import --skip-scripts` vacía `catalogue/levels.json` | `release.py:203-210` | baja | **Arreglado** `53d0cb23` |
| B6 | Una estrategia retirada mientras se paga se cobra y no se entrega | `orders.py:226` | baja | **Arreglado** `3967436c` |
| B7 | Los ajustes de dinero no se comprueban (`spring20=20` da el 70 %) | `settings.py:49-56`, `:130-136` | baja | **Arreglado** `b49a17b9` |
| B8 | Los límites por IP: cada IPv6 aparte, y por proceso | `routes.py:79`, `web.py:103` | baja | **En parte** `a2f2141d`: la IPv6, por su /64. Queda «por proceso» (técnico, 6.2) |
| B9 | Fin de línea en Windows (el import, `restore-scripts`, `tuisku_strategy_scripts`) | `publish.py:555`, `cli.py:55` | baja | Sigue · técnico (6.1) y dueño 2 |
| B10 | Los cambios de moneda de ejemplo, sin decirlo | `tasks.py:47`, `fx()` en `media.py` | baja | Sigue · dueño 14 |
| B11 | El redondeo por línea, y «Añade X…» no mira el tope (latentes) | `pricing.py:141-142`, `:90` | baja | **En parte** `58e36f41`: «Añade X…». Queda el redondeo (técnico, 6.3) |
| B12 | Pequeños de código | `media.py:70-74` y otros | baja | **En parte** `7c223eb4`: el 500 de `/thumbs`. Quedan cuatro (técnico, 6.4) |
| B13 | Las pruebas de un correo no caducan nunca | `proofs.py:37` | baja (diseño) | Sigue · dueño 15 |
| B14 | El PayPal simulado vive en la memoria de cada proceso | `paypal.py:79` | baja (nota) | Sigue · dueño 16 (sólo saberlo) |

## 3 · Las correcciones, una por una

Para cada una:

- **Prueba:** la que falla sin el cambio, y cómo falla.
- **En vivo:** lo que se repitió contra la tienda de 5105, que se recarga sola con el árbol de trabajo. Las salidas están
  en `resultados/c01_antes.json`, `c02_antes_A1.json` y `c03_despues.json`, y los guiones en `scripts/c01_antes.py`,
  `c02_antes_A1.py` y `c03_despues.py`.

Lo que no se puede provocar en la tienda en marcha (un PayPal de verdad, una IPv6, otro catálogo a medio pagar) se
valida sólo con su prueba, y lo dice.

### 3.1 · A3 · Las vistas previas, cortadas al final del primer árbol · `d348f711`

**Antes:** el corte se hacía 50 líneas después del primer árbol. Con árboles pequeños cabían dos o tres:

- ADBE 1S00 (69 US$) enseñaba su bosque entero, los 3 árboles;
- PYPL 1MAD, su único árbol;
- otras seis de pago, 2 o 3 árboles.

**El cambio:**

- El corte acaba donde acaba la función del primer árbol (la primera línea que no está en blanco ni sangrada), o a las
  50 líneas si el árbol es más largo.
- Una vista previa cortada antes se vuelve a cortar con la misma regla.
- Las 94 se recortaron desde las del repo (cambian 85), no desde el paquete del generador, que trae tuisku.eu.
- «Cómo decide» sólo pintaba el primer árbol: sigue igual.

**Prueba:** `tests/test_site.py::test_a_public_preview_holds_one_tree_at_most`. Sin el cambio falla en la primera vista
previa con más de un árbol, y el corte viejo deja 3 árboles de un bosque de 3 (`corr_A3_sin_cambio.txt`).

**En vivo:**

- Antes, 8 vistas previas públicas con más de un árbol.
- Después, ninguna: ADBE 1S00 trae 1 árbol, y su «Cómo decide» se pinta sin errores.

![Antes: `GET` de la vista previa de ADBE 1S00, sin sesión: tres `decision_tree_`](capturas/c01_01_A3_vista_previa_ADBE_1S00_tres_arboles.png){width=80%}

![Después: la misma, con un árbol](capturas/c03_01_A3_vista_previa_ADBE_1S00_un_arbol.png){width=80%}

![Después: «Cómo decide» de ADBE 1S00 sigue pintando su primer árbol](capturas/c03_02_A3_como_decide_ADBE_1S00.png){width=80%}

### 3.2 · A1 y A2 · Un cobro sin confirmar se pregunta a PayPal, y `PENDING` espera · `c229e8de`

**Antes:**

- **A1:** PayPal cobraba y la respuesta no llegaba (un tiempo agotado, un reinicio, recargar «Gracias» a mitad). Cada
  intento siguiente recibía 422 `ORDER_ALREADY_CAPTURED` y la página decía «No se te ha cobrado nada». El pedido se
  quedaba sin pagar para siempre, y quien compraba sin cuenta podía pagar otra vez.
- **A2:** un cobro `PENDING` (PayPal lo revisa) se apuntaba como `FAILED` para siempre, con el mismo texto.

**El cambio:**

- Si el cobro falla, se pregunta a PayPal por el pedido (`GET /v2/checkout/orders/{id}`) antes de decir nada. Si cobró,
  el pedido queda pagado, con sus enlaces y su recibo.
- El cobro lleva `PayPal-Request-Id`, y un error de red es un `PayPalError` (antes, un 500 sin más).
- `PENDING` deja el pedido en `PENDING`, con 402 `errPaymentPending`, y la visita siguiente lo cobra cuando PayPal lo
  completa.
- Si PayPal no contesta, 502 `errPayPalCapture`: el texto pide recargar en unos minutos y **no volver a pagar**.
- La página se queda en `/thanks?token=…`, con la tienda debajo, para que recargar vuelva a preguntar. Los dos textos
  nuevos están en los 8 idiomas.

**Prueba:** cuatro en `tests/test_orders.py`:

- `…never_arrives_is_paid_from_what_paypal_says`;
- `…unreachable_the_order_waits_for_a_reload`;
- `…pending_capture_waits_and_is_paid_once_paypal_completes_it`;
- `test_paypal_rest_capture_with_a_lost_answer_asks_for_the_order`.

Las cuatro fallan sin el cambio (`corr_A1A2_sin_cambio.txt`).

**En vivo:** se creó un pedido y, tras una recarga del servidor, el PayPal simulado lo había olvidado. Es lo más
parecido a «PayPal no contesta» que permite el modo `fake`.

- Antes: 502 `errPayPal`, «No se te ha cobrado nada», y vuelta a la tienda sin el pedido.
- Después: 502 `errPayPalCapture`, «No lo pagues otra vez: recarga esta página…», y la dirección sigue en
  `/thanks?token=…`.

`PENDING` y «cobrado sin respuesta» no se pueden provocar con el PayPal simulado, así que sólo los cubre su prueba. En
`sandbox` haría falta repetirlo («Para el dueño» 5).

![Antes: «No se te ha cobrado nada», ya en la tienda](capturas/c02_01_A1_gracias_dice_no_se_te_ha_cobrado_nada.png){width=80%}

![Después: pide recargar y no pagar otra vez; la dirección guarda el pedido](capturas/c03_04_A1_gracias_pide_recargar_y_no_volver_a_pagar.png){width=80%}

### 3.3 · M4 · Un `HEAD` mira sin gastar · `cfb0d63e`

**Antes:** Flask contesta un `HEAD` con la vista del `GET`, que gasta una descarga. Así piden los escáneres de correo y
las vistas previas de los chats.

**El cambio:** un `HEAD` a `/api/download/<token>` o `/api/download/all` comprueba el enlace como el `GET` (los mismos
404, 410 o 429) y no gasta nada.

**Prueba:** `tests/test_orders.py::test_a_head_request_spends_no_download`. Sin el cambio da 429 al tercer `HEAD`, con un
límite de 2 (`corr_M4_sin_cambio.txt`).

**En vivo:** tras 3 `HEAD`, quedaban 7 descargas antes del cambio y quedan 10 después.

### 3.4 · B4 · Quién pagó, sólo para quien ve los enlaces · `b31031c4`

**Antes:** `POST /api/orders/<id>/capture` desde otro navegador, con sólo el id del pedido, devolvía `"payer":
"b•••@example.com"`: el dominio entero del correo de quien compró.

**El cambio:** quien no puede ver los enlaces recibe `"payer": ""`.

**Prueba:** `tests/test_orders.py::test_the_receipt_links_go_only_to_the_buyers_browser`, con lo nuevo. Sin el cambio
falla por `payer` (`corr_B4_sin_cambio.txt`).

**En vivo:** otro navegador recibía `b•••@example.com` y ahora recibe `""`. El navegador que compró sigue viendo
`b•••@example.com`.

### 3.5 · M10 · La miniatura, con la versión de su gráfico · `39567bff`

**Antes:** `/thumbs/<raíz>.webp` se guardaba un año como inmutable, con la misma dirección aunque el gráfico cambiara.

**El cambio:** la API da `/thumbs/<raíz>.webp?v=<fecha del gráfico, en hexadecimal>`. Cambia cuando `publish.py`
reescribe el gráfico, y no cuando trae el mismo.

**Prueba:** `tests/test_media.py::test_a_new_chart_gets_a_new_thumbnail_address`, y la de `tests/test_search.py`. Las dos
fallan sin el cambio (`corr_M10_sin_cambio.txt`).

**En vivo:**

- Antes: `/thumbs/PYPL_1Day_1MAC_2a2425c6_profit.webp`.
- Después: `/thumbs/PYPL_1Day_1MAC_2a2425c6_profit.webp?v=6af8b1e6`, con el mismo `immutable`.

### 3.6 · M7 y M6 · Dos límites: códigos probados por IP, correos de prueba por dirección · `83deddef`

**Antes:**

- **M7:** 300 códigos probados en 1,1 s, todos contestados, sin límite.
- **M6:** «Confirma tu correo» a la misma dirección ajena cada 61 s, desde cualquier cuenta.

**El cambio:**

- **Códigos:** una IP que ya probó 20 códigos que no valen en una hora recibe 429 con cualquier código, también uno que
  vale. Vale para el presupuesto y para el pedido. El presupuesto sin código sigue, y un código que vale no gasta.
- **Correos de prueba:** como mucho 5 al día a una misma dirección, de cualquier cuenta, con la respuesta de siempre.

Los dos límites viven en memoria, por proceso, como los de antes (6.2).

**Prueba:** en `tests/test_security.py`, `test_discount_codes_cannot_be_guessed` y
`test_proof_emails_to_one_address_are_limited_per_day`. Sin el cambio (`corr_M7_sin_cambio_rutas.txt`):

- el código bueno sigue valiendo tras 20 malos (200);
- a la misma dirección salen 8 correos, no 5.

**En vivo:**

- **M7:** antes, 300 de 300 con 200. Después, 20 con 200 y 280 con 429 `errTooMany`, y el presupuesto sin código, 200.
- **M6:** no se repitió en vivo, porque pide varias cuentas y esperar entre correos. Lo cubre su prueba.

### 3.7 · B7 · Los ajustes de dinero que no tienen sentido no arrancan · `b49a17b9`

**Antes:** `DISCOUNT_CODES=spring20=20` arrancaba y daba el tope del 70 %. Además, `MAX_DISCOUNT` de 1 o más lo
regalaba todo, y un código negativo subía el precio.

**El cambio:** como con `PAYPAL_MODE`, no arranca (`ValueError`) si:

- un código está fuera de (0, 1);
- un precio fijo es 0 o menos;
- `MAX_DISCOUNT` está fuera de [0, 1).

**Prueba:** `tests/test_security.py::test_money_settings_that_make_no_sense_do_not_start`, con seis casos. Sin el cambio
fallan los seis (`corr_B7_sin_cambio.txt`).

**En vivo:** no se repitió, porque pide arrancar otra tienda con otro `.env`. Lo cubre su prueba.

### 3.8 · B1 y B2 · La página aguanta un enlace mal formado y un código guardado que no vale · `f4282154`

**Antes:**

- **B1:** `/#s=%E0%A4` dejaba la página en blanco, con «URI malformed» en la consola.
- **B2:** un código de 70 caracteres guardado en el navegador daba «Algo de esta petición no es válido» en cada carga, y
  el carrito enseñaba «Pagas 0,00 US$».

**El cambio:**

- **B1:** el id mal escrito va tal cual, y la página dice «No encontramos esa estrategia.».
- **B2:** un código guardado que no es un texto de hasta 64 caracteres se olvida. Las casillas del código de Lite y Pro
  llevan `maxlength="64"`, como ya llevaban las del buscador.

**Prueba:** `tests/test_page_inputs.py`, dos pruebas nuevas en un Chromium de verdad (el kit del núcleo). Las dos fallan
con el JS de antes (`corr_B1B2_sin_cambio.txt`).

**En vivo:**

- **B1:** antes, la página en blanco. Después, el aviso y la tienda.
- **B2:** antes, el aviso y 0,00 US$. Después, ningún aviso y «Pagas 69,00 US$».

![B1 antes: la barra y nada más](capturas/c01_03_B1_hash_mal_formado.png){width=80%}

![B1 después: «No encontramos esa estrategia.» y la tienda](capturas/c03_05_B1_hash_mal_formado.png){width=80%}

![B2 antes: el aviso y «Pagas 0,00 US$»](capturas/c01_04_B2_codigo_largo_atascado.png){width=80%}

![B2 después: sin aviso, «Pagas 69,00 US$»](capturas/c03_06_B2_codigo_largo.png){width=80%}

### 3.9 · B6 · Lo que salió del catálogo mientras se pagaba no se cobra · `3967436c`

**Antes:** si se publicaba un catálogo sin una estrategia mientras alguien pagaba en PayPal, se cobraba el total y no
había enlace para ella.

**El cambio:** un pedido `CREATED` con una estrategia que ya no está se rechaza antes de cobrar (409
`errStrategyGone`). No se cobra nada: lo aprobado caduca en PayPal.

**Prueba:** `tests/test_orders.py::test_a_strategy_gone_while_paying_is_not_charged`. Sin el cambio, el cobro da 200
(`corr_B6_sin_cambio.txt`).

**En vivo:** no se repitió, porque pide publicar otro catálogo con la tienda en marcha. Lo cubre su prueba.

### 3.10 · B12a · `/thumbs` da 404, no 500, si su gráfico falta o está roto · `7c223eb4`

**Antes:** tras un `import --prune` con la tienda en marcha, o con un PNG roto, `/thumbs` daba un 500.

**El cambio:** da 404 `errNotFound`.

**Prueba:** `tests/test_media.py::test_a_chart_gone_or_broken_is_a_404`. Sin el cambio, la excepción llega hasta la
prueba (`corr_B12_sin_cambio.txt`).

**En vivo:** no se repitió, porque pide borrar un gráfico del repo con la tienda en marcha.

### 3.11 · B8 · Los límites agrupan una IPv6 por su /64 · `a2f2141d`

**Antes:** cada IPv6 tenía su propio límite, así que bastaba con cambiar los últimos números.

**El cambio:** los límites de pruebas de correo, gratis y códigos cuentan una IPv6 por su /64, como el núcleo. Una IPv4
sigue igual.

**Prueba:** `tests/test_security.py::test_an_ipv6_network_shares_one_limit`. Sin el cambio, la petición 21 del mismo /64
da 200 (`corr_B8_sin_cambio.txt`).

**En vivo:** no se repitió, porque la tienda local sólo recibe 127.0.0.1.

### 3.12 · B5 · `--skip-scripts` sin ningún script deja los niveles publicados · `53d0cb23`

**Antes:** en una máquina sin los scripts de pago, `import --skip-scripts` escribía un `catalogue/levels.json` vacío
encima del publicado.

**El cambio:** lo deja como estaba y lo dice: «catalogue/levels.json se queda como estaba…».

**Prueba:** `tests/test_release.py::test_skip_scripts_without_any_script_keeps_the_published_levels`. Sin el cambio, el
fichero queda en `{}` (`corr_B5_sin_cambio.txt`).

**En vivo:** no se repitió, porque importar escribe en el repo.

### 3.13 · B11b · «Añade X para llegar al N %» no promete lo que el tope no da · `58e36f41`

**Antes:** con un código del 30 % o más, ya en el tope del 70 %, la página seguía ofreciendo el tramo siguiente, que no
quita nada más. Es latente: el único código de hoy es del 20 %.

**El cambio:** si el tramo siguiente no baja el precio, no se ofrece.

**Prueba:** `tests/test_pricing.py::test_no_next_tier_is_offered_once_the_cap_is_reached`. Sin el cambio, ofrece el del
20 % (`corr_B11_sin_cambio.txt`).

**En vivo:** no se repitió, porque no hay ningún código del 30 % en la tienda.

## 4 · Para el dueño (decisiones, con mi recomendación)

1. **Subir el núcleo a 0.35.** La CI ya está en verde con los dos núcleos, sin subirlo. Al subir la etiqueta:
   - leer su CHANGELOG;
   - mirar si la tienda cobra con los pagos del núcleo (Stripe y PayPal, con su webhook), que cubren lo que A1 y A2
     arreglan aquí a mano.

   **Recomiendo** subirlo antes de pasar a `sandbox`, y decidir ahí si se cambia el PayPal propio por el del núcleo.
2. **El catálogo y el dominio (I4, I5, B9).** El paquete de `d_result` lleva tuisku.eu. Además:
   - sus `.pine` de `pine_TW_b` vienen con `\r\n`;
   - `tuisku_strategy_scripts` no tiene `.gitattributes`, así que en Windows sus ficheros no casan con su propio
     `manifest.json`.

   **Recomiendo:**
   - volver a escribir el paquete con el generador de hoy (`SHOP_URL` ya es tuisku.ai);
   - añadir `*.pine text eol=lf` en `tuisku_strategy_scripts`.

   **No importar el paquete de `2d00ddc` tal cual.**
3. **Publicar `catalogue/levels.json` (I6, la E9).** Con él, el visitante ve Comprar, Vender o Esperar en «Cómo decide».
   Ojo: A3 ya no deja ver más que el primer árbol, pero los niveles más el primer árbol siguen diciendo mucho de una de
   un solo árbol.

   **Recomiendo** publicarlo sólo para las de varios árboles, o no publicarlo.
4. **«Novedades · 0» (I7).** **Recomiendo** esconder la pestaña cuando está a 0. Alargar `NEW_DAYS` haría «nuevo» lo
   que no lo es.
5. **PayPal `sandbox` (I8).** Para probarlo, el dueño pone en el `.env`:
   - `PAYPAL_MODE=sandbox`;
   - `PAYPAL_CLIENT_ID` y `PAYPAL_CLIENT_SECRET`, de una app de prueba;
   - `ZLECITOOL_PUBLIC_URL`.

   Con eso se repiten el cobro, la cancelación y, sobre todo, A1 y A2 con PayPal de verdad.
6. **El texto del recibo (I9).** Dice «entra con este correo», pero hay que demostrarlo en «¿Compraste sin cuenta?».

   **Propuesta** (es): «Descarga tus estrategias en Mis estrategias: entra (o crea una cuenta) y confirma este correo en
   «¿Compraste sin cuenta?».» En los 8 idiomas.

   Los textos nuevos de A1 y A2 (`errPayPalCapture`, `errPaymentPending`) también son míos: conviene que alguien los lea.
7. **Un pack que encarece (M1).** **Recomiendo** que, para el tramo, cuente lo que valen sueltas las estrategias del
   pack o del lote. Así el pack nunca encarece, que es lo que dice el propio comentario de `pricing.py`.
8. **Una gratis que pasa a ser de pago (M2).** **Recomiendo:**
   - el enlace de la gratis sirve, hasta que caduca, la versión que se pidió;
   - renovarla sólo mientras sigue siendo gratis;
   - tenerla gratis no impide comprarla.
9. **Lo que necesita diseño (M3, B3).**
   - **M3:** confirmar las novedades con un botón y un `POST`, como ya hace la prueba de un correo en Mis estrategias.
     El `GET` sólo pregunta, y así un escáner de correo no puede confirmar por nadie.
   - **B3:** con el presupuesto caído, el carrito debería decir «sin calcular» en vez de enseñar el total de antes.

   Las dos cambian el marcado de las vistas, que viene del diseño: van con la próxima exportación.
10. **Las gratis del día de otro (M5).** **Recomiendo** contar también por quien pide (la IP o la cuenta), y no listar en
    una cuenta lo pedido para una dirección que no es la suya.
11. **Los latentes de precio (M8, M9).** Hoy no hay ningún código de precio fijo ni ninguna v2. Antes de crearlos:
    - **M8:** que un precio fijo nunca suba el total, y que respete el tope;
    - **M9:** que «Ya es tuya» mire la versión cuando la v2 no está incluida.
12. **Baja de las novedades y plazos (M11).** Es RGPD.

    **Recomiendo:**
    - un enlace de baja en cada correo de novedades;
    - borrar las altas sin confirmar a los 30 días, y las gratis caducadas a los 90.
13. **La guía (I14).** No se editó `docs/`. Lo que habría que cambiar está en INFORME, «Propuestas para la guía».
14. **El cambio de moneda de ejemplo (B10).** **Recomiendo** no enseñar «≈» mientras el cambio sea el de ejemplo, o
    pedirlo al BCE al arrancar si no hay `fx.json`.
15. **Que caduquen las pruebas de un correo (B13).** **Recomiendo** 12 meses.
16. **El PayPal simulado y varios procesos (B14).** No es un fallo: en un servidor de pruebas con gunicorn, usar
    `sandbox`, o un solo proceso con `fake`.

## 5 · Para el núcleo (no se tocó)

- **I11:** los importes del recibo, a la inglesa («110.40 USD»). Ya estaba pedido.
- **I12:** «Sin ZLECITOOL_FACTOR_KEY: aquí no hay app de códigos» en cada comando `flask`.
- **I13:** el kit de pruebas elige un puerto al azar que puede ser uno que Chromium bloquea (`ERR_UNSAFE_PORT`, el
  1720).
- **I15:** `/zt/i18n.json` pesa 656 KB (los 8 idiomas) y se pide en cada página.

## 6 · Lo que queda y es técnico

1. **B9, el fin de línea en Windows, en la tienda:**
   - un `*.pine text eol=lf` en `.gitattributes`;
   - comparar sin el fin de línea en `publish.py:555`;
   - `git -c core.autocrlf=false archive` en `restore-scripts`.

   No se hizo porque en este clon cambiaría el fin de línea de las 94 vistas previas, y aquí no se puede volver a
   sacar el árbol (sin `reset` ni cambiar de rama).
2. **B8, los límites por proceso.** Con gunicorn, cada proceso cuenta lo suyo. El tope de verdad de las gratis (10 al
   día por dirección) está en la base de datos. Llevar los demás a la base de datos (o al núcleo) es un cambio mayor.
3. **B11a, el redondeo por línea.** Con códigos de tres decimales o precios con céntimos, las líneas no suman el total.
   El arreglo es exigir dos decimales en los códigos, que va con B7, o repartir el redondeo.
4. **B12, lo que queda:**
   - el recuento de niveles del import cuenta las 49 horarias que deja fuera;
   - dos «Pedir un enlace nuevo» a la vez dan dos enlaces, porque falta una inserción condicional;
   - «Novedades» usa la fecha local del servidor y la caducidad, la UTC;
   - al cambiar de idioma, una respuesta en el idioma de antes puede llegar tarde y pisar la explicación.

## Qué quedó instalado o en marcha

- **La tienda de 5105** sigue en marcha, como estaba: el mismo proceso, en modo de desarrollo, que se recarga con cada
  cambio del repo. Ahora corre `_ztool_dev` con todo lo de aquí.
  - Los límites nuevos viven en su memoria: las pruebas en vivo de M7 dejaron a 127.0.0.1 sin probar códigos, pero las
    recargas de B5 y B11 los pusieron a cero. Hoy está como recién arrancada.
  - Su base de datos (en la carpeta temporal de la sesión) tiene los pedidos simulados de estas pruebas.
- **Los servidores de 5101 a 5103** y los de las otras herramientas no se tocaron. md_pdf (5102) se usó para el PDF.
- **El entorno con el núcleo 0.35.0** (`venv_core_dev`, en la carpeta temporal de la sesión), para probar como la CI.
  `requirements.txt` sigue en `v0.31.2`.
- **El clon `../zlecitool-core`** sigue en `main`. Sólo se hizo un `git fetch` para leer su `_ztool_dev`.
- **El repo de la tienda,** limpio en `_ztool_dev`, igual que `origin/_ztool_dev`.

## Cómo repetirlo

1. Desde `tuisku_strategy_store`, la suite con el núcleo fijado y, aparte, con el de la CI:

   ```
   git switch _ztool_dev && git pull
   .venv/Scripts/python -m pytest -q
   <venv con zlecitool-core de _ztool_dev>/Scripts/python -m pytest -q
   ```

2. Una prueba sin su cambio, en una copia del repo (el repo no se toca):

   ```
   bash scripts/sin_cambio.sh resultados/x.txt edgefolio/orders.py -- tests/test_orders.py -k pending
   ```

3. Lo de en vivo, con la tienda en 5105:

   ```
   python scripts/c03_despues.py A3 M4 B4 M10 M7 B1 B2
   ```

   A1 necesita antes `A1pedido` y una recarga del servidor.
4. La CI:

   ```
   gh run list --branch _ztool_dev
   ```
