---
lang: es
---

# Mejoras · Edgefolio · 15-11-2026

Segunda vuelta del dueño, ya despierto: listar todas las mejoras vistas en las pruebas, mirar lo que cambió en la
nube, aplicar las mejoras y hacer una tabla de dónde está cada cosa. Viene después de la prueba
([INFORME.md](INFORME.md)), la auditoría ([AUDITORIA.md](AUDITORIA.md)) y las correcciones de anoche
([CORRECCIONES.md](CORRECCIONES.md)). La tabla lleva también lo de anoche, para que se vea entero.

Repos de esta sesión:

- `tuisku_strategy_store`, la tienda: se trabaja en `_ztool_dev`;
- `tuisku_strategy_scripts`, los scripts que se venden: sólo tiene `main`.

No se tocó `_ztool_main`, ni las etiquetas, ni el núcleo, ni `docs/`, ni la carpeta del generador.

## Resumen

**61 filas en la tabla:** las 56 de mis listas (INFORME, AUDITORÍA, CORRECCIONES y el núcleo), 2 de la nube y 3 de
la regla del Chromium de la tarde (sección 6).

| | Cuántas |
|---|---:|
| **Hechas aquí** | **42**: 23 hoy, 17 anoche (CORRECCIONES) y 2 antes de la auditoría |
| **Venidas de la nube** | **0**: hay 2 cosas en la nube y ninguna se fusiona (abajo) |
| **Fusionado** | nada: no había nada terminado que fusionar |
| **Quedan** | **19**, cada una con su porqué en la tabla |

Las 19 que quedan:

- **5 del núcleo:** I11, I12, I13, I15 y B8b.
- **5 que esperan algo del dueño o de otro:**
  - las claves de `sandbox` (I8);
  - el diseño de M3 y B3;
  - el paquete del generador (I4 e I5).
- **3 apuntadas a petición del dueño o que no se tocan:**
  - cobrar con los pagos del núcleo (N2);
  - el PR #1 y la rama `wonderful-mayer` (C1, C2).
- **2 textos propuestos para `docs/` y `CLAUDE.md`** (I14b, I14c).
- **2 que no eran fallos** (I10, B9c).
- **2 bajas o latentes** (B12e, B12f).

**Lo que se hizo hoy:**

- **El núcleo, a `v0.35.0`.**
- **Las decisiones del dueño, como se recomendaron:** 3, 4, 6, 7, 8, 10, 11, 12, 14 y 15. Dos con un matiz que
  explico en la sección 2: el 7, para no cambiar los precios, y el 8, por E8.
- **Los técnicos:** B9 en la tienda y en `tuisku_strategy_scripts`, B11a, B12 (tres de sus cuatro restos) y B14.
- **El README.**
- **Por la tarde, la regla del Chromium** (sección 6): un solo Chromium para toda la suite, de 36
  lanzamientos a 1, con una prueba que lo vigila, y la regla 24 de su `CLAUDE.md`, que el dueño aprobó.

Son 21 commits en la tienda, uno por tema, y uno en `tuisku_strategy_scripts`.

**Una línea por repo:**

- **`tuisku_strategy_store`:** todo esto está ya arriba en `_ztool_dev`, con la CI en verde en `63de2159` (run
  43745731690).
- **`tuisku_strategy_scripts`:** su arreglo está arriba en `main` (`6dd1035`). Sólo tiene esa rama y no tiene CI.

Una nota sobre los commits intermedios: entre `1e122781` (M5) y `fd2b494f` (M5b), dos pruebas del navegador estaban en
rojo, porque M5b termina lo que empieza M5. Se subieron juntos, y la CI del push está en verde.

## 1 · La nube

`git fetch --prune` de los dos repos el 15-11 por la mañana, después del apagón:

