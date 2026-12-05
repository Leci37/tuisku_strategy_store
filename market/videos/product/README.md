---
lang: es
---

# Edgefolio · vídeo de producto en español

29-11-2026. Fila 6 de `../PLAN.md`, hecho según `../BRIEF.md`: un vídeo entre técnico y comercial que
recorre la guía de usuario de la tienda (`docs/FLUJO_USUARIO.md`), con la voz de Gabriel Blanco, la música
`09-mercados` y subtítulos aparte. **Listo para subir; no se ha subido**: lo sube la sesión coordinadora con
`SUBIR.md`.

## Qué hay

| | |
|---|---|
| `edgefolio.es.musica.mp4` | **el vídeo final**: 2:41, 1366 × 768, voz + música, sin subtítulos en la imagen |
| `edgefolio.es.srt` | los subtítulos (21 frases) |
| `texto_voz_es.md` | el guion: segundos · lo que se dice · lo que se ve, la pronunciación y la revisión §4 |
| `SUBIR.md` | título, descripción, rutas, duración, versión y créditos |
| `video/edgefolio_060be4ac_producto_escritorio.mp4` | el vídeo mudo (recortado); al lado, lo grabado (`.raw.webm`) y los tiempos de cada escena con lo comprobado (`.tiempos.json`) |
| `salida/` | la voz: `toma.mp3` y `toma.json` (la toma seguida con sus tiempos), una pieza por frase, `cuadre.txt` y el vídeo con voz sin música |
| `salida_toma1/` | la primera toma, descartada (abajo) |
| `comprobar/` | transcripciones, hoja de frases, segundos sueltos y el gasto |
| `capturas/` | la exploración de la tienda antes de escribir el guion |
| `scripts/` | todo lo que lo hace (abajo) |
| `datos/`, `logs/`, `servidor.log` | la carpeta de datos de prueba del servidor (`ZLECITOOL_DATA_DIR` = `datos/data`) y sus logs |

## Cómo se hizo

1. **Copia del código**: `git -C tuisku_strategy_store worktree add --detach ..\_wt_video_edgefolio origin/_ztool_dev`
   (060be4ac: la rama local del dueño iba 10 commits por detrás de `origin`; no se tocó). Sin commits ni push.
   Quitada al acabar.
2. **Servidor** (`scripts/servir.py`, del de `pruebas/2026-11-24_edgefolio_video/`): en el **5206**, comprobado
   libre con un bind exclusivo; datos y base de datos nuevos en cada arranque, la IA falsa del núcleo, el
   PayPal de prueba (`PAYPAL_MODE=fake`: «Pagar» va directo a Gracias) y la cuenta `usuario@pruebas.test` con
   su sesión. Con Bash en segundo plano, sin ventanas. `scripts/rodar.sh` lo reinicia (sólo si el 5206 es
   suyo) y graba. En los logs no sale el correo de la cuenta.
3. **Guion primero**: exploración sin ventana (`explorar*.py`, `capturas/`), luego las 21 frases (problema →
   funciones y lo que aporta cada una → lo que te llevas, que repite el titular final).
4. **Grabación** (`scripts/grabar.py`): Playwright sin ventana, un Chromium y un contexto, 1366 × 768, cursor
   dibujado. Cada escena dura lo que su frase (palabras ÷ 2,9 s + 0,9 s) o lo que tarda lo que se hace en ella.
   **En cada escena se comprueba que lo que nombra la voz está a la vista** (texto, título, etiqueta o
   marcador, dentro de la ventana): en la grabación buena, todo estaba (`checks` de `.tiempos.json`).
5. **Voz** (`scripts/voz_edgefolio.py`, copia de `voz_mutualia.py`): una toma seguida, cortada por frases y
   colocada en su segundo; ritmo 1,1; sin pausas del vídeo (`FREEZES` vacío): todas caben.
6. **Música**: `mezclar.py` con `09-mercados.mp3`, volumen por defecto.

## Comprobado (pauta §6 y §7)

- `salida/cuadre.txt`: ninguna «NO CABE»; un solo retraso, la frase 3 con 0,45 s (menos de 1 s); la voz acaba
  en 157,9 s de 161,4 s.
