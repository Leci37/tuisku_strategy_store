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

- **The bar of every page**: the mark and «Edgefolio», then «Estrategias de TradingView» (`toolName`, in the
  reader's language), with no tuisku logo or word in view. The core (0.36) sets it with
  `"wordmark": ["Edge", "folio"]` and `"mark": "brand/mark-128.png"` in `tool.json`.
- **The footer**: the mark, «Edgefolio» and «Estrategias de TradingView» under it.
- **«Entrar», «Darse de alta» and the other account screens**, with the mark and «Edgefolio» (the core adds them with
  `"mark"`).
- **The tab and `/favicon.ico`** (`"favicon": "brand/favicon-32.png"`, `"favicon_ico": "brand/favicon.ico"`).
- **The share image** (`"og_image": "brand/og.png"`).
- **Bag mode** (`tool.bag.json`, a company tool on a private instance): its `"brand"` names the same files (the mark,
  the favicon and its `.ico`, the phone icon and the share image), with the shop's two colours.
- **Waiting for core 0.37** (not tagged yet; [ESTADO.md](ESTADO.md), «With 0.36»): **the phone icon**
  (`apple-touch-icon.png`; today the page names tuisku's) and **the installed app's icons** (`mark-192.png`,
  `mark-512.png`, `maskable-512.png`; the shop has no `"app"` today, they are ready for it), which core 0.36 only
  takes from a company tool's `brand`: 0.37 brings them for a public tool with its mark (`"touch_icon"`,
  `"icon_192"`, `"icon_512"`, `"icon_maskable"`), and the mark on top of the HTML mails.
- **Still tuisku's**, because they belong to the family: the aqua → blue stripe under the bar, the legal pages, the
  account and the emails' sender and texts.
- **Outside the shop**: the sales web and the videos (`market/`), documents and social media, with the kit. The
  server's panel, with `static/favicon.svg`.
