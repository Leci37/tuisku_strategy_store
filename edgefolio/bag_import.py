# -*- coding: utf-8 -*-
"""Publishing a bag: ``flask --app app edgefolio bag-import PACKAGE [--prune]`` (bag mode only).

A bag is what the generator (Leci37/tuisku_strategy_generator, ``run_bag.py``, its step 5 ``bag/package.py``) leaves
for one buyer: bots for MetaTrader 5 and NinjaTrader 8, each with its backtests and robustness tests, sealed before
he looks. The package is a folder:

    manifest.json     {"kind": "bag", "contract": 1, "name", "title", "created", "generator", "periods", "cutoff",
                      "rows", "files": {relative path: sha256}, "seal"}: written last
    bag.json          the bag: its periods, costs, the honest numbers ("gate") and every bot ("strategies")
    REPORT.md         the same in words
    bots/<id>/        <id>.mq5, <id>.cs (NinjaTrader bots only), <id>.py (optional: the plain Python bot),
                      spec.json, rules.md, equity.png, trades.csv

The seal is the sha256 of the canonical JSON of "files" (keys sorted, no spaces: ``seal_of``), so a change to any
file, or to the list, changes it. This bag contract (``CONTRACT``) is the bag's own: it is not the catalogue's
(``catalogue/contract.json``), which it neither reads nor changes.

Importing is, in this order:

1. ``check_package``: everything, before anything is written. The manifest is a bag of this contract; every
   path stays inside the package (no absolute path, no ``..``, no backslash, no symlink, no hidden name); every
   listed file is there with its sha256; nothing unlisted is there; the seal is the seal of the list; bag.json
   has the shape the pages read and every bot names files of the list; and nothing in it is from the buyer's
   period (the periods end at the cutoff, no year at or after it, no trade dated at or after it). Every problem
   goes into one ``Refused``;
2. ``publish``: the files checked are copied (each one checked again with its sha256 as it is read) into a new
   folder ``releases/<seal>-<stamp>/`` of the private bag folder (EDGEFOLIO_BAG_DIR, never static/), and only
   then ``current.json`` points at it (written beside it and renamed): the bag the pages show changes in one
   step, and a failure half way leaves the previous one as it was. ``--prune`` then deletes the other releases.

Without Flask: the command (bag_routes.py) only passes the folder and prints the summary.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import logging
import os
import re
import secrets
import shutil
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

KIND, CONTRACT = "bag", 1
MANIFEST, BAG, REPORT = "manifest.json", "bag.json", "REPORT.md"
POINTER, RELEASES = "current.json", "releases"
PERIODS = ("warm_up", "train", "validation", "test", "buyer")
PLATFORMS = ("mt5", "nt8")
DIRECTIONS = ("long", "short")
# Each kind of a bot's file and the extension it must have
FILE_KINDS = {"mq5": ".mq5", "cs": ".cs", "py": ".py", "spec": ".json", "rules": ".md", "equity": ".png",
              "trades": ".csv"}
METRICS = ("Net Profit", "Net Profit_per", "Total Closed Trades", "Percent Profitable", "Profit Factor",
           "Max Drawdown", "Max Drawdown_per", "Avg Trade", "Avg Trade_per", "Avg # Bars in Trades")
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.+-]{0,95}$")
SAFE_PART = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.+-]{0,127}$")
TIMEFRAME = re.compile(r"^[A-Za-z0-9]{1,12}$")
YEAR = re.compile(r"^(19|20)\d\d$")
MAX_FILES = 20000
MAX_DEPTH = 4
PNG = b"\x89PNG\r\n\x1a\n"
SHOWN = 10
NOTHING = "nothing was published: the bag shown is the one before"


class Refused(Exception):
    """The package cannot be published; ``problems`` says everything that fails. Nothing was written."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("\n".join(self.problems))


@dataclass
class Checked:
    """What ``check_package`` checked: the manifest (and its exact bytes), bag.json and each file's sha256."""
    manifest: dict
    manifest_bytes: bytes
    bag: dict
    files: dict


def listed(names) -> str:
    names = list(names)
    more = f" and {len(names) - SHOWN} more" if len(names) > SHOWN else ""
    return ", ".join(map(str, names[:SHOWN])) + more


def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_sha256(value) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value.lower())


def canonical(files: dict) -> bytes:
    """The canonical JSON of the manifest's "files", as the generator seals it: keys sorted, no spaces, ASCII."""
    return json.dumps(files, sort_keys=True, separators=(",", ":")).encode("utf-8")


