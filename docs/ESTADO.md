# Edgefolio status

What is done, what is missing and what is asked of the core (the core's `docs/estandar/DOCS.md`, §1). It starts on
2026-11-15, with the logs round; earlier work is in the README ("What changed since the FastAPI version" and "Before
selling again"), in `design/STATUS.md` (the design's) and in the repo history.

## Done

### Eleven on sale, and what is bought said next to the price (2026-12-30, `claude/que-compras-y-filtro`, not merged)

Ideas 1 and 3 of the owner's before-and-after page ([DECISIONES.md](DECISIONES.md), 2026-12-30); `tests/test_on_sale.py`:

- **On sale, 11 of the 94** (`catalogue/listed.json`), and the overfitting note says which filter they passed. The other
  83 stay for whoever has them. The bundles, rebuilt with the 11.
- **EF-33**, **EF-34**: «Qué compras exactamente» on the strategy page, with the expiry, the money and the dates of the
  test, and under a price in another currency, the dollars charged.
- **EF-4**: the collection is «Colección privada» (`collectionPrivate`; `private` in `catalogue.csv`).

- **The necio test of 2026-12-31** (three visitors on a local copy: buy the Adobe one, get a free one, is the bitcoin one
  any good; `pruebas/2026-12-31_edgefolio_necio` in the `tuisku` workspace). All three got there. Fixed, in
  `tests/test_necio.py`: **EF-40** «Gratis» looked as if nothing had changed, with the paid bundles on top of its list: in
  any tab but the first, the list goes first. **EF-41** on a phone, with «Gratis» kept by a reload (EF-26) and out of the
  screen, «bitcoin» found nothing: the tab that is on is in sight, and the search offers the whole shop. EF-35 seen again.

**When it is published**, on the server: `COLLECTION_USERS=<id>=private` (it was the buyer's name) before restarting.
Until then that account does not start with its collection ticked (a warning in the log); what it has stays in Mis
estrategias. Do not run `edgefolio grant private`: it would make a second gift order.

### The flow and the necio test, on a local copy (2026-12-24, `_ztool_dev`, not deployed)

The owner asked for both tests again. **The flow:** every step of [FLUJO_USUARIO.md](FLUJO_USUARIO.md) compared with the
screen, the document brought up to it, and its main road walked by a test, `tests/test_flow.py`. **The necio:** a
clumsy first-time visitor, blind, on a local copy with false payments; then, with the first fixes in, another one
(`pruebas/2026-12-24_edgefolio_necio-local` and `…_2` in the `tuisku` workspace). Both got a free script and got it
again from «Mis estrategias»; neither got stuck. One failing test, the fix and one commit each; `tests/test_necio.py`
unless it says otherwise:

- **EF-16** the «Backtest» bar measured against 100 % and always looked empty: against the shop's own best
  (`tests/test_scales.py`, `tests/test_search.py`). **EF-17** Pro's filters counted the buyer's collection, which was
  not on show (`tests/test_search.py`).
- **EF-18** the answer of a search was under the bundles, so «Gratis» with «nvidia» looked empty: the answer first, and
  Enter goes to it.
- **EF-19** «Cómo decide» showed values that cannot be together (MFI 33 with «MFI menos 80» −65.93), in 859 of its 1,498
  results: those of one indicator move together.
- **EF-20** the cart said «≈ 0 €» until its price arrived: «…».
- **EF-21** and **EF-29** links, buttons and sliders of 13–23 px: 24 at least. **EF-27** the small grey print, at
  2.7–2.8:1: 4.5:1 at least.
- **EF-22** the tutorial's × covered «Save» and «Add to chart» of its pictures.
- **EF-23** a double click on «Favoritas» left it out.
- **EF-24** the charts could not be enlarged. A link to the picture alone was tried and taken back the same day: the
  pictures are 751 px wide, so it enlarges nothing (EF-37, below).
- **EF-25** «nvida» found nothing and said no more: «¿Querías decir NVIDIA?».
- **EF-26** a reload lost the search and the tab.
- **EF-28** «Borrar filtros» left Pro's switch for the buyer's collection on, and it went on in Lite, where nothing
  shows it: the shop was left with 6 strategies until a reload.
- **EF-30** «Vaciar carrito» could not be undone, and «Pagar» stayed lit with nothing to pay.
- **EF-31** the tree opened scrolled to its result, with step 1 cut off.
- **EF-32** the search box had no name for a screen reader.

Both visitors also met again EF-4, EF-6, EF-9 and EF-10, which are the owner's, and saw EF-8's fix work (a double click
on «Enviarme el enlace» sent one email). What they found that only the owner can decide is below, EF-33 to EF-39.

### The necio test's findings, fixed (2026-12-22, `_ztool_dev`)

The «usuario necio» test was designed on 2026-12-22 (`pruebas/2026-12-22_diseno_tests_necio_por_herramienta/05_edgefolio.md`
in the `tuisku` workspace; its findings, rows EF-1 to EF-15 of `HALLAZGOS_Y_ARREGLOS.html`). Each row marked «Confirmar
primero» was checked on the code and in a Chromium; all of them reproduced. As the core's `docs/estandar/TESTNECIO.md`
§9 asks, one failing test, the fix and one commit each, with the core the README pins (v0.37.0):

- **EF-3** «Conectar TradingView» turned into «Conectado» and connected nothing: the chip now says «Cómo instalarla en
  TradingView» and opens the 5-step tutorial (`tests/test_lists_cart.py`). **EF-3b** (2026-12-24, seen live after
  deploying it): in Pro, on an empty My strategies or in Lite before its list, step 3 had no strategy («Busca  y elige
  el intervalo ,», a blank chart, «Abrir  en TradingView»); now the tutorial takes one on screen, any the page has
  seen, or one asked of the server before opening.
- **EF-5** «Hecho. Mira tu correo» did not say the free strategy was already in My strategies: signed in and sent to
  the account's email, «Hecho» also offers «Ir a Mis estrategias» (`tests/test_buying_page.py`).
- **EF-7** «Comprar» is a toggle and a double click took the strategy out without a word: taking one out shows the
  core's toast with «Deshacer» (`tests/test_lists_cart.py`; one more client log line, [tecnico/LOGS.md](tecnico/LOGS.md)).
- **EF-8** «Enviarme el enlace» did not change while it waited: grey with a spinner and busy, like «Pagar»
  (`tests/test_buying_page.py`).
- **EF-11** «¿Compraste sin cuenta?» showed open to every account whose email the shop had not proven: folded, its
  title opens it (`tests/test_mine_page.py`).

Confirmed but not fixed here, because what fixes them is the owner's (below, «For the owner»): **EF-10** (new wording)
and **EF-15** (quant). EF-12 and EF-13 are the core's (its session). The «Decide el dueño» rows are below, unchanged.

### Its logo everywhere, on core 0.37 (2026-12-06, branch `claude/marca-propia`, not deployed)

The owner, the same day: "the new logos have to appear everywhere: the admin panel, statistics, the commercial web,
the app icons, everywhere". The core's `_ztool_dev` (0.37.0, merges `21d8d7a` and `2296d2c`, **not tagged**) carries
a public tool's whole brand; the shop asks for it ([MARCA.md](MARCA.md), «Where it shows»):

- `tool.json`: `"touch_icon"` (the phone icon), `"icon_192"`, `"icon_512"` and `"icon_maskable"` (the installed
  app's and phone notices' icons; the shop has no `"app"` or `"notices"` yet), the files that were already in
  `static/brand/`. With `"mark"`, the core's HTML mails carry the drawing and «Edgefolio» on top, and every tool's
  admin panel and statistics paint it beside the shop's name (`core_tool.icon`, recorded at start-up). The bag card
  (`tool.bag.json`) does not change: its `"brand"` already had the phone icon, and its `check_tool()` passes.
- [DATOS.md](DATOS.md): its generated tables, written again by the 0.37 core, now in English (its CHANGELOG, «For
  the tools»).
- `tests/test_brand.py`: the four keys in the card, `<link rel="apple-touch-icon">` naming ours on the shop and on
  «Entrar», the sign-in link mail with our drawing attached (`cid:zt-mark`) and «Edgefolio», and `zt_tool_icon`
  painting our drawing (tuisku's blob for a tool without one).
- Checked for tuisku's logo where Edgefolio's should be: the shop's own mails are plain text (no image), the zip's
  `README.txt` is plain text headed «Edgefolio», and nothing in `i18n/ui.json`, the templates or `market/` names
  tuisku's logo for the shop. What still shows it: the screenshots in `docs/img/` and the two guide videos, made
  before the logo (below, "What is missing").
- **On v0.37.0** (pinned 2026-12-06): `requirements.txt` pins the 0.37 tag, which knows the four new keys (an
  older core refuses them: the shop would not start). The suite passes against the tag.

### Its own logo, on core 0.36.0 (2026-12-06, branch `claude/marca-propia`, not deployed)

The owner's pick in the family's logo round: the lowercase «e» with two candles and the tuisku wind, inside the
tuisku blob ([MARCA.md](MARCA.md)).

- The kit from one drawing, `brand/` with `brand/generar.py`; what the web serves, in `static/brand/`, and
  `static/favicon.svg` (the server's panel) is now the small drawing, no longer the white «E».
- `tool.json`: `"mark"`, `"favicon"`, `"favicon_ico"` and `"og_image"` beside the `"wordmark"`. The bar and the
  footer carry the mark and «Edgefolio», with no tuisku in view; «Entrar» too; the tab and `/favicon.ico` are the
  shop's, and the share image is `static/brand/og.png`. Bag mode's `"brand"` (`tool.bag.json`) names the same files,
  plus the phone icon.
- `requirements.txt` on `v0.37.0` (since 2026-12-06; `"mark"` needs 0.36 or later), with [DATOS.md](DATOS.md) (the core's generated tables,
  which its `check_tool()` requires) and `accesslog = None` in `gunicorn.conf.py` (below, «With 0.36»).
- `tests/test_brand.py`: both tool cards, the kit at its sizes from the owner's drawing, and what the pages show and
  serve.
- The phone icon, the installed app's icons and the mark on the HTML mails waited for core 0.37: done the same day
  on its `_ztool_dev` (above, «Its logo everywhere»), pinned at the 0.37.0 tag the same evening.

### Bag mode (2026-12-05, branch `claude/quant-bag`, not deployed)

For one buyer's test (bots mined and validated only before a cutoff, sealed before he looks), an Edgefolio instance
can run in **bag mode** (`EDGEFOLIO_BAG_DIR`): the same code with `tool.bag.json`, a business ficha (no open sign-up,
only members of a company with the tool), the bag's pages instead of the shop's, and `flask --app app edgefolio
bag-import` to publish the generator's sealed package into a private folder, checked in full first. With the setting
off the shop does not change. The second instance on the server (its install file, database, keys, unit and site) is
the owner's to write, from [BAG_MODE.md](BAG_MODE.md), «The second instance». Nothing was asked of the core: invite-only
is the core's business type.

### Deployed (2026-12-03/04)

The shop runs at https://edgefolio.tuisku.ai on the family server, from `_ztool_main` (merged by the owner on
2026-12-04), on core 0.35.0 (the core's `docs/familia/SERVIDOR.md` §9.5). **It does not sell yet**: `PAYPAL_MODE`
is still `fake` (so `gunicorn.conf.py` runs a single process), and the paid scripts are not in the server's
`STRATEGIES_DIR` (a paid download answers `errFileMissing`). What is left, under "What is missing". The user guide,
`GUIA_USO.md`, was written on the published site.

### Core 0.35.0 — wrapping up the 0.36 cycle (2026-11-25)

What the cycle's coordinator answered, delegated by the owner (`pruebas/2026-11-24_ciclo_036/RESPUESTAS.md`,
«Edgefolio»; rule 1: nothing is promised that is not true today):

- **The trust row says «Recibo por correo»** (`trustInvoice`, in the 8 languages): it said «Factura por correo», and
  what arrives is a receipt with no invoice number or VAT. It goes back to «Factura» with the core's VAT receipt
  (below, "What is missing"). `tests/test_texts.py` watches it.
- **Step 3 of the welcome tour** (`tour3Text`) states the days of `DOWNLOAD_DAYS`, in its number's form, like the
  trust row and the free strategy's «Hecho»: it had a hard-coded 7 in the 8 languages. Its test, in a Chromium, is in
  `tests/test_texts.py`.

### Core 0.35.0 — the 0.36 cycle in the documents (2026-11-25)

Without touching the code: `docs/` in the core's four blocks (a new `README.md`; `VISION.md`, `DECISIONES.md`,
`COSTES.md`, `DATOS.md` and `FLUJO_ADMINISTRADOR.md`, written from the code and what already existed; the previous
index and the shop's 2024 notes, to `historico/`), the links to the core's new paths, `market/` (how it is sold) and
the videos of the two flows (`market/videos/VIDEOS.md`). What the code already asks of 0.36 is still waiting: below,
"With 0.36".

### Core 0.35.0 — the logs round (2026-11-15)

- Every state change leaves its line (orders and captures, links and downloads, free strategies and the newsletter,
  email proofs, favourites, Your data), with ids and counts, never an email, a code or a token; every refusal, a
  single line, with the route's rule; every task says what it did; the ECB and PayPal failing, a WARNING; the
  unexpected, with its traceback. File by file, in [tecnico/LOGS.md](tecnico/LOGS.md); the tests, in
  `tests/test_logs.py`.
- The second round (2026-11-16 and 2026-11-24, the owner asked for 25 % more and at least 30 per layer): client from
  1 to 37 lines, server from 52 to 71 and endpoint from 5 to 30. The client has its own helper,
  `static/js/lib/log.js`: it writes to the console until 0.36 and will then use `zt.log` with no other change. The
  endpoint gets what the route decides and the per-request line does not say. In
  [tecnico/LOGS.md](tecnico/LOGS.md), "Second round".

## What is missing

- **Selling on the published shop** (deployed above): the paid scripts of the 94 into the server's `STRATEGIES_DIR`
  (from the private repo `Leci37/tuisku_strategy_scripts`; README, "Deploying", step 5), then `PAYPAL_MODE=sandbox`
  with its keys and, after a test purchase, `live` (step 4). Before that, what the README asks in "Before selling
  again".
- **Payments, through the core.** `edgefolio/paypal.py` is the shop's own PayPal client, and since 0.35 payments
  belong to the core (CONTRATO §10, «Pagar: Stripe y PayPal»). Its migration was pending before the logs round, and
  its logs go with it. The owner's decisions for it (Luis, 2026-11-24):
  1. **VAT is included in the price.**
  2. **Gateway: PayPal and Stripe, both**; we do not tie ourselves to one.
  3. **Receipt: a single one, the core's**, which already itemises VAT; the shop shows and links it (and stops
     sending its own, `mailReceiptBody`). With it, the trust row goes back to «Factura por correo» (`trustInvoice`,
     in the 8 languages; until then, «Recibo por correo»: 2026-11-25).
  4. **Its tests wait for nothing:** the core's test gateway exists since 0.35 (`testing.fake_payments`,
     `testing.FakeGateway`; CONTRATO).

  The work was defined as WP1, WP2 and WP3 in the «trade» chat on claude.ai, which is not written in this repo: what
  each one is has to be brought here before starting them. The Alpaca keys, only through the secure form, never
  through a chat.
- **The screenshots and the guide videos with the logo**: `docs/img/` (`tools/screenshots.py`, with the shop
  running) still shows tuisku's logo on «Entrar» and the bar without the mark, and so do the two guide videos
  (`market/videos/VIDEOS.md`: both to re-record).
- **What of the logs is left from 0.36** (below, «With 0.36»): the trace of the ECB call (`external_call`) and the
  `Refused |` lines the core's per-request line now repeats. What the shop will do with each, in
  [tecnico/LOGS.md](tecnico/LOGS.md).
- **What is still open from October**, for the owner to decide (TradingView's terms for selling scripts, expired
  strategies that keep being sold, the levels on the server…): in «Lo que sigue abierto» of
  [handoff/2026-10-06/CAMBIOS.md](handoff/2026-10-06/CAMBIOS.md). What is already decided, in
  [DECISIONES.md](DECISIONES.md).

## With 0.36

Core 0.36.0 came out on 2026-12-04, but the owner decided that day that only alter moves up: the tools that work on
0.35.0 stay pinned to it and adopt 0.36 when they need it (the core's `docs/plan/DECISIONES.md`). The shop needed it
for its own logo (`"mark"`), so it moved up on 2026-12-06 (above, «Its own logo»), with only what the move itself
asks. **Done**:

- **The pin**, `v0.36.0` in `requirements.txt`; the whole suite passes against the tag (on Windows, 479 passed and
  2 skipped: no symlinks, no paid scripts on this machine).
- **`docs/DATOS.md`, its "Tables"**, generated (`flask --app app zt tables --write docs/DATOS.md`) and checked by
  `check_tool()`.
- **`check_tool()` with `logs_check`**: nothing to fix (no own handlers, `print` or loggers outside the slug).
- **The per-request line is the core's** (`zlecitool.requests`), and `accesslog = None` in `gunicorn.conf.py`
  (decided on 2026-11-15). **`zt.log`** is on every page: `static/js/lib/log.js` uses it with no change («For the
  core», 1).

**Still to do** (the core's `docs/estandar/ESTRUCTURA.md` §12 and its CHANGELOG, «Para las herramientas»):

- **`tests/test_flow.py`** with `testing.flow` and `flow.assert_walked` (today the purchase walk-through is
  `tests/test_walkthrough.py`); the `<!-- zt:paso … -->` markers in the two flows, their screenshots (`FLOW_SHOTS=1`,
  in `docs/img/flujo/`) and `tests/test_docs.py` with `flow.doc_problems`.
- **`external_call` for the ECB** («For the core», 2), the `Refused |` lines the core's line now says, and the
  browser tests of a failure reaching `POST /zt/log` ([tecnico/LOGS.md](tecnico/LOGS.md), «What depends on 0.36», 1
  to 3).
- **Pin core 0.37 when the owner tags it** (`v0.37.0` in `requirements.txt` and in the README's «Deploying»): the
  four keys of «Its logo everywhere» are already in `tool.json` and only a 0.37 core accepts them, so `_ztool_main`
  and the server wait for it. With the pin, read its CHANGELOG («For the tools»: the logs and `check_tool()` texts
  in English) and run the suite against the tag.

## For the owner («Para el dueño»)

From the necio test of 2026-12-22 (`HALLAZGOS_Y_ARREGLOS.html`, rows EF-*). Copied as they are; nothing here was
changed in the shop, the server or its settings.

- **EF-1** (fallo, «Decide el dueño»). «Pagar» completa la compra al instante, sin PayPal y sin decir que es de
  mentira. Va derecho a «gracias» con un pedido «Pagado con PayPal · FAKE-…» sin haber pagado nada. Propuesta: no
  servir `PAYPAL_MODE=fake` en producción: PayPal sandbox, o «Pagar» apagado con «Pagos próximamente». Si se deja, un
  banner que lo diga. Dónde: `edgefolio/paypal.py:119-124`, `settings.py` (`PAYPAL_MODE`); config del servidor.
- **EF-2** (bloqueo, «Decide el dueño»). Ninguna descarga funciona si la carpeta de scripts del servidor está vacía, ni
  las 10 gratis. Pide una gratis y sale «El fichero no está disponible ahora. Escríbenos». Nunca llega nada.
  Propuesta: copiar los scripts de `tuisku_strategy_scripts` al servidor (README, Deploying, paso 5) y cambiar el
  aviso. Dónde: servidor, `data/edgefolio/strategies`; `edgefolio/downloads.py:63`, `free.py:107`, `mine.py:211`.

- **EF-6** (confuso, «Decide el dueño»). Con sesión iniciada, la gratis pide el correo con el campo vacío. Ya ha
  entrado y se pregunta para qué le piden el correo. Propuesta: rellenarlo con el de la cuenta, o no pedirlo. Dónde:
  `views/dialogs.js` (diálogo gratis). (Today it is empty on purpose: [FLUJO_USUARIO.md](FLUJO_USUARIO.md) §6.)
- **EF-9** (confuso, «Decide el dueño»). No queda claro cuánto se paga: «≈ 64 €» y «Pagas 69,00 US$». No sabe cuánto
  le cobrarán en euros. Propuesta: una sola cifra, la que se cobra, con el cambio aproximado en pequeño. Dónde:
  `static/js/lib/vals_cart.js`, `i18n/ui.json`.
- **EF-14** (fallo, «Decide el dueño»). quant: cualquier miembro vería todo el bolso del comprador real. Una cuenta de
  prueba de una empresa con la herramienta vería sus robots y ficheros. Propuesta: limitar la bolsa a las cuentas del
  comprador y decidir si quant sigue viva (`cuenta-guille.sh` dice que se va). Dónde: modo bolsa (`market/`),
  `tuisku_servidor/quant/`.
- **EF-10** (confuso, confirmed on 2026-12-22, not fixed: new wording). La nota A–D y el aviso de sobreajuste no se
  entienden: «94 estrategias elegidas entre 1531» y una C no le dicen nada. Propuesta: una frase junto a la nota («C =
  pocas operaciones, poca fiabilidad») y el aviso en lenguaje llano. What the code shows today: the grade's
  explanation (`gradeTip` and `gradeCuts`) only as a `title`, on hover (no touch screen sees it), and the notice
  `riskText` + `riskTried`. The new sentences, in the 8 languages, and the risk notice's wording are the owner's.
- **EF-15** (detalle, quant, not touched as asked). quant: reglas en inglés y los `.mq5` se descargan en vez de verse.
  Página en español con reglas en inglés; al abrir un fichero, se descarga. Propuesta: botón «Ver» (inline) aparte de
  «Descargar» y marcar o traducir las reglas. Dónde: `market/`, `templates/edgefolio/bag/`. Seen in the code: the bag's
  files are sent as attachments.
From the necio tests of 2026-12-24 (two blind visitors on a local copy); nothing of these was changed:



- **EF-35** (confuso, los dos). El carrito no enseña qué lleva: dice «Carrito · 1» sin nombres, «En el carrito» la quita
  en vez de llevar a él, y en el ordenador la página de una estrategia no enseña el carrito. Es el diseño. Propuesta:
  una lista con nombre, precio y una × antes de «Pagar». Dónde: `views/lite.js`, `views/pro.js`, `views/detail.js`.
- **EF-36** (confuso, los dos). No se sabe qué pasa después de los 7 días del enlace, ni si se puede devolver. Las
  condiciones no hablan de devoluciones, caducidad ni versiones nuevas. Propuesta: una línea antes de pagar y su punto
  en las condiciones. Dónde: `i18n/ui.json`, páginas legales.
- **EF-37** (detalle, los dos). Los gráficos no se leen en el móvil ni se pueden ampliar: son imágenes de 751 × 145 px.
  Además enseñan «Tuisku_AMD…» donde el fichero se llama «Edgefolio_AMD…». Propuesta: generarlos de nuevo, más grandes
  y con el nombre de la tienda. Dónde: `static/assets/charts/`.
- **EF-38** (detalle). Textos que se contradicen o prometen de más: «un solo árbol» y «todos los árboles de su bosque»;
  «qué valores llevan a comprar o vender», cuando un visitante solo ve puntuaciones; «Top 5 por beneficio» cuenta solo
  las de pago. Dos tarjetas de NVDA se ven iguales porque no dicen su indicador. Dónde: `i18n/ui.json`,
  `static/trees/ui.json`, `views/lite.js`.
- **EF-39** (detalle). Los descuentos por cantidad (del 15 al 70 %) solo se ven en Pro. Propuesta: decirlos también en
  el carrito de Lite. En el móvil, la cabecera fija ocupa 172 de los 812 px. Dónde: `views/lite.js`, `views/header.js`.
- **Question: is quant still alive?** `tuisku_servidor/edgefolio/cuenta-guille.sh` (2026-12-06) says «quant.tuisku.ai
  goes»; the core's `SERVIDOR.md` still lists it. EF-14 and EF-15 wait for that answer.

## For the core

1. **The front end: `zt.log`** (0.36, CONTRATO §27: `debug`/`info` to the console, `warn`/`error` also to the server
   via `POST /zt/log`, and `zt.log.view(tipo, nombre)`). Since the second round, the shop already writes in place with
   its helper, `static/js/lib/log.js`, with the same signatures: in `App.fail` (the shop fetches with its own
   `lib/api.js`, not `zt.fetchJSON`, so the core does not see its network failures), in the `catch` blocks that were
   silent, and in `App.componentDidUpdate` for its screens, tabs and dialogs (its dialogs are not `zt.openDialog`).
   Until 0.36 it only writes to the console; after the upgrade, the helper uses `zt.log` and `warn` and `error` reach
   the server, with nothing else touched. **On 0.36 since 2026-12-06.**
2. **`external_call`** (0.36: `from zlecitool_core.observability.trace import external_call`): the trace of the ECB
   call (`edgefolio/fx.py`). The shop is on 0.36 since 2026-12-06: still to do («With 0.36»).
3. **The `check_tool()` checks**: no own handlers and no `print` in the package, and, with `privacy_sample`, that the
   test account's email and name do not show in the logs. **Passing on 0.36 since 2026-12-06**, with nothing to fix.
4. **The per-request line.** With `python app.py`, the core sends werkzeug's line to the day's file, and it carries
   the IP, the path with its credentials (`/api/download/<token>`, `/api/news/confirm?token=…`,
   `/api/download/all?t=…`), the query the person typed (`GET /api/strategies?q=…`, seen with the test account on
   2026-11-15) and, at start-up, werkzeug's `Debugger PIN`. With gunicorn, the `accesslog = "-"` of
   `gunicorn.conf.py`, in its default format (IP, request with its query, referer and agent), sends it to standard
   output. 0.36 solves it: the per-request line is the core's (`zlecitool.requests`, by the route's rule, with the
   account by its id, the result, the time and `error=errAlgo` on a refusal; no IP or query) and werkzeug's goes.
   And when moving to 0.36, in the same change, `accesslog = "-"` becomes `accesslog = None` in `gunicorn.conf.py`,
   like the template (decided on 2026-11-15; the core will say so in «Para las herramientas» of its CHANGELOG).
   **Done on 2026-12-06**, with the move to 0.36.
