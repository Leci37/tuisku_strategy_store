# -*- coding: utf-8 -*-
"""Bag mode: one buyer's bag of bots, as the pages read it (bag_routes.py). Without Flask.

The bag is the release ``current.json`` points at in the private bag folder (EDGEFOLIO_BAG_DIR), published by
``flask --app app edgefolio bag-import`` (bag_import.py), which checked it in full. Here it is read (once per
release and process: a new import is seen on the next request, without a restart), filtered and grouped for the
home page, and each file is served only if it still has the sha256 the seal covers: a file changed on the server
after the import is never handed over (``Tampered``).
"""
from __future__ import annotations

import io
import json
import logging
import threading
import zipfile
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

from .bag_import import (BAG, FILE_KINDS, MANIFEST, PERIODS, PLATFORMS, DIRECTIONS, REPORT, RELEASES,
                         canonical, read_pointer, sha256_of)

log = logging.getLogger(__name__)

# How each kind of file is handed over: its media type and whether a page shows it (the equity image)
MEDIA = {"mq5": "text/plain", "cs": "text/plain", "py": "text/plain", "spec": "application/json", "rules": "text/markdown",
         "equity": "image/png", "trades": "text/csv", "report": "text/markdown", "manifest": "application/json"}
# The order of the timeframes the generator writes: the short bars first
TIMEFRAME_ORDER = {"1Min": 1, "5Min": 5, "15Min": 15, "30Min": 30, "1Hour": 60, "4Hour": 240, "1Day": 1440}
_lock = threading.Lock()
_loaded = {}


class Tampered(Exception):
    """A published file no longer has the sha256 the seal covers: it is not handed over."""


@dataclass(frozen=True)
class Bot:
    data: dict

    @property
    def id(self) -> str:
        return self.data["id"]

    @property
    def symbol(self) -> str:
        return self.data["symbol"]

    @property
    def timeframe(self) -> str:
        return self.data["timeframe"]

    @property
    def direction(self) -> str:
        return self.data["direction"]

    @property
    def platforms(self) -> list:
        return list(self.data["platforms"])

    @property
    def contracts(self) -> list:
        return list(self.data.get("contracts") or [])

    @property
    def files(self) -> dict:
        return dict(self.data.get("files") or {})

    @property
    def mt5(self) -> dict:
        return self.data["metrics"]["mt5"]

    def nt8(self, contract: str) -> dict:
        return (self.data["metrics"].get("nt8") or {}).get(contract) or {}

    @property
    def robustness(self) -> dict:
        return self.data.get("robustness") or {}

    def key(self, name: str, period: str = "test"):
        """One number of its MetaTrader 5 backtest (``period``: validation or test), or None."""
        return (self.mt5.get(period) or {}).get(name)


@dataclass
class Group:
    symbol: str
    name: str
    timeframe: str
    bots: list = field(default_factory=list)


