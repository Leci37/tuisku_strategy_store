## Dinero (confirmado)

D1 alta — Cobro hecho en PayPal y no apuntado: irrecuperable y dice «No se te ha cobrado nada».
  orders.py:137-152 capture; paypal.py:67-75 sin envolver httpx (ReadTimeout/ConnectError → 500, no PayPalError);
  sin reconciliar (GET /v2/checkout/orders/{id}) ni 422 ORDER_ALREADY_CAPTURED tratado; sin PayPal-Request-Id; sin webhook.
  app.js:508 capture().catch → fail + go shop (se pierde el token; el carrito no se vacía: sin cuenta puede pagar otra vez).
  Simulado (audit_tests/test_cobro_perdido.py): 1.º 500, 2.º y 3.º 502 errPayPal «ORDER_ALREADY_CAPTURED», pedido CREATED.
  Texto errPayPal: «PayPal no respondió. No se te ha cobrado nada: inténtalo dentro de unos minutos.»
  Además el 502 devuelve `detail` con el texto crudo de PayPal al navegador.
  Más probable: recargar /thanks mientras el primer cobro espera (la 2.ª ve 422 → aviso «no se te ha cobrado», la 1.ª acaba PAID).
D2 alta — Cobro PENDING → FAILED y «no se te ha cobrado nada por él» (orders.py:141-144). Simulado: 402 errPayment, FAILED.
  Un reintento: 422 → errPayPal. Nada lo pasa a PAID cuando PayPal lo libera.
D3 media-alta — Lote/pack que encarece al bajar de tramo (pricing.py:119-121,132; vals_cart.js addBundle quita las sueltas).
  Reproducido por API y en la página: 15 en el carrito 633,00 → con «Top 5» 704,25 US$ (≈ 582 € → ≈ 648 €), con «Ahorra un 32 %».
  Contradice pricing.py:5-7 «un pack nunca cuesta más que comprarlas sueltas».
D4 media — Código de precio fijo sube el total y salta MAX_DISCOUNT (pricing.py:123-129). launch=0.99: 246,40 → 249,99 «aplicado».
D5 media (latente) — Dueño de una caducada no puede comprar la v2 suelta: errAlreadyOwned (orders.py:84, mine.owned por clave)
  y errUpdateExpired en Mis estrategias (mine.py:120-121). Sólo en un lote o el pack.
D6 media-baja — Códigos adivinables: /api/quote sin límite; 300 códigos en 1,1 s, code_status applied/invalid.
D7 baja-media — Estrategia retirada entre pedido y cobro: se cobra y no se entrega (orders.py:226).
D8 baja-media (configuración) — Sin comprobar DISCOUNT_CODES/FLAT/MAX_DISCOUNT: spring20=20 aceptado → 70 %.
D9 baja (latente) — Redondeo por línea ≠ total: odd=0.125, 3×69 → líneas 150,09, cobro 150,08 (pricing.py:141-142).
D10 baja — Presupuesto caído deja el total viejo: «Carrito · 2» con «Pagas 73,00 US$» (app.js:447-454). Con aviso.
D11 baja (latente) — «Añade X para llegar al N %» no mira el tope (con códigos ≥ 0,31; hoy demo20 no).