def seal_of(files: dict) -> str:
    return sha256_of(canonical(files))


def path_problem(key) -> Optional[str]:
    """Why a manifest key is not a safe relative path of the package (None if it is): at most four levels of
    plain names, nothing absolute, no ``.``/``..``, no backslash, no drive or colon, no hidden name. So nothing
    outside the package is ever read, nor anything outside the release written."""
    if not isinstance(key, str) or not key or len(key) > 400:
        return f"{key!r}: not a relative path of the package"
    if "\\" in key or ":" in key or "\x00" in key or key.startswith("/"):
        return f"{key!r}: escapes the package (absolute, a drive, a backslash)"
    parts = key.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return f"{key!r}: escapes the package (an empty, . or .. part)"
    if len(parts) > MAX_DEPTH or not all(SAFE_PART.match(p) for p in parts):
        return f"{key!r}: not a plain path of the package (at most {MAX_DEPTH} levels of letters, digits and _.+-)"
    if key == MANIFEST:
        return f"{MANIFEST}: lists itself"
    return None


def _date(value) -> Optional[date]:
    """An ISO date (YYYY-MM-DD, or a datetime in ISO form: its day), or None."""
    if not isinstance(value, str) or len(value) < 10:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None   # without a line: the caller says which value is not a date, as one of the problems


def _number(value) -> bool:
    return value is None or (isinstance(value, (int, float)) and not isinstance(value, bool))


# ── 1. the check ─────────────────────────────────────────────────────────────

def _read_manifest(package: Path):
    path = package / MANIFEST
    if path.is_symlink() or not path.is_file():
        raise Refused([f"{package}: no {MANIFEST} (the generator writes it last, in its bag/package/)"])
    try:
        data = path.read_bytes()
        manifest = json.loads(data.decode("utf-8"))
    except (OSError, ValueError) as e:
        # a problem of the package: the command says it and logs the refusal (bag_cli.py)
        raise Refused([f"{MANIFEST}: not valid JSON ({e})"])
    if not isinstance(manifest, dict):
        raise Refused([f"{MANIFEST}: not a JSON object"])
    if manifest.get("kind") != KIND:
        raise Refused([f"{MANIFEST}: kind is {manifest.get('kind')!r}, not {KIND!r} (a catalogue package goes "
                       "through `edgefolio import`, in the shop)"])
    if type(manifest.get("contract")) is not int or manifest["contract"] != CONTRACT:
        raise Refused([f"bag of contract {manifest.get('contract')!r}: this shop reads bag contract {CONTRACT}"])
    return manifest, data


def _manifest_problems(manifest: dict) -> list:
    problems = []
    for key, kind in (("name", str), ("title", str), ("created", str), ("cutoff", str), ("generator", dict),
                      ("periods", dict), ("files", dict), ("seal", str)):
        if not isinstance(manifest.get(key), kind):
            problems.append(f"{MANIFEST}: {key} is missing or not a {'text' if kind is str else 'JSON object'}")
    if type(manifest.get("rows")) is not int or manifest["rows"] < 0:
        problems.append(f"{MANIFEST}: rows is missing or not a whole number")
    if isinstance(manifest.get("cutoff"), str) and _date(manifest["cutoff"]) is None:
        problems.append(f"{MANIFEST}: cutoff {manifest['cutoff']!r} is not an ISO date")
    files = manifest.get("files")
    if isinstance(files, dict) and not files:
        problems.append(f"{MANIFEST}: files is empty")
    if isinstance(files, dict) and len(files) > MAX_FILES:
        problems.append(f"{MANIFEST}: {len(files)} files, more than {MAX_FILES}")
    return problems


def _file_problems(package: Path, files: dict, keep: set) -> tuple:
    """Each listed file: a safe path, a regular file inside the package, with its sha256. Returns (problems,
    {path: bytes} of the ones in ``keep``, read once: what is hashed is what is parsed)."""
    problems, kept = [], {}
    root = os.path.realpath(package)
    bad_path, missing, wrong = [], [], []
    for key, digest in files.items():
        problem = path_problem(key)
        if problem:
            bad_path.append(problem)
            continue
        path = package / key
        if (path.is_symlink() or not path.is_file()
                or not os.path.realpath(path).startswith(root + os.sep)
                or any((package / Path(*key.split("/")[:i])).is_symlink() for i in range(1, key.count("/") + 1))):
            missing.append(key)
            continue
        try:
            data = path.read_bytes()
        except OSError as e:
            problems.append(f"{key}: cannot be read ({e})")   # one of the problems the refusal lists
            continue
        if not is_sha256(digest) or sha256_of(data) != digest.lower():
            wrong.append(key)
        elif key in keep:
            kept[key] = data
    problems += bad_path[:SHOWN] + ([f"and {len(bad_path) - SHOWN} more paths that escape the package"]
                                    if len(bad_path) > SHOWN else [])
    if missing:
        problems.append(f"{len(missing)} files of the manifest are not regular files of the package (missing, a "
                        f"symlink or outside it): {listed(sorted(missing))}")
    if wrong:
        problems.append(f"{len(wrong)} files do not have the manifest's sha256: {listed(sorted(wrong))}")
    return problems, kept


