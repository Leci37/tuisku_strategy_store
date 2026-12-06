# -*- coding: utf-8 -*-
"""Bag mode's pages (EDGEFOLIO_BAG_DIR set: app.py registers this blueprint instead of the shop's). Thin: the work
is done by bag.py and bag_import.py, without Flask.

The instance runs tool.bag.json, a business ficha: the core asks for a session on every route (none here is
@public; only the core's landing page, ``with_landing``, is seen without one, and it says nothing of the bag) and,
after the session, lets in only members of a company that has the tool (the door). There is no sign-up (the core
closes /register in a business tool), no price and no PayPal: the shop's routes are not registered.

    /                         the bag: its periods, the honest numbers and the bots (?platform=mt5|nt8,
                              ?direction=long|short)
    /bots/<id>                one bot: its rules, numbers, robustness, equity and downloads
    /bots/<id>/files/<kind>   one of its files (mq5, cs, py, spec, rules, trades, equity); /equity.png, inline
    /bots/<id>/zip            all of them, with their sha256
    /seal                     the seal: what it covers and how to check it
    /seal/manifest.json, /seal/report.md, /seal/package.zip   the sealed package, as published

Every file leaves only if it still has the sha256 the seal covers (bag.Tampered otherwise: a 500 the core logs
and alerts on).
"""
from __future__ import annotations

import logging

from flask import Blueprint, Response, abort, current_app, render_template, request

from zlecitool_core import current_tool
from zlecitool_core.accounts import current_user
from zlecitool_core.i18n import request_language
from zlecitool_core.landing import with_landing

from . import bag_cli
from .bag import FILE_KINDS, load, filters, number, rules_html, timeline
from .settings import bag_dir, bag_dir_setting

log = logging.getLogger(__name__)

bp = Blueprint("edgefolio_bag", __name__, cli_group="edgefolio")
bag_cli.register(bp)

EXTENSION = "edgefolio_bag"
PRIVATE = {"Cache-Control": "private, no-store"}


@bp.record_once
def _start(state):
    """The private bag folder of this instance, from EDGEFOLIO_BAG_DIR (inside the data folder if relative)."""
    app = state.app
    with app.app_context():
        data_dir = current_tool().data_dir
    raw = bag_dir_setting()
    if not raw:
        raise RuntimeError("the bag's blueprint runs only in bag mode, with EDGEFOLIO_BAG_DIR set (app.py)")
    if app.config.get("SESSION_COOKIE_DOMAIN"):
        # With an install file the core already refuses it for a business tool; without one (variables set by hand),
        # the session would be shared with every subdomain: the bag's stays on its own host
        raise RuntimeError("bag mode is invite-only and its session stays on its own host: leave "
                           "ZLECITOOL_COOKIE_DOMAIN empty on this instance")
    folder = bag_dir(data_dir, raw)
    app.extensions[EXTENSION] = folder
    with app.app_context():
        bag = load(folder)
    log.info("Bag mode | published=%s bots=%s", "yes" if bag else "no", len(bag.bots) if bag else 0)


def folder():
    return current_app.extensions[EXTENSION]


def _render(template: str, **context):
    lang = request_language()

    def num(value, decimals: int = 2, sign: bool = False, suffix: str = "") -> str:
        return number(value, lang, decimals, sign, suffix)

    def pct(fraction, decimals: int = 0) -> str:
        """A share from 0 to 1 as a percentage."""
        return number(None if fraction is None else fraction * 100, lang, decimals, suffix=" %")

    return render_template(template, num=num, pct=pct, **context)


def _bot(bot_id: str):
    """The bag and one of its bots, or a 404 (no bag yet, or no such bot: never what was typed in the log)."""
    bag = load(folder())
    bot = bag.bot(bot_id) if bag is not None else None
    if bot is None:
        log.info("Bot not in the bag: 404 | user_id=%s published=%s", current_user.id, "yes" if bag else "no")
        abort(404)
    return bag, bot


def _file(data: bytes, mimetype: str, name: str, inline: bool = False) -> Response:
    disposition = "inline" if inline else "attachment"
    return Response(data, mimetype=mimetype,
                    headers={**PRIVATE, "Content-Disposition": f'{disposition}; filename="{name}"'})


# ── the pages ────────────────────────────────────────────────────────────────

