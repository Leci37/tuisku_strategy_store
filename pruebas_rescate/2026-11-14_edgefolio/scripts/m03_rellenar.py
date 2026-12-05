"""Mejoras: rellena MEJORAS.md (todo menos {TABLA}, que pone m02_tabla.py) con los commits de hoy y la CI."""
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = pathlib.Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad")
STORE = pathlib.Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_store")
C = json.loads((S / "topics2_commits.json").read_text(encoding="utf-8"))
last_ci = json.loads(subprocess.run(["gh", "run", "list", "--branch", "_ztool_dev", "--limit", "1", "--json",
                                     "databaseId,headSha,conclusion"], cwd=STORE, capture_output=True,
                                    text=True).stdout)[0]
HEAD = last_ci["headSha"][:8]
CI_OK = last_ci["conclusion"] == "success"


def c(topic):
    return f"`{C[topic]}`"


HOY = f"""**El núcleo a `v0.35.0`** · `77fc53e3`. Su CHANGELOG sólo pide dos cosas a Edgefolio:

- `"ads": false` en la ficha, que ya estaba;
- dejar su PayPal propio por los pagos del núcleo, que el dueño dijo apuntar y no hacer.

La suite pasa entera con la `v0.35.0` (363 pruebas entonces), y el README dice la misma etiqueta que
`requirements.txt`, con una prueba que lo mira.

**Las decisiones del dueño, como se recomendaron:**

- **3 · Niveles en «Cómo decide»** ({c("LEVELS")}):
  - `catalogue/levels.json`, publicado, sacado con `flask edgefolio levels` de los scripts de
    `tuisku_strategy_scripts` (94 de 94, iguales a los del import de la guía);
  - el visitante los ve sólo en las de varios árboles (28 de 94). En una de un árbol, ese árbol y sus niveles son el
    modelo entero.
- **4 · «Novedades · 0» se esconde** ({c("UI")}).
- **6 · El recibo** ({c("I9")}): dice que lo comprado sin cuenta se ve al confirmar el correo en «¿Compraste sin
  cuenta?», en los 8 idiomas.
- **7 · El pack nunca encarece** ({c("M1")}), con una salvedad que explico abajo: 633,00 → 563,40 US$ con «Top 5»
  (antes, 704,25).
- **8 · La gratis que pasa a ser de pago** ({c("M2")}): su enlace sirve, hasta que caduca, la versión que se pidió;
  ya no se renueva (`errNoLongerFree`); y, gastado o caducado, se puede comprar. Mientras sirve, es suya y no se vende
  suelta, por E8.
- **10 · M5** ({c("M5")} y {c("M5b")}): el tope del día de una dirección se cuenta por quien pide (la cuenta o la IP),
  más 20 al día por dirección de todos. Con la sesión abierta, una gratis sale en la cuenta si se mandó a su propio
  correo o a uno demostrado, y no si se mandó a cualquier otra dirección.
- **11 · Las guardas de M8 y M9** ({c("M8M9")}):
  - un código de precio fijo nunca sube el total ni pasa el tope;
  - la v2 de una caducada se vende, y «Ya es tuya» mira si se puede renovar.
- **12 · Las novedades** ({c("M11")}):
  - un enlace de baja en cada correo de novedades (también en `flask edgefolio subscribers`);
  - una tarea diaria, `purge`, que borra las altas sin confirmar de 30 días y las gratis caducadas hace 90.
- **14 · Sin «≈» con el cambio de ejemplo** ({c("UI")}): los precios, en dólares hasta el primer cambio del BCE.
- **15 · Las pruebas de un correo valen 12 meses** ({c("B13")}).

**Los técnicos y los menores:**

- **B9a, en la tienda** ({c("B9")}): `*.pine text eol=lf`, y el import no reescribe una vista previa sólo por el fin
  de línea.
- **B9b, en `tuisku_strategy_scripts`** (`6dd1035`, en `main`): `*.pine text eol=lf`. En un clon de Windows casaban 0
  de 143 scripts con su `manifest.json`; ahora, 143.
- **B11a** ({c("B11a")}): un código con más de dos decimales no arranca.
- **B14** ({c("B14")}): con el PayPal simulado, gunicorn arranca un solo proceso.
- **B12:**
  - «Novedades» con la fecha UTC ({c("B12date")});
  - el recuento de niveles del import sin las que deja fuera ({c("B12count")});
  - dos «Pedir un enlace nuevo» a la vez dan uno ({c("B12renew")}).
- **El README** ({c("README")}): lo que propuso el INFORME (instalar el núcleo de la etiqueta, lo que gasta un
  enlace), la vista previa al final del primer árbol, y las gratis y las novedades como quedan.

**Dos cosas que no salieron como las recomendé, y por qué:**

- **7, el pack.** Recomendé «que, para el tramo, cuente lo que valen sueltas las estrategias del pack». Hecho así,
  también bajaría el precio de todos los packs: «Top 5», solo, pasaría de 229 a 183,20 US$. Eso es cambiar las cifras
  de los precios, que no me toca. Lo hice con la otra opción de la auditoría:
  - el tramo cuenta lo que valen sueltas sólo cuando, con el de la oferta, el carrito costaría más que con las
    estrategias sueltas;
  - si no, todo sigue igual.

  Con los lotes de hoy sólo cambia el caso raro (el carrito grande). En las pruebas, el lote «duo» (150 US$, que vale
  172) costaba más solo que suelto: ahora, 127,50.
- **8, la gratis.** Recomendé «tenerla gratis no impide comprarla», pero E8 (decisión escrita del dueño) dice que lo
  que ya es de la cuenta no se vende suelto, y una gratis lo es. Así que mientras su enlace sirve es suya. Cuando
  caduca, como ya no se renueva, deja de serlo y se puede comprar.

**Lo que se vio al revisar:** B9c, «`restore-scripts` saca `\\r\\n`», no era un fallo del comando. Los scripts del
commit `c3fa796` que trae están guardados así en git, y `git archive` los da tal cual. La auditoría se equivocó ahí.

**En vivo** (antes → después):

- las pestañas, con «Novedades · 0» → sin ella;
- el carrito de 15 con el cambio de ejemplo, «≈ 971 € · ≈ 582 € · Pagas 633,00 US$» → «1.055,00 US$ · 633,00 US$»;
- con «Top 5»: 704,25 (−25 %) → 563,40 US$ (−40 %);
- «Cómo decide» de ADBE 1S00 (tres árboles): sin Comprar ni Vender → con ellos; PYPL 1MAD (un árbol): igual, sin ellos;
- el recibo: «(entra con este correo)» → la línea nueva;
- el correo de una gratis con novedades: sin baja → con su enlace de baja.

![Antes: «Novedades · 0»](capturas/m01_antes_01_pestanas.png){{width=80%}}

![Después: sin la pestaña](capturas/m01_despues_01_pestanas.png){{width=80%}}

![Antes: con «Top 5», 704,25 US$ (−25 %)](capturas/m01_antes_03_carrito_con_top5.png){{width=80%}}

![Después: con «Top 5», 563,40 US$ (−40 %), sin «≈»](capturas/m01_despues_03_carrito_con_top5.png){{width=80%}}

![Antes: «Cómo decide» de ADBE 1S00, sin niveles](capturas/m01_antes_04_como_decide_tres_arboles.png){{width=80%}}

![Después: con Comprar, Vender y Esperar (tres árboles)](capturas/m01_despues_04_como_decide_tres_arboles.png){{width=80%}}"""

