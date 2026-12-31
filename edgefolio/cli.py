# -*- coding: utf-8 -*-
"""Los comandos de la tienda: ``flask --app app edgefolio …``.

    import PAQUETE [--scripts DIR | --skip-scripts] [--prune]
                                publica un paquete del generador: catálogo, ficheros y scripts (release.py)
    levels                      los niveles de cada script de STRATEGIES_DIR a catalogue/levels.json (levels.py)
    restore-scripts [--force]   copia los scripts de pago a la carpeta privada desde la historia del repo
    fx-update                   los cambios de moneda del día (del BCE), a mano: el reloj del núcleo los trae solo
    send-alerts                 los avisos de las favoritas, a mano: el reloj del núcleo los manda cada día
    subscribers                 quién ha confirmado las novedades (CSV)
    grant COLLECTION [--days N] a collection's strategies, given to the accounts of COLLECTION_USERS (orders.gift)

Los scripts de pago no están en el repo, sólo en su historia (``git checkout c3fa796 --
d_result/pine_TW_b``). ``restore-scripts`` los saca de ahí sin tocar la copia de trabajo ni el índice
(``git archive``) y los deja con sus nombres en STRATEGIES_DIR (por defecto, <datos>/edgefolio/strategies):
es lo que hace el lanzador de la familia la primera vez.
"""
from __future__ import annotations

import csv
import io
import logging
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import click
from flask import current_app

from .settings import ROOT

log = logging.getLogger(__name__)

SCRIPTS_COMMIT = "c3fa796"
SCRIPTS_PATH = "d_result/pine_TW_b"
# Lo que dice el import de las filas que no publica, por regla (las de catalogue/publish.py, LEFT_OUT)
LEFT_OUT_SAYS = {
    "intraday_stocks": "{n} intraday stock strategies left out (LIST_INTRADAY_STOCKS=1 publishes them): "
                       "TradingView's free plan shows other intraday stock data (Cboe BZX only), so they trade "
                       "differently there than in their backtest. catalogue/release.json says which",
}
SINCE_RELEASE_SAYS = {
    "copied": "catalogue/since_release.csv: each strategy's result since its release, from the package",
    "removed": "catalogue/since_release.csv deleted: it was from an older catalogue and the package has none",
    "stale": "catalogue/since_release.csv is from an older catalogue and the package has none: kept (--prune "
             "deletes it)",
}


