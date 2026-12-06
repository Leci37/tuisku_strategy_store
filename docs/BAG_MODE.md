# Edgefolio · Bag mode

A **bag** is what the generator (`Leci37/tuisku_strategy_generator`, `run_bag.py`) leaves for one buyer who asked for
a test: bots for **MetaTrader 5** (CFDs) and **NinjaTrader 8** (index futures, mined on the index CFDs' candles), on
15-minute and 1-hour bars, each with its backtests and robustness tests, mined, chosen and tested only before a
**cutoff** and **sealed** with sha256 before he looks. He measures what came after the cutoff himself.

**Bag mode** turns an Edgefolio instance into that buyer's private room, on its own subdomain: the same code, a
second instance on the same server (like the Mascotas demo, `tuisku_servidor/demopets/`), with its own install file,
database, port and keys. Written on 2026-12-05 with the code (`edgefolio/bag.py`, `bag_import.py`, `bag_routes.py`,
`bag_cli.py`, `tool.bag.json`, `templates/edgefolio/bag/`); if they disagree, the code wins.

## Turning it on

One setting, read like the shop's others (`edgefolio/settings.py`):

| Variable | Default | |
|---|---|---|
| `EDGEFOLIO_BAG_DIR` | not set: the shop, unchanged | the bag's **private** folder. Relative, it is inside the tool's data folder (`EDGEFOLIO_BAG_DIR=bag` is `<ZLECITOOL_DATA_DIR>/edgefolio/bag`); absolute, as given. Under `static/` the instance does not start (the bots are the buyer's) |

With it set, `app.py`:

- starts the core with **`tool.bag.json`** instead of `tool.json`: the same slug (`edgefolio`: the same package,
  table prefix and data folder), but a **business** ficha (`"audience": "business"`, `"door": "members"`, the
  Edgefolio brand from the kit in `static/brand/` (the logo, the tab icon and `/favicon.ico`, the phone icon and the
  share image; [MARCA.md](MARCA.md)) and the shop's two colours, no ads, no `"schedule"`);
- registers the bag's blueprint (`edgefolio/bag_routes.py`) and **not** the shop's: no catalogue, prices, PayPal,
  free strategies, My strategies or newsletter, and none of the shop's tasks (`fx_update`, `send_alerts`, `purge`);
- keeps «Your data» registered as in the shop: the shop's tables exist in the instance's database, empty.

It reads `EDGEFOLIO_BAG_DIR` before the core starts (it picks the ficha), from the process environment or, when not
there, from the instance's install file (`ZLECITOOL_INSTALL`: `tools.edgefolio.env` or its `env_files`), with the
core's `install.environment()`, which changes nothing. Without the setting, `app.py` does exactly what it did before.

## Who gets in

Everything the core gives a business tool (its `CONTRATO.md`, §2 and §5), nothing made by the shop:

- **No open sign-up.** `/register` answers «el acceso es por invitación» (403; `errInviteOnly` to a script). `/login`
  offers «¿Aún no tienes acceso? Solicítalo», to the contact form.
- **The door.** After the session, the core lets in only members of an active company that has the tool
  (`errNoAccess` otherwise), before any route of the bag. tuisku creates the buyer's company and invites him
  (`flask --app app zt org create … --tool edgefolio`, `flask --app app zt org invite <company> <email>`, or the
  panel's «Clientes»). Admins have no shortcut: they enter through a company, like him.
- **Every bag route needs a session.** None is `@public`. Without one, `/` is the core's business landing (title and
  subtitle `landingTitle` and `landingSub`: «Un espacio privado», «solo entra quien ha sido invitado»; «Solicitar una
  demo» and «Ya tengo cuenta»), which says nothing of the bag, its bots or its buyer; any other route sends a browser
  to `/login` and answers a script `401 errLoginRequired`.
- **The session is the instance's alone.** A business tool's cookie is host-only: with an install file, the core
  does not start it with a cookie domain, nor with a `FLASK_SECRET_KEY` that comes from the file's common part
  (`install.apply`); its own key goes in its `env_file`, and must not be a copy of the family's (the core cannot tell
  a copied value). Without an install file, bag mode itself refuses to start with `ZLECITOOL_COOKIE_DOMAIN` set. The
  public tools' cookie (`Domain=tuisku.ai`) does reach the bag's subdomain, but signed with
  another key, so the core ignores it (as with demopets, the core's `docs/familia/SERVIDOR.md` §9.12).
- **Its own database**, so its accounts are not the family's: the buyer's account exists only there.

## The package (bag contract 1)

The generator's step 5 (`bag/package.py`) writes a folder:

```
manifest.json   {"kind": "bag", "contract": 1, "name", "title", "created" (UTC ISO), "generator": {"repo", "commit"},
                 "periods", "cutoff", "rows", "files": {relative path: sha256}, "seal"}      written last
bag.json        "name", "title", "asked", "periods", "cutoff", "assumptions", "costs" {cfd, futures}, "tried",
                "gate" (the honest numbers), "instruments", "strategies" (each bot: id, symbol, timeframe, family,
                indicators, direction, platforms, contracts, thresholds, stop and targets, "metrics" {mt5:
                {validation, test, by_year}, nt8: {contract: {validation, test}}}, "robustness", "files")
REPORT.md       the same in words
bots/<id>/      <id>.mq5, <id>.cs (NinjaTrader bots only), spec.json, rules.md, equity.png, trades.csv
```

The **seal** is the sha256 of the canonical JSON of `"files"`: `json.dumps(files, sort_keys=True,
separators=(",", ":"))`, UTF-8 (ASCII-escaped, Python's default): the generator's `seal_of`, and `bag_import.seal_of`
here. This contract is the bag's own, apart from the catalogue's (`catalogue/contract.json`, version 1), which bag mode
neither reads nor changes. A change to the package's shape raises `"contract"` in both repos at once.

## Importing a bag

```
flask --app app edgefolio bag-import PACKAGE [--prune]
```

Only on an instance in bag mode (the shop has no such command, and the bag none of the shop's). On the server, with
the instance's install file: `ZLECITOOL_INSTALL=/etc/tuisku/<bag>/instalacion.yaml flask --app app edgefolio
bag-import <package>`, as the user the service runs as. `edgefolio/bag_import.py`:

1. **Checks everything before writing anything**, and says every problem at once (`Refused`; the command exits 1):
   - the manifest is a bag of contract 1, with its keys;
   - every listed path stays inside the package: at most four levels of plain names, nothing absolute, no `..` or
     `.`, no backslash, no drive or colon, no hidden name; no symlink, at any level;
   - every listed file is there, a regular file, with its sha256; nothing unlisted is in the package (the seal
     would not cover it);
   - the seal is the seal of the list (a file replaced and its line updated, but not the seal, is refused);
   - `bag.json` (parsed from the very bytes that were hashed) has the shape the pages read: the periods (exactly
     warm-up, train, validation, test and the buyer's, in order, matching the manifest's), each bot's id (a plain
     name, unique), direction (long or short), platforms (mt5 and/or nt8; NinjaTrader bots, and only they, name their
     contracts), numbers where numbers go, and its files, each a file of the manifest in its own `bots/<id>/` with
     the right extension (every bot brings its rules, spec, equity and trades, `.mq5` for MetaTrader and `.cs` for
     NinjaTrader);
   - **nothing from the buyer's period**: every period ends at or before the cutoff and his starts on it; no year in
     `by_year` at or after it; no date in any `trades.csv` (each column whose name says time or date) at or after it.
2. **Publishes in one step** into the private folder:

   ```
   EDGEFOLIO_BAG_DIR/
     current.json                      {"release", "seal", "published"}: the bag the pages show
     releases/<seal16>-<UTC stamp>-<random>/   manifest.json (byte for byte) and every file, as sealed
   ```

   The files are copied into a staging folder beside the releases, each checked again with its sha256 as it is read,
   the staging folder is renamed into its release and only then `current.json` is replaced (written beside it and
   renamed). A failure half way leaves the bag shown as it was. The pages see the new bag on the next request: no
   restart. Without `--prune` the older releases stay (an earlier bag can be pointed at again by hand);
   `--prune` deletes every release but the new one.

## The pages

All with a session and a company with the tool; light theme (no `"dark"`), the shop's colours (`theme.css`), the
core's components and `static/css/bag.css`; no JavaScript of their own (the filters are links). The bar carries the
Edgefolio brand and two links, «Bots» and «Sello».

| Route | What |
|---|---|
| `/` | the bag's title, what was asked, the date sealed, the cutoff and the seal's first characters; **the periods** as one bar, each segment as wide as its days, the buyer's after the cutoff hatched and «no usado: es tuyo para medir», with the note that nothing from the cutoff on was used (the import checks it); **the honest numbers** of the gate (models trained, candidates chosen on validation, how many made money in the internal test, their median profit factor and net together, the luck test against chance, how many went in the bag); costs and the generator's assumptions (folded); and **the bots** by instrument and timeframe, each with its direction, platforms and contracts and its key numbers (PF in validation and in the internal test, trades, net and maximum drawdown in the test, luck), filtered by platform (`?platform=mt5\|nt8`) and direction (`?direction=long\|short`) |
| `/bots/<id>` | its rules in words (its `rules.md`, in English as the generator writes it), validation and internal-test numbers on MetaTrader 5 and on each NinjaTrader contract, net by year (the training years marked in-sample), robustness (luck, Monte Carlo, costs ×2 and ×3, moved parameters, sister markets; on the validation and test years together), the equity image and its downloads |
| `/bots/<id>/files/<kind>` | one of its files (`mq5`, `cs`, `spec`, `rules`, `trades`, `equity`), as an attachment; `/bots/<id>/equity.png`, the image inline for the page |
| `/bots/<id>/zip` | all of them in `<id>.zip`, with `SHA256SUMS` (`sha256sum -c` checks it) and the bag's seal |
| `/seal` | the seal, when it was made, the cutoff, how many files and bots, the generator and its commit; how to check it (each file with `sha256sum -c` or PowerShell's `Get-FileHash`, the seal with a Python line); the file list with each sha256 |
| `/seal/manifest.json`, `/seal/report.md`, `/seal/package.zip` | the manifest byte for byte, `REPORT.md`, and the whole sealed package in a folder with, beside it, `<folder>.sha256` |

**Every file leaves only as it was sealed**: each is read again and compared with the manifest's sha256 before it is
handed over (also inside the zips). A file changed on the server after the import is not handed over: an ERROR line
and a 500 the core logs and alerts on. The release's manifest must still carry the seal `current.json` recorded, and
`bag.json` its sha256, or no bag is shown. Every response is `no-store`.

The texts are in `i18n/ui.json` (`bag*`, `landingTitle`, `landingSub`), in the shop's eight languages; numbers are
printed by the server in the reader's language (`1.234,50` in Spanish, `1,234.50` in English). The bag's own words
(its title, what was asked, the assumptions, the rules) are the generator's, as they come.

## The second instance

The server side is written in `tuisku_servidor/` (like `demopets/`), not here. What the instance needs, as the core's
install file sees it:

```yaml
# /etc/tuisku/<bag>/instalacion.yaml: the bag instance's own install file (no secrets in it)
version: 1
name: tuisku-<bag>
mode: saas
domain: tuisku.ai
session:
  public_share: false        # business tool: host-only cookie (the core refuses the shared one anyway)
paths:                       # its own folders, never production's
  tools: /srv/tuisku-<bag>
  data: /var/lib/tuisku-<bag>
  logs: /var/log/tuisku-<bag>
  venv: .venv
proxy: {kind: nginx, trusted: 1, tls: {kind: letsencrypt, cert_dir: /etc/letsencrypt/live}}
service: {kind: systemd, user: tuisku, host: 127.0.0.1, gunicorn: {workers: 1, threads: 4, timeout: 360}}
ports: {range: [5100, 5199]}
# no common env_files: /etc/tuisku/comun.env carries production's DATABASE_URL and the shared key
env:
  ZLECITOOL_STORAGE: local
  ZLECITOOL_BACKUP_DAILY_AT: "03:50"
tools:
  edgefolio:
    port: <a free port outside the family's table>
    subdomain: <its subdomain>
    dir: /srv/tuisku-<bag>/edgefolio                 # this repo
    env_files: [/etc/tuisku/<bag>/<bag>.env]         # 640 root:tuisku
    env:
      EDGEFOLIO_BAG_DIR: bag                         # bag mode: <data>/edgefolio/bag
      ZLECITOOL_PUBLIC_URL: https://<subdomain>.tuisku.ai
      ZLECITOOL_NOINDEX: "1"                         # nothing for search engines
      ZLECITOOL_MAIL_FROM: "Edgefolio <no-reply@tuisku.ai>"
```

And in its `env_files` (secrets, never in the file or in git): its own `DATABASE_URL` (its own database and role,
with no rights on production's), its own `FLASK_SECRET_KEY` (a new one, never a copy of the family's: the core refuses
one from the file's common part, but cannot tell a copied value), its own `ZLECITOOL_FACTOR_KEY`, and SMTP if the invitation and sign-in links go by mail (without SMTP,
invite with a temporary password: `flask --app app zt org invite <company> <email> --password`, shown once).

What to know when writing the unit and the site:

- **The port.** The shop's `gunicorn.conf.py` binds `0.0.0.0:$PORT` (default `5105`, production's) and does not ask
  the install file, which only reaches the app inside `init_tool`, after gunicorn has bound: the bag's unit must set
  `Environment=PORT=<its port>`, or it would try production's port.
- **One process** is enough (`workers: 1`); without `PAYPAL_MODE`, `gunicorn.conf.py` forces one anyway.
- **Names.** As with demopets, never `server systemd edgefolio --write` or `server nginx edgefolio --write` with the
  bag's install file: they would overwrite production's `tuisku-edgefolio` unit or site. Ask for the text and save it
  under the bag's own name. `server check` with the bag's install file reads `tool.json` (the shop's public ficha) from
  the folder: the business checks run when the instance starts (`init_tool` reads `tool.bag.json`).
- **Then:** `flask --app app zt org create "<company>" --tool edgefolio`, invite the buyer, and `flask --app app
  edgefolio bag-import <package>`; nothing of the bag goes to the repo or to `static/`.

## Tests

`tests/test_bag.py` (with `tests/bagpkg.py`, a synthetic package made in the test: never a real bot, bag or buyer's
name) and the bag lines of `tests/test_logs.py`: the import (a good one, a changed file, a wrong seal, a list changed
after sealing, paths that escape, a symlink, an unlisted file, another kind or contract, anything from the buyer's
period, a `bag.json` the pages cannot read, publishing again and `--prune`, a failure leaving the bag as it was); who
gets in (nothing without a session, no sign-up, nobody outside the company, none of the shop's routes); the pages, the
filters and every download against the package's bytes; a file changed on the server; `check_tool()` on the bag
instance; and bag mode off leaving the shop as it was.
