---
lang: es
---

# Guion de la prueba · Edgefolio · 2026-11-14

Escrito **antes de probar**, a partir de lo que dice el repo `tuisku_strategy_store` en `_ztool_dev`
(`03d7be12`, tras `git switch _ztool_dev` y `git pull`): `CLAUDE.md`, `README.md`, `docs/FLUJO_USUARIO.md`
(pantallas 1–9, teclado), `docs/PANTALLAS.md` y `docs/design/FLUJO_USUARIO.md` (el flujo del diseño del 6 oct).
Y del código cuando la guía no lo dice: `edgefolio/routes.py`, `paypal.py`, `cli.py`, `release.py`.

- **Herramienta:** Edgefolio (`edgefolio`), pública, en **http://localhost:5105** (no `127.0.0.1`: la
  cookie de la cuenta es de `localhost`).
- **Núcleo:** `zlecitool-core` **v0.31.2**, instalado por pip desde su etiqueta (no el clon de al lado).
- **Pago:** `PAYPAL_MODE=fake` (el de `.env.example`): «Pagar» va directo a Gracias como si PayPal
  hubiera aprobado. No hay claves de PayPal ni de Stripe, y no se meten datos de pago en ningún sitio.
- **Correo:** sin SMTP, el núcleo deja cada correo en `<datos>/mail/*.eml`; de ahí se leen los enlaces.
- **Datos:** una carpeta propia en la temporal de la sesión; cuentas inventadas `@pruebas.test`.
- **Capturas:** Playwright con Chromium, en español, a 1280×860 (escritorio) y 390×844 táctil (móvil).

Marcas del informe: ✅ hace lo que dice la guía · ❌ no · 🟡 a medias, distinto de la guía o por confirmar.

En **cursiva**, lo que la guía no cuenta y este guion añade.

---

## 0 · Preparación

| # | Paso | Se espera |
|---|---|---|
| 0.1 | `git switch _ztool_dev`, `git pull` | La herramienta Flask (en `main` está la web estática vieja) |
| 0.2 | venv `py -3.12`; `requirements.txt` (núcleo v0.31.2 por git) + `pytest`, `pandas`, `playwright`, sin `-e ../zlecitool-core` | `pip show zlecitool-core` → 0.31.2 |
| 0.3 | `.env` desde `.env.example` con clave de 48, datos en carpeta temporal, `ZLECITOOL_PUBLIC_URL=http://localhost:5105` | Arranca con `python app.py` en 5105 |
| 0.4 | `pytest` en el clon limpio | En verde (las de navegador corren con el Chromium de Playwright) |

## 1 · El catálogo: importar el paquete del generador