def restore(target: Path, commit: str = SCRIPTS_COMMIT, path: str = SCRIPTS_PATH, repo: Path = ROOT,
            force: bool = False) -> int:
    """Copia a ``target`` los .pine de ``path`` en ``commit``; devuelve cuántos. Si ya hay alguno, no
    hace nada (salvo con ``force``) y devuelve -1."""
    target = Path(target)
    if not force and target.is_dir() and any(target.glob("*.pine")):
        return -1
    tar = subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", commit, path],
                         capture_output=True, check=False)
    if tar.returncode != 0:
        raise click.ClickException(f"git archive {commit} {path}: {tar.stderr.decode(errors='replace').strip()}")
    target.mkdir(parents=True, exist_ok=True)
    count = 0
    prefix = path.rstrip("/") + "/"
    with tarfile.open(fileobj=io.BytesIO(tar.stdout)) as archive:
        for member in archive.getmembers():
            name = member.name
            # sólo los ficheros que hay justo dentro de la carpeta, y con su nombre (nada de rutas)
            if not member.isfile() or not name.startswith(prefix) or "/" in name[len(prefix):]:
                continue
            leaf = name[len(prefix):]
            if not leaf.endswith(".pine") or leaf.startswith("."):
                continue
            data = archive.extractfile(member).read()
            tmp = target / (leaf + ".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, target / leaf)
            count += 1
    return count


def formats_say(tested: dict) -> str:
    """What a check of the formats says in one line (formats_check.check_all)."""
    out = f"formats: {tested['checked'] - len(tested['bad'])} of {tested['checked']} strategies pass (.pine, .py, .js, .md)"
    if not tested["node"]:
        out += "; Node is not installed here: the .js were read back, not run"
    if tested["without"]:
        out += f"; {len(tested['without'])} have no script here and were not checked"
    return out


def register(bp):
    """Los comandos, en el grupo del blueprint: ``flask edgefolio …``."""

    def shop():
        from .shop import of
        return of(current_app)

    @bp.cli.command("import")
    @click.argument("package", type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--scripts", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  help="The folder of the full scripts (the generator's d_result/pine_TW_b): the manifest's are copied, "
                       "their sha256 checked.")
    @click.option("--skip-scripts", is_flag=True, help="Publish even if scripts are missing from STRATEGIES_DIR (says how many).")
    @click.option("--prune", is_flag=True, help="Delete the charts and previews no row uses any more, and an old "
                                                "catalogue/since_release.csv if the package has none.")
    def import_package(package, scripts, skip_scripts, prune):
        """Publish a generator package (its d_result/package/), checked in full before anything is written."""
        from . import levels, release
        if scripts and skip_scripts:
            raise click.UsageError("--scripts or --skip-scripts, not both")
        try:
            done = release.import_package(package, shop().settings, scripts=scripts, skip_scripts=skip_scripts,
                                          prune=prune)
        except release.Refused as e:
            log.warning("Import refused | package=%s problems=%s", Path(package).name, len(e.problems))
            raise click.ClickException(f"{package} not imported:\n" + "\n".join(f"  - {p}" for p in e.problems))
        except ModuleNotFoundError as e:
            # publish.py usa pandas, que sólo está en requirements-dev.txt: se importa donde se desarrolla y se
            # despliega lo que deja (el catálogo y static/assets van en el repo; los scripts, a STRATEGIES_DIR)
            if e.name != "pandas":
                raise
            raise click.ClickException("import needs pandas, which only requirements-dev.txt installs: import on the "
                                       "development machine (pip install -r requirements-dev.txt) and deploy "
                                       "what it leaves") from e
        click.echo(f"{done['rows']} strategies of contract {done['contract']}, from the generator run of "
                   f"{done['created']} (commit {done['commit'][:12] or 'unknown'})")
        for rule, n in done["left_out"].items():
            click.echo(LEFT_OUT_SAYS[rule].format(n=n))
        click.echo(f"chosen from {done['tried']} strategies tried (the shop says so in the overfitting notice)"
                   if done["tried"] else "the package does not say how many strategies were tried: the shop does not "
                                         "say it")
        if done["since_release"]:
            click.echo(SINCE_RELEASE_SAYS[done["since_release"]])
        click.echo(f"{done['files']} files copied to static/assets ({done['cut']} previews cut, "
                   f"{done['pruned']} unused deleted); {done['scripts']} scripts copied; "
                   f"{done['thumbs']} thumbnails deleted")
        click.echo("catalogue/levels.json left as it was: with --skip-scripts no script was checked"
                   if done.get("levels_kept") else levels.summary(done["levels"], done["rows"]))
        click.echo(formats_say(done["formats"]))
        if done["kept"]:
            click.echo(f"{len(done['kept'])} package logos differ from the shop's and the shop's were kept (to take the "
                       "generator's, delete it from static/assets/icons and import again): "
                       f"{release.listed(done['kept'])}")
        if done["listing"]:
            # a new catalogue is not on sale until the list names it: nothing is sold that the owner did not choose
            click.echo(f"catalogue/listed.json puts {done['listing']['on_sale']} of the {done['rows']} on sale: the rest "
                       "are only for whoever already has them. Change the list to sell others, or delete it to sell all")
            if done["listing"]["missing"]:
                click.echo(f"{len(done['listing']['missing'])} strategies of catalogue/listed.json are not in this "
                           f"catalogue: {release.listed(done['listing']['missing'])}")
        if done["bundles_out"]:
            click.echo(f"{len(done['bundles_out'])} bundles of catalogue/bundles.json name strategies the catalogue no "
                       "longer has, and the shop will leave them out whole: change or remove them: "
                       f"{release.listed(done['bundles_out'])}")
        if skip_scripts:
            click.echo(f"{done['scripts_missing']} package scripts are not in STRATEGIES_DIR: those strategies "
                       "cannot be delivered until they are")
            if done["scripts_outdated"]:
                click.echo(f"{done['scripts_outdated']} scripts in STRATEGIES_DIR are not the package's (another "
                           "sha256): those strategies are delivered in their old version until copied "
                           "(--scripts)")
        # la tienda lee el catálogo al arrancar (shop.load_catalogue): la que está en marcha sigue con el de antes
        click.echo("restart the shop so it serves this catalogue")

    @bp.cli.command("levels")
    def publish_levels():
        """The levels of each published strategy's script (from STRATEGIES_DIR) to catalogue/levels.json, so the
        visitor's tree says buy, sell or wait: what the import does with --scripts."""
        from . import levels
        s = shop()
        folder = Path(s.settings.strategies_dir)

        def script(strategy):
            path = folder / strategy.private_file
            return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None

        found, counted = levels.collect((strategy.id, script(strategy)) for strategy in s.catalogue)
        if not found:
            # p. ej. con las copias de prueba de otra máquina: un fichero vacío borraría los niveles de verdad
            raise click.ClickException(levels.summary(counted, len(s.catalogue)) + f". No script in {folder} is its "
                                       f"strategy's: {levels.FILE} left untouched")
        levels.write(s.settings.levels, found)
        log.info("Levels published | strategies=%s of=%s", len(found), len(s.catalogue))
        click.echo(levels.summary(counted, len(s.catalogue)))
        # la tienda lee el catálogo, y con él los niveles, al arrancar (shop.load_catalogue)
        click.echo("restart the shop so it serves these levels")

    @bp.cli.command("check-formats")
    def check_formats():
        """Compile and validate every format (.pine, .py, .js, .md) of each published strategy's script in
        STRATEGIES_DIR. Fails, saying which, if one would not do what its Pine script does. Writes nothing."""
        from . import formats_check
        s = shop()
        folder = Path(s.settings.strategies_dir)

        def script(strategy):
            path = folder / strategy.private_file
            return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None

        tested = formats_check.check_all((strategy.id, script(strategy)) for strategy in s.catalogue)
        click.echo(formats_say(tested))
        if tested["bad"]:
            raise click.ClickException("these are not handed over until they pass:\n" +
                                       "\n".join(f"  - {line}" for line in formats_check.lines(tested["bad"])))

    @bp.cli.command("restore-scripts")
    @click.option("--force", is_flag=True, help="Copy them even if the folder already has scripts.")
    @click.option("--commit", default=SCRIPTS_COMMIT, show_default=True, help="The commit that has them.")
    def restore_scripts(force, commit):
        """The paid scripts, from the repo's history to the private folder."""
        target = shop().settings.strategies_dir
        n = restore(target, commit=commit, force=force)
        if n < 0:
            log.info("Paid scripts: the folder already has them, left as they are (--force copies them)")
            click.echo(f"{target} already has scripts: left untouched (--force copies them again)")
            return
        if n == 0:
            raise click.ClickException(f"{commit}:{SCRIPTS_PATH} has no .pine")
        log.info("Paid scripts restored | n=%s commit=%s", n, commit)
        click.echo(f"{n} scripts in {target}")

    @bp.cli.command("fx-update")
    def fx_update():
        """Today's ECB rates, for the «≈» prices in the viewer's currency (the core's clock fetches them every
        weekday: the fx_update task)."""
        from . import fx
        out = shop().settings.fx_today
        try:
            data = fx.update(out)
        except fx.FAILURES as e:
            raise click.ClickException(f"no new rates ({out.name} left as it was): {e}") from e
        click.echo(f"{out}: {len(data['rates'])} rates of {data['date']}")

    @bp.cli.command("send-alerts")
    def send_alerts():
        """The favourite alerts (the core's clock sends them daily: the send_alerts task; the first run only records
        the catalogue's state)."""
        from zlecitool_core.mail import send

        from . import alerts
        from .tasks import public_link

        def link(endpoint, **values):
            try:
                return public_link(endpoint, **values)
            except RuntimeError as e:
                raise click.ClickException(f"{e} (in development, ZLECITOOL_INSECURE_COOKIES=1 gives "
                                           "http://localhost:<PORT> ones)") from e

        result = alerts.run(shop(), link, send)
        if result["first_run"]:
            click.echo("first run: the catalogue's state is recorded; alerts go out from the next run")
        else:
            click.echo(f"{result['changes']} strategies changed; {result['emails']} mails; "
                       f"{result['unconfirmed']} accounts without a confirmed email")

    @bp.cli.command("grant")
    @click.argument("collection")
    @click.option("--days", default=365, show_default=True, help="how long each download link lasts")
    def grant(collection, days):
        """A collection's strategies, given to every account COLLECTION_USERS names for it: they show in its
        Mis estrategias and download without paying (one order of 0 each, GIFT-<collection>-<id>)."""
        from .orders import gift
        s = shop()
        users = sorted(uid for uid, name in s.settings.collection_users.items() if name == collection)
        if not users:
            raise click.ClickException(f"COLLECTION_USERS names no account for {collection!r}")
        for uid in users:
            try:
                order, new = gift(s, uid, collection, days)
            except ValueError as e:
                raise click.ClickException(str(e)) from e
            click.echo(f"account {uid}: {order}, {new} new strategies")

    @bp.cli.command("subscribers")
    def list_subscribers():
        """The addresses that confirmed the newsletter, as CSV (the only list that may be mailed)."""
        from zlecitool_core.http import external_url
        from .free import news_token, subscribers
        out = csv.writer(sys.stdout)
        # con el enlace de baja de cada una, para ponerlo en su correo (2026-11-15)
        out.writerow(["email", "lang", "source", "consent_at", "confirmed_at", "unsubscribe_url"])
        rows = subscribers()
        for row in rows:
            unsub = external_url("edgefolio.unsubscribe_news", trusted_host_ok=False,
                                 t=news_token(row["email"], current_app.secret_key)) or ""
            out.writerow([row["email"], row["lang"], row["source"], row["consent_at"].isoformat(),
                          row["confirmed_at"].isoformat(), unsub])
        # saca correos de personas: que quede su rastro (cuántos, nunca cuáles)
        log.info("Newsletter list exported | addresses=%s", len(rows))