def _unlisted(package: Path, files: dict) -> list:
    out = []
    for here, dirs, names in os.walk(package):
        here = Path(here)
        for name in names + [d for d in dirs if (here / d).is_symlink()]:
            rel = (here / name).relative_to(package).as_posix()
            if rel != MANIFEST and rel not in files:
                out.append(rel)
    return out


def _period_problems(periods, cutoff: Optional[date], where: str) -> list:
    if not isinstance(periods, dict) or set(periods) != set(PERIODS):
        return [f"{where}: periods must be exactly {', '.join(PERIODS)}"]
    problems, previous_end = [], None
    for name in PERIODS:
        span = periods[name]
        if not isinstance(span, list) or len(span) != 2:
            problems.append(f"{where}: periods.{name} is not [from, to]")
            continue
        start, end = _date(span[0]), _date(span[1]) if span[1] is not None else None
        if start is None or (span[1] is not None and end is None):
            problems.append(f"{where}: periods.{name} has a date that is not ISO")
            continue
        if name == "buyer":
            if span[1] is not None:
                problems.append(f"{where}: periods.buyer is [cutoff, null]: the buyer's period has no end")
            if cutoff is not None and start != cutoff:
                problems.append(f"{where}: periods.buyer starts on {span[0]}, not on the cutoff")
        elif end is None or not start < end:
            problems.append(f"{where}: periods.{name} does not end after it starts")
        elif cutoff is not None and end > cutoff:
            problems.append(f"{where}: periods.{name} ends after the cutoff: it would use the buyer's period")
        if previous_end is not None and start is not None and start < previous_end:
            problems.append(f"{where}: periods.{name} starts before the previous period ends")
        previous_end = end if end is not None else previous_end
    return problems


def _metrics_problems(m, where: str) -> list:
    if not isinstance(m, dict):
        return [f"{where} is not an object"]
    bad = [k for k in METRICS if k in m and not _number(m[k])]
    return [f"{where}: {', '.join(bad)} not numbers"] if bad else []