@bp.get("/")
@with_landing("edgefolio/bag/landing.html")
def home():
    bag = load(folder())
    platform, direction = filters(request.args)
    if (request.args.get("platform") and not platform) or (request.args.get("direction") and not direction):
        # without the value: it is the address's
        log.debug("Bag home: a filter that is not ours, ignored")
    if bag is None:
        log.info("Bag home without a published bag | user_id=%s", current_user.id)
        return _render("edgefolio/bag/home.html", bag=None, groups=[], platform="", direction="")
    groups = bag.groups(platform, direction)
    shown = sum(len(g.bots) for g in groups)
    log.debug("Bag home | user_id=%s platform=%s direction=%s shown=%s of=%s", current_user.id, platform or "all",
              direction or "all", shown, len(bag.bots))
    return _render("edgefolio/bag/home.html", bag=bag, groups=groups, platform=platform, direction=direction,
                   shown=shown, spans=timeline(bag))


@bp.get("/bots/<bot_id>")
def bot_page(bot_id):
    bag, bot = _bot(bot_id)
    rules = bag.bot_file(bot, "rules")
    blocks = rules_html(rules[0].decode("utf-8", errors="replace")) if rules else []
    years = sorted((bot.mt5.get("by_year") or {}).items())
    log.info("Bot page | user_id=%s bot=%s", current_user.id, bot.id)
    return _render("edgefolio/bag/bot.html", bag=bag, bot=bot, rules=blocks,
                   years=[(y, net, bag.period_of_year(y)) for y, net in years],
                   biggest=max([abs(n) for _, n in years if n is not None] or [1]) or 1)


@bp.get("/bots/<bot_id>/equity.png")
def equity(bot_id):
    bag, bot = _bot(bot_id)
    out = bag.bot_file(bot, "equity")
    if out is None:
        abort(404)   # without a line: the page only asks for it when the bot has one
    return _file(out[0], out[2], out[1], inline=True)


@bp.get("/bots/<bot_id>/files/<kind>")
def bot_file(bot_id, kind):
    bag, bot = _bot(bot_id)
    out = bag.bot_file(bot, kind) if kind in FILE_KINDS else None
    if out is None:
        log.info("Bot file not in the bag: 404 | user_id=%s bot=%s", current_user.id, bot.id)
        abort(404)
    data, name, mimetype = out
    log.info("Bot file downloaded | user_id=%s bot=%s kind=%s", current_user.id, bot.id, kind)
    return _file(data, mimetype, name)


@bp.get("/bots/<bot_id>/zip")
def bot_zip(bot_id):
    bag, bot = _bot(bot_id)
    data, name = bag.bot_zip(bot)
    log.info("Bot zip downloaded | user_id=%s bot=%s files=%s", current_user.id, bot.id, len(bot.files))
    return _file(data, "application/zip", name)


@bp.get("/seal")
def seal_page():
    bag = load(folder())
    log.debug("Seal page | user_id=%s published=%s", current_user.id, "yes" if bag else "no")
    return _render("edgefolio/bag/seal.html", bag=bag)


def _sealed(kind: str):
    bag = load(folder())
    if bag is None:
        log.info("Sealed file asked for without a published bag: 404 | user_id=%s kind=%s", current_user.id, kind)
        abort(404)
    return bag


@bp.get("/seal/manifest.json")
def manifest_file():
    bag = _sealed("manifest")
    log.info("Bag manifest downloaded | user_id=%s seal=%s", current_user.id, bag.seal[:12])
    return _file(bag.read("manifest.json"), "application/json", "manifest.json")


@bp.get("/seal/report.md")
def report_file():
    bag = _sealed("report")
    if not bag.has_report:
        log.info("The bag has no REPORT.md: 404 | user_id=%s", current_user.id)
        abort(404)
    log.info("Bag report downloaded | user_id=%s seal=%s", current_user.id, bag.seal[:12])
    return _file(bag.read("REPORT.md"), "text/markdown", "REPORT.md")


@bp.get("/seal/package.zip")
def package_zip():
    bag = _sealed("package")
    data, name = bag.package_zip()
    log.info("Bag package downloaded | user_id=%s seal=%s files=%s bytes=%s", current_user.id, bag.seal[:12],
             len(bag.manifest["files"]) + 1, len(data))
    return _file(data, "application/zip", name)