- **`origin/_ztool_dev` de la tienda:** nada nuevo desde el último push de anoche (`58e36f41`).
- **Las ramas `claude/*` de la tienda:** sólo una con commits que no están en `_ztool_dev`,
  `claude/wonderful-mayer-efzq8h`, con 9 commits del 6 de octubre:
  - 7 ya están en `_ztool_dev` con otro hash (`git cherry` los marca con «-»);
  - los otros 2 son de antes de que `_ztool_dev` los hiciera de otra forma: «WIP (untested): tools/dc2htm.py,
    tools/design_update.py…» y la fila de confianza del 6 de octubre. Las dos cosas están arriba, más nuevas.

  No se fusiona: está a medias («WIP») y fusionarla traería versiones viejas encima de las de hoy.
- **Los PR abiertos de la tienda:** el #1, de octubre, contra `main` (`claude/optimistic-babbage-b45m85`). Todo lo
  suyo ya está en `_ztool_dev` (0 commits que no estén). Apuntado, sin tocar.
- **`tuisku_strategy_scripts`:** sólo `main`, sin ramas nuevas ni PR.

Así que en esta tienda **no hay nada de la nube que fusionar**: todo lo de la tabla se hizo en esta sesión.

## 2 · Lo que se hizo hoy

Cada mejora cumple cuatro cosas:

- **una prueba que falla sin el cambio:** se corre con el código de antes y sus salidas están en
  `resultados/mej_*_sin_cambio.txt`;
- **`pytest` en verde** con el núcleo `v0.35.0`;
- **un commit por tema;**
- **la CI en verde** tras subirla.

Lo que se ve en la página se comprobó en vivo contra la tienda de 5105, con capturas de antes y de después
(`scripts/m01_vivo.py`, `resultados/m01_antes.json` y `m01_despues.json`).

**El núcleo a `v0.35.0`** · `77fc53e3`. Su CHANGELOG sólo pide dos cosas a Edgefolio:

- `"ads": false` en la ficha, que ya estaba;
- dejar su PayPal propio por los pagos del núcleo, que el dueño dijo apuntar y no hacer.

La suite pasa entera con la `v0.35.0` (363 pruebas entonces), y el README dice la misma etiqueta que
`requirements.txt`, con una prueba que lo mira.

**Las decisiones del dueño, como se recomendaron:**

- **3 · Niveles en «Cómo decide»** (`b680201d`):
  - `catalogue/levels.json`, publicado, sacado con `flask edgefolio levels` de los scripts de
    `tuisku_strategy_scripts` (94 de 94, iguales a los del import de la guía);
  - el visitante los ve sólo en las de varios árboles (28 de 94). En una de un árbol, ese árbol y sus niveles son el
    modelo entero.
- **4 · «Novedades · 0» se esconde** (`3e4e07a2`).
- **6 · El recibo** (`fdfaada2`): dice que lo comprado sin cuenta se ve al confirmar el correo en «¿Compraste sin
  cuenta?», en los 8 idiomas.
- **7 · El pack nunca encarece** (`3594aa53`), con una salvedad que explico abajo: 633,00 → 563,40 US$ con «Top 5»
  (antes, 704,25).
- **8 · La gratis que pasa a ser de pago** (`adfb039d`): su enlace sirve, hasta que caduca, la versión que se pidió;
  ya no se renueva (`errNoLongerFree`); y, gastado o caducado, se puede comprar. Mientras sirve, es suya y no se vende
  suelta, por E8.
- **10 · M5** (`1e122781` y `fd2b494f`): el tope del día de una dirección se cuenta por quien pide (la cuenta o la IP),
  más 20 al día por dirección de todos. Con la sesión abierta, una gratis sale en la cuenta si se mandó a su propio
  correo o a uno demostrado, y no si se mandó a cualquier otra dirección.
- **11 · Las guardas de M8 y M9** (`f92fce40`):
  - un código de precio fijo nunca sube el total ni pasa el tope;
  - la v2 de una caducada se vende, y «Ya es tuya» mira si se puede renovar.