def _strategy_problems(s, i: int, files: dict, cutoff: Optional[date], seen: set) -> list:
    where = f"{BAG}: strategies[{i}]"
    if not isinstance(s, dict):
        return [f"{where} is not an object"]
    problems = []
    sid = s.get("id")
    if not isinstance(sid, str) or not SAFE_ID.match(sid) or ".." in sid:
        return [f"{where}: id {sid!r} is not a plain name (letters, digits and _.+-)"]
    where = f"{BAG}: bot {sid}"
    if sid in seen:
        problems.append(f"{where}: its id is repeated")
    seen.add(sid)
    for key in ("symbol", "family"):
        if not isinstance(s.get(key), str) or not s[key].strip() or len(s[key]) > 40:
            problems.append(f"{where}: {key} is not a short text")
    if not isinstance(s.get("timeframe"), str) or not TIMEFRAME.match(s["timeframe"]):
        problems.append(f"{where}: timeframe {s.get('timeframe')!r} is not like 15Min or 1Hour")
    if s.get("direction") not in DIRECTIONS:
        problems.append(f"{where}: direction is {s.get('direction')!r}, not long or short")
    if not isinstance(s.get("indicators"), list) or not all(isinstance(x, str) for x in s["indicators"]):
        problems.append(f"{where}: indicators is not a list of names")
    platforms, contracts = s.get("platforms"), s.get("contracts", [])
    if (not isinstance(platforms, list) or not platforms or len(set(platforms)) != len(platforms)
            or not set(platforms) <= set(PLATFORMS)):
        problems.append(f"{where}: platforms must be mt5 and/or nt8, each once")
        platforms = []
    if not isinstance(contracts, list) or not all(isinstance(c, str) and c.strip() for c in contracts):
        problems.append(f"{where}: contracts is not a list of names")
        contracts = []
    if bool(contracts) != ("nt8" in platforms):
        problems.append(f"{where}: NinjaTrader bots name their contracts, and only they")
    for key in ("entry_threshold", "exit_threshold", "stop_loss_pct"):
        if not _number(s.get(key)):
            problems.append(f"{where}: {key} is not a number")
    tp = s.get("take_profit_pct")
    if not isinstance(tp, list) or len(tp) != 3 or not all(_number(x) and x is not None for x in tp):
        problems.append(f"{where}: take_profit_pct is not three numbers")
    metrics = s.get("metrics")
    if not isinstance(metrics, dict) or not isinstance(metrics.get("mt5"), dict):
        problems.append(f"{where}: metrics.mt5 is missing")
    else:
        mt5 = metrics["mt5"]
        for period in ("validation", "test"):
            problems += _metrics_problems(mt5.get(period), f"{where}: metrics.mt5.{period}")
        by_year = mt5.get("by_year", {})
        if not isinstance(by_year, dict) or not all(YEAR.match(str(y)) and _number(v) for y, v in by_year.items()):
            problems.append(f"{where}: metrics.mt5.by_year is not {{year: net}}")
        elif cutoff is not None and any(date(int(y), 1, 1) >= cutoff for y in by_year):
            problems.append(f"{where}: metrics.mt5.by_year has a year at or after the cutoff: the buyer's period")
        nt8 = metrics.get("nt8", {})
        if not isinstance(nt8, dict):
            problems.append(f"{where}: metrics.nt8 is not an object")
        else:
            for contract in contracts:
                if not isinstance(nt8.get(contract), dict):
                    problems.append(f"{where}: metrics.nt8.{contract} is missing")
                    continue
                for period in ("validation", "test"):
                    problems += _metrics_problems(nt8[contract].get(period), f"{where}: metrics.nt8.{contract}.{period}")
    rob = s.get("robustness", {})
    if not isinstance(rob, dict) or not isinstance(rob.get("mc", {}), dict) or not isinstance(rob.get("sister", {}), dict):
        problems.append(f"{where}: robustness is not an object with mc and sister")
    else:
        plain = ("luck", "cost_x2_pf", "cost_x3_pf", "jitter_profitable", "jitter_median_pf")
        if not all(_number(rob.get(k)) for k in plain) or not all(_number(v) for v in rob.get("mc", {}).values()) \
                or not all(_number(v) for v in rob.get("sister", {}).values()):
            problems.append(f"{where}: robustness has values that are not numbers")
    own = s.get("files")
    if not isinstance(own, dict):
        return problems + [f"{where}: files is not an object"]
    for kind, rel in own.items():
        if kind not in FILE_KINDS:
            problems.append(f"{where}: files.{kind} is not a kind of file the bag knows ({', '.join(FILE_KINDS)})")
        elif not isinstance(rel, str) or rel not in files:
            problems.append(f"{where}: files.{kind} is not a file of the manifest")
        elif not rel.startswith(f"bots/{sid}/") or not rel.endswith(FILE_KINDS[kind]):
            problems.append(f"{where}: files.{kind} is not a {FILE_KINDS[kind]} in bots/{sid}/")
    needed = ["spec", "rules", "equity", "trades"] + (["mq5"] if "mt5" in platforms else []) \
        + (["cs"] if "nt8" in platforms else [])
    absent = [k for k in needed if k not in own]
    if absent:
        problems.append(f"{where}: no {', '.join(absent)} file (each bot carries its bot files, rules, equity and "
                        "trades)")
    return problems


def _trades_problems(name: str, data: bytes, cutoff: date) -> list:
    """No trade of a bag is dated at or after the cutoff: every column whose name says time or date."""
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
        columns = [c for c in (reader.fieldnames or []) if "time" in c.lower() or "date" in c.lower()]
        late = 0
        for row in reader:
            for c in columns:
                day = _date(row.get(c) or "")
                if day is not None and day >= cutoff:
                    late += 1
    except (UnicodeDecodeError, csv.Error) as e:
        return [f"{name}: not a CSV table ({e})"]   # one of the problems the refusal lists
    return [f"{name}: {late} dates at or after the cutoff: the buyer's period"] if late else []


