# Edgefolio's brand

The guidelines for Edgefolio's logo and colours. The owner chose it on 6-12-2026, in the logo round for the tools
that still carried tuisku's or had no drawing (`pruebas/2026-12-06_logos/` in the family folder: ten proposals for
Edgefolio; the winner, «C», with its alternatives in `svg/edgefolio/`). Until then the shop had only the word
Edgefolio and, for the server's panel and bag mode, a white «E» on a blue square (`static/favicon.svg`). Edgefolio is
still part of tuisku: the family brand is in the core's `docs/familia/MARCA.md`.

![Edgefolio's logo: the «e» with two candles and the wind, inside the blob, with «Edgefolio» beside it](../brand/edgefolio-logo-192.png)

## The logo

**A lowercase «e» with two candles and the tuisku wind, inside the blob** (proposal C). The blob is the shape of the
tuisku logo, the same outline, with the family gradient, from aqua `#47f9e5` (bottom left) to blue `#0950e3` (top
right). Inside, in the master: a white «e» on the left; to its right, two chart candles with their wicks, a short
white one and, higher up, a taller yellow one (`#dfe43e`), the price going up; and under them a white line that ends
in a curl below the white candle, the wind of the tuisku logo.

Beside it goes **«Edgefolio»** in Ubuntu 700 (the family font): «Edge» in the text colour (`#16263a`) and «folio» in
the tool's blue (`#0950e3`). On dark, «Edge» in white and «folio» in `#86a8ff`.

## The rules

- **The «e» and its candles, always with the blob behind them.** At every size, from the 16 px favicon to 1024 px:
  they never go alone, nor on another shape.
- **The blob keeps its shape.** No stretching, no rotating, no shadows or shine, no other gradient. The gradient
  always runs from bottom left (aqua) to top right (blue), like tuisku's.
- **At 16, 24 and 32 px, the small drawing** (`brand/edgefolio-mark-small.svg`): a bigger «e», one candle (the
  yellow one, wider and without wicks) and the wind as a thick straight line, so it still reads in a browser tab.
  From 48 px up, the master.
- **On a plain background**: light, with the dark letters (`edgefolio-logo`), or dark, with the white ones
  (`edgefolio-logo-white`). Never on a photo or a chart.
- **The letters beside it, in their place.** No text on top of the blob or inside it beyond its «e». On the web,
  «Edgefolio» is HTML (readable at any zoom, searchable, with `translate="no"`); in an image, as outlines (the kit's
  SVGs already have them).
- **Nothing is retouched by hand.** If the logo changes, change the master (and the small one) and make the kit
  again.

## The kit

Everything comes from one drawing, the master `brand/edgefolio-mark.svg`, and its small version
`brand/edgefolio-mark-small.svg`, with `brand/generar.py` (`pip install fonttools brotli`, on top of Pillow and
Playwright, then `python brand/generar.py`). In `brand/`:

| File | What |
|---|---|
| `edgefolio-mark.svg` | **The master**: the blob with the «e», the two candles and the wind, as vectors. Everything from 48 px up comes from it |
| `edgefolio-mark-small.svg` | The same drawing for 16, 24 and 32 px and the favicon |
| `edgefolio-mark-{16…1024}.png` | The mark alone, transparent: 16, 24, 32, 48, 64, 96, 128, 192, 256, 512 and 1024 px |
| `edgefolio-logo.svg`, `edgefolio-logo-white.svg` | The mark with «Edgefolio» beside it, the letters as outlines: for any size |
| `edgefolio-logo-{48,96,192,384}.png` (and `-white-`) | The whole logo, height in px |
| `favicon.ico`, `favicon-32.png` | The tab icon: 16, 32 and 48 px in the `.ico`, from the small drawing |
| `apple-touch-icon.png` | 180 px on white: the icon when the page is added to a phone's home screen |
| `edgefolio-app-maskable-512.png` | For an installed app: the mark inside the 80 % circle, on white |
| `og.png` | 1200 × 630, the image when a link is shared: the logo on a light wash of the gradient |

What the web serves is copied by `brand/generar.py` to `static/`: `favicon.svg` (the small drawing, which the
server's panel shows next to the tool) and, in `static/brand/`, `mark-128.png`, `mark-192.png`, `mark-512.png`,
`favicon-32.png`, `favicon.ico`, `apple-touch-icon.png`, `maskable-512.png` and `og.png`. `tests/test_brand.py`
checks that they are all there, at their size, and that both tool cards name them.

![The mark alone, at 128 px](../brand/edgefolio-mark-128.png)

## The colours

The shop's colours do not change: those of `static/css/theme.css`, the family's.

| Colour | What for |
|---|---|
| `#0950e3` (`--pri`) | The brand in the shop: «folio», links, buttons, the selected item; also the blue end of the drawing |
| `#47f9e5` → `#0950e3` | Only the drawing (the blob) and the stripe under the bar, never text |
| `#dfe43e` | The yellow candle, only in the drawing |
| `#16263a` | «Edge» and the text |
| `#86a8ff` | «folio» on dark (the core's dark `--pri`) |

## Where it shows

The owner, 2026-12-06: "the new logos have to appear everywhere: the admin panel, statistics, the commercial web, the
app icons, everywhere". The core paints all of it from `tool.json`; the shop draws none of it by hand.

**Core 0.37 is not tagged yet.** What is marked (0.37) below works on the core's `_ztool_dev` (what the CI and
`.venv` install) and is tested by `tests/test_brand.py`, but `requirements.txt` still pins `v0.36.0`, and a 0.36.0
core refuses the four new keys of `tool.json` (an unknown key is an error: the shop would not start). **Before this
reaches `_ztool_main` or the server, pin the 0.37 tag** ([ESTADO.md](ESTADO.md), «With 0.36»).

- **The bar of every page**: the mark and «Edgefolio», then «Estrategias de TradingView» (`toolName`, in the
  reader's language), with no tuisku logo or word in view. The core (0.36) sets it with
  `"wordmark": ["Edge", "folio"]` and `"mark": "brand/mark-128.png"` in `tool.json`.
- **The footer**: the mark, «Edgefolio» and «Estrategias de TradingView» under it.
- **«Entrar», «Darse de alta» and the other account screens**, with the mark and «Edgefolio» (the core adds them with
  `"mark"`).
- **The tab and `/favicon.ico`** (`"favicon": "brand/favicon-32.png"`, `"favicon_ico": "brand/favicon.ico"`).
- **The share image** (`"og_image": "brand/og.png"`).
- **The phone icon** (0.37, `"touch_icon": "brand/apple-touch-icon.png"`): every page names it in
  `<link rel="apple-touch-icon">`, the icon a phone puts on its home screen when the shop is added there. Until
  0.37, tuisku's.
- **The installed app's and phone notices' icons** (0.37, `"icon_192": "brand/mark-192.png"`,
  `"icon_512": "brand/mark-512.png"`, `"icon_maskable": "brand/maskable-512.png"`, all three or none). The shop has
  no `"app"` and no `"notices"` today, so there is no manifest, offline page or phone notice yet; declared now, the
  day it gets them they carry the mark with nothing else to change (the core's offline page puts the drawing before
  the word).
- **The core's mails** (0.37, its nine HTML mails: the sign-in link, the password reset, the second factor, «Mis
  datos» ready or failed, the deletion link and the account deleted, an invitation and a receipt): on top, the drawing (`mark-128.png`, attached inline, so it shows without «load images») and «Edgefolio»,
  «folio» in the shop's `--pri`. The shop's own mails (the receipt, the free strategy, the favourite alerts, the
  email proof) are plain text: they name Edgefolio in words and carry no image, tuisku's or anyone's.
- **Every tool's admin panel and statistics** (0.37): at start-up the shop records its drawing (`core_tool.icon`, a
  64 px PNG of the mark), and the panel of any tool on the shared database paints it beside «edgefolio» in metrics,
  quality, contact, «Sistema», «Clientes», a company's tools and movements, the audit log, the devices and «Mis
  documentos». Until the shop itself runs on 0.37 it records none, and those panels show tuisku's blob beside it.
- **Printed documents and QR cards** (0.37, `brand.mark_data_uri()`, `people.cards_page`): the shop prints neither;
  if it ever does, through the core, they carry the drawing. The zip a buyer downloads holds the script, its rules
  and a plain-text `README.txt` headed «… - Edgefolio»: no image.
- **Bag mode** (`tool.bag.json`, a company tool on a private instance): its `"brand"` names the same files (the mark,
  the favicon and its `.ico`, the phone icon and the share image), with the shop's two colours; no app icons (they
  need `"app"`).
- **Still tuisku's**, because they belong to the family: the aqua → blue stripe under the bar, the legal pages, the
  account, and the mails' sender and texts (the account is tuisku's). The contact address, `sales@tuisku.ai`, is an
  address, not the logo.
- **Outside the shop**: the sales web and the videos (`market/`), documents and social media, with the kit. The
  server's panel, with `static/favicon.svg`. The screenshots in `docs/img/` and the two guide videos were made before
  the logo: they show tuisku's on «Entrar» and the bar without the mark until they are made again
  (`tools/screenshots.py`; `market/videos/VIDEOS.md`).