- **12 · Las novedades** (`b579c53d`):
  - un enlace de baja en cada correo de novedades (también en `flask edgefolio subscribers`);
  - una tarea diaria, `purge`, que borra las altas sin confirmar de 30 días y las gratis caducadas hace 90.
- **14 · Sin «≈» con el cambio de ejemplo** (`3e4e07a2`): los precios, en dólares hasta el primer cambio del BCE.
- **15 · Las pruebas de un correo valen 12 meses** (`eba9872d`).

**Los técnicos y los menores:**

- **B9a, en la tienda** (`f8235bcd`): `*.pine text eol=lf`, y el import no reescribe una vista previa sólo por el fin
  de línea.
- **B9b, en `tuisku_strategy_scripts`** (`6dd1035`, en `main`): `*.pine text eol=lf`. En un clon de Windows casaban 0
  de 143 scripts con su `manifest.json`; ahora, 143.
- **B11a** (`e3f86f5e`): un código con más de dos decimales no arranca.
- **B14** (`c17e87c9`): con el PayPal simulado, gunicorn arranca un solo proceso.
- **B12:**
  - «Novedades» con la fecha UTC (`b09ee442`);
  - el recuento de niveles del import sin las que deja fuera (`620a39d0`);
  - dos «Pedir un enlace nuevo» a la vez dan uno (`a92c8455`).