@dataclass
class Bag:
    """A published bag: its release folder, the manifest and bag.json, as the import checked them."""
    folder: Path
    release: str
    manifest: dict
    doc: dict
    bots: list
    manifest_bytes: bytes = b""

    @property
    def seal(self) -> str:
        return self.manifest["seal"].lower()

    @property
    def cutoff(self) -> str:
        return self.manifest["cutoff"]

    def bot(self, bot_id: str) -> Optional[Bot]:
        return next((b for b in self.bots if b.id == bot_id), None)

    def instrument_name(self, symbol: str) -> str:
        return ((self.doc.get("instruments") or {}).get(symbol) or {}).get("name") or symbol

    def chosen(self, platform: str = "", direction: str = "") -> list:
        return [b for b in self.bots if (not platform or platform in b.platforms)
                and (not direction or b.direction == direction)]

    def groups(self, platform: str = "", direction: str = "") -> list:
        """The bots shown, by instrument (in bag.json's order of instruments, then as they come) and timeframe (the
        short bars first)."""
        order = {s: i for i, s in enumerate(self.doc.get("instruments") or {})}
        out = {}
        for b in self.chosen(platform, direction):
            key = (b.symbol, b.timeframe)
            if key not in out:
                out[key] = Group(b.symbol, self.instrument_name(b.symbol), b.timeframe)
            out[key].bots.append(b)
        first = {}
        for i, b in enumerate(self.bots):
            first.setdefault(b.symbol, i)
        return sorted(out.values(), key=lambda g: (order.get(g.symbol, len(order) + first[g.symbol]),
                                                   TIMEFRAME_ORDER.get(g.timeframe, 10 ** 6), g.timeframe))

    def periods(self) -> list:
        """(name, from, to) in their order; the buyer's ``to`` is None."""
        p = self.doc["periods"]
        return [(name, p[name][0], p[name][1]) for name in PERIODS]

    def period_of_year(self, year: str) -> str:
        """Which period a year's first day falls in (train: in-sample)."""
        day = date(int(year), 1, 1)
        for name, start, end in self.periods():
            if date.fromisoformat(start[:10]) <= day and (end is None or day < date.fromisoformat(end[:10])):
                return name
        return "warm_up"

    def read(self, rel: str) -> bytes:
        """A published file, only if it is still the one the seal covers."""
        if rel == MANIFEST:
            return self.manifest_bytes   # as checked when the release was loaded
        digest = self.manifest["files"].get(rel)
        if digest is None:   # only what the manifest lists (checked paths) is ever read
            raise KeyError(rel)
        data = self.folder.joinpath(*rel.split("/")).read_bytes()
        if sha256_of(data) != digest.lower():
            log.error("Bag file changed since its import: not handed over | release=%s file=%s", self.release, rel)
            raise Tampered(rel)
        return data

    def bot_file(self, bot: Bot, kind: str):
        """(bytes, file name, media type) of one of a bot's files, or None if it has none of that kind."""
        rel = bot.files.get(kind)
        if kind not in FILE_KINDS or not rel:
            return None
        leaf = rel.rsplit("/", 1)[-1]
        name = leaf if leaf.startswith(bot.id) else f"{bot.id}_{leaf}"
        return self.read(rel), name, MEDIA[kind]

    def bot_zip(self, bot: Bot):
        """Everything of a bot in one zip, in a folder named after it, with SHA256SUMS (``sha256sum -c`` checks it)
        and the bag's seal. (bytes, file name)."""
        out, sums = io.BytesIO(), []
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for kind in FILE_KINDS:
                rel = bot.files.get(kind)
                if not rel:
                    continue
                leaf = rel.rsplit("/", 1)[-1]
                z.writestr(f"{bot.id}/{leaf}", self.read(rel))
                sums.append(f"{self.manifest['files'][rel].lower()}  {leaf}")
            z.writestr(f"{bot.id}/SHA256SUMS", "\n".join(sums) + "\n")
            z.writestr(f"{bot.id}/SEAL.txt", f"bag seal {self.seal}\nfiles in the bag's manifest.json as "
                                             f"bots/{bot.id}/<file>\n")
        return out.getvalue(), f"{bot.id}.zip"

    def package_zip(self):
        """The whole published package, as it was sealed (manifest.json included), in a folder, and beside it the
        sha256 of each file in ``sha256sum -c`` form. (bytes, file name)."""
        top = f"edgefolio-bag-{self.seal[:12]}"
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"{top}/{MANIFEST}", self.read(MANIFEST))
            for rel in sorted(self.manifest["files"]):
                z.writestr(f"{top}/{rel}", self.read(rel))
            z.writestr(f"{top}.sha256", "".join(f"{d.lower()}  {top}/{rel}\n"
                                                 for rel, d in sorted(self.manifest["files"].items())))
        return out.getvalue(), f"{top}.zip"

    def files_list(self) -> list:
        return sorted(self.manifest["files"].items())

    def recomputed_seal(self) -> str:
        return sha256_of(canonical(self.manifest["files"]))

    @property
    def has_report(self) -> bool:
        return REPORT in self.manifest["files"]


def load(bag_dir) -> Optional[Bag]:
    """The bag ``current.json`` points at, or None if none was published (or its release no longer is what was
    imported: said once, as an ERROR). Read and checked once per release and process."""
    bag_dir = Path(bag_dir)
    pointer = read_pointer(bag_dir)
    if pointer is None:
        return None
    key = (str(bag_dir), pointer["release"])
    with _lock:
        if key in _loaded:
            return _loaded[key]
    bag = _read_release(bag_dir / RELEASES / pointer["release"], pointer)
    with _lock:
        if len(_loaded) > 8:
            _loaded.clear()
        _loaded[key] = bag
    if bag is not None:
        log.info("Bag loaded | release=%s bots=%s seal=%s", bag.release, len(bag.bots), bag.seal[:12])
    return bag