QUEDA = """**Lo de la nube:**

- el PR #1, abierto contra `main`: su contenido ya está en `_ztool_dev`;
- `claude/wonderful-mayer-efzq8h`: a medias y superada.

No se fusiona ninguno.

**Del dueño, con mi recomendación:**

- **5 · PayPal `sandbox`.** Necesita las claves del dueño en el `.env` (`PAYPAL_MODE=sandbox`, `PAYPAL_CLIENT_ID`,
  `PAYPAL_CLIENT_SECRET`, `ZLECITOOL_PUBLIC_URL`). Con ellas se repite el cobro, sobre todo A1 y A2.
- **Cobrar con los pagos del núcleo** (su `add_order_handler` y su aviso de PayPal) en vez del PayPal propio: el
  dueño dijo apuntarlo. Recomiendo hacerlo antes de cobrar de verdad, porque el aviso firmado de PayPal cierra A1 y
  A2 del todo.
- **9 · M3 y B3.** Esperan el diseño:
  - M3: confirmar las novedades con un botón y un `POST`;
  - B3: el carrito «sin calcular» cuando el presupuesto falla.
- **I4 e I5, el paquete con tuisku.eu.** La carpeta del generador sólo se lee: que el generador vuelva a escribir su
  paquete (su `SHOP_URL` ya es tuisku.ai). Con B9b, los scripts de `tuisku_strategy_scripts` ya casan con su propio
  manifiesto en Windows.

**Del núcleo** (no se tocó):

- I11: los importes del recibo, a la inglesa;
- I12: «Sin ZLECITOOL_FACTOR_KEY» en cada comando;
- I13: un puerto que Chromium bloquea;
- I15: `/zt/i18n.json` de 656 KB;
- B8b: los límites por IP, por proceso. Llevarlos a la base de datos es grande, y mejor en el núcleo.

**Técnicos, bajos:**

- **B12e, la respuesta tardía al cambiar de idioma.** La solución es pequeña: en `fetchOne`, descartar la explicación
  si el idioma cambió mientras llegaba. Su prueba pide retener una respuesta en el navegador.
- **B12f, los latentes** (una opción vacía en Pro, un ticker con punto): ningún dato de hoy los provoca.

**`docs/`:** el texto propuesto, en la sección 5."""