def _bag_problems(doc, manifest: dict, files: dict, kept: dict) -> list:
    if not isinstance(doc, dict):
        return [f"{BAG}: not a JSON object"]
    problems = []
    for key in ("name", "title"):
        if not isinstance(doc.get(key), str):
            problems.append(f"{BAG}: {key} is not a text")
    cutoff = _date(manifest.get("cutoff"))
    problems += _period_problems(doc.get("periods"), cutoff, BAG)
    if isinstance(manifest.get("periods"), dict) and doc.get("periods") != manifest["periods"]:
        problems.append(f"{BAG}: its periods are not the manifest's")
    if "cutoff" in doc and _date(doc["cutoff"]) != cutoff:
        problems.append(f"{BAG}: its cutoff is not the manifest's")
    if "asked" in doc and not isinstance(doc["asked"], str):
        problems.append(f"{BAG}: asked is not a text")
    if not isinstance(doc.get("assumptions", []), list) or not all(isinstance(a, str) for a in doc.get("assumptions", [])):
        problems.append(f"{BAG}: assumptions is not a list of texts")
    for key in ("tried", "gate"):
        part = doc.get(key, {})
        if not isinstance(part, dict) or not all(_number(v) for v in part.values()):
            problems.append(f"{BAG}: {key} is not an object of numbers")
    costs = doc.get("costs", {})
    if (not isinstance(costs, dict)
            or not all(isinstance(costs.get(k, {}), dict) for k in ("cfd", "futures"))
            or not all(isinstance(c, dict) and all(_number(v) for v in c.values())
                       for k in ("cfd", "futures") for c in costs.get(k, {}).values())):
        problems.append(f"{BAG}: costs is not {{cfd: {{symbol: {{…}}}}, futures: {{contract: {{…}}}}}} of numbers")
    instruments = doc.get("instruments", {})
    if not isinstance(instruments, dict) or not all(isinstance(v, dict) and isinstance(v.get("name", ""), str)
                                                    for v in instruments.values()):
        problems.append(f"{BAG}: instruments is not {{symbol: {{name, …}}}}")
    strategies = doc.get("strategies")
    if not isinstance(strategies, list):
        return problems + [f"{BAG}: strategies is not a list"]
    if type(manifest.get("rows")) is int and manifest["rows"] != len(strategies):
        problems.append(f"{MANIFEST}: rows is {manifest['rows']}, bag.json has {len(strategies)} bots")
    seen = set()
    for i, s in enumerate(strategies):
        problems += _strategy_problems(s, i, files, cutoff, seen)
    if cutoff is not None:
        for name in sorted(n for n in kept if n.endswith(".csv")):
            problems += _trades_problems(name, kept[name], cutoff)
        for name in sorted(n for n in kept if n.endswith(".png")):
            if not kept[name].startswith(PNG):
                problems.append(f"{name}: not a PNG image")
    return problems


def check_package(package) -> Checked:
    """Checks a bag package before anything is written (Refused with every problem). Returns what was checked."""
    package = Path(package)
    if package.is_symlink() or not package.is_dir():
        raise Refused([f"{package}: not a folder"])
    manifest, manifest_bytes = _read_manifest(package)
    problems = _manifest_problems(manifest)
    files = manifest.get("files") if isinstance(manifest.get("files"), dict) else {}
    # bag.json is parsed from the bytes that were hashed; the trades and images, checked from them too
    trades_and_images = {k for k in files if isinstance(k, str) and k.startswith("bots/")
                         and (k.endswith(".csv") or k.endswith(".png"))}
    found, kept = _file_problems(package, files, {BAG} | trades_and_images)
    problems += found
    unlisted = _unlisted(package, files)
    if unlisted:
        problems.append(f"{len(unlisted)} files in the package are not in the manifest (the seal does not cover "
                        f"them): {listed(sorted(unlisted))}")
    seal = manifest.get("seal")
    if isinstance(seal, str) and files and (not is_sha256(seal) or seal.lower() != seal_of(files)):
        problems.append(f"{MANIFEST}: the seal is not the sha256 of its file list (a file or the list changed after "
                        "sealing)")
    doc = None
    if BAG not in files:
        problems.append(f"{BAG}: not in the manifest")
    elif BAG in kept:
        try:
            doc = json.loads(kept[BAG].decode("utf-8"))
        except ValueError as e:
            problems.append(f"{BAG}: not valid JSON ({e})")   # one of the problems the refusal lists
    if doc is not None:
        problems += _bag_problems(doc, manifest, files, kept)
    if problems:
        raise Refused(problems)
    return Checked(manifest=manifest, manifest_bytes=manifest_bytes, bag=doc, files=dict(files))


