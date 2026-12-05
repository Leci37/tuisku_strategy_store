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
   sólo había `\r\n`) y dos pruebas que suponían Linux. `pytest` aquí pasa de 7 fallos a 0.
6. ❌ **La CI de `_ztool_dev` está en rojo, y no por estos commits** (§15.4): prueba contra el núcleo de `_ztool_dev`,
   que ya es la 0.35, y la tienda no arranca con él (una clave de textos repetida) y tiene dos cosas más que adaptar.
   Es subir el núcleo: decisión del dueño («Pendiente», 0, con el arreglo de la clave ya preparado).

## Resumen por sección

| Sección | Pasos | ✅ | 🟡 | ❌ |
|---|---:|---:|---:|---:|
| 1 · Antes de importar el catálogo | 1 | 1 | 0 | 0 |
| 1 · Importar el catálogo del generador | 5 | 3 | 1 | 1 |
| 2 · Al llegar y la barra | 10 | 10 | 0 | 0 |
| 3 · Lite: la lista, los packs y las tarjetas | 13 | 12 | 1 | 0 |
| 4 · Pro: filtros, deslizadores, orden y vistas | 14 | 14 | 0 | 0 |
| 5 · La ficha de una estrategia | 11 | 11 | 0 | 0 |
| 6 · Cómo decide, antes de importar (sin niveles) | 8 | 8 | 0 | 0 |
| 6b · Cómo decide, después de importar (con niveles) | 2 | 2 | 0 | 0 |
| 7–8 · Carrito, pago simulado y lo que recibe quien compra (sin cuenta) | 21 | 21 | 0 | 0 |
| 9 · Una gratis por correo | 8 | 8 | 0 | 0 |
| 10 · Cuenta, Mis estrategias y «¿Compraste sin cuenta?» | 20 | 20 | 0 | 0 |
| 11 · Mis datos: descargar y borrar la cuenta | 6 | 6 | 0 | 0 |
| 12 · Idioma | 7 | 7 | 0 | 0 |
| 13 · Móvil (390×844, táctil) | 13 | 13 | 0 | 0 |
| 14 · Lo que debe fallar | 9 | 9 | 0 | 0 |
| 15 · Las pruebas del repo, su recorrido y la CI | 4 | 2 | 0 | 2 |
| **Total** | **152** | **147** | **2** | **3** |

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

## 1 · Antes de importar el catálogo

La tienda arranca con el catálogo publicado en el repo (94 estrategias) y sin ningún script de pago en su carpeta
privada (`STRATEGIES_DIR`).

### 1.1 Antes de importar: pedir una gratis sin el script en el servidor — ✅

- **Qué se hace:** Con STRATEGIES_DIR vacía, en la ficha de PYPL 1MAC: «Descargar», un correo inventado, «Enviarme el enlace»
- **Qué sale:** aviso: «No se pudo hacer El fichero de esta estrategia no está disponible ahora. Escríbenos y te lo mandamos. »
- **Nota:** Lo que dice la guía (errFileMissing). Sin scripts, todo lo demás de la tienda funciona.

![1.1 Antes de importar: pedir una gratis sin el script en el servidor](capturas/e01_01_gratis_sin_script.png){width=80%}

## 1 · Importar el catálogo del generador

`flask --app app edgefolio import`, con el paquete de `..\tuisku_strategy_generator\d_result\package` (143 filas de
la ejecución `2d00ddc`, 18 oct 2026) y los scripts de pago. **`d_result` sólo se leyó**: su huella es la misma antes y
después. Lo que había: `package/`, `pine_TW_b/` (150 scripts), `pine_TW/`, `pine_TW_hide/`, `pine_TW_img/`, `icons/`,
`mosaico/`… Importar no pidió nada que faltara.

### 1.2 Importar con los scripts de `tuisku_strategy_scripts` — 🟡

- **Qué se hace:** `flask --app app edgefolio import …\d_result\package --scripts ..\tuisku_strategy_scripts\strategies`
- **Qué sale:** Rechazado sin escribir nada: los 94 scripts de ese repo tienen otro sha256 que el manifiesto del paquete
- **Nota:** Es lo esperado y lo explica el README de `tuisku_strategy_scripts`: el 25 oct se cambió tuisku.eu por tuisku.ai en tres líneas de cada script, y el manifiesto de la ejecución 2d00ddc ya no coincide. Pero entonces el import de la guía entrega los de antes (con tuisku.eu): ver 1.3 y 8.x.

```
Sin ZLECITOOL_FACTOR_KEY: aquí no hay app de códigos (segundo factor)
Error: no se importa C:\Users\leci\Documents\tuisku\tuisku_strategy_generator\d_result\package:
  - 94 scripts de C:\Users\leci\Documents\tuisku\tuisku_strategy_scripts\strategies no tienen el sha256
    del manifiesto (¿son de otra ejecución del generador?): Q1JXRF8xRGF5XzFTUVV0dWlza3U0MTFjYjYwOA.pine,
    Q1JXRF8xRGF5XzJNTTB0dWlza3VmZDdkMWUxMg.pine, QU1EXzFEYXlfMU0wMHR1aXNrdWM3NTIwY2M3.pine,
    QU1EXzFEYXlfMU1BQ3R1aXNrdTg3NWFjOTQ4.pine, QU1EXzFEYXlfMU1BRHR1aXNrdWFjZTc2YjBi.pine,
    QU1EXzFEYXlfMVdJTHR1aXNrdWFkZTQ0ZWY3.pine, QU1EXzFEYXlfMk1UMHR1aXNrdTYyNWNjZDY4.pine,
    QU1EXzFEYXlfMkJCMHR1aXNrdWViYTllZTIz.pine, QU1EXzFEYXlfMlNWMHR1aXNrdWUwODM3MWJi.pine,
    QU1aTl8xRGF5XzFBRFh0dWlza3UxYzFiZDVkZA.pine y 84 más
```

### 1.3 Importar con los scripts de `d_result\pine_TW_b` (lo que dice CLAUDE.md) — ✅

- **Qué se hace:** `flask --app app edgefolio import …\d_result\package --scripts …\d_result\pine_TW_b`
- **Qué sale:** Importado: 94 publicadas, 49 horarias de acciones fuera, scripts copiados, niveles escritos

```
catalogue\catalogue.csv: 94 strategies (0 repeated rows dropped, 94 files copied into static/assets, 94
    previews cut to their public part)
49 rows left out (TradingView's free plan shows other intraday stock data (only Cboe BZX), so intraday
    stock strategies trade there differently from their backtest): ABNB_1Hour_1MAD_8a16f2cb,
    ADBE_1Hour_1SUP_0c7321ad, ADBE_1Hour_2CM0_8d25faee, ADBE_1Hour_2SV0_6068f0e3,
    AMD_1Hour_1BOL_dc980641, AMD_1Hour_1FIB_fd6c6e62, AMD_1Hour_1TMA_e9a48486, AMD_1Hour_2BT0_4e6eef5d,
    AMD_1Hour_2BV0_07a4aea6, AMD_1Hour_2MV0_a4127c2f and 39 more
64 logos of the package differ from the shop's and were kept (the shop's are taken to be the real ones;
    delete one from static/assets/icons to take the factory's): ABNB.svg, ABNB_big.svg, ADBE.svg,
    ADBE_big.svg, AMD.svg, AMD_big.svg, AMZN.svg, AMZN_big.svg, AVAX+USDT.svg, AVAX+USDT_big.svg and 54
    more
release.json: contract 1, factory run of 2026-10-18T09:17:39Z (2d00ddc27982), chosen among 1531 tried
0 files in static/assets/{charts,previews} are not used by any row
94 estrategias del contrato 1, de la ejecución del generador del 2026-10-18T09:17:39Z (commit
    2d00ddc27982)
49 estrategias intradía de acciones fuera (LIST_INTRADAY_STOCKS=1 las publica): el plan gratis de
    TradingView enseña otros datos intradía de las acciones (sólo Cboe BZX), así que allí operan distinto
    que en su backtest. catalogue/release.json dice cuáles
elegidas entre 1531 estrategias probadas (la tienda lo dice en el aviso de sobreajuste)
94 ficheros copiados a static/assets (94 vistas previas cortadas, 0 sin usar borrados); 94 scripts
    copiados; 168 miniaturas borradas
catalogue/levels.json: 94 de 94 estrategias con los niveles de su script; 49 sin su script: en su árbol,
    el visitante ve la puntuación de cada resultado
64 logos del paquete son distintos de los de la tienda y se han dejado los de la tienda (para tomar el
    del generador, bórralo de static/assets/icons y vuelve a importar): ABNB.svg, ABNB_big.svg, ADBE.svg,
    ADBE_big.svg, AMD.svg, AMD_big.svg, AMZN.svg, AMZN_big.svg, AVAX+USDT.svg, AVAX+USDT_big.svg y 54 más
reinicia la tienda para que sirva este catálogo
Sin ZLECITOOL_FACTOR_KEY: aquí no hay app de códigos (segundo factor)
```

### 1.4 Qué cambió en el repo de la tienda — ❌

- **Qué se hace:** `git status --short` antes y después
- **Qué sale:** Además de `catalogue/levels.json` (nuevo), las 94 vistas previas públicas de `static/assets/previews/` cambian, todas en su primera línea: «created by the team at Tuisku.ai» pasa a «Tuisku.eu». El paquete del generador (ejecución 2d00ddc, 18 oct) es de antes del cambio de dominio del 25 oct, que se hizo a mano en el repo de la tienda y en `tuisku_strategy_scripts`. Los 94 scripts de pago copiados a STRATEGIES_DIR son también los de tuisku.eu: los 143 de `pine_TW_b` y los de `tuisku_strategy_scripts` sólo se diferencian en esas tres líneas (comparados uno a uno).
- **Nota:** Seguir la guía hoy devuelve el dominio viejo (no comprado) a lo público y a lo que se vende. No es un arreglo puntual: o el generador vuelve a escribir el paquete (su próxima ejecución ya pone tuisku.ai), o el import acepta los scripts de `tuisku_strategy_scripts` (ver «Pendiente»). Para seguir probando, las vistas previas se devolvieron a las del repo (`git restore static/assets/previews`) y la tienda sirve los scripts de `tuisku_strategy_scripts` (§8).

```
 M static/assets/previews/… (94 ficheros, 94 insertions(+), 94 deletions(-))
?? catalogue/levels.json

git diff -U0 static/assets/previews, agrupado:
     94 -//Welcome to © Tuisku Trading Strategy, created by the team at Tuisku.ai. …
     94 +//Welcome to © Tuisku Trading Strategy, created by the team at Tuisku.eu. …
```

### 1.5 Importar otra vez lo mismo — ✅

- **Qué se hace:** El mismo comando
- **Qué sale:** git status igual: sí

```
iones (sólo Cboe BZX), así que allí operan distinto que en su backtest. catalogue/release.json dice
    cuáles
elegidas entre 1531 estrategias probadas (la tienda lo dice en el aviso de sobreajuste)
0 ficheros copiados a static/assets (0 vistas previas cortadas, 0 sin usar borrados); 0 scripts copiados;
    0 miniaturas borradas
catalogue/levels.json: 94 de 94 estrategias con los niveles de su script; 49 sin su script: en su árbol,
    el visitante ve la puntuación de cada resultado
64 logos del paquete son distintos de los de la tienda y se han dejado los de la tienda (para tomar el
    del generador, bórralo de static/assets/icons y vuelve a importar): ABNB.svg, ABNB_big.svg, ADBE.svg,
    ADBE_big.svg, AMD.svg, AMD_big.svg, AMZN.svg, AMZN_big.svg, AVAX+USDT.svg, AVAX+USDT_big.svg y 54 más
reinicia la tienda para que sirva este catálogo
Sin ZLECITOOL_FACTOR_KEY: aquí no hay app de códigos (segundo factor)
```

### 1.6 `d_result` sigue igual — ✅

- **Qué se hace:** Huella de `d_result\package` antes y después (sha256 de todos sus ficheros)
- **Qué sale:** f337b05abc84 → f337b05abc84
- **Nota:** La carpeta del generador sólo se leyó. `mosaico/` y `pine_TW/` no los usa la tienda (README: «Lo que no pasa»).