- **El README** (`afa38f7b`): lo que propuso el INFORME (instalar el núcleo de la etiqueta, lo que gasta un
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

**Lo que se vio al revisar:** B9c, «`restore-scripts` saca `\r\n`», no era un fallo del comando. Los scripts del
commit `c3fa796` que trae están guardados así en git, y `git archive` los da tal cual. La auditoría se equivocó ahí.

**En vivo** (antes → después):

- las pestañas, con «Novedades · 0» → sin ella;
- el carrito de 15 con el cambio de ejemplo, «≈ 971 € · ≈ 582 € · Pagas 633,00 US$» → «1.055,00 US$ · 633,00 US$»;
- con «Top 5»: 704,25 (−25 %) → 563,40 US$ (−40 %);
- «Cómo decide» de ADBE 1S00 (tres árboles): sin Comprar ni Vender → con ellos; PYPL 1MAD (un árbol): igual, sin ellos;
- el recibo: «(entra con este correo)» → la línea nueva;
- el correo de una gratis con novedades: sin baja → con su enlace de baja.

![Antes: «Novedades · 0»](capturas/m01_antes_01_pestanas.png){width=80%}

![Después: sin la pestaña](capturas/m01_despues_01_pestanas.png){width=80%}

![Antes: con «Top 5», 704,25 US$ (−25 %)](capturas/m01_antes_03_carrito_con_top5.png){width=80%}

![Después: con «Top 5», 563,40 US$ (−40 %), sin «≈»](capturas/m01_despues_03_carrito_con_top5.png){width=80%}

![Antes: «Cómo decide» de ADBE 1S00, sin niveles](capturas/m01_antes_04_como_decide_tres_arboles.png){width=80%}

![Después: con Comprar, Vender y Esperar (tres árboles)](capturas/m01_despues_04_como_decide_tres_arboles.png){width=80%}

## 3 · La tabla: dónde está cada cosa

Comprobada con `git branch -r --contains <commit>` (la columna «¿En `_ztool_dev`?» dice si `origin/_ztool_dev` lo
contiene) y con `gh run list` (el run de la CI del push que lo subió). «Aquí» es esta sesión; ninguna fila viene de
la nube.

**3a · Qué es cada cosa, de dónde salió y, si no se hizo, por qué** (las 61):

| # | Qué | De dónde salió | Arreglado aquí o en la nube | Si no se hizo, por qué |
|---|---|---|---|---|
| I1 | La CI de `_ztool_dev` en rojo con el núcleo 0.35 (clave repetida y dos pruebas) | INFORME, Pendiente 0 | aquí (esta sesión) | — |
| I2 | `tools/design_update.py` falla en Windows | INFORME §15.1 | aquí (esta sesión), antes de la auditoría | — |
| I3 | Dos pruebas suponían Linux | INFORME §15.1 | aquí (esta sesión), antes de la auditoría | — |
| N1 | El núcleo a `v0.35.0` (`requirements.txt`, README) | CORRECCIONES, dueño 1 | aquí (esta sesión) | — |
| N2 | Cobrar con los pagos del núcleo en vez del PayPal propio | CHANGELOG del núcleo 0.35; dueño 1 | — | El dueño: se apunta, no se hace |
| A1 | Un cobro hecho y no apuntado no se recupera y dice «No se te ha cobrado nada» | AUDITORÍA | aquí (esta sesión) | — |
| A2 | Un cobro `PENDING` queda `FAILED` para siempre | AUDITORÍA | aquí (esta sesión) | — |
| A3 | Las vistas previas enseñan modelos enteros que se venden | AUDITORÍA | aquí (esta sesión) | — |
| M1 | Un pack encarece el carrito (dueño 7) | AUDITORÍA; CORRECCIONES, dueño 7 | aquí (esta sesión) | — |
| M2 | Una gratis que pasa a ser de pago (dueño 8) | AUDITORÍA; CORRECCIONES, dueño 8 | aquí (esta sesión) | — |
| M3 | Las novedades se confirman con un GET | AUDITORÍA; CORRECCIONES, dueño 9 | — | Espera el diseño: un botón nuevo en la página |
| M4 | Un `HEAD` gasta descargas | AUDITORÍA | aquí (esta sesión) | — |
| M5 | Dejar a otra dirección sin sus gratis; una cuenta veía lo pedido para cualquier dirección (dueño 10) | AUDITORÍA; CORRECCIONES, dueño 10 | aquí (esta sesión) | — |
| M6 | «Confirma tu correo» cada minuto a la misma dirección | AUDITORÍA | aquí (esta sesión) | — |
| M7 | Los códigos de descuento se adivinan | AUDITORÍA | aquí (esta sesión) | — |
| M8 | Un código de precio fijo sube el total y se salta el tope (dueño 11) | AUDITORÍA; CORRECCIONES, dueño 11 | aquí (esta sesión) | — |
| M9 | La v2 de una caducada no se puede comprar suelta (dueño 11) | AUDITORÍA; CORRECCIONES, dueño 11 | aquí (esta sesión) | — |
| M10 | Las miniaturas, en caché un año aunque cambien | AUDITORÍA | aquí (esta sesión) | — |
| M11 | Sin baja de las novedades; lo no confirmado no se borra (dueño 12) | AUDITORÍA; CORRECCIONES, dueño 12 | aquí (esta sesión) | — |
| B1 | Un enlace `#s=` mal formado deja la página en blanco | AUDITORÍA | aquí (esta sesión) | — |
| B2 | Un código de más de 64 caracteres atasca el carrito | AUDITORÍA | aquí (esta sesión) | — |
| B3 | Con el presupuesto caído, el carrito enseña el total de antes | AUDITORÍA; CORRECCIONES, dueño 9 | — | Espera el diseño: un estado «sin calcular» |
| B4 | El cobro da a cualquiera el dominio del correo de PayPal | AUDITORÍA | aquí (esta sesión) | — |
| B5 | `import --skip-scripts` vacía `levels.json` | AUDITORÍA | aquí (esta sesión) | — |
| B6 | Lo retirado mientras se paga se cobra y no se entrega | AUDITORÍA | aquí (esta sesión) | — |
| B7 | Los ajustes de dinero no se comprueban | AUDITORÍA | aquí (esta sesión) | — |
| B8a | Los límites por IP tratan cada IPv6 aparte | AUDITORÍA | aquí (esta sesión) | — |
| B8b | Los límites por IP son por proceso | AUDITORÍA; CORRECCIONES 6.2 | — | Grande: los límites a la base de datos, mejor en el núcleo |
| B9a | Fin de línea: el import reescribe las 94 vistas previas en Windows | AUDITORÍA; CORRECCIONES 6.1 | aquí (esta sesión) | — |
| B9b | Fin de línea: `tuisku_strategy_scripts`, 0 de 143 casan con su manifiesto en Windows | AUDITORÍA; CORRECCIONES, dueño 2 | aquí (esta sesión) (`tuisku_strategy_scripts`) | — |
| B9c | Fin de línea: `restore-scripts` saca `\r\n` | AUDITORÍA | — | No era un fallo: los scripts de `c3fa796` están así en git |
| B10 | El «≈» con los cambios de ejemplo (dueño 14) | AUDITORÍA; CORRECCIONES, dueño 14 | aquí (esta sesión) | — |
| B11a | El redondeo por línea con códigos de tres decimales | AUDITORÍA; CORRECCIONES 6.3 | aquí (esta sesión) | — |
| B11b | «Añade X…» no mira el tope | AUDITORÍA | aquí (esta sesión) | — |
| B12a | `/thumbs` da 500 sin su gráfico | AUDITORÍA | aquí (esta sesión) | — |
| B12b | El recuento de niveles del import cuenta las que deja fuera | AUDITORÍA; CORRECCIONES 6.4 | aquí (esta sesión) | — |
| B12c | Dos «Pedir un enlace nuevo» a la vez dan dos | AUDITORÍA; CORRECCIONES 6.4 | aquí (esta sesión) | — |
| B12d | «Novedades» con la fecha local; la caducidad, con la UTC | AUDITORÍA; CORRECCIONES 6.4 | aquí (esta sesión) | — |
| B12e | Al cambiar de idioma, una respuesta tardía pisa la explicación | AUDITORÍA; CORRECCIONES 6.4 | — | Baja; su prueba pide retener una respuesta en el navegador: queda apuntada |
| B12f | Latentes: una opción vacía en Pro, un ticker con punto | AUDITORÍA | — | Latentes: ningún dato de hoy los provoca |
| B13 | Las pruebas de un correo no caducan (dueño 15: 12 meses) | AUDITORÍA; CORRECCIONES, dueño 15 | aquí (esta sesión) | — |
| B14 | El PayPal simulado en varios procesos (dueño 16) | AUDITORÍA; CORRECCIONES, dueño 16 | aquí (esta sesión) | — |
| I4 | El paquete de `d_result` trae tuisku.eu | INFORME, Pendiente 1 | — | La carpeta del generador sólo se lee: volver a escribir el paquete es del generador |
| I5 | El import rechaza los scripts de `tuisku_strategy_scripts` (otro sha256) | INFORME §1.2 | — | Sus scripts son los de tuisku.ai y el manifiesto del paquete, los de tuisku.eu: va con I4 |
| I6 | `catalogue/levels.json` sin publicar (dueño 3) | INFORME, Pendiente 2; CORRECCIONES, dueño 3 | aquí (esta sesión) | — |
| I7 | «Novedades · 0» (dueño 4) | INFORME, Pendiente 3; CORRECCIONES, dueño 4 | aquí (esta sesión) | — |
| I8 | PayPal `sandbox` sin probar (dueño 5) | INFORME, Pendiente 4 | — | Necesita las claves del dueño en el `.env` |
| I9 | El recibo dice «entra con este correo» (dueño 6) | INFORME, Pendiente 5; CORRECCIONES, dueño 6 | aquí (esta sesión) | — |
| I10 | `errBundleOverlap` sin probar en la página | INFORME, Pendiente 6 | — | No es un fallo: ningún par de lotes comparte estrategia |
| I11 | Los importes del recibo, a la inglesa | INFORME, Para el núcleo | — | Del núcleo |
| I12 | «Sin ZLECITOOL_FACTOR_KEY…» en cada comando | INFORME, Para el núcleo | — | Del núcleo |
| I13 | El kit de pruebas elige un puerto que Chromium bloquea | INFORME, Para el núcleo | — | Del núcleo |
| I14a | README: el núcleo de `../zlecitool-core`, lo que da un enlace, la vista previa | INFORME, Propuestas para la guía | aquí (esta sesión) | — |
| I14b | `docs/`: «Novedades · 94», capturas, el recibo en `fake`, las rutas nuevas | INFORME, Propuestas; CORRECCIONES, dueño 13 | — | `docs/` no se toca: el texto propuesto, en «Para `docs/`» |
| I14c | `CLAUDE.md`: avisar del paquete de `2d00ddc` y contar `tuisku_strategy_scripts` | INFORME, Propuestas para la guía | — | Son las instrucciones de las sesiones: el texto propuesto, en «Para `docs/`» |
| I15 | `/zt/i18n.json` pesa 656 KB en cada página | AUDITORÍA, Para el núcleo | — | Del núcleo |
| CH1 | Un solo Chromium para toda la sesión de pytest (36 lanzamientos → 1), con una prueba que lo vigila | Regla del dueño (15 nov), por la sesión de SolarVillage | aquí (esta sesión) | — |
| CH3 | Una carrera en la prueba de la v2 (de M9): contaba antes de que llegara lo de la cuenta | Al medir lo del Chromium | aquí (esta sesión) | — |
| CH2 | La regla del Chromium, en el `CLAUDE.md` de Edgefolio (regla 24) | Regla del dueño (15 nov); aprobada por él en persona | aquí (esta sesión) | — |
| C1 | PR #1: `main` ← `claude/optimistic-babbage-b45m85` (5 oct) | La nube | nube (sesión de octubre) | Abierto contra `main`; lo suyo ya está en `_ztool_dev` (0 commits que no estén): no se toca |
| C2 | `claude/wonderful-mayer-efzq8h`: 9 commits del 6 oct | La nube | nube (sesión de octubre) | No se fusiona: 7 ya están en `_ztool_dev` con otro hash y 2 son de antes (uno, «WIP (untested)»), con versiones más nuevas arriba |

**3b · Dónde está cada commit** (las 42 que tienen):

| # | Commit | ¿En `_ztool_dev`? | ¿Subido? | CI |
|---|---|---|---|---|
| I1 | `c10bfa5a`, `7db6d949` | sí | sí | verde (run 43648557900) |
| I2 | `ed56698f` | sí | sí | rojo en su push (run 43634740559, por I1); verde desde el run 43648557900 |
| I3 | `8c961a1e` | sí | sí | rojo en su push (run 43634740559, por I1); verde desde el run 43648557900 |
| N1 | `77fc53e3` | sí | sí | verde (run 43705817066) |
| A1 | `c229e8de` | sí | sí | verde (run 43650603031) |
| A2 | `c229e8de` | sí | sí | verde (run 43650603031) |
| A3 | `d348f711` | sí | sí | verde (run 43649317393) |
| M1 | `3594aa53` | sí | sí | verde (run 43713330921) |
| M2 | `adfb039d` | sí | sí | verde (run 43713330921) |
| M4 | `cfb0d63e` | sí | sí | verde (run 43650603031) |
| M5 | `1e122781`, `fd2b494f` | sí | sí | verde (run 43713330921) |
| M6 | `83deddef` | sí | sí | verde (run 43651804570) |
| M7 | `83deddef` | sí | sí | verde (run 43651804570) |
| M8 | `f92fce40` | sí | sí | verde (run 43713330921) |
| M9 | `f92fce40` | sí | sí | verde (run 43713330921) |
| M10 | `39567bff` | sí | sí | verde (run 43651804570) |
| M11 | `b579c53d` | sí | sí | verde (run 43713330921) |
| B1 | `f4282154` | sí | sí | verde (run 43651804570) |
| B2 | `f4282154` | sí | sí | verde (run 43651804570) |
| B4 | `b31031c4` | sí | sí | verde (run 43650603031) |
| B5 | `53d0cb23` | sí | sí | verde (run 43651804570) |
| B6 | `3967436c` | sí | sí | verde (run 43651804570) |
| B7 | `b49a17b9` | sí | sí | verde (run 43651804570) |
| B8a | `a2f2141d` | sí | sí | verde (run 43651804570) |
| B9a | `f8235bcd` | sí | sí | verde (run 43713330921) |
| B9b | `6dd1035` | no aplica: sólo tiene `main` | sí, en `main` | no tiene CI |
| B10 | `3e4e07a2` | sí | sí | verde (run 43713330921) |
| B11a | `e3f86f5e` | sí | sí | verde (run 43713330921) |
| B11b | `58e36f41` | sí | sí | verde (run 43652486325) |
| B12a | `7c223eb4` | sí | sí | verde (run 43651804570) |
| B12b | `620a39d0` | sí | sí | verde (run 43713330921) |
| B12c | `a92c8455` | sí | sí | verde (run 43713330921) |
| B12d | `b09ee442` | sí | sí | verde (run 43713330921) |
| B13 | `eba9872d` | sí | sí | verde (run 43713330921) |
| B14 | `c17e87c9` | sí | sí | verde (run 43713330921) |
| I6 | `b680201d` | sí | sí | verde (run 43713330921) |
| I7 | `3e4e07a2` | sí | sí | verde (run 43713330921) |
| I9 | `fdfaada2` | sí | sí | verde (run 43713330921) |
| I14a | `afa38f7b` | sí | sí | verde (run 43713330921) |
| CH1 | `1409ab55` | sí | sí | verde (run 43724854303) |
| CH3 | `eda686ce` | sí | sí | verde (run 43724854303) |
| CH2 | `63de2159` | sí | sí | verde (run 43745731690) |

## 4 · Lo que queda, y por qué

**Lo de la nube:**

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

**`docs/`:** el texto propuesto, en la sección 5.

## 5 · Para `docs/` y `CLAUDE.md` (el texto propuesto; no se editó)

**`docs/FLUJO_USUARIO.md`:**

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
a su `strategies/`. Para un catálogo nuevo, que el generador vuelva a escribir el paquete.»

## 6 · Un solo Chromium para toda la suite

Regla nueva del dueño para todas las herramientas, el 15-11 por la tarde, a través de la sesión de SolarVillage: en las
pruebas, un Chromium para toda la sesión de pytest, nunca uno por prueba, porque los minutos de la CI se pagan. En
SolarVillage, uno por prueba se comía 20 de sus 82 minutos.

**Cómo estaba:** 36 lanzamientos en Edgefolio, uno por cada prueba con navegador, con
`with mobile.serve(…) as live, mobile.browser() as chromium:` dentro de cada una, en 12 ficheros.

**Commits:**

- **`1409ab55`, el cambio:**
  - en `tests/conftest.py`, una fixture `chromium` de sesión (el `mobile.browser()` del kit del núcleo);
  - cada prueba abre su propio contexto con `mobile.open_page` (sus cookies y su almacenamiento) y lo cierra;
  - una fixture automática cierra lo que una prueba deje abierto tras un fallo, para que no pase a la siguiente.
- **La prueba que lo vigila**, en el mismo commit: `tests/test_layout.py::test_one_chromium_for_the_whole_test_session`.
  - Fuera de `conftest.py` no puede quedar ningún `mobile.browser()`, `chromium.launch()` ni `sync_playwright()`.
  - Toda fixture de navegador tiene que ser de sesión.
  - Con las pruebas de antes falla: encuentra los 36 lanzamientos (`resultados/chromium_sin_cambio.txt`).
- **La regla, escrita** en el README («Pruebas»), en la fixture de `tests/conftest.py` y en la prueba, con el porqué.
- **`eda686ce`, aparte:** midiendo apareció una carrera en una prueba que cambié esta mañana para M9 (contaba
  «Actualización disponible» antes de que llegara lo de la cuenta). Con la máquina cargada fallaba; ya no.

**Lo medido:**

| | Antes | Después |
|---|---:|---:|
| Chromium lanzados por la suite | 36 | 1 |
| Aquí: los 12 ficheros con navegador (56 pruebas), con la máquina cargada por otras suites | 848 s | 304 s |
| Aquí: lanzar Chromium y cerrarlo (mediana de 5) frente a abrir un contexto con su pestaña (mediana de 20) | 9,5 s cada uno | 0,12 s cada uno |
| CI: pytest entero | 139,5 s, 154,2 s y 177,7 s (los tres últimos runs) | 183,3 s y 137,1 s (runs 43724854303 y 43745731690) |

Lo de aquí se midió con la máquina muy cargada (otra sesión pasaba a la vez varias suites de Mascotas), así que las
cifras absolutas son altas; la diferencia, en las mismas condiciones, es lo que cuenta. La suite entera, después:
1.045 s, con esa misma carga (la de antes no se midió entera: se paró a medias porque iba a tardar media hora).

En la CI, las dos medidas de después (183 y 137 s, una media de 160) están dentro de lo que el runner varía de una
vez a otra (139 a 178 s antes, una media de 157), así que **no puedo decir que ahí haya bajado**. En Linux, lanzar Chromium cuesta mucho menos que aquí: el ahorro
esperado ronda los 15–35 s, menos que esa variación. Para medirlo bien harían falta varios runs de cada uno, y cada
run gasta minutos de la CI: no lo he hecho sin preguntar.

**La regla, en el `CLAUDE.md` de Edgefolio: `63de2159`.** Al principio no la escribí, porque la pidió la sesión que
coordina y `CLAUDE.md` son las instrucciones de las sesiones: no lo edito a petición de otra sesión. El dueño la
aprobó después, en persona («Sí, añádela»), y entró como regla 24. La prueba que vigila el Chromium mira también que la
regla siga escrita, con su porqué (sin ella, falla: `resultados/regla24_sin_cambio.txt`). El texto:

> 24. **Un solo Chromium para toda la sesión de pytest.** La fixture `chromium` de `tests/conftest.py` es de sesión
>     (`scope="session"`), y cada prueba abre su contexto con `mobile.open_page` y lo cierra. Nunca un
>     `with mobile.browser()` ni un `chromium.launch()` dentro de una prueba, ni una fixture de navegador que no sea
>     de sesión: lanzar Chromium cuesta 1-2 s cada vez y **los minutos de la CI se pagan** (en SolarVillage, uno por
>     prueba se comía 20 de sus 82 minutos). `tests/test_layout.py` lo vigila. Regla del dueño, 15-11-2026: que no se
>     repita en ninguna herramienta.

## Qué quedó instalado o en marcha

- **La tienda de 5105** vuelve a estar en marcha tras el apagón, como estaba: `python app.py` oculto, en modo de
  desarrollo, que se recarga con el repo.
  - Corre `_ztool_dev` con todo lo de aquí y su catálogo: el del repo, con `catalogue/levels.json`.
  - Su salida va a `resultados/servidor_5105_mejoras.log`.
  - Sus datos, en la carpeta temporal de la sesión (`edgefolio_datos`). Al arrancar con la 0.35, el núcleo añadió la
    columna `requester_hash`.
- **El `.venv` de la tienda** tiene ahora `zlecitool-core` `v0.35.0` (`6168d34`), de la etiqueta, por pip.
- **El clon `../zlecitool-core`** sigue en `main`: sólo un `git fetch` de la etiqueta.
- **`tuisku_strategy_scripts`:** el clon tiene sus 143 `.pine` con `\n`. Es su contenido en git: `git status`
  limpio.
- **Los servidores de 5101 a 5103** y los de las otras herramientas no se tocaron. md_pdf (5102) se usó para el PDF.

## Cómo repetirlo

1. **La suite**, desde `tuisku_strategy_store` (con el `.venv` del núcleo `v0.35.0`):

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
   ```
