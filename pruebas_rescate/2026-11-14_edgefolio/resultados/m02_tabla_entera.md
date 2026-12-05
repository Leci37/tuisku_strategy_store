| # | Qué | De dónde salió | Arreglado aquí o en la nube | Commit | ¿En `_ztool_dev`? | ¿Subido? | CI | Si no se hizo, por qué |
|---|---|---|---|---|---|---|---|---|
| I1 | La CI de `_ztool_dev` en rojo con el núcleo 0.35 (clave repetida y dos pruebas) | INFORME, Pendiente 0 | aquí (esta sesión) | `c10bfa5a`, `7db6d949` | sí | sí | verde (run 43648557900) |  |
| I2 | `tools/design_update.py` falla en Windows | INFORME §15.1 | aquí (esta sesión), antes de la auditoría | `ed56698f` | sí | sí | rojo en su push (run 43634740559, por I1); verde desde el run 43648557900 |  |
| I3 | Dos pruebas suponían Linux | INFORME §15.1 | aquí (esta sesión), antes de la auditoría | `8c961a1e` | sí | sí | rojo en su push (run 43634740559, por I1); verde desde el run 43648557900 |  |
| N1 | El núcleo a `v0.35.0` (`requirements.txt`, README) | CORRECCIONES, dueño 1 | aquí (esta sesión) | `77fc53e3` | sí | sí | verde (run 43705817066) |  |
| N2 | Cobrar con los pagos del núcleo en vez del PayPal propio | CHANGELOG del núcleo 0.35; dueño 1 | — | — | — | — | — | El dueño: se apunta, no se hace |
| A1 | Un cobro hecho y no apuntado no se recupera y dice «No se te ha cobrado nada» | AUDITORÍA | aquí (esta sesión) | `c229e8de` | sí | sí | verde (run 43650603031) |  |
| A2 | Un cobro `PENDING` queda `FAILED` para siempre | AUDITORÍA | aquí (esta sesión) | `c229e8de` | sí | sí | verde (run 43650603031) |  |
| A3 | Las vistas previas enseñan modelos enteros que se venden | AUDITORÍA | aquí (esta sesión) | `d348f711` | sí | sí | verde (run 43649317393) |  |
| M1 | Un pack encarece el carrito (dueño 7) | AUDITORÍA; CORRECCIONES, dueño 7 | aquí (esta sesión) | `3594aa53` | sí | sí | verde (run 43713330921) |  |
| M2 | Una gratis que pasa a ser de pago (dueño 8) | AUDITORÍA; CORRECCIONES, dueño 8 | aquí (esta sesión) | `adfb039d` | sí | sí | verde (run 43713330921) |  |
| M3 | Las novedades se confirman con un GET | AUDITORÍA; CORRECCIONES, dueño 9 | — | — | — | — | — | Espera el diseño: un botón nuevo en la página |
| M4 | Un `HEAD` gasta descargas | AUDITORÍA | aquí (esta sesión) | `cfb0d63e` | sí | sí | verde (run 43650603031) |  |
| M5 | Dejar a otra dirección sin sus gratis; una cuenta veía lo pedido para cualquier dirección (dueño 10) | AUDITORÍA; CORRECCIONES, dueño 10 | aquí (esta sesión) | `1e122781`, `fd2b494f` | sí | sí | verde (run 43713330921) |  |
| M6 | «Confirma tu correo» cada minuto a la misma dirección | AUDITORÍA | aquí (esta sesión) | `83deddef` | sí | sí | verde (run 43651804570) |  |
| M7 | Los códigos de descuento se adivinan | AUDITORÍA | aquí (esta sesión) | `83deddef` | sí | sí | verde (run 43651804570) |  |
| M8 | Un código de precio fijo sube el total y se salta el tope (dueño 11) | AUDITORÍA; CORRECCIONES, dueño 11 | aquí (esta sesión) | `f92fce40` | sí | sí | verde (run 43713330921) |  |
| M9 | La v2 de una caducada no se puede comprar suelta (dueño 11) | AUDITORÍA; CORRECCIONES, dueño 11 | aquí (esta sesión) | `f92fce40` | sí | sí | verde (run 43713330921) |  |
| M10 | Las miniaturas, en caché un año aunque cambien | AUDITORÍA | aquí (esta sesión) | `39567bff` | sí | sí | verde (run 43651804570) |  |
| M11 | Sin baja de las novedades; lo no confirmado no se borra (dueño 12) | AUDITORÍA; CORRECCIONES, dueño 12 | aquí (esta sesión) | `b579c53d` | sí | sí | verde (run 43713330921) |  |
| B1 | Un enlace `#s=` mal formado deja la página en blanco | AUDITORÍA | aquí (esta sesión) | `f4282154` | sí | sí | verde (run 43651804570) |  |
| B2 | Un código de más de 64 caracteres atasca el carrito | AUDITORÍA | aquí (esta sesión) | `f4282154` | sí | sí | verde (run 43651804570) |  |
| B3 | Con el presupuesto caído, el carrito enseña el total de antes | AUDITORÍA; CORRECCIONES, dueño 9 | — | — | — | — | — | Espera el diseño: un estado «sin calcular» |
| B4 | El cobro da a cualquiera el dominio del correo de PayPal | AUDITORÍA | aquí (esta sesión) | `b31031c4` | sí | sí | verde (run 43650603031) |  |
| B5 | `import --skip-scripts` vacía `levels.json` | AUDITORÍA | aquí (esta sesión) | `53d0cb23` | sí | sí | verde (run 43651804570) |  |
| B6 | Lo retirado mientras se paga se cobra y no se entrega | AUDITORÍA | aquí (esta sesión) | `3967436c` | sí | sí | verde (run 43651804570) |  |
| B7 | Los ajustes de dinero no se comprueban | AUDITORÍA | aquí (esta sesión) | `b49a17b9` | sí | sí | verde (run 43651804570) |  |
| B8a | Los límites por IP tratan cada IPv6 aparte | AUDITORÍA | aquí (esta sesión) | `a2f2141d` | sí | sí | verde (run 43651804570) |  |
| B8b | Los límites por IP son por proceso | AUDITORÍA; CORRECCIONES 6.2 | — | — | — | — | — | Grande: los límites a la base de datos, mejor en el núcleo |
| B9a | Fin de línea: el import reescribe las 94 vistas previas en Windows | AUDITORÍA; CORRECCIONES 6.1 | aquí (esta sesión) | `f8235bcd` | sí | sí | verde (run 43713330921) |  |
| B9b | Fin de línea: `tuisku_strategy_scripts`, 0 de 143 casan con su manifiesto en Windows | AUDITORÍA; CORRECCIONES, dueño 2 | aquí (esta sesión) (`tuisku_strategy_scripts`) | `6dd1035` | no aplica: sólo tiene `main` | sí, en `main` | no tiene CI |  |
| B9c | Fin de línea: `restore-scripts` saca `\r\n` | AUDITORÍA | — | — | — | — | — | No era un fallo: los scripts de `c3fa796` están así en git |
| B10 | El «≈» con los cambios de ejemplo (dueño 14) | AUDITORÍA; CORRECCIONES, dueño 14 | aquí (esta sesión) | `3e4e07a2` | sí | sí | verde (run 43713330921) |  |
| B11a | El redondeo por línea con códigos de tres decimales | AUDITORÍA; CORRECCIONES 6.3 | aquí (esta sesión) | `e3f86f5e` | sí | sí | verde (run 43713330921) |  |
| B11b | «Añade X…» no mira el tope | AUDITORÍA | aquí (esta sesión) | `58e36f41` | sí | sí | verde (run 43652486325) |  |
| B12a | `/thumbs` da 500 sin su gráfico | AUDITORÍA | aquí (esta sesión) | `7c223eb4` | sí | sí | verde (run 43651804570) |  |
| B12b | El recuento de niveles del import cuenta las que deja fuera | AUDITORÍA; CORRECCIONES 6.4 | aquí (esta sesión) | `620a39d0` | sí | sí | verde (run 43713330921) |  |
| B12c | Dos «Pedir un enlace nuevo» a la vez dan dos | AUDITORÍA; CORRECCIONES 6.4 | aquí (esta sesión) | `a92c8455` | sí | sí | verde (run 43713330921) |  |
| B12d | «Novedades» con la fecha local; la caducidad, con la UTC | AUDITORÍA; CORRECCIONES 6.4 | aquí (esta sesión) | `b09ee442` | sí | sí | verde (run 43713330921) |  |
| B12e | Al cambiar de idioma, una respuesta tardía pisa la explicación | AUDITORÍA; CORRECCIONES 6.4 | — | — | — | — | — | Baja; su prueba pide retener una respuesta en el navegador: queda apuntada |
| B12f | Latentes: una opción vacía en Pro, un ticker con punto | AUDITORÍA | — | — | — | — | — | Latentes: ningún dato de hoy los provoca |
| B13 | Las pruebas de un correo no caducan (dueño 15: 12 meses) | AUDITORÍA; CORRECCIONES, dueño 15 | aquí (esta sesión) | `eba9872d` | sí | sí | verde (run 43713330921) |  |
| B14 | El PayPal simulado en varios procesos (dueño 16) | AUDITORÍA; CORRECCIONES, dueño 16 | aquí (esta sesión) | `c17e87c9` | sí | sí | verde (run 43713330921) |  |
| I4 | El paquete de `d_result` trae tuisku.eu | INFORME, Pendiente 1 | — | — | — | — | — | La carpeta del generador sólo se lee: volver a escribir el paquete es del generador |
| I5 | El import rechaza los scripts de `tuisku_strategy_scripts` (otro sha256) | INFORME §1.2 | — | — | — | — | — | Sus scripts son los de tuisku.ai y el manifiesto del paquete, los de tuisku.eu: va con I4 |
| I6 | `catalogue/levels.json` sin publicar (dueño 3) | INFORME, Pendiente 2; CORRECCIONES, dueño 3 | aquí (esta sesión) | `b680201d` | sí | sí | verde (run 43713330921) |  |
| I7 | «Novedades · 0» (dueño 4) | INFORME, Pendiente 3; CORRECCIONES, dueño 4 | aquí (esta sesión) | `3e4e07a2` | sí | sí | verde (run 43713330921) |  |
| I8 | PayPal `sandbox` sin probar (dueño 5) | INFORME, Pendiente 4 | — | — | — | — | — | Necesita las claves del dueño en el `.env` |
| I9 | El recibo dice «entra con este correo» (dueño 6) | INFORME, Pendiente 5; CORRECCIONES, dueño 6 | aquí (esta sesión) | `fdfaada2` | sí | sí | verde (run 43713330921) |  |
| I10 | `errBundleOverlap` sin probar en la página | INFORME, Pendiente 6 | — | — | — | — | — | No es un fallo: ningún par de lotes comparte estrategia |
| I11 | Los importes del recibo, a la inglesa | INFORME, Para el núcleo | — | — | — | — | — | Del núcleo |
| I12 | «Sin ZLECITOOL_FACTOR_KEY…» en cada comando | INFORME, Para el núcleo | — | — | — | — | — | Del núcleo |
| I13 | El kit de pruebas elige un puerto que Chromium bloquea | INFORME, Para el núcleo | — | — | — | — | — | Del núcleo |
| I14a | README: el núcleo de `../zlecitool-core`, lo que da un enlace, la vista previa | INFORME, Propuestas para la guía | aquí (esta sesión) | `afa38f7b` | sí | sí | verde (run 43713330921) |  |
| I14b | `docs/`: «Novedades · 94», capturas, el recibo en `fake`, las rutas nuevas | INFORME, Propuestas; CORRECCIONES, dueño 13 | — | — | — | — | — | `docs/` no se toca: el texto propuesto, en «Para `docs/`» |
| I14c | `CLAUDE.md`: avisar del paquete de `2d00ddc` y contar `tuisku_strategy_scripts` | INFORME, Propuestas para la guía | — | — | — | — | — | Son las instrucciones de las sesiones: el texto propuesto, en «Para `docs/`» |
| I15 | `/zt/i18n.json` pesa 656 KB en cada página | AUDITORÍA, Para el núcleo | — | — | — | — | — | Del núcleo |
| CH1 | Un solo Chromium para toda la sesión de pytest (36 lanzamientos → 1), con una prueba que lo vigila | Regla del dueño (15 nov), por la sesión de SolarVillage | aquí (esta sesión) | `1409ab55` | sí | sí | verde (run 43724854303) |  |
| CH3 | Una carrera en la prueba de la v2 (de M9): contaba antes de que llegara lo de la cuenta | Al medir lo del Chromium | aquí (esta sesión) | `eda686ce` | sí | sí | verde (run 43724854303) |  |
| CH2 | La regla del Chromium, en el `CLAUDE.md` de Edgefolio (regla 24) | Regla del dueño (15 nov); aprobada por él en persona | aquí (esta sesión) | `63de2159` | sí | sí | verde (run 43745731690) |  |
| C1 | PR #1: `main` ← `claude/optimistic-babbage-b45m85` (5 oct) | La nube | nube (sesión de octubre) | — | — | — | — | Abierto contra `main`; lo suyo ya está en `_ztool_dev` (0 commits que no estén): no se toca |
| C2 | `claude/wonderful-mayer-efzq8h`: 9 commits del 6 oct | La nube | nube (sesión de octubre) | — | — | — | — | No se fusiona: 7 ya están en `_ztool_dev` con otro hash y 2 son de antes (uno, «WIP (untested)»), con versiones más nuevas arriba |