`..\tuisku_strategy_generator\d_result\` **sólo se lee**. Lo que hay: `package/` (143 filas, ejecución
`2d00ddc`, 2026-10-18), `pine_TW_b/` (150 scripts), `pine_TW/`, `mosaico/`…

| # | Paso | Se espera |
|---|---|---|
| 1.1 | *Antes de importar:* la tienda arranca con el catálogo del repo (94) y sin scripts de pago | Todo se ve; una descarga o una gratis contesta `errFileMissing` |
| 1.2 | *`import PAQUETE --scripts ..\tuisku_strategy_scripts\strategies`* (los scripts «del producto», reescritos a tuisku.ai el 25 oct) | *Se rechaza sin escribir nada: su sha256 ya no es el del manifiesto (lo dice su README)* |
| 1.3 | `import PAQUETE --scripts d_result\pine_TW_b` (lo que dice `CLAUDE.md`) | Comprueba todo; publica 94 (49 horarias de acciones fuera, con su porqué); copia 94 scripts a `STRATEGIES_DIR`; escribe `catalogue/levels.json`; recuerda reiniciar |
| 1.4 | *`git status` del repo después* | *Misma ejecución que lo publicado: `catalogue.csv` y `static/assets` sin cambios; `levels.json` nuevo (no se sube: es decisión del dueño)* |
| 1.5 | *Volver a importar lo mismo* | *Idempotente: no cambia nada* |
| 1.6 | *`STRATEGIES_DIR` → `..\tuisku_strategy_scripts\strategies` (como dice el README de ese repo)* | *La tienda entrega esos ficheros, byte a byte* |
| 1.7 | `mosaico/` y `pine_TW/` | La tienda no los usa (README: «Lo que no pasa») |

## 2 · Al llegar y la barra (escritorio)

| # | Paso | Se espera |
|---|---|---|
| 2.1 | `/` por primera vez | Recorrido de bienvenida, «Paso 1 de 3», seis logos (MSFT, NVDA, AMZN, ADBE, BTC, SOL) |
| 2.2 | Continuar → paso 2 → Atrás → → (flecha) → Empezar | Pasos 1–3; se cierra y no vuelve al recargar |
| 2.3 | Esc con el recorrido abierto; clic en el fondo | Esc cierra; el fondo no |
| 2.4 | Barra sin sesión | «Edgefolio · Estrategias de TradingView», Lite \| Pro, Mis estrategias, Ver tutorial, Conectar TradingView, EUR, «ES Español», Entrar |
| 2.5 | Conectar TradingView | Abre tradingview.com en otra pestaña; pasa a «TradingView ● Conectado»; se recuerda |
| 2.6 | Moneda EUR → USD → EUR | Precios «≈ 67 €» ↔ «73 US$»; no se guarda al recargar |
| 2.7 | Título de la pestaña y pie | «Edgefolio · Estrategias de TradingView»; Privacidad, Cookies, Condiciones, Aviso legal, Contacto; sin anuncios |
| 2.8 | *Las páginas legales y Contacto del pie* | *Abren las del núcleo* |

## 3 · Lite: la lista, los packs y las tarjetas

| # | Paso | Se espera |
|---|---|---|
| 3.1 | La cinta | 12 de pago en orden `hot`; se desliza de lado, no se pulsa |
| 3.2 | Pestañas: Destacadas, Tasa de acierto, Acciones, Cripto, Novedades · N, Gratis | *Hoy, 14 nov, «Novedades · 0»: la guía dice que el catálogo del 13 oct salía en Novedades «hasta el 12 nov 2026»* |
| 3.3 | Contador «Mostrando 24 de 94» y Ver más | 48 de 94…; Ver más desaparece al final |
| 3.4 | Buscador: «eth», «NVDA», «  snow  », «1BOL» | «eth» → las 26 cripto; sin distinguir mayúsculas ni espacios |
| 3.5 | Buscador dentro de la pestaña Cripto, cambiar a Acciones | Lo escrito se queda |
| 3.6 | Aviso de sobreajuste | «Estas 94 estrategias se eligieron entre 1531 probadas…» |
| 3.7 | Packs: Top 5, Inicio en cripto, Pareja Amazon | Precio, tachado, «Ahorra un N %», iconos |
| 3.8 | «?» de una cifra; nota A–D al pasar el ratón | Burbuja con su ×; explicación con los cortes 100/50/25 |
| 3.9 | ♡ sin sesión | Se guarda en el navegador |
| 3.10 | Comparar 1, 2, 3 y una 4.ª | La 4.ª no entra; píldora «Comparar · 3»; tabla con lo mejor en verde |
| 3.11 | Arma tu pack: abrir, buscar «USDT», elegir 5, una 6.ª | «N / 5»; la 6.ª no se marca; «Hecho» |

## 4 · Pro: filtros, deslizadores, orden y vistas

| # | Paso | Se espera |
|---|---|---|
| 4.1 | Lite \| Pro → Pro | Panel, «94 estrategias mostradas», escalera del carrito |
| 4.2 | Orden: Beneficio neto, Tasa de acierto, Precio, Operaciones cerradas | De mayor a menor |
| 4.3 | *Deslizador Beneficio neto ($): arrastrar el asa izquierda con el ratón* | *El recuento baja; la etiqueta en negrita con su valor* |
| 4.4 | Casillas mín./máx.: «70,5 $», «abc», mínimo > máximo | 71; «abc» vuelve al anterior; el mínimo se queda en el máximo |
| 4.5 | Tasa de acierto ≥ 60 y Símbolo ADAUSDT + AVAXUSDT | 4 estrategias (como la captura de la guía) |
| 4.6 | Los rangos plegables: abrir uno pliega el anterior | Uno abierto cada vez |
| 4.7 | Desplegable: «Quitar todo» | «Ninguna estrategia coincide», «0–0 de 0» |
| 4.8 | Etiquetas de filtros con su ×; Borrar filtros; Restablecer filtros | Quitan uno / todo |
| 4.9 | Solo GRATIS | Las 10 gratis |
| 4.10 | Vistas Filas / Tarjetas / Tabla; recargar | La vista se recuerda; los filtros no |
| 4.11 | Tabla: cabeceras que ordenan, paginador, desplegar una fila | Dos gráficos, el indicador, Abrir en TradingView, Ficha técnica, Cómo decide |
| 4.12 | Filtros, ficha, Atrás | Los filtros siguen |

## 5 · La ficha de una estrategia (`/s/<id>`)

| # | Paso | Se espera |
|---|---|---|
| 5.1 | Desde una tarjeta (SNOW 1BOL) | Cabecera, «En TradingView, pon el gráfico en la temporalidad 1D.», backtest, versiones, gráficos, 14 resultados, indicador, vista previa cortada, 4 formatos |
| 5.2 | Título de la pestaña | «Snowflake · SNOW · 1BOL · 1Day · Edgefolio» |
| 5.3 | Abrir en TradingView | `tradingview.com/symbols/NYSE-SNOW/` en otra pestaña |
| 5.4 | Una gratis (PYPL 1MAC) | «Gratis», «Descargar»; textos de gratis, no de compra |
| 5.5 | *Una de cripto de 1Hour* | *«…temporalidad 1h»; `BINANCE:…`* |
| 5.6 | ♡ Favoritas y Abrir en otra pestaña | — |
| 5.7 | *Recargar la ficha, Atrás y Adelante* | *Se queda en la ficha* |

## 6 · Cómo decide (`/s/<id>/tree`)

| # | Paso | Se espera |
|---|---|---|
| 6.1 | Pestaña Cómo decide, visitante, **sin** `levels.json` | Cada resultado con su «Puntuación ±x,xx», sin Comprar/Vender/Esperar; «La estrategia tiene un solo árbol…» |
| 6.2 | *Lo mismo **con** `levels.json` (tras importar)* | *Comprar, Vender o Esperar, con su color; la leyenda ya no es «Puntuación»* |
| 6.3 | Árbol \| Bloques; Visitante \| Propietario | Propietario sin sesión: «Entrar» y «Comprar para desbloquear» |
| 6.4 | Deslizadores de los indicadores; No \| Sí | El camino cambia; «Resultado del árbol» sigue |
| 6.5 | Ejemplos «Puntuación más alta» / «más baja» | Ponen los valores de los extremos |
| 6.6 | Ver todas las reglas en frases | Agrupadas, de la más alta a la más baja |
| 6.7 | Comprar para desbloquear | Añade al carrito; «Añadida al carrito» |
| 6.8 | *Una de 5 árboles, como propietario (tras comprarla)* | *«Árbol 1 del bosque» pasa a un botón por árbol; «Vista de propietario…», «Descargar .pine»* |

## 7 · El carrito y el pago (simulado)

| # | Paso | Se espera |
|---|---|---|
| 7.1 | Comprar 1, 2, 3 en Lite | Carrito flotante «Carrito · N», presupuesto del servidor |
| 7.2 | ¿Tienes un código? «demo20»; « DEMO20 »; «nada99» | «Código de descuento aplicado»; el malo en rojo, sigue escrito |
| 7.3 | Escalera en Pro: «Añade X más para llegar al 15 %» | Con el carrito vacío, 160,01 US$ |
| 7.4 | Un pack + sus estrategias sueltas | Las sueltas salen; «✓ En el carrito» |
| 7.5 | Moneda EUR | «≈ … €» y «Pagas X US$ con PayPal» |
| 7.6 | Fila de confianza | «PayPal: nunca vemos tu tarjeta», «Enlaces: 7 días, 10 descargas», «Factura por correo», sales@tuisku.ai |
| 7.7 | **Sin cuenta:** Pagar | (fake) directo a `/thanks?token=FAKE-…`; carrito vacío; código se queda |
| 7.8 | Vaciar carrito (Pro) | Fuera estrategias y packs; el código se queda |
| 7.9 | **Con cuenta:** registrarse, comprar 2 | Gracias con enlaces; tarjetas «Ya es tuya · Descargar», sin precio |
| 7.10 | *Con cuenta, meter en el carrito lo que ya es suyo (otra pestaña / API)* | *«Carrito actualizado»: lo quita* |
| 7.11 | *Recargar Gracias* | *No cobra otra vez* |
| 7.12 | *El recibo por correo* | *Un `.eml` en `<datos>/mail/`, «47.45 USD» a la inglesa (pedido al núcleo)* |

## 8 · Gracias y lo que recibe quien compra

| # | Paso | Se espera |
|---|---|---|
| 8.1 | Tutorial de instalación al llegar | 5 pasos; Esc/×/Listo; no vuelve; «Ver el tutorial» lo reabre |
| 8.2 | .pine de una fila | *Un `.pine` igual byte a byte al de `tuisku_strategy_scripts/strategies` (o al de `pine_TW_b`, según de dónde se importó)* |
| 8.3 | .zip | *.pine + .md (reglas en palabras) + .py (beta) + .js (beta)* |
| 8.4 | Descargar todo | Un zip con los `.pine` del pedido |
| 8.5 | *El mismo enlace 10 veces y la 11.ª* | *La 11.ª, `errDownloadLimit` en un aviso* |
| 8.6 | Gracias en otro navegador | «Tus enlaces están en Mis estrategias», «Entrar para descargar», sin tutorial |
| 8.7 | *¿Qué hay dentro del `.pine`?* | *Cabecera, «Expiry date» (13 jun 2027), dominio (tuisku.ai o tuisku.eu), bosque entero* |

## 9 · Una gratis por correo

| # | Paso | Se espera |
|---|---|---|
| 9.1 | Descargar en una gratis | Diálogo, cursor en el correo, casilla de novedades sin marcar |
| 9.2 | Correo vacío; «hola@» | Bajo el campo, con borde rojo |
| 9.3 | Correo bueno + novedades | «Hecho. Mira tu correo: el enlace vale 7 días.» |
| 9.4 | El `.eml`: enlace .pine, .zip y Mis estrategias; el de confirmar novedades | Funcionan; `/?news=confirmed` → «Suscripción confirmada»; otra vez → «ha caducado» |
| 9.5 | Con sesión, una gratis | En Mis estrategias en seguida; «Ya es tuya» |

## 10 · Mis estrategias, la prueba de un correo y las favoritas

| # | Paso | Se espera |
|---|---|---|
| 10.1 | Mis estrategias sin sesión | `/login?next=/mine`: contraseña, enlace por correo, llave de acceso, Regístrate |
| 10.2 | Registrarse desde ahí | Llega a `/mine` |
| 10.3 | ¿Compraste sin cuenta? con el correo de un pedido sin cuenta (el de PayPal falso: `buyer@example.com`) | `proofSent`; correo con `/mine?proof=…` |
| 10.4 | Abrir el enlace; «Sí, … es mío» | Lo comprado sin cuenta sale en la lista |
| 10.5 | El enlace otra vez | `errProofExpired` en nota naranja |
| 10.6 | *Entrar con un enlace por correo (núcleo 0.26)* | *Correo con enlace y código de 8 cifras; vuelve a `/mine`* |
| 10.7 | Favoritas: las del navegador pasan a la cuenta; alertas Versión nueva, Bajada de precio, En un pack | Se guardan; ♥ quita |
| 10.8 | Pedir un enlace nuevo (tras gastarlo) | Otros 7 días y 10 descargas |
| 10.9 | Añádela a TradingView; Salir | Tutorial; sesión cerrada, a la tienda |

## 11 · Mis datos (núcleo 0.30)

| # | Paso | Se espera |
|---|---|---|
| 11.1 | Cuenta → Mi cuenta → Mis datos (`/cuenta/datos`) | Descargar mis datos, Borrar mi cuenta |
| 11.2 | Descargar mis datos | Zip con `edgefolio/`: pedidos, enlaces, gratis, favoritas, pruebas; sin tokens ni hashes |
| 11.3 | Borrar mi cuenta | *Se cierra la sesión; los pedidos se quedan sin correo (se ve en la base de datos); favoritas y gratis, fuera* |
| 11.4 | *Entrar otra vez con la cuenta borrada* | *No entra* |

## 12 · Idioma

| # | Paso | Se espera |
|---|---|---|
| 12.1 | ES → EN sin recargar | Textos, moneda USD (chip desactivado), título |
| 12.2 | Árabe | De derecha a izquierda, SAR, cifras latinas |
| 12.3 | *Chino e hindi: ficha y árbol* | *Explicación del indicador en su idioma* |
| 12.4 | Recargar | Se recuerda (`zt_lang`) |

## 13 · Móvil (390×844, táctil)

| # | Paso | Se espera |
|---|---|---|
| 13.1 | Lite | Barra del núcleo en 4 filas, fija; barra de abajo Tienda/Buscar/Carrito/Mías; una columna |
| 13.2 | Recorrido con el dedo (deslizar) | Cambia de paso |
| 13.3 | Carrito flotante sobre la barra de abajo; Comparar dentro | — |
| 13.4 | Pro; «Buscar» de la barra de abajo | El buscador bajo la barra fija |
| 13.5 | Ficha y Cómo decide; tocar una caja | Explicación que se queda abierta |
| 13.6 | Gratis en el móvil, y tumbado (844×390) | «Enviarme el enlace» se alcanza |
| 13.7 | Comprar, Gracias, Mías | Barra de abajo en todas; «Mías» en azul |
| 13.8 | *Ninguna página se desplaza de lado (también en árabe)* | *`scrollWidth` = 390* |

## 14 · Lo que debe fallar

| # | Paso | Se espera |
|---|---|---|
| 14.1 | Filtros que no dan nada (Pro: aciertos ≥ 99 % y precio ≤ 1; Lite: buscar «zzzz») | «Ninguna estrategia coincide», «Mostrando 0 de 0» |
| 14.2 | `/s/NOEXISTE` | 302 a la tienda, sin aviso |
| 14.3 | `/#s=NOEXISTE` | La tienda y «No encontramos esa estrategia.» |
| 14.4 | `/s/<id>/` con la barra final; `/mine/` | «Esta página no existe.» del núcleo |
| 14.5 | Una URL inventada (`/precios`, `/admin.php`) | 404 del núcleo |
| 14.6 | Carrito vacío: Pagar (Pro) | No hace nada |
| 14.7 | Pago cancelado: `/?checkout=cancel` | La tienda, carrito y código intactos, sin aviso |
| 14.8 | `/thanks` sin token; `/thanks?token=FAKE-NOEXISTE` | A la tienda; «No encontramos ese pedido.» |
| 14.9 | Sesión caducada: cerrar sesión en otra pestaña y tocar ♥ / una alerta en Mis estrategias | `errLoginRequired`: «Tu sesión ha caducado…»; la página no se mueve |
| 14.10 | Enlace de descarga inventado `/api/download/xyz` | A la tienda con `errLinkNotFound` |
| 14.11 | *API a mano: `POST /api/quote` sin CSRF, con un id que no existe, con un pack de 4* | *Rechazos con clave (`errAlgo`), nunca un 500* |
| 14.12 | *Buscar con 150 caracteres* | *La casilla corta en 100* |
| 14.13 | Contraseña mala al entrar | El texto del núcleo |

## 15 · Las pruebas del repo y la CI

| # | Paso | Se espera |
|---|---|---|
| 15.1 | `pytest` en este Windows | En verde |
| 15.2 | `gh run list` de `_ztool_dev` | La última, en verde |
| 15.3 | `tools/screenshots.py` (el recorrido propio del repo) | Para en el primer fallo; si pasa, sus capturas |
