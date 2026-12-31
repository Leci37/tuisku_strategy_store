# Messages · Edgefolio

The shop's texts that sell, with their `i18n/ui.json` key: here they are thought out in Spanish; there they go in
all 8 languages. The «Texto» column is the Spanish text, copied from `i18n/ui.json` on 2026-11-25: if they differ,
`ui.json` rules. The core's (the bar, «Entrar», the footer) are not listed. Where each one appears, in
[web/PAGES.md](web/PAGES.md).

| Where | Texto | Key |
|---|---|---|
| Name, next to the word Edgefolio | Estrategias de TradingView | `toolName` |
| Tool sheet for search engines and the family | Estrategias de TradingView en Pine Script con su backtest: fíltralas, mira la curva, mira cómo decide cada una y descarga el script. | `description` of `tool.json` |
| Lite headline | Estrategias para TradingView | `liteTitle` |
| Lite subtitle | Elige un mercado, mira la curva y descarga el Pine Script. | `liteSub` |
| The search box | Busca una empresa, cripto o indicador | `searchPh` |
| The overfitting notice | Riesgo de sobreajuste · Estos resultados son backtests de TradingView sobre precios pasados. Una estrategia ajustada al pasado puede estar sobreajustada y rendir peor con datos nuevos. Los resultados pasados no garantizan rentabilidades futuras. | `riskTitle`, `riskText` |
| Below it, with its figure | Estas {n} estrategias se eligieron entre {m} probadas; sus cifras salen de datos que los modelos nunca vieron. | `riskTried` |
| And the filter they passed | Todas pasan este filtro en su prueba: {n} operaciones o más, ganar al menos {pf} por cada 1 que pierden y superar al {pct} de sus copias al azar. Pasarlo no promete nada. | `riskRule` |
| The short notice | Backtests sobre precios pasados: los resultados pueden estar sobreajustados y no garantizan rentabilidades futuras. | `riskShort` |
| The packs | Top 5 por beneficio · Pareja Adobe; «Ahorra un {p}» | `bundleTop`, `bundleAdbe`, `saveP` |
| Build your pack | Arma tu pack · Elige {n} más · {size} por {price} | `packTitle`, `packHint` |
| The grade | Muestra: {n} operaciones cerradas. Menos operaciones, más riesgo de sobreajuste. | `gradeTip` |
| Welcome tour, 1 | Elige un mercado · Busca una empresa o una cripto, o usa las pestañas: Destacadas, Tasa de acierto, Acciones, Cripto y Gratis. (En Pro: Acota el catálogo con los filtros del panel…) | `tour1Title`, `tour1Lite`, `tour1Pro` |
| Welcome tour, 2 | Lee la curva · Cada curva es el backtest de TradingView de la estrategia. Mira la tasa de acierto y el número de operaciones, y ten presente el aviso de sobreajuste: los resultados pasados no prometen los futuros. | `tour2Title`, `tour2Text` |
| Welcome tour, 3 | Compra y cárgala en TradingView · Paga con PayPal y descarga el Pine Script. En TradingView, pégalo en el Pine Editor y pulsa «Add to chart». Los enlaces de descarga valen {days}. | `tour3Title`, `tour3Text` |
| The trust row, under «Pagar» | PayPal: nunca vemos tu tarjeta · Enlaces: {days}, {downloads} · Recibo por correo | `trustPaypal`, `trustLinks`, `trustInvoice` |
| Under the total | Pagas {amount} con PayPal | `payNote` |
| The free claim | Consíguela gratis · Escribe tu correo y te enviamos el enlace de descarga. · Avísame también de estrategias nuevas (opcional) | `freeTitle`, `freeText`, `newsOpt` |
| Thanks | ¡Gracias! El pago se ha completado. · Tus estrategias están listas para descargar. · Añádela a TradingView | `thanksTitle`, `thanksSub`, `installTitle` |

**Changed in the 0.36 cycle wrap-up** (2026-11-25, `docs/DECISIONES.md`):

- **«Recibo por correo»** (`trustInvoice`): it said «Factura por correo», and what arrives is a receipt, with no
  tax data (for an invoice, the shop gives `CONTACT_EMAIL`: README, «Downloads»). The design said «By email,
  with VAT»: neither. It returns to «Factura» with the core's receipt, with VAT itemised (decided on 2026-11-24).
- **Step 3 of the tour** (`tour3Text`) takes the days from `DOWNLOAD_DAYS`, like `trustLinks` and `freeSent`: it
  had the 7 hard-coded.