## 2 · Al llegar y la barra

La primera visita a `/` en un navegador nuevo, el recorrido de bienvenida, la barra de la tienda (Lite | Pro,
Mis estrategias, Ver tutorial, TradingView, la moneda) y el pie del núcleo.

### 2.1 Primera visita: recorrido de bienvenida — ✅

- **Qué se hace:** Abrir http://localhost:5105/ en un navegador nuevo
- **Qué sale:** × Paso 1 de 3 Elige un mercado Busca una empresa o una cripto, o usa las pestañas: Destacadas, Tasa de acierto, Acciones, Cripto y Gratis. Continuar
- **Nota:** Los seis logos son MSFT, NVDA, AMZN, ADBE, BTC y SOL, como dice la guía.

![2.1 Primera visita: recorrido de bienvenida](capturas/e02_01_tour_paso1.png){width=80%}

### 2.2 Recorrer los pasos: Continuar, flecha →, Atrás — ✅

- **Qué se hace:** Continuar → paso 2; tecla → → paso 3; Atrás → paso 2; → otra vez
- **Qué sale:** «× Paso 2 de 3 Lee la curva Cada curva es» · «× .pine Paso 3 de 3 Compra y cárgala en TradingView Paga con» · Atrás: «× Paso 2 de 3 Lee la»

![2.2 Recorrer los pasos: Continuar, flecha →, Atrás](capturas/e02_02_tour_paso3.png){width=80%}

### 2.3 Cerrar el recorrido y recargar — ✅

- **Qué se hace:** Clic en el fondo oscuro; después «Empezar»; recargar la página
- **Qué sale:** el clic en el fondo no lo cierra; «Empezar» lo cierra; al recargar no vuelve

![2.3 Cerrar el recorrido y recargar](capturas/e02_03_tienda_sin_tour.png){width=80%}

### 2.4 La barra sin sesión — ✅

- **Qué se hace:** Mirar la barra de arriba
- **Qué sale:** Edgefolio Estrategias de TradingView Lite Pro Mis estrategias ? Ver tutorial Conectar TradingView EUR Idioma ES Español ▾ Entrar

![2.4 La barra sin sesión](capturas/e02_04_barra.png){width=80%}

### 2.5 «? Ver tutorial» y Esc — ✅

- **Qué se hace:** Pulsar «Ver tutorial»; Esc
- **Qué sale:** abre «× Paso 1 de 3 Elige un mercado»; Esc lo cierra; foco en «? Ver tutorial»

### 2.6 Conectar TradingView — ✅