def _read_release(folder: Path, pointer: dict) -> Optional[Bag]:
    """The release, if its manifest still carries the seal the import wrote in current.json and bag.json is still
    the one of the manifest (each is parsed from the bytes that were checked)."""
    try:
        manifest_bytes = (folder / MANIFEST).read_bytes()
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        doc_bytes = (folder / BAG).read_bytes()
    except (OSError, ValueError) as e:
        log.error("Bag release unreadable: no bag shown | release=%s | %s: %s", folder.name, type(e).__name__, e)
        return None
    seal = str(manifest.get("seal", "")).lower() if isinstance(manifest, dict) else ""
    if (not seal or not isinstance(manifest.get("files"), dict) or sha256_of(canonical(manifest["files"])) != seal
            or seal != str(pointer.get("seal", "")).lower()):
        log.error("Bag manifest changed since its import: no bag shown | release=%s", folder.name)
        return None
    if sha256_of(doc_bytes) != str(manifest["files"].get(BAG, "")).lower():
        log.error("Bag file changed since its import: no bag shown | release=%s file=%s", folder.name, BAG)
        return None
    doc = json.loads(doc_bytes.decode("utf-8"))
    return Bag(folder=folder, release=folder.name, manifest=manifest, doc=doc, manifest_bytes=manifest_bytes,
               bots=[Bot(s) for s in doc["strategies"]])


def filters(args) -> tuple:
    """(platform, direction) of the home page's filter, from the query string; what is not one of ours is ''."""
    platform, direction = args.get("platform", ""), args.get("direction", "")
    return (platform if platform in PLATFORMS else "", direction if direction in DIRECTIONS else "")


# ── what the pages print ─────────────────────────────────────────────────────

# The decimal and thousands separators of each of the shop's languages (the page is printed by the server)
SEPARATORS = {"es": (",", "."), "pt": (",", " "), "fr": (",", " "), "de": (",", "."), "en": (".", ","),
              "zh": (".", ","), "ar": (".", ","), "hi": (".", ",")}


def number(value, lang: str = "en", decimals: int = 2, sign: bool = False, suffix: str = "") -> str:
    """A number in the reader's language: ``1.234,56`` in Spanish, ``1,234.56`` in English; None (NaN in the bag) is
    a dash."""
    if value is None or not isinstance(value, (int, float)) or value != value:
        return "–"
    point, group = SEPARATORS.get(lang, SEPARATORS["en"])
    rounded = round(value, decimals)
    text = f"{abs(rounded):,.{decimals}f}".replace(",", "\x00").replace(".", point).replace("\x00", group)
    lead = "−" if rounded < 0 else ("+" if sign and rounded > 0 else "")
    return f"{lead}{text}{suffix}"


def rules_html(text: str) -> list:
    """rules.md as blocks the template prints, escaped by Jinja: [("h", text) | ("li", [items]) | ("p", text)].
    Only what the generator writes: a title, bullets and paragraphs."""
    blocks, items = [], []
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("- "):
            items.append(line[2:].strip())
            continue
        if items:
            blocks.append(("li", items))
            items = []
        if not line.strip():
            continue
        if line.startswith("#"):
            blocks.append(("h", line.lstrip("#").strip()))
        else:
            blocks.append(("p", line.strip()))
    if items:
        blocks.append(("li", items))
    return blocks


def timeline(bag: Bag) -> list:
    """The periods as segments of a bar: (name, from, to, share of the width in %). The buyer's period has no end:
    it gets a fixed share, hatched, «not used»."""
    spans = []
    for name, start, end in bag.periods():
        if end is None:
            spans.append((name, start, None, None))
        else:
            days = (date.fromisoformat(end[:10]) - date.fromisoformat(start[:10])).days
            spans.append((name, start, end, max(days, 1)))
    total = sum(d for *_, d in spans if d) or 1
    buyer_share = 16.0
    return [(name, start, end, round((d / total) * (100 - buyer_share), 2) if d else buyer_share)
            for name, start, end, d in spans]
