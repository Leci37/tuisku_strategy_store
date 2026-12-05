# -*- coding: utf-8 -*-
"""Bag mode's command: ``flask --app app edgefolio bag-import PACKAGE [--prune]``.

It exists only on an instance in bag mode (EDGEFOLIO_BAG_DIR set, in the environment or in the instance's install
file): the shop's commands (import, levels…) are not there, and the shop does not have this one. The work is
bag_import.py's; here, the summary for whoever runs it.
"""
from __future__ import annotations

import logging
from pathlib import Path

import click
from flask import current_app

log = logging.getLogger(__name__)


def register(bp):
    """The command, in the blueprint's group (``cli_group="edgefolio"``): ``flask edgefolio bag-import``."""

    @bp.cli.command("bag-import")
    @click.argument("package", type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--prune", is_flag=True, help="Delete the bag's older releases once this one is published.")
    def bag_import_command(package, prune):
        """Publish a bag package (the generator's bag/package/), checked in full (every sha256 and the seal)
        before anything is written, into this instance's private bag folder (EDGEFOLIO_BAG_DIR)."""
        from . import bag_import
        from .bag_routes import EXTENSION
        folder = current_app.extensions[EXTENSION]
        try:
            done = bag_import.publish(package, folder, prune=prune)
        except bag_import.Refused as e:
            log.warning("Bag import refused | problems=%s", len(e.problems))
            raise click.ClickException(f"{package} not imported:\n" + "\n".join(f"  - {p}" for p in e.problems))
        click.echo(f"{done['bots']} bots, {done['files']} files ({done['bytes']:,} bytes), sealed {done['created']} "
                   f"by the generator at commit {done['commit'][:12] or 'unknown'}; cutoff {done['cutoff']}")
        click.echo(f"seal {done['seal']}")
        if done["same"]:
            click.echo("the same seal as the bag shown before: published again as a new release")
        elif done["previous"]:
            click.echo(f"it replaces the bag sealed {done['previous']}")
        click.echo(f"published in {folder} (release {done['release']}); the pages show it from the next request")
        if prune:
            click.echo(f"{done['pruned']} older releases deleted")