DOCS = """**`docs/FLUJO_USUARIO.md`:**

- §1 y las tarjetas: «La pestaña «Novedades · N» sale sólo si hay alguna estrategia publicada en los últimos
  `NEW_DAYS` días (salvo que sea la marcada); con 0, no sale.» Las capturas `edgefolio_es_lite.png` y
  `edgefolio_lite.png` se rehacen.
- §5, «Pagar» en `fake`: «El recibo va a buyer@example.com, el correo que pone el PayPal simulado; para ver lo comprado
  sin cuenta hay que demostrar ese correo en «¿Compraste sin cuenta?».»
- Los precios: «El «≈» en la moneda local sale sólo con el cambio del día (el del BCE, con su fecha). Con los de
  ejemplo del repo, los precios van en dólares.»
- «Cómo decide»: «El visitante ve Comprar, Vender o Esperar sólo en las estrategias de varios árboles; en las de uno,
  cada resultado enseña su puntuación.»

**`docs/API_ENDPOINTS.md` y `docs/API_ENDPOINTS_referencia.md`:**

- **#3:** `buy_at` y `close_at`, sólo en las de varios árboles.
- **#10:** un `HEAD` comprueba el enlace y no gasta.
- **#16:** 403 `errNoLongerFree`, para una gratis que ya es de pago.
- **El cobro:**
  - 502 `errPayPalCapture`, si PayPal no confirma y no se le pudo preguntar;
  - 402 `errPaymentPending`, con el pedido en `PENDING`;
  - 409 `errStrategyGone`, si una estrategia del pedido salió del catálogo;
  - `payer` vacío para quien no ve los enlaces.
- **`/api/quote` y `/api/orders`:** 429 `errTooMany` tras 20 códigos que no valen en una hora.
- **Nueva:** `GET /api/news/unsubscribe?t=…`, que redirige a `/?news=unsubscribed`.
- **Las miniaturas:** `thumb_profit` y `thumb_candle` llevan `?v=`.

**`CLAUDE.md`, «La aplicación gemela»:** «Ojo: el paquete de `d_result` de la ejecución `2d00ddc` lleva tuisku.eu (el
dominio de antes). Los scripts del producto, con tuisku.ai, están en `tuisku_strategy_scripts`: `STRATEGIES_DIR` apunta
a su `strategies/`. Para un catálogo nuevo, que el generador vuelva a escribir el paquete.»"""

INSTALADO = """- **La tienda de 5105** vuelve a estar en marcha tras el apagón, como estaba: `python app.py` oculto, en modo de
  desarrollo, que se recarga con el repo.
  - Corre `_ztool_dev` con todo lo de aquí y su catálogo: el del repo, con `catalogue/levels.json`.
  - Su salida va a `resultados/servidor_5105_mejoras.log`.
  - Sus datos, en la carpeta temporal de la sesión (`edgefolio_datos`). Al arrancar con la 0.35, el núcleo añadió la
    columna `requester_hash`.
- **El `.venv` de la tienda** tiene ahora `zlecitool-core` `v0.35.0` (`6168d34`), de la etiqueta, por pip.
- **El clon `../zlecitool-core`** sigue en `main`: sólo un `git fetch` de la etiqueta.
- **`tuisku_strategy_scripts`:** el clon tiene sus 143 `.pine` con `\\n`. Es su contenido en git: `git status`
  limpio.
- **Los servidores de 5101 a 5103** y los de las otras herramientas no se tocaron. md_pdf (5102) se usó para el PDF."""

REPETIR = """1. **La suite**, desde `tuisku_strategy_store` (con el `.venv` del núcleo `v0.35.0`):

   ```
   git switch _ztool_dev && git pull
   .venv/Scripts/python -m pytest -q
   ```

2. **Lo de en vivo**, con la tienda en 5105:

   ```
   python scripts/m01_vivo.py despues
   ```

3. **La tabla**, comprobada otra vez con git y `gh`:

   ```
   python scripts/m02_tabla.py
   ```

4. **La CI:**

   ```
   gh run list --branch _ztool_dev
   ```"""

doc = ROOT / "MEJORAS.md"
t = doc.read_text(encoding="utf-8")
for key, value in (("{HOY}", HOY), ("{QUEDA}", QUEDA), ("{DOCS}", DOCS), ("{INSTALADO}", INSTALADO),
                   ("{REPETIR}", REPETIR)):
    t = t.replace(key, value)
doc.write_text(t, encoding="utf-8")
print("ok", HEAD, CI_OK)
