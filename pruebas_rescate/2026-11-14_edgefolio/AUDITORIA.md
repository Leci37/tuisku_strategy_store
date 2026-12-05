---
lang: es
---

# Auditoría de fallos · Edgefolio · 14-11-2026

Segunda pasada sobre la tienda, después de la prueba de punta a punta ([INFORME.md](INFORME.md)). El código se leyó
en tres zonas (el dinero; el acceso y la privacidad; el catálogo, la búsqueda, la importación y la página), y cada
indicio se comprobó aparte de una de estas tres maneras:

- **reproducido** contra la tienda en marcha (http://localhost:5105, `PAYPAL_MODE=fake`), con su captura cuando se ve
  en la página;
- **simulado** con el kit de pruebas del propio repo (`tests/conftest.py`), con ficheros de prueba fuera del repo;
- **leído** en el código, con fichero y línea, cuando no se puede provocar aquí (un PayPal de verdad, otro servidor).

Cada hallazgo dice cuál. **No se ha cambiado código en esta pasada**; los arreglos de la prueba (`ed56698f`,
`8c961a1e`) están en el informe.

Gravedad:

- **alta:** dinero o producto en juego (cobrar sin entregar, regalar lo que se vende);
- **media:** funciona, pero mal para alguien (cobra de más, gasta lo que no debe, deja a alguien fuera);
- **baja:** pulido, latente con los datos de hoy, o higiene.

## Resumen

28 hallazgos: 3 altos, 11 medios y 14 bajos. Las dos cosas grandes de la prueba (el import que devuelve tuisku.eu y la
CI en rojo con el núcleo 0.35) siguen en [INFORME.md](INFORME.md), «Pendiente», y no se repiten aquí.

| # | Zona | Hallazgo | Gravedad | Cómo se sabe | Arreglo |
|---|---|---|---|---|---|
| A1 | Cobro | Un cobro que PayPal hace y la tienda no llega a apuntar no se recupera nunca, y dice «No se te ha cobrado nada» | **alta** | Simulado + código | Mediano, con `sandbox` |
| A2 | Cobro | Un cobro `PENDING` de PayPal queda `FAILED` para siempre, con «no se te ha cobrado nada» | **alta** | Simulado + código | Decisión + mediano |
| A3 | Producto | Las vistas previas públicas enseñan el modelo entero de 2 estrategias de pago, y 2 o 3 árboles de otras 6 | **alta** | Medido en las 94 | **Puntual** (cortar al final del primer árbol) |
| M1 | Precio | Añadir un pack o «Arma tu pack» puede encarecer el carrito: lo baja de tramo | media | Reproducido + captura | Decisión |
| M2 | Acceso | Una gratis sigue dando el script, y sus versiones nuevas, aunque pase a ser de pago | media | Simulado + código | Pequeño |
| M3 | Privacidad | Las novedades se confirman con un GET: el escáner de correo de un tercero las confirma | media | Reproducido + código | Pequeño |
| M4 | Descargas | Un `HEAD` (y los escáneres de enlaces) gasta descargas | media | Reproducido | **Puntual** |
| M5 | Abuso | Cualquiera deja a otra dirección sin sus 10 gratis del día (y le manda 10 correos) | media | Reproducido + simulado | Decisión |
| M6 | Abuso | Correos de «Confirma tu correo» a una misma dirección cada minuto, sin tope | media | Simulado | Pequeño |
| M7 | Precio | Los códigos de descuento se adivinan: `/api/quote` no tiene límite y dice cuál vale | media | Reproducido | Pequeño |
| M8 | Precio | Un código de precio fijo puede subir el total y se salta el tope del 70 % | media (latente) | Cálculo | Decisión |
| M9 | Precio | Quien tiene la v1 de una estrategia caducada no puede comprar la v2 suelta | media (latente) | Código | Decisión |
| M10 | Página | Las miniaturas se guardan un año como «inmutables», pero cambian con cada catálogo | media | Reproducido | **Puntual** |
| M11 | Privacidad | Sin baja de las novedades, y sin purga de lo no confirmado | media | Código | Pequeño + decisión |
| B1 | Página | Un enlace `#s=` mal formado deja la página en blanco | baja | Reproducido + captura | **Puntual** |
| B2 | Página | Un código de más de 64 caracteres atasca el carrito y enseña «Pagas 0,00 US$» | baja | Reproducido + captura | **Puntual** |
| B3 | Página | Si falla el presupuesto, el carrito enseña el total anterior | baja | Reproducido + captura | Pequeño |
| B4 | Privacidad | El cobro devuelve a cualquiera con el id del pedido el dominio del correo de PayPal | baja | Reproducido | **Puntual** |
| B5 | Importar | `import --skip-scripts` deja `catalogue/levels.json` vacío | baja | Código | **Puntual** |
| B6 | Cobro | Una estrategia retirada entre el pedido y el cobro se cobra y no se entrega | baja | Código | Pequeño |
| B7 | Ajustes | Los ajustes de dinero no se comprueban (`spring20=20` da el 70 %) | baja | Cálculo | **Puntual** |
| B8 | Abuso | Los límites por IP son por proceso y por IPv6 entera | baja | Código | Pequeño |
| B9 | Windows | Fin de línea: el import reescribe las 94 vistas previas, `restore-scripts` y `tuisku_strategy_scripts` dan `\r\n` | baja | Medido | Pequeño |
| B10 | Moneda | Los cambios de moneda de ejemplo, sin fecha y sin decirlo | baja | Reproducido | Pequeño |
| B11 | Precio | El redondeo por línea no cuadra con el total, y «Añade X…» no mira el tope | baja (latente) | Cálculo | Pequeño |
| B12 | Varios | Pequeños de código: `/thumbs` con 500 tras `--prune`, el recuento de niveles, dos renovaciones a la vez, fecha local frente a UTC, carreras al cambiar de idioma | baja | Código | Pequeños |
| B13 | Acceso | Las pruebas de un correo no caducan nunca | baja (diseño) | Código | Decisión |
| B14 | Cobro | En `fake`, el PayPal simulado vive en la memoria de cada proceso | baja | Código | Nota |

**Por dónde empezaría:**

1. **A3**, la vista previa: un cambio de una línea en `catalogue/previews.py`, y volver a cortar las 94. Hoy se regalan
   dos modelos que se venden.
2. **A1 y A2**, antes de pasar a `sandbox` o `live`: es el único sitio donde la tienda puede cobrar sin entregar. La
   reconciliación (preguntar a PayPal por el pedido cuando dice «ya cobrado») cubre las dos.
3. **M4 y M10**, puntuales.
4. **M1**, decidir qué hace un pack que encarece.
5. **M3 y M11**, que tocan al RGPD.

**Lo que en la prueba parecía un fallo y no lo es:**

- La 11.ª descarga devuelve 429: es `errDownloadLimit`, que usa ese código a propósito (`downloads.py:47`).
- «Tasa de acierto ≥ 99» da una estrategia: SPOT 1FIB ganó 5 de 5 (100 %), y por eso no tiene factor de beneficio.
- Entrar con un enlace por correo lleva a «Mi cuenta» y no a `/mine`: es lo del núcleo con una cuenta que tenía
  contraseña.
- El deslizamiento del recorrido en el móvil, con eventos sintéticos, no avanzaba; con toques de verdad, sí.
- El `.zip` sale igual de un script con `\r\n` que de uno con `\n` (143 de 143).

**Comprobado y bien** (las revisiones y las sondas, además de la prueba):

- **Registros y recursos:**
  - ningún 500 ni traza en los registros del servidor de toda la prueba;
  - los únicos 4xx son los provocados;
  - no falta ningún recurso.
- **Cobro:**
  - los precios sólo en el servidor (un `price` o `total` que mande el navegador se ignora);
  - el carrito con las 84 de pago y «demo20» cuadra al céntimo (5.621 → 1.686,30 US$, tope del 70 %);
  - tramos estrictos («más de 160»), con el tope bien aplicado;
  - `Decimal` de punta a punta, y PayPal recibe siempre dos decimales;
  - el recibo por correo sale una vez;
  - capturar dos veces no cobra dos.
- **Enlaces y descargas:**
  - los enlaces del recibo sólo para la cookie de quien compró, la cuenta o un correo demostrado;
  - otro navegador, sin enlaces;
  - el gasto con un `UPDATE` condicional;
  - «Descargar todo» con enlaces repetidos gasta uno.
- **Pruebas de correo:** sólo el hash del token, de un uso, ligadas a la cuenta que las pidió, y mirar el enlace no lo
  gasta.
- **Borrar la cuenta:** los pedidos se quedan sin correo, sin payer y sin hash, y el resto se va. El zip de «Mis datos»
  sin tokens ni hashes.
- **Avisos de favoritas:** sólo a un correo demostrado, a ninguna cuenta borrada, y una vez aunque se repita la tarea.
- **Rutas raras:** `/thumbs`, `/static` y las vistas previas, sin salir de su carpeta. Los alias `/s/<alias>` nunca
  llevan fuera.
- **`/api/strategies`:** con 31 parámetros raros, ninguno da 500, y los recuentos de los filtros cuadran con 300
  combinaciones contadas a mano.
- **Página:**
  - los 94 árboles de «Cómo decide» se pintan sin un error de consola y sin un valor sin nombre;
  - las 188 páginas de ficha y árbol no se desbordan en el móvil;
  - los `.py` y `.js` del zip de los 143 scripts compilan;
  - los correos salen en el idioma de la petición (ar, en, hi);
  - las 268 claves de `i18n/ui.json` están en los 8 idiomas con las mismas variables;
  - lo privado va con `no-store`, la CSP está en todo y la cookie de quien compra es `HttpOnly`, `SameSite=Lax`.

---

## A1 · Un cobro hecho en PayPal y no apuntado no se recupera nunca · **alta**

**Lo que pasa.** PayPal cobra, pero la tienda no llega a apuntarlo. Puede pasar por cuatro cosas:

- la respuesta tarda más de 20 s;
- se corta la conexión;
- falla la base de datos antes del `commit`;
- se reinicia el proceso.

Lo más fácil es una persona que recarga «Gracias» mientras el primer cobro espera. Desde ese momento:

1. El pedido sigue en `CREATED`.
2. Cada vez que se abre «Gracias», la tienda vuelve a pedir el cobro. PayPal contesta 422 `ORDER_ALREADY_CAPTURED` y la
   tienda lo enseña como `errPayPal`: «PayPal no respondió. **No se te ha cobrado nada**: inténtalo dentro de unos
   minutos.»
3. No hay enlaces, ni recibo, ni nada en Mis estrategias.
4. La página vuelve a la tienda sin el número de pedido, y con el carrito lleno (no llegó `paid_now`): sin cuenta, se
   puede pagar otra vez.

**Por qué (código):**

- `edgefolio/paypal.py:67-76` llama a `httpx.post` sin envolver sus errores: un `httpx.ReadTimeout` no es un
  `PayPalError`, así que acaba en un 500 sin más.
- `edgefolio/orders.py:137-140` sólo recoge `PayPalError`. Nadie pregunta a PayPal por el pedido
  (`GET /v2/checkout/orders/{id}`) cuando dice «ya cobrado». No hay `PayPal-Request-Id` (idempotencia) ni webhook.
- `static/js/app.js:508`: ante cualquier error, `this.fail(e); this.go({ page: 'shop' })`.
- El 502 devuelve además `detail` con el texto crudo de PayPal al navegador.

**Cómo se comprobó.** Simulado con el kit del repo (`audit_tests/test_cobro_perdido.py`, fuera del repo), con un
PayPal falso que se porta como el de verdad: la primera vez cobra y la respuesta se pierde, y después contesta 422.
Resultado:

- 1.ª petición: 500;
- 2.ª y 3.ª: 502 `errPayPal` con «ORDER_ALREADY_CAPTURED»;
- el pedido, en `CREATED`.

**Arreglo propuesto:**

1. En `PayPalREST`, envolver los errores de `httpx` como `PayPalError`.
2. Ante un 422 `ORDER_ALREADY_CAPTURED` o un error de red, pedir el pedido a PayPal y, si está `COMPLETED` por el importe
   del pedido, apuntarlo como pagado.
3. Mandar `PayPal-Request-Id` con el `paypal_id`.
4. Que el texto de `errPayPal` no prometa «no se te ha cobrado nada».

Se prueba con `sandbox` (hacen falta sus claves) y con una prueba como la simulada.

## A2 · Un cobro `PENDING` queda `FAILED` para siempre · **alta**

**Lo que pasa.** PayPal contesta `PENDING` cuando retiene el dinero (revisión, eCheck, una moneda que la cuenta no
acepta sola). La tienda pone el pedido en `FAILED` y dice «PayPal no confirmó el pago de este pedido, así que no se te
ha cobrado nada por él.». Cuando PayPal lo libera, el dinero llega, pero el pedido nunca pasa a pagado: un reintento
recibe 422, como en A1.

**Por qué:** `edgefolio/orders.py:141-144` trata todo lo que no es `COMPLETED` como fallo.

**Cómo se comprobó.** Simulado (mismo fichero): 402 `errPayment` con `79.00 USD PENDING`, y el pedido en `FAILED`.

**Arreglo:** decidir qué ve quien compra mientras está pendiente («Tu pago está pendiente en PayPal») y apuntarlo como
`PENDING`, no `FAILED`. Para pasarlo a `PAID` cuando se libere hace falta la reconciliación de A1 o el webhook de PayPal.
El núcleo 0.35 trae `POST /zt/pay/webhook/paypal`: otra razón para pensar ya en pasar a los pagos del núcleo.

## A3 · Las vistas previas enseñan modelos enteros que se venden · **alta**

**Lo que pasa.** La vista previa pública (`static/assets/previews/*.pine`, el editor de la ficha y lo que lee «Cómo
decide») se corta 50 líneas después del primer árbol. Cuando los árboles son pequeños, en esas 50 líneas caben más.
Medido en las 94:

| Estrategia | Precio | Árboles enteros en la vista previa |
|---|---:|---|
| ADBE 1Day 1S00 | 69 US$ | **3 de 3: el modelo entero** |
| PYPL 1Day 1MAD | 73 US$ | **1 de 1: el modelo entero** |
| AMD 1Day 2SV0 | 69 US$ | 3 de 5 |
| AVAXUSDT 1Day 2MT0 | 59 US$ | 2 de 3 |
| NIO 1Day 1T00 | 69 US$ | 2 de 3 |
| SNOW 1Day 1WAV | 73 US$ | 2 de 3 |
| U 1Day 2BB0 | 59 US$ | 2 de 3 |
| UPST 1Day 1WIL | 73 US$ | 2 de 5 |

En ADBE 1S00, las líneas 1–58 de la vista previa son iguales a las del script de pago: los tres árboles, hasta el
`ret //return` del último, y el principio del indicador. Faltan los niveles de compra y cierre y las salidas. Si se
publica `catalogue/levels.json` (INFORME, «Pendiente» 2), la API #3 da también los niveles: queda casi todo.

**Por qué:** `catalogue/previews.py:7` y `:19` cortan en `start + PREVIEW_TREE_LINES` líneas, no al final del primer
árbol. `static/js/tree.js` da por hecho que la vista previa «sólo trae el primero» y enseña uno solo, pero el `.pine`
está a la vista de cualquiera en `/static/assets/previews/`.

**Arreglo:** cortar en el final del primer árbol, o en las 50 líneas si es antes, y volver a cortar las 94 (desde las de
hoy, que ya llevan el primer árbol entero). Con una prueba que cuente árboles enteros en cada vista previa publicada.
Ojo: no hacerlo volviendo a importar el paquete de `d_result`, que trae tuisku.eu (INFORME, «Pendiente» 1).

## M1 · Un pack que encarece el carrito · media

**Lo que pasa.** El tramo de descuento se calcula sobre el subtotal, y el pack cuenta a su precio, no al de sus
estrategias. Un carrito grande puede bajar de tramo al añadir un pack que «ahorra un 32 %».

En la página: 15 estrategias en el carrito (las 5 de «Top 5» y 10 de 69 US$), con −40 %, a **633,00 US$** (≈ 582 €).
Se pulsa «Añadir pack» en «Top 5 por beneficio»: −25 %, **704,25 US$** (≈ 648 €). Pasa lo mismo con «Arma tu pack» y
con el lote de cripto en el tramo de 500.

**Por qué:** `edgefolio/pricing.py:132` (`tier_rate(subtotal…)`, con el precio del pack dentro) contra su propio
comentario (`:5-7`: un pack «nunca cuesta más que comprarlas sueltas»). La página quita las sueltas al añadir el pack
(`static/js/lib/vals_cart.js`, `addBundle`).

**Cómo se comprobó.** Por la API (`/api/quote`) y en la página, antes y después:

![Antes: 15 sueltas, −40 %, ≈ 582 €](capturas/a10_01_antes_del_pack.png){width=80%}

![Después de «Añadir pack»: −25 %, ≈ 648 € (Pagas 704,25 US$)](capturas/a10_02_despues_del_pack.png){width=80%}

**Arreglo (decisión):** contar para el tramo el valor de las estrategias del pack, o no aplicar el pack cuando encarece,
o avisarlo en la página.

## M2 · Una gratis da el script para siempre, aunque pase a ser de pago · media

**Lo que pasa.** Se pide una gratis y, en otro catálogo, esa estrategia cuesta dinero. `docs/catalogue-updates.md`
prevé cambiar a diario cuáles son gratis. Aun así:

- el enlace del correo sigue dando el script entero;
- Mis estrategias renueva el enlace (otros 10) cuantas veces se quiera, ya en su versión nueva;
- el script del propietario sigue saliendo;
- comprarla da `errAlreadyOwned`.

Quien la pagó, en cambio, pierde las versiones nuevas al caducar.

**Por qué:** `edgefolio/catalogue.py:186`, `serves()`: `return not paid or …`, es decir, un enlace de una gratis sirve
siempre. El precio sólo se mira al pedirla (`edgefolio/free.py:66`).

**Cómo se comprobó.** Simulado con el kit del repo (precio 0 → 50): descarga 200, renovar 200 `kind: free`, script del
propietario 200 y presupuesto 409.

**Arreglo:** que `serves()` mire si la estrategia sigue siendo gratis (o la versión de la gratis) y que renovar no dé
una gratis que ya es de pago.

## M3 · Las novedades se confirman con un simple GET · media

**Lo que pasa.**

1. Alguien pide una gratis con el correo de otra persona y marca «Avísame también de estrategias nuevas».
2. El correo llega con el enlace `GET /api/news/confirm?token=…`.
3. Muchos filtros de correo (Safe Links, Proofpoint) abren los enlaces para revisarlos: con eso, la otra persona queda
   suscrita sin haber hecho clic.

En la prueba (§9.6) bastó abrir el enlace: «Suscripción confirmada».

**Por qué:** `edgefolio/routes.py:328-334` confirma en el propio GET. La prueba de un correo de Mis estrategias se hizo
justo al revés, para evitarlo (`proofs.py`: mirar el enlace no confirma, confirma el clic, con un POST).

**Arreglo:** como la prueba del correo: el GET pregunta «¿Confirmas?» y el botón hace el POST.

## M4 · Un HEAD gasta descargas · media

**Lo que pasa.** Flask contesta un `HEAD` corriendo la vista del `GET`, y esa vista gasta la descarga. Los escáneres de
correo y los que hacen la vista previa de un enlace (Slack, Teams) piden así el enlace del correo de una gratis, que
lleva dos (`.pine` y `.zip`). Las 10 descargas se gastan antes de que la persona haga clic.

**Cómo se comprobó.** Reproducido en la tienda en marcha: 3 × `HEAD /api/download/<token>` y después sólo quedan 7
descargas.

**Arreglo (puntual):** en `routes.download` y `download_all`, a un `HEAD` contestar sin gastar (o rechazarlo con
405). Con una prueba.

## M5 · Dejar a otra dirección sin sus gratis del día · media

**Lo que pasa.** El límite de 10 gratis al día se cuenta por dirección. Cualquiera, sin cuenta, pide 10 con el correo
de otra persona y:

- ella recibe 10 correos;
- su propia petición contesta 429 `errFreeDaily` hasta el día siguiente;
- con la sesión abierta, quien las pidió ve los 10 enlaces en su Mis estrategias al momento.

**Cómo se comprobó.** Reproducido: 12 peticiones para la misma dirección (alternando mayúsculas), 10 × 200 y 2 × 429.
Simulado: la cuenta que las pidió ve el enlace, y la dueña del correo recibe 429.

**Arreglo (decisión):** contar también por quien pide (la IP o la cuenta), o no listar en la cuenta lo pedido para una
dirección que no es la suya.

## M6 · «Confirma tu correo» cada minuto a la misma dirección · media

**Lo que pasa.** Una cuenta (y crear cuentas no cuesta nada) puede pedir «¿Compraste sin cuenta?» para la misma
dirección ajena cada 61 segundos, sin fin. El correo lleva el correo de la cuenta que lo pide. Sólo lo frena el límite
por IP (10 cada 10 minutos, por proceso: B8).

**Por qué:** `edgefolio/proofs.py:57`: la única pausa por dirección es de 60 s, y `MAX_PENDING` (`:59-63`) sólo cuenta
al crear la fila. La gratis tiene un tope de 10 al día; la prueba, ninguno, pese a su comentario «no sirve para llenar
buzones ajenos».

**Cómo se comprobó.** Simulado: 5 correos de 5 pedidos, uno por minuto.

**Arreglo:** un tope diario por dirección, como la gratis.

## M7 · Los códigos de descuento se pueden adivinar · media

**Lo que pasa.** `POST /api/quote` contesta `code_status: applied` o `invalid` a cualquier código, sin límite. Con un
diccionario («spring20», «partner40»…) se encuentran los que valen. La regla 12 dice que ningún código llega al
navegador; así se puede llegar a él.

**Cómo se comprobó.** Reproducido: 300 códigos seguidos en 1,1 s, los 300 con 200, y «demo20» sigue `applied` después.

**Arreglo:** un límite por IP a los códigos probados (no a los presupuestos).

## M8 · Un código de precio fijo puede subir el total · media (latente: hoy no hay ninguno)

**Lo que pasa.** Con un código de precio fijo, el pack y los lotes se quedan a su precio y no se aplica ningún tramo.
Con `FLAT_PRICE_CODES=launch=0.99`, una suelta con el lote «Top 5» cuesta **246,40 US$ sin código y 249,99 US$ con
él**, y la página dice «Código de descuento aplicado». Además, se salta el tope del 70 % (0,99 en vez de 73 es un
98,6 % menos).

**Por qué:** `edgefolio/pricing.py:123-129`. Que no haya tramo con un código fijo está escrito; lo que hace con el
total, no.

**Cómo se comprobó.** Calculado con el módulo de precios y el catálogo de verdad.

## M9 · La versión nueva de una estrategia caducada no se puede comprar suelta · media (latente: hoy todo es v1)

**Lo que pasa.** Pasada la «Expiry date», con una v2 publicada, la persona que tiene la v1 se encuentra así:

- Mis estrategias le dice «Esta estrategia caducó: su versión nueva ya no está incluida en tu compra.»;
- la tarjeta dice «Ya es tuya»;
- comprarla suelta da `errAlreadyOwned`.

Sólo puede conseguir la v2 dentro de un pack.

**Por qué:** `edgefolio/orders.py:84` mira la clave de la estrategia, sin versión, y `mine.owned` agrupa por clave.

**Arreglo (decisión):** cuando la v2 no está incluida, contar como «suya» sólo la versión que tiene.

## M10 · Las miniaturas, en caché un año aunque cambien · media

**Lo que pasa.** `/thumbs/<raíz>.webp` sale con `Cache-Control: public, max-age=31536000, immutable`, pero su dirección
no lleva versión. Cuando un catálogo nuevo cambia un gráfico, el servidor rehace la miniatura y los navegadores (y una
caché compartida) siguen enseñando la vieja un año: las tarjetas y la tabla no casan con el PNG de la ficha.

**Por qué:** `edgefolio/routes.py:34` (`FOREVER`) y `:192-200`; la dirección, en `catalogue.py` (`/thumbs/{raíz}.webp`).

**Cómo se comprobó.** Cabecera leída en la tienda en marcha.

**Arreglo (puntual):** añadir `?v=` con la fecha o el sha del gráfico, o quitar `immutable` y dejar un `max-age` corto.

## M11 · Sin baja de las novedades, y lo no confirmado se guarda para siempre · media

**Lo que pasa:**

- No hay forma de darse de baja: `Subscriber.news` no se pone a `False` en ningún sitio, ni hay ruta para ello.
- Las altas que nunca se confirmaron (correo y fecha), las gratis caducadas y las filas del buzón no se borran nunca.
- La única salida es crear una cuenta, demostrar el correo y borrarla.

**Por qué:** búsqueda en `edgefolio/` sin «unsubscribe» ni «baja»; `free.py:103-118` no purga.

**Arreglo:** un enlace de baja en cada correo de novedades (cuando los haya) y una tarea del reloj que borre lo no
confirmado a los 30 días. Es RGPD: decisión del dueño sobre los plazos.

## B1 · Un enlace `#s=` mal formado deja la página en blanco · baja

`/#s=%E0%A4` (o `/#s=%`) deja la página en blanco, con «URI malformed» en la consola, en vez del aviso «No encontramos
esa estrategia.». `static/js/lib/route.js:6` y `:8` llaman a `decodeURIComponent` sin `try`. **Puntual**, con una
prueba.

![`/#s=%E0%A4`: la barra y nada más](capturas/a11_01_hash_mal_formado.png){width=80%}

## B2 · Un código demasiado largo atasca el carrito · baja

La casilla del código no tiene `maxlength`, y el servidor corta en 64 caracteres. Con uno más largo guardado en el
navegador pasa esto:

- cada carga da «Algo de esta petición no es válido. Recarga la página…», y recargar no lo arregla;
- el carrito enseña «≈ 0 €, Pagas 0,00 US$ con PayPal» con una estrategia dentro.

Se sale vaciando la casilla a mano. `views/lite.js:85` y `views/pro.js:20` (sin `maxlength`), y `app.js:64` no comprueba
el tipo de `code` y `applied` leídos del navegador. **Puntual.**

![Un código de 70 caracteres: el aviso y «Pagas 0,00 US$»](capturas/a11_02_codigo_largo_atascado.png){width=80%}

## B3 · Si falla el presupuesto, el carrito enseña el de antes · baja

Con `/api/quote` caído (500 o sin red), el carrito dice «Carrito · 2» y «Pagas 73,00 US$», que es el precio de una. Sale
el aviso, y al pagar el servidor vuelve a poner el precio, así que no se cobra mal. `static/js/app.js:447-454` sólo
avisa. Mejor: quitar el total o marcarlo como «sin calcular».

![Presupuesto caído: dos estrategias y el total de una](capturas/a09_01_presupuesto_caido.png){width=80%}

## B4 · El cobro enseña a cualquiera el dominio del correo de PayPal · baja

`POST /api/orders/<id>/capture` desde otro navegador, con el id de un pedido (que va en la dirección de vuelta de
PayPal: un enlace compartido), devuelve los enlaces escondidos, pero también `"payer": "b•••@example.com"`: la inicial y
el dominio entero, que puede ser el de la empresa de quien compró. La página no lo enseña. `edgefolio/orders.py:230`.
**Puntual:** no mandar `payer` cuando `may_see` es falso.

## B5 · `import --skip-scripts` vacía `catalogue/levels.json` · baja

`edgefolio/release.py:203-210` escribe siempre los niveles de los scripts que encuentra, también si no encuentra
ninguno (`{}`). Un `import --skip-scripts` en una máquina sin los scripts borra los niveles publicados. El comando
`levels` sí se niega a eso (`cli.py`: «un fichero vacío borraría los niveles de verdad»). **Puntual:** no escribir
`levels.json` con `--skip-scripts`.

## B6 · Una estrategia retirada entre el pedido y el cobro se cobra y no se entrega · baja

Si se publica un catálogo sin ella mientras quien compra está en PayPal, el cobro es el total del pedido, pero
`orders.py:226` hace los enlaces sólo de las que siguen en el catálogo: no hay enlace, ni sale en Mis estrategias. El
recibo por correo sí la lista. Raro, pero sin salida para quien compra. Mejor: guardar el script o rechazar el cobro de
lo que ya no está.

## B7 · Los ajustes de dinero no se comprueban · baja

`DISCOUNT_CODES` está documentado como «código=porcentaje», y escribir `spring20=20` es fácil. La tienda arranca y ese
código da el 70 % (el tope). `MAX_DISCOUNT` ≥ 1 quita el tope; un código negativo sube el precio; un código fijo de 0 o
menos da líneas de 0. `edgefolio/settings.py:49-56` y `:130-136`. **Puntual:** no arrancar con un porcentaje fuera de
`(0, 1)`, como hace ya con `PAYPAL_MODE`.

## B8 · Los límites por IP, por proceso y por IPv6 entera · baja

`RateLimit` (`edgefolio/web.py:103`) vive en la memoria de cada proceso: con gunicorn por defecto (2 × núcleos + 1), «20
gratis por IP a la hora» son 180 con 4 núcleos (ya lo dice `docs/API_ENDPOINTS.md`). Y usa la IPv6 entera
(`routes.py:79`): un equipo con un /64 cambia de dirección cuando quiere. El núcleo agrupa por /64 en sus límites. El
tope que de verdad frena (10 gratis al día por dirección) está en la base de datos.

## B9 · Fin de línea en Windows · baja

En un clon de Windows (`core.autocrlf=true`):

- **El import reescribe las 94 vistas previas aunque no cambien:** compara bytes (`catalogue/publish.py:555`), y las
  del clon tienen `\r\n`. `git diff` sale vacío, pero los cuenta como copiados.
- **`restore-scripts` saca los scripts con `\r\n`:** usa `git archive` sin `-c core.autocrlf=false`
  (`edgefolio/cli.py:55`). Así nunca casan con un sha256 del manifiesto.
- **`tuisku_strategy_scripts` no tiene `.gitattributes`:** en este Windows sus `.pine` salen con `\r\n`, y su sha256 en
  disco (`a446ba…`) ya no es el de su propio `manifest.json` (`1f002a…`, el de `\n`). La tienda los entrega así, con
  `\r\n`.
- **Los `.pine` de `d_result\pine_TW_b` son `\r\n` de origen:** el generador los escribió en Windows.

TradingView los lee igual, y los formatos del zip salen iguales. Lo arregla un `*.pine text eol=lf` en los
`.gitattributes` de la tienda y de `tuisku_strategy_scripts`, y comparar sin el fin de línea.

## B10 · Cambios de moneda de ejemplo, sin decirlo · baja

`/api/fx` da `{"source": "example", "date": null, "rates": {"EUR": 0.92, …}}` hasta que corre `fx_update`. Esa tarea
sólo corre los días laborables a las 17:00 de Madrid: esta tienda arrancó un sábado y enseñará «≈ 67 €» con el cambio
de ejemplo hasta el lunes por la tarde. La página no distingue el de ejemplo del del BCE. Mejor: pedir el cambio al
arrancar si no hay `fx.json`, o no enseñar «≈» con el de ejemplo.

## B11 · El redondeo por línea y «Añade X…» · baja (latente)

- **Redondeo:** cada línea se redondea por su cuenta (`pricing.py:141-142`) y el total aparte. Con un código de tres
  decimales (`odd=0.125`) y 3 estrategias de 69, las líneas suman 150,09 US$ y se cobran 150,08. Hoy, con precios
  enteros y códigos de dos decimales, cuadra.
- **«Añade X más para llegar al N %»** no mira el tope del 70 % (`pricing.py:90`). Con un código del 30 % o más,
  promete un tramo que no da nada más. Con «demo20», no pasa.

## B12 · Pequeños de código · baja

- **`/thumbs` puede dar 500** después de un `import --prune` con la tienda en marcha: la raíz sigue en la lista guardada
  y su PNG ya no está (`media.py:70-74`; `routes.thumb` sólo recoge `KeyError`). Lo mismo con un PNG roto.
- **El recuento de niveles del import dice «94 de 94 … ; 49 sin su script»:** cuenta las 49 horarias de acciones que
  deja fuera (`release.py:203`). Se vio en la prueba (INFORME §1.3).
- **Dos «Pedir un enlace nuevo» a la vez dan dos enlaces** (`mine.py:118-128`, sin una inserción condicional): un
  doble clic, 20 descargas.
- **«Novedades» usa la fecha local del servidor; la caducidad, la UTC** (`catalogue.py:172` frente a `:178`): la pestaña
  cambia a medianoche de donde esté el servidor.
- **Carreras al cambiar de idioma:** una respuesta en el idioma de antes que llega tarde (`fetchOne`, `app.js:300`)
  pisa la explicación del indicador, que va marcada con su idioma. En Pro, `reloadPro` cancela los histogramas
  pendientes.
- **Latentes:** una opción vacía en un desplegable de Pro (`search.py:107` frente a `:258`) y un ticker con punto
  (BRK.B) que no pasaría el patrón de las miniaturas.

## B13 · Las pruebas de un correo no caducan nunca · baja (diseño)

Una cuenta que demostró `x@empresa` lo sigue teniendo para siempre (`proofs.py:37`). Si la dirección pasa a otra
persona y esta compra sin cuenta, la primera ve sus enlaces y los renueva. Decisión del dueño (¿caducar a los N meses?).

## B14 · El PayPal simulado vive en la memoria de cada proceso · baja

`FakePayPal` (`paypal.py:79`) guarda los pedidos en un diccionario del proceso. Con `PAYPAL_MODE=fake` y varios procesos
de gunicorn (un servidor de pruebas), el cobro puede llegar a otro proceso: «pedido desconocido» → `errPayPal`. En local
(`python app.py`, un proceso) no pasa. Basta saberlo, o usar `sandbox` en un servidor de pruebas.

---

## Para el núcleo (no se tocó)

- `/zt/i18n.json` pesa 656 KB (los 8 idiomas) y se pide en cada página, con `max-age=300`; con el servidor de
  desarrollo va sin comprimir. Detrás de nginx con gzip pesará mucho menos, pero cada página baja los 8 idiomas.
- El kit de pruebas elige un puerto al azar que puede ser uno que Chromium bloquea (`ERR_UNSAFE_PORT`, el 1720).
- Cada comando `flask` imprime «Sin ZLECITOOL_FACTOR_KEY: aquí no hay app de códigos».

## Cómo se hizo

- **Revisiones de código:** tres, por zonas, en paralelo y sin tocar el repo (sus guiones de cálculo, en la carpeta
  temporal de la sesión).
- **Confirmación de cada hallazgo:** se volvió a hacer aparte. Los guiones de esta pasada están en `scripts/a01_…` a
  `a11_…`, y sus salidas, en `resultados/auditoria_*.json`. Las simulaciones con el kit del repo, en
  `%TEMP%\claude\…\scratchpad\audit_tests\` y `…\audit\`; se corren con
  `python -m pytest -p tests.conftest -c pytest.ini --rootdir . <fichero>` desde el repo, y no escriben en él.
- **El repo** quedó como estaba (`git status` limpio, en `8c961a1e`).