- **Qué se hace:** Pulsar «Conectar TradingView»
- **Qué sale:** abre otra pestaña (https://www.tradingview.com/); el chip dice «TradingView Conectado»

![2.6 Conectar TradingView](capturas/e02_05_tv_conectado.png){width=80%}

### 2.7 TradingView se recuerda y se apaga — ✅

- **Qué se hace:** Recargar; pulsar el chip encendido
- **Qué sale:** tras recargar «TradingView Conectado»; al pulsarlo «Conectar TradingView», sin abrir nada

### 2.8 Moneda EUR ↔ USD — ✅

- **Qué se hace:** Pulsar «EUR»; recargar
- **Qué sale:** antes «≈ 336 €», después «365,00 US$»; al recargar vuelve a «EUR»

![2.8 Moneda EUR ↔ USD](capturas/e02_06_moneda_usd.png){width=80%}

### 2.9 Título de la pestaña y pie — ✅

- **Qué se hace:** Mirar el título y bajar al pie
- **Qué sale:** título «Edgefolio · Estrategias de TradingView»; pie: Privacidad Cookies Condiciones de uso Aviso legal Contacto Edgefolio Estrategias de TradingView

![2.9 Título de la pestaña y pie](capturas/e02_07_pie.png){width=80%}

### 2.10 Lo legal y Contacto del pie — ✅

- **Qué se hace:** Abrir cada enlace del pie
- **Qué sale:** Las cinco páginas contestan 200 (/legal/privacidad, /legal/cookies, /legal/terminos, /legal/aviso-legal, /contacto?from=/). Contacto: «Escríbenos…», con «Producto: Edgefolio»

![2.10 Lo legal y Contacto del pie](capturas/e02_08_contacto.png){width=80%}

## 3 · Lite: la lista, los packs y las tarjetas

La vista sencilla, la que sale por defecto: la cinta, el buscador, las pestañas, «Ver más», los packs, «Arma tu pack»,
las burbujas de las cifras, las favoritas sin cuenta y Comparar.

### 3.1 La cinta — ✅

- **Qué se hace:** Mirar la cinta bajo la barra
- **Qué sale:** SNOW · 1BOL +0,40 % ADBE · 2BV0 +0,34 % META · 2BB0 +0,32 % AMD · 1M00 +0,28 % CRWD · 1SQU +0,27 % NVDA · 1M00 +0,26 % PYPL · 1SUP +0,26 % LTCUSDT · 2BC0 +0,24 % BABA · 1BOL +0,23 % UPST · 1WIL +0,23
- **Nota:** Empieza por SNOW 1BOL, ADBE 2BV0, META 2BB0, AMD 1M00 y CRWD 1SQU, como dice la guía.

![3.1 La cinta](capturas/e03_01_lite_arriba.png){width=80%}

### 3.2 Pestañas y «Novedades» — 🟡

- **Qué se hace:** Mirar las pestañas y pulsar «Novedades · N»
- **Qué sale:** pestañas: Destacadas | Tasa de acierto | Acciones | Cripto | Novedades · 0 | Gratis; Novedades: «Mostrando 0 de 0», «Ninguna estrategia coincide»
- **Nota:** La guía (25–26 oct) dice «Novedades · 94» y que todas llevan la marca «Novedades» «hasta el 12 nov 2026; después, 0». Hoy, 14 nov, es 0: la tienda hace lo previsto, pero la guía y sus capturas ya no cuentan cómo es hoy (propuesta en el informe). Una pestaña vacía en el escaparate tampoco luce: es una decisión del dueño.

![3.2 Pestañas y «Novedades»](capturas/e03_02_novedades_0.png){width=80%}

### 3.3 Las pestañas Cripto y Gratis — ✅

- **Qué se hace:** Pulsar «Cripto» y «Gratis»
- **Qué sale:** Cripto: «Mostrando 24 de 26»; Gratis: «Mostrando 10 de 10»

![3.3 Las pestañas Cripto y Gratis](capturas/e03_03_gratis.png){width=80%}

### 3.4 «Ver más» hasta el final — ✅

- **Qué se hace:** Pulsar «Ver más» hasta que no sale
- **Qué sale:** «Mostrando 24 de 94» (24 tarjetas) → «Mostrando 48 de 94» → «Mostrando 94 de 94», sin «Ver más»

![3.4 «Ver más» hasta el final](capturas/e03_04_ver_mas_final.png){width=80%}

### 3.5 Buscador (y una búsqueda que no da nada) — ✅

- **Qué se hace:** Escribir «eth», «NVDA», « snow », «1bol» y «zzzz»
- **Qué sale:** «eth» → Mostrando 24 de 26; «NVDA» → Mostrando 2 de 2; « snow » → Mostrando 2 de 2; «1bol» → Mostrando 4 de 4; «zzzz» → Mostrando 0 de 0
- **Nota:** «zzzz» es el caso que no da nada: «Ninguna estrategia coincide» y «Mostrando 0 de 0»; las pestañas, el aviso y los packs siguen.

![3.5 Buscador (y una búsqueda que no da nada)](capturas/e03_05_buscar_vacio.png){width=80%}

### 3.6 El buscador dentro de una pestaña — ✅

- **Qué se hace:** Buscar «USDT» en Cripto y pasar a Acciones
- **Qué sale:** Cripto: Mostrando 24 de 26; Acciones: Mostrando 0 de 0; la casilla sigue con «USDT»

![3.6 El buscador dentro de una pestaña](capturas/e03_06_usdt_en_acciones.png){width=80%}

### 3.7 Buscar con 150 caracteres — ✅

- **Qué se hace:** Escribir 150 «x» en el buscador
- **Qué sale:** la casilla se queda con 100

### 3.8 Aviso de sobreajuste y packs — ✅

- **Qué se hace:** Mirar el aviso y los packs
- **Qué sale:** Estas 94 estrategias se eligieron entre 1531 probadas; sus cifras salen de datos que los modelos nunca vieron. · Arma tu pack Ahorra un 28 % + + + + + Elige 5 más · 5 por ≈ 229 € Añadir pack | Ahorra un 14 % Pareja Amazon 2 estrategias · AMZN ≈ 127 € ≈ 109 € Añadir pack | Ahorra un 16 % Inicio en cripto 2 estrategias · LTCUSDT · ADAUSDT ≈ 131 € ≈ 109 € Añadir pack | Ahorra un 32 % Top 5 por beneficio 5 estrategias · SNOW · ADBE · META · AMD · CRWD ≈ 336 € ≈ 229 € Añadir pack

![3.8 Aviso de sobreajuste y packs](capturas/e03_07_aviso_y_packs.png){width=80%}

### 3.9 El «?» de una cifra y la nota — ✅

- **Qué se hace:** Pulsar el «?» del beneficio de la primera tarjeta; pasar el ratón por la nota
- **Qué sale:** burbuja: «Beneficio neto %: lo que ganó la estrategia en el backtest, como porcentaje del capital inicial. »; nota: «Muestra: 37 operaciones cerradas. Menos operaciones, más riesgo de sobreajuste. A desde 100 operaciones, B desde 50, C desde 25; D, menos de 25.»

![3.9 El «?» de una cifra y la nota](capturas/e03_08_burbuja_beneficio.png){width=80%}

### 3.10 ♡ sin sesión — ✅

- **Qué se hace:** Pulsar el corazón de la primera tarjeta
- **Qué sale:** localStorage edgefolio-favs-v1 = {"favs":["PYPL_1Day_1MAC_2a2425c6"],"alerts":{}}

### 3.11 Comparar cuatro — ✅

- **Qué se hace:** Pulsar «Comparar» en cuatro tarjetas y abrir la píldora
- **Qué sale:** píldora «Comparar · 3»; tabla: × Comparar estrategias Hasta 3 estrategias PYPL · 1MAC × SNOW · 1BOL × AMD · 1MAC × Beneficio neto (%) +0,44 % +0,40 % +0,36 % Tasa de acierto (%) 56,76 % 55,56 % 51,72 % Operaciones cerradas 37 9 29
- **Nota:** La cuarta no entra, sin aviso (como dice la guía).

![3.11 Comparar cuatro](capturas/e03_09_comparar.png){width=80%}

### 3.12 Arma tu pack — ✅

- **Qué se hace:** Abrir un hueco, buscar «USDT», marcar seis, «Hecho»
- **Qué sale:** selector: «Arma tu pack 5 / 5 ✓ LTCUSDT · 2BC0 Bull Bear Power + Chaikin Money Flow +0,24 % ✓ ADAUSDT · 1C00 Chaikin Money Flow (CM»; tarjeta: «Arma tu pack Ahorra un 28 %»
- **Nota:** Con cinco elegidas, la sexta no se marca, sin aviso.

![3.12 Arma tu pack](capturas/e03_10_arma_tu_pack.png){width=80%}

### 3.13 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §3
- **Qué sale:** ninguno

## 4 · Pro: filtros, deslizadores, orden y vistas

El panel de filtros (21: «Solo GRATIS», 16 rangos con su histograma y 5 desplegables), las pestañas de orden, las
tres vistas y lo que se recuerda al recargar. Incluye dos combinaciones que no dan nada.

### 4.1 Pasar a Pro — ✅

- **Qué se hace:** Pulsar «Pro» en la barra
- **Qué sale:** 94 estrategias mostradas; escalera: «Añade 160,01 US$ más para llegar al 15 %»

![4.1 Pasar a Pro](capturas/e04_01_pro.png){width=80%}

### 4.2 Las pestañas de orden — ✅

- **Qué se hace:** Pulsar Tasa de acierto, Precio, Operaciones cerradas y Beneficio neto
- **Qué sale:** Tasa de acierto: SPOT (100 %), BABA, AMD; Precio: ADBE (73 US$), ADBE…; Operaciones cerradas: RBLX (63), SOLUSDT…; Beneficio neto: PYPL, SNOW… Siempre de mayor a menor

![4.2 Las pestañas de orden](capturas/e04_02_orden_beneficio.png){width=80%}

### 4.3 Arrastrar el asa del deslizador «Beneficio neto ($)» — ✅

- **Qué se hace:** Con el ratón, el asa izquierda hasta un 30 % de la barra
- **Qué sale:** mínimo «1500 US$»; de 94 a 51 estrategias

![4.3 Arrastrar el asa del deslizador «Beneficio neto ($)»](capturas/e04_03_deslizador_arrastrado.png){width=80%}

### 4.4 Casillas mín. y máx. de «Precio» — ✅

- **Qué se hace:** Escribir «70,5 $» + Intro; «abc» + Intro; máximo «60» (por debajo del mínimo)
- **Qué sale:** casillas: ['Precio ($)', 'Precio ($)']; «70,5 $» → «71 US$» (19 estrategias); «abc» → vuelve «71 US$»; máx. 60 → mín. «71 US$», máx. «71 US$» (0)

![4.4 Casillas mín. y máx. de «Precio»](capturas/e04_04_casillas_min_max.png){width=80%}

### 4.5 Desplegable «Símbolo»: «Quitar todo» (no da nada) — ✅

- **Qué se hace:** Abrir «Símbolo» y pulsar «Quitar todo»
- **Qué sale:** 0 estrategias mostradas; «Ninguna estrategia coincide»: sí

![4.5 Desplegable «Símbolo»: «Quitar todo» (no da nada)](capturas/e04_05_simbolo_quitar_todo.png){width=80%}

### 4.6 Tasa de acierto ≥ 60 % y ADAUSDT + AVAXUSDT — ✅

- **Qué se hace:** Rango de acierto desde 60; marcar ADAUSDT y AVAXUSDT; Esc
- **Qué sale:** 4 estrategias mostradas; etiquetas: ['Quitar Símbolo: ADAUSDT, AVAXUSDT', 'Quitar Tasa de acierto (%): 60\xa0% – 100\xa0%']
- **Nota:** La guía, con este mismo filtro, dice «4 estrategias mostradas».

![4.6 Tasa de acierto ≥ 60 % y ADAUSDT + AVAXUSDT](capturas/e04_06_acierto60_ada_avax.png){width=80%}

### 4.7 Quitar una etiqueta y «Borrar filtros» — ✅

- **Qué se hace:** × de la etiqueta del símbolo; después «Borrar filtros»
- **Qué sale:** sin el símbolo: 38; con «Borrar filtros»: 94

### 4.8 Rangos plegables — ✅

- **Qué se hace:** Abrir «Beneficio neto (%)» y después «Factor de beneficio»
- **Qué sale:** 20 filas que se despliegan (Idioma, Símbolo, Temporalidad, Indicadores, Mercado, Fecha de publicación, Beneficio neto (%), Operaciones cerradas, Tasa de acierto (%), Factor de beneficio, Entrenamiento (meses), Pérdida máxima ($), Pérdida máxima (%), Beneficio medio ($), Beneficio medio (%), Velas medias por operación, Actividad por vela, Número de velas, Precisión f1 (%), Profundidad del árbol); tras abrir el segundo: primero false, segundo true

![4.8 Rangos plegables](capturas/e04_07_plegable_factor.png){width=80%}

### 4.9 «Solo GRATIS» — ✅

- **Qué se hace:** Encender el interruptor
- **Qué sale:** 10 estrategias mostradas

![4.9 «Solo GRATIS»](capturas/e04_08_solo_gratis.png){width=80%}

### 4.10 Filtros que no dan nada — ✅

- **Qué se hace:** Tasa de acierto desde 99 % (queda 1: SPOT 1FIB, gratis, 5 de 5 ganadas) y, además, precio desde 1 US$
- **Qué sale:** con acierto ≥ 99: 1 (SPOT); con el precio: 0 estrategias, «Ninguna estrategia coincide», «0–0 de 0»

![4.10 Filtros que no dan nada](capturas/e04_09_acierto99_precio1_vacio.png){width=80%}

### 4.11 Filas / Tarjetas / Tabla, y recargar — ✅

- **Qué se hace:** Pulsar cada vista; Tabla; recargar
- **Qué sale:** tras recargar: modo «pro», vista «table»

![4.11 Filas / Tarjetas / Tabla, y recargar](capturas/e04_11_vista_tabla.png){width=80%}

### 4.12 La Tabla: ordenar por «Meses de entrenamiento», paginador y desplegar una fila — ✅

- **Qué se hace:** Pulsar la cabecera «Meses…»; desplegar la primera fila
- **Qué sale:** cabeceras: 8; orden: ['MESES DE ENTRENAMIENTO ▼:descending']; paginador «1–25 de 94»; fila: «ADBE B Adobe 1Day 1C00 Chaikin Money Flow (CMF) 824,42 US$ +0,08 % 45,28 % 53 15,56 US$ 71 ≈ 54 €». Desplegada: «Gráfico de la estrategia», «Gráfico de velas», la explicación de 1C00 en español, «Abrir en TradingView», «Ficha técnica» y «Cómo decide»; ninguna pestaña de orden queda marcada, como dice la guía

![4.12 La Tabla: ordenar por «Meses de entrenamiento», paginador y desplegar una fila](capturas/e04_13_tabla_fila_desplegada.png){width=80%}

### 4.13 Filtrar, abrir una ficha y volver con Atrás — ✅

- **Qué se hace:** «Solo GRATIS», «Ficha técnica» de la primera, Atrás del navegador
- **Qué sale:** ficha /s/ADBE_1Day_2BS0_74ea69e8; al volver, 10 estrategias mostradas

![4.13 Filtrar, abrir una ficha y volver con Atrás](capturas/e04_14_atras_conserva_filtros.png){width=80%}

### 4.14 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §4
- **Qué sale:** ninguno

## 5 · La ficha de una estrategia

`/s/<id>`: SNOW 1BOL (de pago), PYPL 1MAC (gratis) y BTCUSDT 1SMA (cripto, de 1Hour).

### 5.1 Abrir la ficha de SNOW 1BOL desde su tarjeta — ✅

- **Qué se hace:** Buscar «1bol» en Lite y pulsar «Ficha técnica»
- **Qué sale:** dirección /s/SNOW_1Day_1BOL_7abec5de; «En TradingView, pon el gráfico en la temporalidad 1D.»

![5.1 Abrir la ficha de SNOW 1BOL desde su tarjeta](capturas/e05_01_ficha_snow.png){width=80%}

### 5.2 Título de la pestaña — ✅

- **Qué se hace:** Mirar el título
- **Qué sale:** «Snowflake · SNOW · 1BOL · 1Day · Edgefolio»

### 5.3 Lo que enseña la ficha, de arriba abajo — ✅

- **Qué se hace:** Bajar por la ficha
- **Qué sale:** La tarjeta de «Cómo decide», la temporalidad («1D»), el aviso de sobreajuste, la caja «Backtest», «Versiones» con «Primera publicación», los dos gráficos, los 14 resultados, «Sobre el indicador» (1BOL · Bollinger RSI Double Strategy, en español) con «Ver el indicador en TradingView», la vista previa y los 4 formatos (.pine, .md, .py beta, .js beta)
- **Nota:** Los títulos de las cajas van en mayúsculas por CSS («BACKTEST», «SOBRE EL INDICADOR»).

![5.3 Lo que enseña la ficha, de arriba abajo](capturas/e05_02_ficha_resultados.png){width=80%}

### 5.4 La vista previa, cortada — ✅

- **Qué se hace:** Mirar el editor de la vista previa
- **Qué sale:** El editor enseña de la línea 5 a la 16 (cabecera, «Expiry date: 2027/06/13», «RANDOM FOREST AI: 1 tree(s)» y el principio del árbol) y debajo unas líneas borrosas con «El resto del script se entrega tras la compra»
- **Nota:** La guía: «las vistas previas públicas van cortadas a 50 líneas de su primer árbol».

![5.4 La vista previa, cortada](capturas/e05_03_ficha_vista_previa.png){width=80%}

### 5.5 «Abrir en TradingView» — ✅

- **Qué se hace:** Pulsar el botón de la cabecera
- **Qué sale:** abre https://www.tradingview.com/symbols/NYSE-SNOW/

### 5.6 «Añadir al carrito» y quitarlo desde la ficha — ✅

- **Qué se hace:** Pulsar «Añadir al carrito»; después «✓ En el carrito»
- **Qué sale:** botón «✓ En el carrito»: sí; carrito {"cart":["SNOW_1Day_1BOL_7abec5de"],"bundles":[],"packIds":[],"code":"","applied":""}; al quitarlo {"cart":[],"bundles":[],"packIds":[],"code":"","applied":""}

### 5.7 Recargar, Atrás y Adelante — ✅

- **Qué se hace:** Recargar la ficha; ir a la tienda; Atrás; Adelante
- **Qué sale:** /s/SNOW_1Day_1BOL_7abec5de → Atrás /s/SNOW_1Day_1BOL_7abec5de → Adelante /

### 5.8 Una gratis: PYPL 1MAC — ✅

- **Qué se hace:** Abrir /s/PYPL_1Day_1MAC_2a2425c6
- **Qué sale:** «Gratis»: sí; «Descargar»: sí; «El resto del script te llega gratis por correo»: sí; «Lo que recibes: el script completo»: sí; «Te llegan por correo»: sí

![5.8 Una gratis: PYPL 1MAC](capturas/e05_04_ficha_gratis.png){width=80%}

### 5.9 Una de cripto de 1Hour: BTCUSDT 1SMA — ✅

- **Qué se hace:** Abrir su ficha y «Abrir en TradingView»
- **Qué sale:** «En TradingView, pon el gráfico en la temporalidad 1h.»; TradingView: https://www.tradingview.com/symbols/BTCUSDT/; título «Bitcoin / TetherUS · BTCUSDT · 1SMA · 1Hour · Edgefolio»
- **Nota:** La tienda abre tradingview.com/symbols/BINANCE-BTCUSDT/ (fmt.js: tv_symbol con «-») y TradingView lo lleva a /symbols/BTCUSDT/.

![5.9 Una de cripto de 1Hour: BTCUSDT 1SMA](capturas/e05_05_ficha_btc_1h.png){width=80%}

### 5.10 «Abrir en otra pestaña» — ✅

- **Qué se hace:** Pulsar el enlace de la ficha
- **Qué sale:** abre /s/BTCUSDT_1Hour_1SMA_4ea3800c

### 5.11 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §5
- **Qué sale:** ninguno

## 6 · Cómo decide, antes de importar (sin niveles)

`/s/<id>/tree` como visitante, con el catálogo del repo, que no trae `catalogue/levels.json`: la tienda no sabe con
qué puntuación compra y cierra cada script.

### 6.1 Cómo decide, visitante, sin niveles publicados — ✅

- **Qué se hace:** En la ficha de SNOW 1BOL, pestaña «Cómo decide» (sin catalogue/levels.json)
- **Qué sale:** dirección /s/SNOW_1Day_1BOL_7abec5de/tree; «La estrategia tiene un solo árbol, este, así que su señal es el resultado de este árbol.»; resultados: ['Puntuación −1,00', 'Puntuación −0,40', 'Puntuación +1,00', 'Puntuación −0,33', 'Puntuación +1,00', 'Puntuación +0,50']
- **Nota:** Sin niveles, cada resultado enseña su puntuación, sin Comprar, Vender ni Esperar (lo que dice la guía).

![6.1 Cómo decide, visitante, sin niveles publicados](capturas/e06_01_arbol_visitante.png){width=80%}

### 6.2 Vista Bloques — ✅

- **Qué se hace:** Pulsar «Bloques»
- **Qué sale:** Las puntuaciones con las que este script compra y cierra están en su script completo: aquí cada resultado enseña solo su puntuación.; «Comprar para desbloquear»: sí

![6.2 Vista Bloques](capturas/e06_02_arbol_bloques.png){width=80%}

### 6.3 «Propietario» sin sesión — ✅

- **Qué se hace:** Pulsar «Propietario»
- **Qué sale:** «Entrar»: sí; «Comprar para desbloquear»: sí

![6.3 «Propietario» sin sesión](capturas/e06_03_arbol_propietario_sin_sesion.png){width=80%}

### 6.4 Los deslizadores de los indicadores — ✅

- **Qué se hace:** Llevar al mínimo los tres primeros (4 deslizadores)
- **Qué sale:** Los deslizadores se mueven con un clic (valores nuevos 0,39 · 1,29 · 68,37) y las condiciones de «Resultado del árbol» cambian con ellos (ver la captura)

![6.4 Los deslizadores de los indicadores](capturas/e06_04_arbol_deslizadores.png){width=80%}

### 6.5 Los ejemplos «Puntuación más alta» y «más baja» — ✅

- **Qué se hace:** Pulsar los dos ejemplos
- **Qué sale:** «Puntuación más alta» → «Puntuación +1,00»; «Puntuación más baja» → «Puntuación −1,00», con la escala −1 / +1 en gris

![6.5 Los ejemplos «Puntuación más alta» y «más baja»](capturas/e06_05_arbol_ejemplo_bajo.png){width=80%}

### 6.6 «Ver todas las reglas en frases» — ✅

- **Qué se hace:** Pulsar el botón
- **Qué sale:** Da esta puntuación cuando se cumplen estas 2 condiciones a la vez:

![6.6 «Ver todas las reglas en frases»](capturas/e06_06_arbol_reglas.png){width=80%}

### 6.7 «Comprar para desbloquear» — ✅

- **Qué se hace:** Pulsarlo en el aviso de las ramas de pago
- **Qué sale:** «Añadida al carrito»: sí; carrito {"cart":["SNOW_1Day_1BOL_7abec5de"],"bundles":[],"packIds":[],"code":"","applied":""}

![6.7 «Comprar para desbloquear»](capturas/e06_07_arbol_anadida.png){width=80%}

### 6.8 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §6
- **Qué sale:** ninguno

## 6b · Cómo decide, después de importar (con niveles)

El import escribió `catalogue/levels.json` (94 de 94) a partir de los scripts de pago. Tras reiniciar la tienda, el
visitante ve Comprar, Vender o Esperar en cada resultado. Ese fichero no se subió (ver «Pendiente»).

### 6b.1 Cómo decide, visitante, con los niveles del import — ✅

- **Qué se hace:** La misma pestaña después de importar (catalogue/levels.json escrito por el import)
- **Qué sale:** dirección /s/SNOW_1Day_1BOL_7abec5de/tree; «La estrategia tiene un solo árbol, este, así que su señal es el resultado de este árbol.»; resultados: ['Vender −1,00', 'Esperar −0,40', 'Comprar +1,00', 'Esperar −0,33', 'Comprar +1,00', 'Comprar +0,50']
- **Nota:** Con niveles, cada resultado dice Comprar, Vender o Esperar, con su fuerza (decisión del dueño E9: publicarlos).

![6b.1 Cómo decide, visitante, con los niveles del import](capturas/e06b_01_arbol_visitante_niveles.png){width=80%}

### 6b.2 Vista Bloques — ✅

- **Qué se hace:** Pulsar «Bloques»
- **Qué sale:** sin la frase de los niveles; «Comprar para desbloquear»: sí

![6b.2 Vista Bloques](capturas/e06b_02_arbol_bloques.png){width=80%}

## 7–8 · Carrito, pago simulado y lo que recibe quien compra (sin cuenta)

Con `PAYPAL_MODE=fake`, «Pagar» crea el pedido en el PayPal simulado de la tienda (`FakePayPal`), que lo aprueba al
momento y vuelve a `/thanks?token=FAKE-…`: es el mismo camino que con PayPal, sin la pantalla de PayPal. Sin claves de
PayPal no hay modo `sandbox`: no se probó (ver «Pendiente»). La tienda sirve los scripts de
`..\tuisku_strategy_scripts\strategies` (`STRATEGIES_DIR` en el `.env`, como dice el README de ese repo).

### 7.1 «Comprar» en tres tarjetas de Lite — ✅

- **Qué se hace:** Pulsar «Comprar» en las tres primeras de pago
- **Qué sale:** Carrito · 3 −15 % ¿Tienes un código? ≈ 201 € ≈ 171 € Pagas 186,15 US$ con PayPal Pagar PayPal: nunca vemos tu tarjeta Enlaces: 7 días, 10 descargas Factura por correo sales@tuisku.ai

![7.1 «Comprar» en tres tarjetas de Lite](capturas/e07_01_carrito_flotante_3.png){width=80%}

### 7.2 Un código malo — ✅

- **Qué se hace:** «¿Tienes un código?», «nada99» + Intro
- **Qué sale:** Carrito · 3 −15 % Aplicar Código no válido: sin descuento ≈ 201 € ≈ 171 € Pagas 186,15 US$ con PayPal Pagar PayPal: nunca vemos tu tarjeta Enlaces: 7 días, 10 descargas Factura por correo sales@tuisku

![7.2 Un código malo](capturas/e07_02_codigo_malo.png){width=80%}

### 7.3 El código «demo20», con mayúsculas y espacios — ✅

- **Qué se hace:** « DEMO20 » + Aplicar
- **Qué sale:** Carrito · 3 −35 % Aplicar Código de descuento aplicado ≈ 201 € ≈ 131 € Pagas 142,35 US$ con PayPal Pagar PayPal: nunca vemos tu tarjeta Enlaces: 7 días, 10 descargas Factura por correo sales@tuisku.ai
- **Nota:** Un 15 % del tramo (más de 160 US$) y un 20 % del código: −35 %.

![7.3 El código «demo20», con mayúsculas y espacios](capturas/e07_03_codigo_demo20.png){width=80%}

### 7.4 Añadir el pack «Top 5 por beneficio» — ✅

- **Qué se hace:** Pulsar «Añadir pack» del primero, con SNOW 1BOL (de ese pack) ya suelto en el carrito
- **Qué sale:** carrito: Carrito · 5 −35 % Aplicar Código de descuento aplicado ≈ 229 € ≈ 149 € Pagas 161,85 US$ con PayPal Pagar PayPal: nunca vemos tu tarjeta Enlaces: 7 días, 10 desc; sueltas []; packs ['top5']
- **Nota:** Las sueltas que van en el pack salen del carrito (la guía).

![7.4 Añadir el pack «Top 5 por beneficio»](capturas/e07_04_carrito_con_pack.png){width=80%}

### 7.5 Total en euros, «Pagas … US$» y la fila de confianza — ✅

- **Qué se hace:** Mirar el carrito flotante
- **Qué sale:** «Pagas 161,85 US$ con PayPal»; «PayPal: nunca vemos tu tarjeta Enlaces: 7 días, 10 descargas Factura por correo sales@tuisku.ai»

### 7.6 La franja del carrito en Pro — ✅

- **Qué se hace:** Pasar a Pro con el mismo carrito
- **Qué sale:** Carrito · 5 Vaciar carrito 15 % de descuento por volumen + 20 % con el código Añade 41,01 US$ más para llegar al 20 % 15 % 160 US$ 20 % 290 US$ 25 % 500 US$ 40 % 1000 US$ 70 % 2500 US$ Aplicar Código de descuento aplicado ≈ 229 € ≈ 149 € Pagas 161,85 US$ con PayPal Pagar PayPal: nunca vemos tu tarje

![7.6 La franja del carrito en Pro](capturas/e07_05_franja_pro.png){width=80%}

### 7.7 «Vaciar carrito» — ✅

- **Qué se hace:** Pulsarlo en la franja
- **Qué sale:** carrito {'cart': [], 'bundles': [], 'packIds': [], 'code': ' DEMO20 ', 'applied': 'DEMO20'}; franja: Carrito · 0 Vaciar carrito Aún sin descuento por volumen Añade 160,01 US$ más para llegar al 15 % 15 % 160 US$ 20 % 290 US$ 25 % 500 US$ 40 % 1000 US$ 70 % 2500
- **Nota:** El código se queda, como dice la guía.

![7.7 «Vaciar carrito»](capturas/e07_06_vaciado.png){width=80%}

### 7.8 «Pagar» con el carrito vacío (debe no hacer nada) — ✅

- **Qué se hace:** Pulsar «Pagar» en Pro con «Carrito · 0»
- **Qué sale:** la dirección sigue en /; avisos: «ninguno»

### 7.9 Volver de PayPal sin pagar (`/?checkout=cancel`) — ✅

- **Qué se hace:** Con ABNB 1SUP y AMZN 1SQU en el carrito y «demo20», abrir /?checkout=cancel
- **Qué sale:** dirección /; carrito igual: sí; avisos: «ninguno»
- **Nota:** En fake no hay pantalla de PayPal donde cancelar: se abre la dirección de vuelta que PayPal usaría.

![7.9 Volver de PayPal sin pagar (`/?checkout=cancel`)](capturas/e07_07_pago_cancelado.png){width=80%}

### 7.10 «Pagar» sin cuenta (PayPal simulado) — ✅

- **Qué se hace:** Pulsar «Pagar» (Pagas 110,40 US$ US$)
- **Qué sale:** va a /thanks?token=FAKE-9DBFF0346D19; el carrito queda [] [], con el código «DEMO20»

### 8.1 El tutorial de instalación se abre solo — ✅

- **Qué se hace:** Llegar a Gracias por primera vez
- **Qué sale:** × Airbnb · ABNB .pine .zip Tuisku_ABNB_1Day_1SUP_4720f882.pine Ctrl + A Ctrl + C Cómo instalarla en TradingView · Paso 1 de 5 Descarga y copia el script Pulsa .pine y abre el archivo con el Bloc de no

![8.1 El tutorial de instalación se abre solo](capturas/e07_08_gracias_tutorial.png){width=80%}

### 8.2 El tutorial hasta el paso 5 y Esc — ✅

- **Qué se hace:** → cuatro veces; Esc
- **Qué sale:** paso 5: «× Add to chart Strategy Tester Cómo instalarla en TradingView · Paso 5 de 5 Añádela al gráfico Pulsa «Add to chart». Ver»; Esc lo cierra

![8.2 El tutorial hasta el paso 5 y Esc](capturas/e07_09_gracias_tutorial_paso5.png){width=80%}

### 8.3 La página de gracias — ✅

- **Qué se hace:** Mirar el pedido
- **Qué sale:** ¡Gracias! El pago se ha completado. Tus estrategias están listas para descargar. Total pagado 110,40 US$ Pagado con PayPal · Pedido FAKE-9DBFF0346D19 Cada enlace vale 7 días y hasta 10 descargas. También están en Mis estrategias. Descargar todo Airbnb · ABNB 1SUP · SuperTrend by KivancOzbilgic · 1Day .pine .zip Ficha técnica Cómo decide Amazon.com · AMZN 1SQU · Squeeze Momentum Indicator (LazyBear

![8.3 La página de gracias](capturas/e07_10_gracias.png){width=80%}

### 8.4 Descargar el .pine: lo que recibe quien compra — ✅

- **Qué se hace:** Pulsar «.pine» en las dos filas y comparar cada fichero, byte a byte, con `tuisku_strategy_scripts/strategies`
- **Qué sale:** Tuisku_ABNB_1Day_1SUP_4720f882.pine (27332 bytes, 10 árboles, Tuisku.ai): igual a tuisku_strategy_scripts/QUJOQl8xRGF5XzFTVVB0dWlza3U0NzIwZjg4Mg.pine; igual a pine_TW_b: no · Tuisku_AMZN_1Day_1SQU_410290db.pine (27309 bytes, 10 árboles, Tuisku.ai): igual a tuisku_strategy_scripts/QU1aTl8xRGF5XzFTUVV0dWlza3U0MTAyOTBkYg.pine; igual a pine_TW_b: no
- **Nota:** Con STRATEGIES_DIR apuntando a `tuisku_strategy_scripts/strategies` (como dice su README para el servidor), se entrega el script del producto, con tuisku.ai.

### 8.5 El .zip — ✅

- **Qué se hace:** Pulsar «.zip» de la primera fila
- **Qué sale:** Tuisku_ABNB_1Day_1SUP_4720f882.zip: ['Tuisku_ABNB_1Day_1SUP_4720f882.pine', 'Tuisku_ABNB_1Day_1SUP_4720f882.md', 'Tuisku_ABNB_1Day_1SUP_4720f882.py', 'Tuisku_ABNB_1Day_1SUP_4720f882.js', 'README.txt']; el .md empieza «# Tuisku_ABNB_1Day_1SUP_4720f882: the rules in plain words Generated from the Pine script of Tuisku_ABNB_1Day_1SUP_4720f882 (Edgefolio). The Pine script is the»

### 8.6 «Descargar todo» — ✅

- **Qué se hace:** Pulsar «Descargar todo»
- **Qué sale:** edgefolio-strategies.zip: ['Tuisku_ABNB_1Day_1SUP_4720f882.pine', 'Tuisku_AMZN_1Day_1SQU_410290db.pine']

### 8.7 Recargar la página de gracias — ✅

- **Qué se hace:** Recargar
- **Qué sale:** ¡Gracias! El pago se ha completado. Tus estrategias están listas para descargar. Total pagado 110,40 US$ Pagado con PayPal · Pedido FAKE-9DBFF0346D19 Cada enlac
- **Nota:** El recibo por correo sale una vez: se cuenta en §8.9 con los .eml.

### 8.8 Gastar las 10 descargas de un enlace — ✅

- **Qué se hace:** Pedir el mismo .pine 12 veces más (ya se bajó una vez) y después abrirlo en la pestaña
- **Qué sale:** Contando las tres de antes (.pine, .zip y «Descargar todo»), las 7 siguientes dan 200 y la 11.ª en adelante, 429 {"error": "errDownloadLimit"}. Abierto en la pestaña, vuelve a la tienda con el aviso «Este enlace ya no tiene descargas: pide otro en Mis estrategias.»
- **Nota:** El .zip y «Descargar todo» gastan del mismo enlace que el .pine: 10 descargas en total por estrategia, no 10 por formato.

![8.8 Gastar las 10 descargas de un enlace](capturas/e07_11_enlace_gastado.png){width=80%}

### 8.9 La misma página de gracias en otro navegador — ✅

- **Qué se hace:** Abrir la dirección de gracias en un navegador sin la cookie de quien compró
- **Qué sale:** ¡Gracias! El pago se ha completado. Tus estrategias están listas para descargar. Total pagado 110,40 US$ Pagado con PayPal · Pedido FAKE-9DBFF0346D19 Tus enlaces están en Mis estrategias Entra con tu cuenta y confirma el correo con el que pagaste para descarga

![8.9 La misma página de gracias en otro navegador](capturas/e07_12_gracias_otro_navegador.png){width=80%}

### 8.11 El recibo por correo — ✅

- **Qué se hace:** Leer `<datos>/mail/` después de pagar y de recargar Gracias
- **Qué sale:** Un solo `edgefolio-receipt.eml`, a buyer@example.com (el correo que da el PayPal simulado), «Tu pedido de Edgefolio FAKE-9DBFF0346D19»: cada línea a 55.20 USD (69 US$ − 20 % del código; 138 US$ no llega al tramo de 160), «Total pagado con PayPal: 110.40 USD», el enlace a Mis estrategias y sales@tuisku.ai
- **Nota:** Los importes van a la inglesa («110.40 USD») también en español: está pedido al núcleo (lo dice la guía). El texto dice «entra con este correo», pero entrar no basta: hay que confirmar el correo en «¿Compraste sin cuenta?» (§10).

```
Gracias por tu compra en Edgefolio.

Pedido: FAKE-9DBFF0346D19
- Airbnb (ABNB · 1SUP · 1Day): 55.20 USD
- Amazon.com (AMZN · 1SQU · 1Day): 55.20 USD

Total pagado con PayPal: 110.40 USD

Descarga tus estrategias en Mis estrategias (entra con este correo): http://localhost:5105/mine
Cada enlace vale 7 días y hasta 10 descargas; allí puedes pedir enlaces nuevos.
```

### 8.10 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §7–§8
- **Qué sale:** ninguno

## 9 · Una gratis por correo

El diálogo de las 10 gratis, sus errores, el correo (en `<datos>/mail/*.eml`), sus enlaces abiertos en otro navegador
y las novedades con doble confirmación. Y una gratis pedida con la sesión abierta.

### 9.1 «Descargar» en una gratis abre el diálogo — ✅

- **Qué se hace:** En la ficha de PYPL 1MAC, pulsar «Descargar»
- **Qué sale:** «× PayPal Holdings · PYPL 1MAC · MACD Ultimate MTF Consíguela gratis Escribe tu correo y te enviamos el enlace de descarga. Correo Avísame también de estrategias»; el foco en «email»; casilla de novedades: false

![9.1 «Descargar» en una gratis abre el diálogo](capturas/e09_01_gratis_dialogo.png){width=80%}

### 9.2 Correo vacío y mal escrito (deben fallar) — ✅

- **Qué se hace:** «Enviarme el enlace» vacío; «hola@»
- **Qué sale:** vacío: «Escribe tu correo y te enviamos el enlace de descarga.»; mal: «Eso no parece un correo electrónico.»

![9.2 Correo vacío y mal escrito (deben fallar)](capturas/e09_02_gratis_correo_mal.png){width=80%}

### 9.3 Un correo bueno y las novedades marcadas — ✅

- **Qué se hace:** gratis.ana@pruebas.test, marcar «Avísame también de estrategias nuevas», «Enviarme el enlace»
- **Qué sale:** Hecho. Mira tu correo: el enlace vale 7 días.

![9.3 Un correo bueno y las novedades marcadas](capturas/e09_03_gratis_hecho.png){width=80%}

### 9.4 El correo de la gratis — ✅

- **Qué se hace:** Leer el .eml de `<datos>/mail/`
- **Qué sale:** 1 correo(s): «Tu estrategia gratis: PayPal Holdings (PYPL, 1Day)» a gratis.ana@pruebas.test; enlaces: ['/api/download/cKGECvqzYg2WAbACq0Iyg6uG9_G-ai8c', '/api/download/cKGECvqzYg2WAbACq0Iyg6uG9_G-ai8c?format=zip', '/mine', '/api/news/confirm']

### 9.5 El enlace .pine del correo, en otro navegador — ✅

- **Qué se hace:** Abrir el enlace del correo sin sesión
- **Qué sale:** 200, 13344 bytes, igual a tuisku_strategy_scripts/UFlQTF8xRGF5XzFNQUN0dWlza3UyYTI0MjVjNg.pine; trae «RANDOM FOREST AI» entero (2 menciones de árbol)

### 9.6 Confirmar las novedades (doble confirmación) y el mismo enlace otra vez — ✅

- **Qué se hace:** Abrir el enlace de confirmar del correo; otra vez
- **Qué sale:** 1.ª: / y «Suscripción confirmada Te escribiremos cuando haya estrategias nuevas. »; 2.ª: «Ese enlace de confirmación ha caducado O ya se usó. Para recibir novedades, marca la casilla la próxima vez que descargues una estrategia gratis. »

![9.6 Confirmar las novedades (doble confirmación) y el mismo enlace otra vez](capturas/e09_04_novedades_confirmadas.png){width=80%}

### 9.7 Con la sesión abierta, una gratis (AMD 2BB0) — ✅

- **Qué se hace:** Entrar como lucia.compras@pruebas.test; «Descargar» en AMD 2BB0; su correo; Esc
- **Qué sale:** el campo venía vacío; la ficha dice «Ya es tuya · Descargar» sin recargar

![9.7 Con la sesión abierta, una gratis (AMD 2BB0)](capturas/e09_05_gratis_con_sesion.png){width=80%}

### 9.8 La gratis en Mis estrategias — ✅

- **Qué se hace:** Abrir Mis estrategias
- **Qué sale:** AMD 2BB0 · Bollinger Bands + Bull Bear Power · 1Day Descarga gratuita el 14 nov 2026 Enlace válido 7 días más

![9.8 La gratis en Mis estrategias](capturas/e09_06_mine_con_gratis.png){width=80%}

## 10 · Cuenta, Mis estrategias y «¿Compraste sin cuenta?»

Una cuenta inventada (lucia.compras@pruebas.test): alta desde «Mis estrategias», compra con la sesión abierta, «Ya es
tuya», un carrito con algo que ya es suyo, la vista de propietario de una estrategia de 5 árboles, la prueba del
correo del pedido sin cuenta (buyer@example.com, el que pone el PayPal simulado), un enlace nuevo, las favoritas y sus
avisos, una sesión que caduca en otra pestaña y una contraseña mala.

### 10.1 «Mis estrategias» sin sesión — ✅

- **Qué se hace:** Pulsar «Mis estrategias» en la barra
- **Qué sale:** va a /login?next=/mine: tuisku Entrar Entra con tu cuenta: es la misma en todas nuestras herramientas. Correo Contraseña ¿Olvidaste tu contraseña? Entrar Entrar con un enlace por correo Entrar con una llave de acceso ¿No tie

![10.1 «Mis estrategias» sin sesión](capturas/e10_01_login_next_mine.png){width=80%}

### 10.2 «Regístrate aquí» y cuenta nueva — ✅

- **Qué se hace:** «Regístrate aquí» (/register?next=/mine), lucia.compras@pruebas.test y una contraseña inventada
- **Qué sale:** llega a /mine: Mis estrategias Todo lo que has comprado o descargado, con su enlace. L Has entrado como lucia.compras@pruebas.test Salir ¿Compraste sin cuenta? Lo que se compró o descargó con un correo aparece aquí cuando confirmas que ese correo es tuyo: te mandamos un enla

![10.2 «Regístrate aquí» y cuenta nueva](capturas/e10_02_registro.png){width=80%}

### 10.3 Mis estrategias de una cuenta nueva — ✅

- **Qué se hace:** Mirar la página
- **Qué sale:** Mis estrategias Todo lo que has comprado o descargado, con su enlace. L Has entrado como lucia.compras@pruebas.test Salir ¿Compraste sin cuenta? Lo que se compró o descargó con un correo aparece aquí cuando confirmas que ese correo es tuyo: te mandamos un enlace. También hace falta para recibir los
- **Nota:** Sin compras: ni lista ni «Añádela a TradingView»; sin favoritas, «Pulsa el corazón…».

![10.3 Mis estrategias de una cuenta nueva](capturas/e10_03_mine_vacia.png){width=80%}

### 7c.1 Comprar con la sesión abierta — ✅

- **Qué se hace:** Añadir ADBE 2CM0 y SOLUSDT 2CV0 desde sus fichas; «Pagar» en la tienda
- **Qué sale:** ¡Gracias! El pago se ha completado. Tus estrategias están listas para descargar. Total pagado 142,00 US$ Pagado con PayPal · Pedido FAKE-F2A68032FF0F Cada enlace vale 7 días y hasta 10 descargas. También están en Mis estrategias. Descargar todo Adobe · ADBE 2CM0 · Chaikin Money Flow + Money Flow Ind

![7c.1 Comprar con la sesión abierta](capturas/e10_04_gracias_con_cuenta.png){width=80%}

### 7c.2 «Ya es tuya» en Lite — ✅

- **Qué se hace:** Volver a la tienda y buscar «2CM0»
- **Qué sale:** +0,28 % Backtest Tasa de acierto 52,78 % 36 operaciones 1Day · NASDAQ C Ficha técnica Cómo decide Ya es tuya · Descargar

![7c.2 «Ya es tuya» en Lite](capturas/e10_05_ya_es_tuya_lite.png){width=80%}

### 7c.3 Un carrito que lleva algo que ya es de la cuenta — ✅

- **Qué se hace:** Poner en el carrito (como otra pestaña) ADBE 2CM0, ya comprada, y NVDA 1M00; recargar
- **Qué sale:** aviso «Carrito actualizado Lo que ya es tuyo no se vuelve a cobrar: lo hemos quitado del carrito. Está en Mis estrategias. »; carrito ['NVDA_1Day_1M00_7ade4419']

![7c.3 Un carrito que lleva algo que ya es de la cuenta](capturas/e10_06_carrito_actualizado.png){width=80%}

### 7c.4 «Cómo decide» como propietario (ADBE 2CM0, 5 árboles) — ✅

- **Qué se hace:** Abrir su árbol con la sesión de quien la compró; elegir el árbol 3
- **Qué sale:** «Vista de propietario: este es el árbol completo. Descarga el script para usarlo en TradingView.», con «Descargar .pine»; «Árbol 1 del bosque» y los botones 2, 3, 4 y 5; «La estrategia combina 5 árboles como este…»; el resultado del árbol dice «Comprar +1,00» con los niveles del script completo

![7c.4 «Cómo decide» como propietario (ADBE 2CM0, 5 árboles)](capturas/e10_07_propietario_5_arboles.png){width=80%}

### 10.4 «¿Compraste sin cuenta?» con el correo vacío y mal escrito — ✅

- **Qué se hace:** Vaciar el campo + Intro; «hola@» + Intro
- **Qué sale:** Vacío: no se manda; «hola@»: «Eso no parece un correo electrónico.» bajo el campo, con el borde rojo

![10.4 «¿Compraste sin cuenta?» con el correo vacío y mal escrito](capturas/e10_08_prueba_correo_mal.png){width=80%}

### 10.5 Pedir el enlace para buyer@example.com (el correo del pedido sin cuenta) — ✅

- **Qué se hace:** Escribir buyer@example.com y «Enviarme el enlace»
- **Qué sale:** «Hecho. Revisa ese correo: el enlace vale 24 horas.»; correo: Confirma tu correo en Edgefolio → buyer@example.com

![10.5 Pedir el enlace para buyer@example.com (el correo del pedido sin cuenta)](capturas/e10_09_prueba_enviada.png){width=80%}

### 10.6 Abrir el enlace y «Sí, … es mío» — ✅

- **Qué se hace:** Abrir el enlace del .eml; pulsar el botón
- **Qué sale:** pregunta: «Sí, buyer@example.com es mío»; después, la lista: ABNB sí, AMZN sí (antes: ABNB no)

![10.6 Abrir el enlace y «Sí, … es mío»](capturas/e10_10_prueba_confirmar.png){width=80%}

### 10.7 Mis estrategias con lo comprado con y sin cuenta — ✅

- **Qué se hace:** Mirar la lista
- **Qué sale:** Mis estrategias Todo lo que has comprado o descargado, con su enlace. L Has entrado como lucia.compras@pruebas.test Salir ¿Compraste sin cuenta? Lo que se compró o descargó con un correo aparece aquí cuando confirmas que ese correo es tuyo: te mandamos un enlace. También hace falta para recibir los avisos de tus favoritas. Correo Enviarme el enlace Privacidad Adobe · ADBE 2CM0 · Chaikin Money Flow + Money Flow Index · 1Day Comprada el 14 nov 2026 Pedido FAKE-F2A68032FF0F Enlace válido 7 días más

![10.7 Mis estrategias con lo comprado con y sin cuenta](capturas/e10_11_mine_con_todo.png){width=80%}

### 10.8 El mismo enlace otra vez (debe fallar) — ✅

- **Qué se hace:** Abrir otra vez el enlace ya usado
- **Qué sale:** test Salir ¿Compraste sin cuenta? Ese enlace de confirmación ha caducado, ya se usó o es de otra cuenta.

![10.8 El mismo enlace otra vez (debe fallar)](capturas/e10_12_prueba_otra_vez.png){width=80%}

### 10.9 «Pedir un enlace nuevo» para el enlace gastado — ✅

- **Qué se hace:** Pulsar «Pedir un enlace nuevo» (1 en la lista)
- **Qué sale:** ['Enlace válido 7 días más', 'Enlace válido 7 días más', 'Enlace válido 7 días más', 'Enlace válido 7 días más']

![10.9 «Pedir un enlace nuevo» para el enlace gastado](capturas/e10_13_enlace_nuevo.png){width=80%}

### 10.10 Favoritas: encender los avisos — ✅

- **Qué se hace:** En Mis estrategias, pulsar «Versión nueva» y «Bajada de precio» de la favorita (SNOW 1BOL, que pasó del navegador a la cuenta al entrar)
- **Qué sale:** la cuenta guarda SNOW_1Day_1BOL_7abec5de: {'bd': False, 'nv': True, 'pd': True}
- **Nota:** Los correos de los avisos sólo van a un correo demostrado en la tienda: la cuenta no ha demostrado el suyo (sólo buyer@example.com).

![10.10 Favoritas: encender los avisos](capturas/e10b_01_favoritas_avisos.png){width=80%}

### 10.11 Sesión caducada (salir en otra pestaña) y tocar un aviso — ✅

- **Qué se hace:** En otra pestaña, «Salir» (POST /logout); en esta, pulsar «En un pack»
- **Qué sale:** logout 200; aviso «No se pudo hacer Tu sesión ha caducado. Vuelve a entrar para seguir. »; la página sigue en /mine

![10.11 Sesión caducada (salir en otra pestaña) y tocar un aviso](capturas/e10b_02_sesion_caducada.png){width=80%}

### 10.11b El ♥ con la sesión caducada — ✅

- **Qué se hace:** Pulsar el corazón de la favorita
- **Qué sale:** aviso «No se pudo hacer Tu sesión ha caducado. Vuelve a entrar para seguir. »; la favorita sigue en la lista: sí

### 10.12 Entrar con una contraseña mala (debe fallar) — ✅

- **Qué se hace:** Correo bueno, contraseña mala
- **Qué sale:** tuisku Entrar Entra con tu cuenta: es la misma en todas nuestras herramientas. Ese correo y esa contraseña no coinciden Correo Contraseña ¿Olvidaste tu contrase

![10.12 Entrar con una contraseña mala (debe fallar)](capturas/e10_16_login_malo.png){width=80%}

### 10.12b Entrar con un enlace por correo (núcleo 0.26) — ✅

- **Qué se hace:** En /login?next=/mine, «Entrar con un enlace por correo» (/cuenta/enlace?next=/mine); el correo de marta.movil@pruebas.test; abrir el enlace del .eml en otro navegador y pulsar «Entrar»
- **Qué sale:** «Si m•••@pruebas.test puede entrar aquí, le hemos mandado un enlace…»; el correo «Tu enlace para entrar en tuisku» trae el enlace y el código de 8 cifras; abierto en otro navegador y pulsado «Entrar», lleva a /cuenta («Mi cuenta»), con la sesión abierta
- **Nota:** Va a «Mi cuenta» y no a /mine porque la cuenta tenía contraseña y entra por primera vez con el enlace: la contraseña deja de valer y el núcleo lleva a «Mi cuenta», como dice la guía (§8, «Entrar»). Entrar así demuestra el correo para el núcleo, no para la tienda.

![10.12b Entrar con un enlace por correo (núcleo 0.26)](capturas/e10c_02_enlace_abierto.png){width=80%}

### 10.13 «Añádela a TradingView» y «Salir» — ✅

- **Qué se hace:** En Mis estrategias, «Añádela a TradingView»; Esc; «Salir»
- **Qué sale:** El tutorial de instalación (paso 1 de 5, con ADBE 2CM0); «Salir» lleva a la tienda y la barra vuelve a «Entrar»

![10.13 «Añádela a TradingView» y «Salir»](capturas/e10_17_salir.png){width=80%}

### 10.14 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §10
- **Qué sale:** Dos errores de recursos, los dos esperados: un 409 (el carrito con ADBE 2CM0 ya comprada, `errAlreadyOwned`, 7c.3) y un 401 (la sesión cerrada en otra pestaña, 10.11)

## 11 · Mis datos: descargar y borrar la cuenta

Lo del núcleo (0.30) con la parte de la tienda (`edgefolio/your_data.py`). La cola del núcleo pasa cada 5 minutos;
aquí se sirvió a mano con `flask --app app zt privacy run`.

### 11.1 El menú de la cuenta y «Mi cuenta» — ✅

- **Qué se hace:** Pulsar el correo de la barra; «Mi cuenta»
- **Qué sale:** menú: «Edgefolio Estrategias de TradingView Lite Pro Mis estrategias ? Ver tutorial Conectar TradingView EUR Idioma ES Español ▾ L lucia.compras@pruebas.test ▾ lucia.c»; Mi cuenta: «Volver a la app L lucia.compras@pruebas.test Tu cuenta, la misma en todas nuestras herramientas. Mi cuenta Créditos Mis documentos Mis datos Segundo factor IDENTIDAD Correo lucia.compras@pruebas.test »

![11.1 El menú de la cuenta y «Mi cuenta»](capturas/e11_01_menu_cuenta.png){width=80%}

### 11.2 «Mis datos» — ✅

- **Qué se hace:** Abrir /cuenta/datos (desde «Mi cuenta» → «Mis datos»)
- **Qué sale:** Dos cajas del núcleo: «Descargar mis datos» (un .zip con lo de cada herramienta, «Tarda unos minutos: te avisamos por correo y lo dejamos 7 días en Mis documentos») y «Borrar mi cuenta» (qué se queda sin nombre ni correo: las compras que pide la ley)

![11.2 «Mis datos»](capturas/e11_02_mis_datos.png){width=80%}

### 11.3 «Descargar mis datos»: el zip, en «Mis documentos» — ✅

- **Qué se hace:** «Pedir mis datos»; servir la cola del núcleo (`flask --app app zt privacy run`, sin esperar sus 5 minutos); «Mis documentos» → el zip
- **Qué sale:** «Listos: en «Mis documentos» hasta el 21/11/2026»; datos-1.zip: 19 ficheros, de la tienda ['edgefolio/orders.json', 'edgefolio/downloads.json', 'edgefolio/free_downloads.json', 'edgefolio/favourites.json', 'edgefolio/email_proofs.json', 'edgefolio/news.json', 'edgefolio/mailboxes.json']; enlaces, tokens o hashes dentro: ninguno
- **Nota:** Lleva lo comprado con la sesión y lo de buyer@example.com, el correo que la cuenta demostró.

```
{
 "edgefolio/orders.json": [
  {
   "paypal_id": "FAKE-9DBFF0346D19",
   "user_id": null,
   "items": [
    "ABNB - 1Day - 1SUP - 4720f882",
    "AMZN - 1Day - 1SQU - 410290db"
   ],
   "code": "demo20",
   "total": "110.40",
   "currency": "USD",
   "status": "PAID",
   "payer": "buyer@example.com",
   "email": "buyer@example.com",
   "lines": {
    "items": [
     {
      "id": "ABNB_1Day_1SUP_4720f882",
      "price": "55.20"
     },
     {
      "id": "AMZN_1Day_1SQU_410290db",
      "price": "55.20"
     }
    ],
    "bundles": [],
    "pack": null
   },
   "created_at": "2026-11-14T19:34:07.806700Z"
  },
  {
…
```

![11.3 «Descargar mis datos»: el zip, en «Mis documentos»](capturas/e11b_01_mis_documentos.png){width=80%}

### 11.4 «Borrar mi cuenta» — ✅

- **Qué se hace:** «Borrar mi cuenta…», la contraseña, «Borrar mi cuenta para siempre» sin marcar la casilla y, después, con «Entiendo que no se puede deshacer»
- **Qué sale:** Sin la casilla no sigue (se queda en la confirmación); con ella: /cuenta/borrada «Tu cuenta se ha borrado Cada herramienta borra lo suyo en los próximos minutos. Lo que este navegador guardaba de nuestras herramientas se vacía ahora. Se queda, sin tu nombre ni tu correo: el histori»

![11.4 «Borrar mi cuenta»](capturas/e11b_04_borrar_hecho.png){width=80%}

### 11.5 Lo que queda en la base de datos — ✅

- **Qué se hace:** Contar las filas de la cuenta antes y después (y servir la cola otra vez)
- **Qué sale:** Antes: 1 pedido de la cuenta, 1 favorita, 1 gratis y 1 prueba de correo. Después: el pedido sigue (user_id de la cuenta), con email, payer y buyer_hash vacíos (''); favoritas, gratis y pruebas, 0. El pedido sin cuenta de buyer@example.com, el correo que la cuenta demostró, también sigue y también sin correo, payer ni hash. La cuenta del núcleo queda como «closed-1-…@closed.zlecitool.invalid». `zt privacy status`: «Nada pendiente».
- **Nota:** Los pedidos se quedan (los pide la ley fiscal) sin correo; lo demás se va (CLAUDE.md, regla 23).

```
('FAKE-9DBFF0346D19', user_id=None, email='', payer='', buyer_hash='', 'PAID')
('FAKE-F2A68032FF0F', user_id=1,    email='', payer='', buyer_hash='', 'PAID')
```

### 11.6 Entrar con la cuenta borrada (debe fallar) — ✅

- **Qué se hace:** Correo y contraseña de la cuenta borrada
- **Qué sale:** /login: «tuisku Entrar Entra con tu cuenta: es la misma en todas nuestras herramientas. Ese correo y esa contraseña no coinciden Correo Contraseña ¿Olvidaste tu contrase»

![11.6 Entrar con la cuenta borrada (debe fallar)](capturas/e11b_05_entrar_borrada.png){width=80%}

## 12 · Idioma

El menú del núcleo, sin recargar: inglés, árabe (de derecha a izquierda), chino e hindi.

### 12.1 Español → inglés — ✅

- **Qué se hace:** Menú del idioma → English
- **Qué sale:** recarga: no; «SNOW · 1BOL +0.40% ADBE · 2BV0 +0.34% META · 2BB0 +0.32% AMD · 1M00 +0.28% CRWD · 1SQU +0.27% NVDA · 1M00 +0.26% PYPL · »; moneda «USD» (aria-disabled true); título «Edgefolio · TradingView strategies»

![12.1 Español → inglés](capturas/e12_01_ingles.png){width=80%}

### 12.2 Árabe — ✅

- **Qué se hace:** Menú del idioma → العربية
- **Qué sale:** dir=rtl, la página de derecha a izquierda, con cifras latinas («+0.40%») y los precios en riales («≈ 274 ر.س.‏» en la ficha)

![12.2 Árabe](capturas/e12_02_arabe.png){width=80%}

### 12.3 Cómo decide en árabe — ✅

- **Qué se hace:** Abrir el árbol de SNOW 1BOL
- **Qué sale:** desborde lateral 0 px; «العودة إلى المتجر Snowflake · SNOW فتح في TradingView 1Day NYSE 1BOL ≈ ‏274 ر.س.‏ أضف إلى السلة فتح في علامة تبويب جديدة»

![12.3 Cómo decide en árabe](capturas/e12_03_arabe_arbol.png){width=80%}

### 12.4 La ficha en chino — ✅

- **Qué se hace:** Menú del idioma → zh; ficha de SNOW 1BOL; bajar a «Sobre el indicador»
- **Qué sale:** La barra, la ficha, la vista previa y los formatos en chino («你购买的是：完整脚本», «脚本其余部分在购买后提供»), la moneda CNY; quedan en latino los nombres, los tickers y el código Pine

![12.4 La ficha en chino](capturas/e12_04_ficha_zh.png){width=80%}

### 12.5 La ficha en hindi — ✅

- **Qué se hace:** Menú del idioma → hi; ficha de SNOW 1BOL; bajar a «Sobre el indicador»
- **Qué sale:** Lo mismo en hindi, con la moneda INR; quedan en latino los nombres, los tickers y el código Pine

![12.5 La ficha en hindi](capturas/e12_05_ficha_hi.png){width=80%}

### 12.6 Recargar recuerda el idioma; volver al español — ✅

- **Qué se hace:** Recargar en hindi; elegir Español
- **Qué sale:** tras recargar lang=hi; ahora lang=es

### 12.7 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §12
- **Qué sale:** ninguno

## 13 · Móvil (390×844, táctil)

Chromium emulando un teléfono (`is_mobile`, `has_touch`, escala 2). Los toques, con `tap()`; el deslizamiento del
recorrido, con toques de verdad de Chromium (CDP `Input.dispatchTouchEvent`).

### 13.1 El recorrido en el móvil, deslizando con el dedo — ✅

- **Qué se hace:** Abrir / en un teléfono; deslizar la imagen con el dedo a la izquierda y después a la derecha (toques de Chromium por CDP)
- **Qué sale:** «× Paso 1 de 3 Elige » → deslizar a la izquierda → «× Paso 2 de 3 Lee la» → a la derecha → «× Paso 1 de 3 Elige »

![13.1 El recorrido en el móvil, deslizando con el dedo](capturas/e13b_01_movil_tour_deslizado.png){width=45%}

### 13.2 Lite en el móvil: barras de arriba y de abajo — ✅

- **Qué se hace:** Cerrar el recorrido; mirar la página
- **Qué sale:** barra de abajo «Tienda Buscar Carrito Mías» (61 px); barra de arriba 165 px; desborde lateral 0 px

![13.2 Lite en el móvil: barras de arriba y de abajo](capturas/e13_02_movil_lite.png){width=45%}

### 13.3 El carrito flotante y Comparar sobre la barra de abajo — ✅

- **Qué se hace:** Tocar «Comprar» en una tarjeta y «Comparar» en otra
- **Qué sale:** Comparar · 1 Carrito · 1 ¿Tienes un código? ≈ 67 € Pagas 73,00 US$ con PayPal Pagar PayPal: nunca vemos tu tarjeta Enlaces: 7 días, 10 descargas Factura por correo sales@tuisku.ai

![13.3 El carrito flotante y Comparar sobre la barra de abajo](capturas/e13_03_movil_carrito.png){width=45%}

### 13.4 Pro en el móvil y «Buscar» de la barra de abajo — ✅

- **Qué se hace:** Pasar a Pro; tocar «Buscar»
- **Qué sale:** el foco va al buscador de pro; desborde lateral 0 px

![13.4 Pro en el móvil y «Buscar» de la barra de abajo](capturas/e13_04_movil_pro_buscar.png){width=45%}

### 13.5 «Carrito» de la barra de abajo en Pro — ✅

- **Qué se hace:** Tocar «Carrito»
- **Qué sale:** la franja del carrito a 165 px de arriba

![13.5 «Carrito» de la barra de abajo en Pro](capturas/e13_05_movil_pro_carrito.png){width=45%}

### 13.6 La ficha en el móvil — ✅

- **Qué se hace:** Abrir la ficha de SNOW 1BOL
- **Qué sale:** desborde lateral 0 px; «Volver a la tienda Snowflake · SNOW Abrir en TradingView 1Day NYSE 1BOL ≈ 67 € En el carrito Abrir en otra pestaña Favor»

![13.6 La ficha en el móvil](capturas/e13_06_movil_ficha.png){width=45%}

### 13.7 Cómo decide en el móvil: tocar un resultado — ✅

- **Qué se hace:** Abrir el árbol; tocar una caja de resultado
- **Qué sale:** «Vender · Señal muy fuerte (−1,00) × Vende cuando se cumplen estas 2 condiciones a la vez: Banda de Bollinger inferior 0,347 o menos Banda de»; desborde lateral 0 px

![13.7 Cómo decide en el móvil: tocar un resultado](capturas/e13_07_movil_arbol.png){width=45%}

### 13.8 La gratis en el móvil — ✅

- **Qué se hace:** Tocar «Descargar» en PYPL 1MAC
- **Qué sale:** el diálogo mide 358 px; «Enviarme el enlace» a la vista: True

![13.8 La gratis en el móvil](capturas/e13_08_movil_gratis.png){width=45%}

### 13.9 Tumbado (844×390) — ✅

- **Qué se hace:** Girar el teléfono con el diálogo abierto
- **Qué sale:** «Enviarme el enlace» se alcanza: True

![13.9 Tumbado (844×390)](capturas/e13_09_movil_tumbado.png){width=80%}

### 13.10 Pagar en el móvil (con cuenta nueva) y Gracias — ✅

- **Qué se hace:** Abrir / en un teléfono; deslizar la imagen con el dedo a la izquierda y después a la derecha (toques de Chromium por CDP)
- **Qué sale:** «× Paso 1 de 3 Elige » → deslizar a la izquierda → «× Paso 2 de 3 Lee la» → a la derecha → «× Paso 1 de 3 Elige »

![13.10 Pagar en el móvil (con cuenta nueva) y Gracias](capturas/e13b_01_movil_tour_deslizado.png){width=45%}

### 13.11 «Mías» en la barra de abajo — ✅

- **Qué se hace:** Abrir / en un teléfono; deslizar la imagen con el dedo a la izquierda y después a la derecha (toques de Chromium por CDP)
- **Qué sale:** «× Paso 1 de 3 Elige » → deslizar a la izquierda → «× Paso 2 de 3 Lee la» → a la derecha → «× Paso 1 de 3 Elige »

![13.11 «Mías» en la barra de abajo](capturas/e13b_01_movil_tour_deslizado.png){width=45%}

### 13.12 En árabe, ninguna pantalla se desplaza de lado — ✅

- **Qué se hace:** Abrir / en un teléfono; deslizar la imagen con el dedo a la izquierda y después a la derecha (toques de Chromium por CDP)
- **Qué sale:** «× Paso 1 de 3 Elige » → deslizar a la izquierda → «× Paso 2 de 3 Lee la» → a la derecha → «× Paso 1 de 3 Elige »

![13.12 En árabe, ninguna pantalla se desplaza de lado](capturas/e13b_01_movil_tour_deslizado.png){width=45%}

### 13.13 Consola del navegador — ✅

- **Qué se hace:** Abrir / en un teléfono; deslizar la imagen con el dedo a la izquierda y después a la derecha (toques de Chromium por CDP)
- **Qué sale:** «× Paso 1 de 3 Elige » → deslizar a la izquierda → «× Paso 2 de 3 Lee la» → a la derecha → «× Paso 1 de 3 Elige »

![13.13 Consola del navegador](capturas/e13b_01_movil_tour_deslizado.png){width=45%}

## 14 · Lo que debe fallar

Además de los casos que ya salieron arriba (una búsqueda sin resultados, 3.5; filtros que no dan nada, 4.5 y 4.10; un
código malo, 7.2; «Pagar» con el carrito vacío, 7.8; el pago cancelado, 7.9; un enlace gastado, 8.8; correos mal
escritos, 9.2 y 10.4; una prueba de correo usada, 10.8; la sesión caducada, 10.11; la contraseña mala, 10.12; entrar
con una cuenta borrada, 11.6): direcciones que no existen, pedidos y enlaces inventados, y la API a mano.

### 14.1 Una estrategia que no existe: /s/NOEXISTE — ✅

- **Qué se hace:** Abrir la dirección
- **Qué sale:** 302 → /; la tienda, aviso: «ninguno»
- **Nota:** La guía: 302 a la tienda, sin aviso.

![14.1 Una estrategia que no existe: /s/NOEXISTE](capturas/e14_01_s_noexiste.png){width=80%}

### 14.2 Un enlace antiguo que no existe: /#s=NOEXISTE — ✅

- **Qué se hace:** Abrir la dirección
- **Qué sale:** aviso «No se pudo hacer No encontramos esa estrategia. »

![14.2 Un enlace antiguo que no existe: /#s=NOEXISTE](capturas/e14_02_hash_noexiste.png){width=80%}

### 14.3 Un enlace antiguo que sí existe: /#s=SNOW_1Day_1BOL_7abec5de — ✅

- **Qué se hace:** Abrir la dirección
- **Qué sale:** /#s=SNOW_1Day_1BOL_7abec5de; título «Snowflake · SNOW · 1BOL · 1Day · Edgefolio»

### 14.4 Direcciones inventadas o con la barra final — ✅

- **Qué se hace:** Pedir cada una
- **Qué sale:** /s/SNOW_1Day_1BOL_7abec5de/ → 404, /mine/ → 404, /thanks/ → 404, /precios → 404, /admin.php → 404, /api/nada → 404, /s/SNOW_1Day_1BOL_7abec5de/tree/x → 404, /../etc/passwd → 404; la página: «Esta página no existe. Volver a la app»

![14.4 Direcciones inventadas o con la barra final](capturas/e14_03_url_inventada.png){width=80%}

### 14.5 Gracias sin pedido y con un pedido inventado — ✅

- **Qué se hace:** Abrir /thanks y /thanks?token=FAKE-NOEXISTE
- **Qué sale:** sin token → /; inventado → / y «No se pudo hacer No encontramos ese pedido. »

![14.5 Gracias sin pedido y con un pedido inventado](capturas/e14_04_thanks_inventado.png){width=80%}

### 14.6 Un enlace de descarga inventado, abierto en la pestaña — ✅

- **Qué se hace:** Abrir /api/download/xyz123
- **Qué sale:** / y «No se pudo hacer No lo encontramos. Puede que el enlace sea antiguo o que ya no exista. »

![14.6 Un enlace de descarga inventado, abierto en la pestaña](capturas/e14_05_descarga_inventada.png){width=80%}

### 14.7 La API a mano: lo que debe rechazar — ✅

- **Qué se hace:** POST a /api/quote, /api/orders, /api/free, /capture y /api/mine/renew con datos malos
- **Qué sale:** sin CSRF: 400 errStaleForm · un id que no existe: 400 errUnknownItems · un pack de 4: 400 errPackSize · dos packs que comparten estrategia: 200 {"bundles": [{"key": "top5", "price": "211.65"}], "code_rate · un lote que no existe: 400 errUnknownBundles · una gratis en el carrito: 200 {"bundles": [], "code_rate": "0", "code_status": "", "discou · pedido vacío: 400 errCartEmpty · cuerpo que no es JSON: 400 errRequest · una gratis de pago: 400 errNotFree · cobrar un pedido inventado: 404 errUnknownOrder · renovar sin sesión: 401 errLoginRequired
- **Nota:** Ninguno da un 500: cada rechazo es una clave del diccionario (regla 15). Repetir un lote cuenta una vez (no hay dos lotes del catálogo que compartan estrategia para probar `errBundleOverlap`). Además: pedido con sólo una gratis: 400 errNothingToPay; un código de 500 caracteres: 400 errRequest.

### 14.8 El catálogo con parámetros raros — ✅

- **Qué se hace:** GET /api/strategies con size=1000, page=-1, page=abc, win_min=abc, sort y tab inventados, q de 300…
- **Qué sale:** size=1000: 400 errRequest · page=-1: 400 errRequest · page=abc: 400 errRequest · win_min=abc: 400 errRequest · sort=nada: 400 errRequest · tab=nada: 400 errRequest · sym=: 200 total 0, size 25 · q=xxxxxxxxxxxxxxxxxx: 400 errRequest · ind_lang=klingon: 200 total 94, size 25

### 14.9 Consola del navegador — ✅

- **Qué se hace:** Errores de la consola durante §14
- **Qué sale:** [('error', 'Failed to load resource: the server responded with a status of 404 (NOT FOUND)'), ('error', 'Failed to load resource: the server responded with a status of 404 (NOT FOUND)'), ('error', 'Failed to load resource: the server responded with a status of 404 (NOT FOUND)')]
- **Nota:** Los 404 y los avisos de esta sección son los esperados.

## 15 · Las pruebas del repo, su recorrido y la CI

`pytest` en este Windows, antes y después de los arreglos; `tools/screenshots.py`, el recorrido de punta a punta del
propio repo (con `OUT` en la carpeta del informe, para no tocar `docs/img`); y la CI de GitHub.

### 15.1 `pytest` antes de tocar nada — ❌

- **Qué se hace:** `python -m pytest -q` en el venv, con el clon recién puesto en `_ztool_dev`
- **Qué sale:** 7 mal, 330 bien, 1 saltada (los scripts de pago del catálogo no estaban en `STRATEGIES_DIR` de la prueba). Las 7 son de Windows: 5 de `test_design_update.py` (`tools/design_update.py` se cae al escribir «↗» en la consola cp1252 y, arreglado eso, cree que cambian 8 ficheros que sólo tienen `\r\n`), `test_free.py` (la prueba escribe el script con `\r\n`) y `test_publish.py` (crear un enlace simbólico pide un privilegio de Windows)

```
FAILED tests/test_design_update.py::test_an_export_like_the_last_one_changes_nothing
FAILED tests/test_design_update.py::test_a_design_change_reaches_the_adapted_view
FAILED tests/test_design_update.py::test_an_october_export_like_the_last_one_changes_nothing
FAILED tests/test_design_update.py::test_a_new_vendor_copy_reaches_docs_design
FAILED tests/test_design_update.py::test_a_note_the_shop_does_not_have_yet_comes_whole
FAILED tests/test_free.py::test_claim_emails_a_link_to_the_script_and_its_zip
FAILED tests/test_publish.py::test_what_cannot_be_published_safely_is_refused
7 failed, 330 passed, 1 skipped in 283.21s (0:04:43)
```

### 15.2 `pytest` después de los arreglos — ✅

- **Qué se hace:** La suite entera, con el clon limpio (sin `levels.json`), contra el núcleo fijado (0.31.2) y, en un venv aparte, contra el `_ztool_dev` del núcleo (0.35.0), que es lo que usa la CI
- **Qué sale:** Núcleo 0.31.2: 338 bien, 1 saltada y 1 mal, `test_tree.py::test_the_tree_tab_its_names_languages_cart_and_owner_views`, sólo porque estaba `catalogue/levels.json` del import; quitado, `test_tree.py` da 5 de 5. Otra vuelta entera (con el renombre de «Pendiente», 0): 338 bien y 1 mal por azar (`net::ERR_UNSAFE_PORT`, el puerto 1720), que repetida pasa 3 de 3. Núcleo 0.35.0: con la clave renombrada, 337 bien, 1 saltada y 2 mal (`test_site.py`, la cabecera `Referrer-Policy`; `test_texts.py`, `?lang=` en JSON); sin el renombre, la app no arranca
- **Nota:** Con el núcleo que fija la tienda (0.31.2), en verde. Con `catalogue/levels.json` en el clon (lo deja el import) falla `test_tree.py::test_the_tree_tab_its_names_languages_cart_and_owner_views`, que da por hecho que el visitante no tiene niveles («Pendiente», 2). Con el núcleo 0.35.0 quedan tres cosas por adaptar («Pendiente», 0).

### 15.3 `tools/screenshots.py`, el recorrido del propio repo — ✅

- **Qué se hace:** `OUT=`<informe>`/capturas/repo_screenshots python tools/screenshots.py`, con el servidor en marcha
- **Qué sale:** Termina sin parar en ningún paso, con «console errors: 0»: 36 capturas (carrito con código, filtros, compra sin cuenta, descarga, alta y prueba del correo, comparar, pack, gratis, tres idiomas, móvil y «Ya es tuya»). Están en `capturas/repo_screenshots/`

![15.3 `tools/screenshots.py`, el recorrido del propio repo](capturas/repo_screenshots/edgefolio_es_owned.png){width=45%}

### 15.4 La CI de GitHub — ❌

- **Qué se hace:** `gh run list --branch _ztool_dev` tras cada push
- **Qué sale:** Run 43634740559 (ed56698f y 8c961a1e): rojo en 1 min 16 s, «1 failed, 129 passed, 1 skipped, 209 errors»: `DictionaryError: … repite claves del núcleo: mailReceiptSubject`. La anterior en verde era del 27 oct (03d7be12), con el núcleo de entonces
- **Nota:** Rojo, y no por estos commits: la CI de `_ztool_dev` instala el `_ztool_dev` del núcleo, que desde la 0.35 tiene una clave `mailReceiptSubject` igual que la de la tienda, y la app no arranca. Desde el 27 oct no se había subido nada a la tienda, así que nadie lo había visto. Con el renombre preparado quedan otros dos fallos de la 0.35: es subir el núcleo («Pendiente», 0), y no se subió nada más.

## Arreglos (en `_ztool_dev`, con `git pull --rebase` antes del push)

Sólo fallos puntuales; ninguno toca el núcleo, `docs/` ni `_ztool_main`, y no hay etiquetas.

| Commit | Qué | La prueba que fallaba sin él |
|---|---|---|
| `ed56698f` | `tools/design_update.py` en Windows: la consola cp1252 ya no lo tira al escribir «↗» (sale «?»; con `--apply` se caía después de escribir, a medio contar), y un fichero que sólo cambia en el fin de línea (`\r\n` de un clon con `core.autocrlf`) no cuenta como cambio | `test_a_console_that_is_not_utf8_gets_the_report_too` y `test_a_windows_checkout_with_crlf_is_not_a_change` (nuevas; fallan también en Linux sin el arreglo), y 5 de `test_design_update.py` que fallaban en Windows |
| `8c961a1e` | Dos pruebas que suponían Linux: el script de la gratis se escribe en bytes (con `write_text`, Windows le ponía `\r\n`) y el enlace simbólico de `test_publish` se prueba sólo donde el sistema deja crearlo | `test_claim_emails_a_link_to_the_script_and_its_zip` y `test_what_cannot_be_published_safely_is_refused`, en Windows |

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
  `DISCOUNT_CODES=demo20=0.20` y `STRATEGIES_DIR=…\tuisku_strategy_scripts\strategies` (sólo se lee).
- **Un segundo venv**, sólo para probar contra el núcleo 0.35.0 (`_ztool_dev`, instalado por pip desde git, sin tocar el
  clon compartido de `zlecitool-core`, que sigue en `main`): `%TEMP%\claude\…\scratchpad\venv_core_dev`. Se puede
  borrar.
- **Los datos** de la prueba (SQLite, los `.eml`, las miniaturas y los 94 scripts con tuisku.eu que copió el import), en
  `%TEMP%\claude\…\scratchpad\edgefolio_datos`: se pueden borrar.
- **El servidor** `python app.py` en **http://localhost:5105**, en marcha, lanzado oculto con `Start-Process` (su
  salida, en `resultados/servidor_5105_final.log`). Para pararlo: `Stop-Process` de los `python.exe app.py` de
  `tuisku_strategy_store` (el del venv y su hijo, el del recargador). Sirve el clon tal cual: sin `levels.json` y con
  los scripts de `tuisku_strategy_scripts`. Los de 5101–5103 y los de las otras herramientas no se tocaron.
- **`..\tuisku_strategy_generator\d_result`** y **`..\tuisku_strategy_scripts`**: sólo se leyeron (la huella de
  `d_result\package` es la misma antes y después).

## Cómo repetirlo

```
cd C:\Users\leci\Documents\tuisku\tuisku_strategy_store
git switch _ztool_dev && git pull
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt pytest pandas playwright
copy .env.example .env      (y dentro: FLASK_SECRET_KEY, ZLECITOOL_DATA_DIR, ZLECITOOL_PUBLIC_URL=http://localhost:5105)
.venv\Scripts\python app.py                       (http://localhost:5105)
```

- **El catálogo:** `flask --app app edgefolio import ..\tuisku_strategy_generator\d_result\package --scripts
  ..\tuisku_strategy_generator\d_result\pine_TW_b`, y después `git restore static/assets/previews` (ver
  «Pendiente», 1) y reiniciar la tienda. Para servir los scripts del producto, `STRATEGIES_DIR` a
  `..\tuisku_strategy_scripts\strategies`.
- **Los recorridos:** `scripts\s01_antes.py` y `s01_import.py`, después `s02_llegar.py` … `s14_fallos.py` (cada uno deja
  sus pasos en `resultados\eNN.json` y sus capturas en `capturas\`), con el venv de la tienda:
  `..\..\tuisku_strategy_store\.venv\Scripts\python s02_llegar.py`. `s06_arbol.py antes|despues`; `s10_cuenta.py`
  antes que `s11b_datos.py` (que borra esa cuenta). Los `p*.py` apuntan lo revisado a mano en las capturas.
- **El informe:** `python scripts\informe.py` escribe `INFORME.md`; `scripts\exportar_pdf.py` lo pasa a PDF con md_pdf
  (5102), como en la prueba de cv_lin, md_pdf y exam_c1.
- **Las pruebas del repo:** `.venv\Scripts\python -m pytest -q` (unos 5 minutos) y, con el servidor en marcha,
  `set OUT=<carpeta> && .venv\Scripts\python tools\screenshots.py`.