- `silencedetect` (−40 dB, 0,8 s) en el **final con música**: ningún silencio. En la voz sola, los silencios
  son sólo los huecos entre frases (cada uno acaba donde empieza la siguiente); los más largos, 5,9 s (se
  quitan las dos de Comparar y se abre la ficha) y 5,8 s (se añaden dos al carrito), con la música debajo.
  Y ningún trozo de voz de menos de 0,25 s entre dos silencios (un resto de otra frase).
- **Transcripción del vídeo final** (`comprobar/transcripcion_final.txt`), leída de arriba abajo y comparada
  palabra a palabra con el guion: 369 palabras frente a 370, y la única diferencia es «IA», dicha
  «inteligencia artificial» como se quería. Edgefolio, TradingView, Pine Script, Python, JavaScript y PayPal
  se oyen bien.
- **Rótulos segundo a segundo**: `comprobar/hoja_frases.png` (un fotograma en mitad de cada frase) y, para las
  dudosas, segundo a segundo (`comprobar/seg_*.png` contra los tiempos de cada palabra): «Cómo decide» suena
  al pulsar la pestaña y el árbol sale medio segundo después; el diálogo de Comparar se abre al decir «lo
  mejor de cada fila»; la franja del 15 % ya está cuando se dice; Mis estrategias llega medio segundo después de
  nombrarla.

## Lo que cambió por el camino

- **La primera toma (840 créditos) se descartó**: cabía y se oía entera, pero dejaba cinco huecos de unos 5 s
  sin voz (Comparar, la ficha, Solo gratis, el carrito y Pagar). Esas cinco frases se alargaron con lo que se
  ve en pantalla (las aspas, «Pérdida máxima» y «Entrenamiento (meses)», «Solo GRATIS», «Carrito · 3»,
  «Recibo por correo»), se volvió a grabar para comprobar esos rótulos y se generó la segunda toma (909).
- **El carrito**: con los dos «Añadir al carrito» dentro de su escena, la franja del 15 % salía 2 s después de
  que la voz lo dijera. Los dos clics pasaron al final de la escena anterior, ya callada la voz; la toma no
  cambió (sin gasto).
- **El corte de cada frase** (en `voz_edgefolio.py`, distinto de `voz_mutualia.py`): el de Mutualia corta al
  final del punto, y en la toma seguida el punto dura la pausa y su final ya trae el arranque de la frase
  siguiente: tras «el recibo te llega por correo» se oía medio «Listo» (0,16 s) y había otros cinco
  chasquidos de 20–40 ms. Ahora corta 0,22 s después de la última letra y 0,1 s antes de la frase siguiente,
  y entre dos frases deja 0,3 s como mínimo (con 0,12 la transcripción juntaba «…Gratis» y «Sin esconder…»).
  Puede pasar lo mismo en los otros vídeos que copian `voz_mutualia.py`: se ve con `silencedetect` a 0,3 s
  buscando trozos de voz muy cortos.
- P13 decía «sigue mirando» justo detrás de «sigue el camino»: ahora «mira otras».
- Se quitó el `slow_mo` de Playwright: con él, el recorrido duraba 3:25 y dejaba huecos largos.

## Lo que se quedó fuera, y por qué

- **El recorrido de bienvenida** (los tres pasos al llegar) y **«Ver tutorial»**: se graba con el recorrido ya
  visto para que el vídeo empiece por el problema y no por un diálogo; lo que cuenta (elige un mercado, lee
  la curva, compra y cárgala) ya lo dicen otras escenas.
- **El diálogo de la gratis por correo** (pantalla 6): sólo se enseña «Solo GRATIS» con sus diez; pedir una
  manda un correo (capturado en la prueba) y no añadía nada que se vea.
- **Pro a fondo**: la Tabla, Comparar desde la Tabla, las pestañas de orden y los 16 rangos; sólo se señalan
  los filtros y sus histogramas. Comparar se enseña en las tarjetas de Lite.
- **Packs y «Arma tu pack»** se nombran, pero no se añaden; tampoco el código de descuento ni la escalera
  más allá del 15 %.
