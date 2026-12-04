# Edgefolio · Vision

What the shop is, for whom and on what principles. Written on 2026-11-25 from what was already written: the root
`README.md` (the introduction, "How it works" and "Before selling again"), `tool.json` (`description`), `CLAUDE.md`
(the rules), the design guide (`IMPLEMENTATION-v7.md` §1, the two modes) and the owner's decisions of 2026-10-26
(`handoff/2026-10-06/CAMBIOS.md`, «Las preguntas abiertas»). It adds nothing that is not there. How it is sold, in
`../market/` (`PITCH.md`).

## What it is

Edgefolio is the tuisku.ai shop of **TradingView strategies**: Pine Script v5 scripts, each with its backtest. They
are browsed in a simple view, **Lite**, or filtered in **Pro**; you see **how each one decides** (its decision
tree); you buy with **PayPal** and download the script, which you paste into TradingView. Ten are free and go by
email.

The shop is the interface: it shows, charges and delivers. The strategies, their figures, charts and scripts are made
by its twin app, `tuisku_strategy_generator`, and arrive in a versioned package (README, "The twin app").

## For whom

- **Someone who wants a ready-made strategy** and does not know the indicators: Lite, with the featured ones, the
  packs, each one's grade and a three-step welcome tour.
- **Someone who already trades** and searches by figures: Pro, with 21 filters (each slider with its histogram),
  three views (rows, cards and table) and Compare up to three.
- In both cases, a **TradingView** user (the script is pasted into its Pine editor) who pays in **USD with PayPal**;
  the page comes in 8 languages, Arabic right to left, with approximate prices in the language's currency.

## Principles

- **Nothing is promised.** The figures are the backtest's on data the models did not see, and the overfitting notice
  in Lite and Pro says out of how many tried they were chosen (decided on 2026-10-26, E1). The generator warns that,
  tested that way, they lose on average after costs: how to list them is the owner's call (README, "Before selling
  again"). The grade (A, B, C, D) says how much evidence backs the backtest, not what it will earn.
- **Prices only on the server**: the browser sends ids, bundle keys and the typed code; no discount code reaches the
  page (rule 12).
- **The full script only through a link the shop gave**, which expires and has counted downloads; public previews are
  cut (rule 13).
- **An email is not an account**: what was bought without an account only shows in an account that has proven that
  email (rule 11).
- **You can buy without an account**; with one, purchases stay in My strategies. Accounts, language, the bar, the
  footer and the legal pages belong to the core: one account works for every tuisku tool.
- **No ads** (`"ads": false`) and no credits: the shop charges with PayPal (`tool.json` has no `"prices"`).

## Glossary

| Word | What it is |
|---|---|
| Strategy | a Pine Script v5 script for TradingView, with a symbol (*ticker*), a time frame (1Day, 1Hour) and one or two indicators; its id, `SYMBOL_timeframe_indicator_hash` |
| Backtest | its results over the test period: net profit, closed trades, win rate, profit factor, max drawdown… (the 14 on the strategy page) |
| Grade | A, B, C or D: how much evidence backs the backtest, by its closed trades (`GRADE_CUTOFFS`: 100, 50 and 25) |
| «Cómo decide» | the strategy's decision tree (its forest), box by box; whoever bought it sees it whole |
| Preview | the public start of the script, cut at the end of its first tree |
| Bundle | a set of strategies with its own price (`catalogue/bundles.json`); «Arma tu pack», the one the buyer picks (`PACK_SIZE` for `PACK_PRICE`) |
| Tier | the discount by cart amount (from $160 to $2,500, from 15 % to 70 %), with the code added and the `MAX_DISCOUNT` cap |
| Free strategy | one of the strategies priced 0: its link goes by email |
| My strategies | an account's purchases and free claims, with their links, versions and favourites (`/mine`) |
| Email proof | the link that proves an email belongs to the account: that is how purchases made without an account show in it |
| Expiry | the «Expiry date» in each script's header: until then, the new version is free for whoever owns it |
| Lite, Pro | the shop's two modes (above, "For whom") |