# ── 2. publishing ────────────────────────────────────────────────────────────

def read_pointer(bag_dir: Path) -> Optional[dict]:
    """current.json: which release the pages show ({"release", "seal", "published"}), or None if none was
    published yet (or it is unreadable: the pages say there is no bag)."""
    path = Path(bag_dir) / POINTER
    try:
        pointer = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None   # without a line: no bag published yet, the pages say so (and the start-up line)
    except (OSError, ValueError) as e:
        log.error("Bag pointer unreadable: no bag shown | file=%s | %s: %s", POINTER, type(e).__name__, e)
        return None
    release = pointer.get("release") if isinstance(pointer, dict) else None
    if not isinstance(release, str) or not SAFE_PART.match(release) or release.startswith("."):
        log.error("Bag pointer names no release folder: no bag shown | file=%s", POINTER)
        return None
    return pointer


def _write_atomic(path: Path, data: bytes) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{secrets.token_hex(4)}.tmp")
    try:
        tmp.write_bytes(data)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def publish(package, bag_dir, prune: bool = False, now: Optional[datetime] = None) -> dict:
    """Checks ``package`` and publishes it as the bag of ``bag_dir`` (Refused if it does not check, without having
    written anything the pages read). Returns the summary."""
    package, bag_dir = Path(package), Path(bag_dir)
    log.info("Bag import starts | prune=%s", "yes" if prune else "no")
    try:
        checked = check_package(package)
    except Refused as e:
        # the command logs the refusal once (bag_cli.py); here it only adds that nothing changed
        raise Refused(e.problems + [NOTHING]) from e
    manifest, seal = checked.manifest, checked.manifest["seal"].lower()
    log.info("Bag package checked | bots=%s files=%s seal=%s", manifest["rows"], len(checked.files), seal[:12])
    releases = bag_dir / RELEASES
    releases.mkdir(parents=True, exist_ok=True)
    before = read_pointer(bag_dir)
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    final = releases / f"{seal[:16]}-{stamp}-{secrets.token_hex(3)}"
    staging = releases / f".staging-{final.name}"
    written = 0
    try:
        size = 0
        for rel, digest in sorted(checked.files.items()):
            data = (package / rel).read_bytes()
            if sha256_of(data) != digest.lower():
                raise Refused([f"{rel}: changed in the package during the import"])
            dest = staging.joinpath(*rel.split("/"))
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            size += len(data)
        # the manifest as it was checked, byte for byte: its sha256 is what the buyer may have written down
        (staging / MANIFEST).write_bytes(checked.manifest_bytes)
        os.replace(staging, final)
        pointer = {"release": final.name, "seal": seal, "published": stamp}
        _write_atomic(bag_dir / POINTER, json.dumps(pointer, indent=1).encode("utf-8"))
        written = 1
    except Exception as e:
        expected = isinstance(e, Refused)
        if not expected:
            # the unexpected, with its traceback: the command only shows its type and message
            log.exception("Bag import failed: the bag shown is unchanged | seal=%s", seal[:12])
        shutil.rmtree(staging, ignore_errors=True)
        if not written:
            shutil.rmtree(final, ignore_errors=True)
        problems = e.problems if expected else [f"{type(e).__name__}: {e}"]
        raise Refused(problems + [NOTHING]) from e
    pruned = prune_releases(bag_dir, keep=final.name) if prune else 0
    previous = (before or {}).get("seal")
    log.info("Bag published | release=%s bots=%s files=%s seal=%s replaced=%s pruned=%s", final.name, manifest["rows"],
             len(checked.files), seal[:12], (previous or "none")[:12], pruned)
    generator = manifest.get("generator") or {}
    return {"bots": manifest["rows"], "files": len(checked.files), "bytes": size, "seal": seal,
            "created": manifest["created"], "cutoff": manifest["cutoff"],
            "commit": str(generator.get("commit") or ""), "release": final.name,
            "previous": previous, "same": previous == seal, "pruned": pruned}


def prune_releases(bag_dir: Path, keep: str) -> int:
    """Deletes every release folder but ``keep`` (and staging folders an interrupted import left). Returns how
    many."""
    gone = 0
    for folder in sorted((Path(bag_dir) / RELEASES).iterdir()):
        if folder.name == keep or not folder.is_dir() or folder.is_symlink():
            continue
        shutil.rmtree(folder)
        gone += 1
    if gone:
        log.info("Old bag releases deleted | releases=%s", gone)
    return gone