- **El chip de TradingView, el de la moneda y el cambio de idioma**: el menú de idiomas se abre, pero no se
  cambia (cambiarlo se guarda en la cuenta).
- **Cómo decide a fondo**: Bloques, Propietario y «Ver todas las reglas en frases»; sólo el árbol y un
  deslizador.
- **«¿Compraste sin cuenta?»** de Mis estrategias, **el móvil** (pantalla 9), **el administrador** (la fila
  dice sólo usuario) y **el inglés** (el brief es sólo en español).
- **Una línea en un `INFORME.md`** (pauta §11): esta prueba no tiene; los enlaces los apunta la coordinadora
  en `../PLAN.md`.

## Lo que no cuadró entre la guía y la aplicación

Nada que impidiera el recorrido. Lo apuntado:

- **La pestaña «Novedades · N»**: la guía la pone entre Cripto y Gratis; hoy no sale (las 94 se publicaron el
  13 oct y Novedades cuenta 30 días; la guía dice que pasa a 0, no que desaparece). La voz nombra las que se
  ven: Destacadas, Acciones, Cripto, Gratis.
- **La explicación de la nota** («Muestra: N operaciones cerradas…») es un `title` del navegador: no se graba.
  La voz dice lo que se ve (la letra y lo que significa), y «Nota» se enseña en la ficha.
- **La búsqueda de Lite sigue en Pro** como la etiqueta «“NVDA”» (la guía lo dice: «siguen al pasar por
  Lite»); en el vídeo se quita con su × antes de hablar de los filtros.
- **El PayPal de prueba** no enseña la página de PayPal: la voz dice «paga con PayPal», que es lo que pasa en
  producción. Con el de prueba, Gracias tarda unos 5 s en salir.
- **Los avisos de las favoritas** se encienden en Mis estrategias, pero los correos sólo van a un correo
  demostrado en la tienda (la guía, pantalla 8); la voz dice «sus avisos», sin prometer el correo.
- La cabecera de la guía dice núcleo 0.31.2; la tienda grabada usa la 0.35.0.

## Para el dueño

- **Nada de rentabilidades ni consejos**: la voz habla de lo que la tienda deja hacer, recuerda que «el pasado
  no garantiza el futuro» y la descripción acaba con «no prometen resultados ni son consejo de inversión».
- **Marcas de terceros en pantalla**: el catálogo de la tienda es el publicado (94 backtests de valores
  reales), así que salen los nombres y logos de NVIDIA, Amazon, Snowflake, PayPal Holdings…, además de
  TradingView y PayPal, que son parte de la herramienta. No hay un catálogo de ejemplo en el repo; inventarlo
  sería cambiar la aplicación. Las cuentas y las compras son de prueba (`@pruebas.test`, pedidos `FAKE-…`).

## Los scripts (`scripts/`)

| Script | Qué hace |
|---|---|
| `servir.py` | el servidor de prueba en el 5206 |
| `rodar.sh` | reinicia ese servidor (sólo el suyo) y graba |
| `explorar.py`, `explorar2.py`, `explorar3.py` | la exploración, con capturas |
| `grabar.py` | la grabación, escena a escena, con la comprobación de lo que nombra la voz |
| `guion.py` | rehace la tabla de `texto_voz_es.md` con los segundos de la última grabación |
| `voz_edgefolio.py` | la voz, el `.srt` y el vídeo con voz |
| `transcribir.py` | la transcripción (copia del de exam_c1) |
| `hoja_frases.py` | un fotograma en mitad de cada frase, con su texto |
| `creditos.py`, `gasto.py` | el gasto de ElevenLabs |

Para rehacerlo: la copia del código otra vez (`git -C tuisku_strategy_store worktree add --detach ..\_wt_video_edgefolio 060be4ac`, la ruta que lee `servir.py`; se quitó al acabar), `scripts/rodar.sh`; recortar `video/edgefolio_producto.raw.webm` desde su `lead` a
`video/edgefolio_060be4ac_producto_escritorio.mp4`; `guion.py`; `voz_edgefolio.py` (reutiliza `toma.mp3`
si el texto no cambia); `mezclar.py`. La clave de ElevenLabs no está en ningún archivo.
