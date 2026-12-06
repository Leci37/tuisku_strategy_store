# -*- coding: utf-8 -*-
"""A small SYNTHETIC bag package, made in the test, as the generator's bag/package.py writes one: manifest.json (with
every file's sha256 and the seal), bag.json, REPORT.md and bots/<id>/. Every name, number and bot here is invented
(the repo is public: never a real bot, a real bag or a buyer's name)."""
import copy
import hashlib
import io
import json
from pathlib import Path

PERIODS = {"warm_up": ["2018-07-01", "2019-01-01"], "train": ["2019-01-01", "2022-01-01"],
           "validation": ["2022-01-01", "2023-01-01"], "test": ["2023-01-01", "2024-01-01"],
           "buyer": ["2024-01-01", None]}
CUTOFF = "2024-01-01"
TITLE = "Synthetic test bag"


def metrics(net: float, pf: float, trades: int = 40) -> dict:
    return {"Net Profit": net, "Net Profit_per": net / 100, "Total Closed Trades": trades, "Percent Profitable": 52.5,
            "Profit Factor": pf, "Max Drawdown": 310.0, "Max Drawdown_per": 3.1, "Avg Trade": net / trades,
            "Avg Trade_per": 0.04, "Avg # Bars in Trades": 7.5}


# (id, symbol, timeframe, direction, futures contracts)
BOTS = [("EURUSD_15Min_rf01", "EURUSD", "15Min", "long", []),
        ("US500_1Hour_rf02", "US500", "1Hour", "short", ["ES", "MES"]),
        ("US500_15Min_rf03", "US500", "15Min", "long", ["MES"])]


def png() -> bytes:
    from PIL import Image
    out = io.BytesIO()
    Image.new("RGB", (8, 4), (31, 111, 235)).save(out, format="PNG")
    return out.getvalue()


def trades(last: str = "2023-12-28 15:00") -> str:
    return ("period,entry_time,exit_time,side,pnl\n"
            "train,2019-03-04 10:00,2019-03-04 14:15,long,12.5\n"
            "validation,2022-05-02 09:30,2022-05-02 11:00,long,-4.0\n"
            f"test,2023-12-27 10:00,{last},long,8.25\n")


def strategy(bot_id, symbol, timeframe, direction, contracts) -> dict:
    platforms = ["mt5"] + (["nt8"] if contracts else [])
    files = {"mq5": f"bots/{bot_id}/{bot_id}.mq5", "py": f"bots/{bot_id}/{bot_id}.py", "spec": f"bots/{bot_id}/spec.json",
             "rules": f"bots/{bot_id}/rules.md", "equity": f"bots/{bot_id}/equity.png",
             "trades": f"bots/{bot_id}/trades.csv"}
    if contracts:
        files["cs"] = f"bots/{bot_id}/{bot_id}.cs"
    return {"id": bot_id, "symbol": symbol, "timeframe": timeframe, "family": "RSI",
            "indicators": ["RSI_14", "ATR_14"], "direction": direction, "platforms": platforms,
            "contracts": contracts, "entry_threshold": 0.31, "exit_threshold": -0.12, "stop_loss_pct": 1.2,
            "take_profit_pct": [0.6, 1.1, 2.4],
            "metrics": {"mt5": {"validation": metrics(820.0, 1.42), "test": metrics(-150.0 if direction == "short"
                                                                                     else 410.0, 1.18),
                                "by_year": {"2019": 1200.0, "2020": 300.5, "2021": -80.0, "2022": 820.0,
                                            "2023": 410.0}},
                        "nt8": {c: {"validation": metrics(700.0, 1.33), "test": metrics(250.0, 1.12)}
                                for c in contracts}},
            "robustness": {"luck": 0.04, "mc": {"p5_net": -120.0, "p95_drawdown": 640.0, "p_loss": 0.12},
                           "cost_x2_pf": 1.21, "cost_x3_pf": 1.05, "jitter_profitable": 0.75,
                           "jitter_median_pf": 1.19, "sister": {"USTEC": 1.11, "US30": None} if symbol == "US500"
                           else {}},
            "files": files}


def bot_files(s: dict) -> dict:
    out = {s["files"]["mq5"]: f"// synthetic MetaTrader 5 bot {s['id']}\n".encode(),
           s["files"]["py"]: f"# synthetic Python bot {s['id']}\n".encode(),
           s["files"]["spec"]: json.dumps({"id": s["id"], "synthetic": True}).encode(),
           s["files"]["rules"]: (f"# {s['id']}\n\n- Instrument: {s['symbol']}, {s['timeframe']} bars.\n"
                                 f"- Entry: when flat and op >= 0.31, it buys at the next bar's open.\n"
                                 f"- One position at a time.\n\nSynthetic rules for the tests.\n").encode(),
           s["files"]["equity"]: png(),
           s["files"]["trades"]: trades().encode()}
    if "cs" in s["files"]:
        out[s["files"]["cs"]] = f"// synthetic NinjaTrader 8 bot {s['id']}\n".encode()
    return out


def bag_doc(strategies) -> dict:
    return {"name": "synthetic", "title": TITLE, "asked": "Bots mined only before the cutoff (an invented request).",
            "periods": copy.deepcopy(PERIODS), "cutoff": CUTOFF,
            "assumptions": ["Candles: invented for the tests.", f"Nothing at or after {CUTOFF} was used."],
            "costs": {"cfd": {"EURUSD": {"spread": 0.00012}, "US500": {"spread": 0.5}},
                      "futures": {"ES": {"commission_side": 2.5, "slippage_ticks": 1, "point_value": 50},
                                  "MES": {"commission_side": 0.6, "slippage_ticks": 1, "point_value": 5}}},
            "tried": {"models": 240, "candidates": 60},
            "gate": {"candidates": 60, "traded_in_test": 55, "test_profitable_share": 0.42, "test_median_pf": 0.97,
                     "test_sum_net": -1530.0, "luck_tested": 20, "luck_pass": 4, "luck_expected_by_chance": 2.0,
                     "in_bag": len(strategies)},
            "instruments": {"EURUSD": {"name": "Euro / US Dollar", "mt5": "EURUSD", "futures": []},
                            "US500": {"name": "US 500 index", "mt5": "US500", "futures": ["ES", "MES"]}},
            "strategies": strategies}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def seal_of(files: dict) -> str:
    return sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def write_manifest(folder: Path, files: dict, rows: int, seal: str = None, **changes) -> dict:
    manifest = {"kind": "bag", "contract": 1, "name": "synthetic", "title": TITLE, "created": "2026-12-05T10:00:00+00:00",
                "generator": {"repo": "Leci37/tuisku_strategy_generator", "commit": "0123456789abcdef0123"},
                "periods": copy.deepcopy(PERIODS), "cutoff": CUTOFF, "rows": rows, "files": dict(sorted(files.items())),
                "seal": seal or seal_of(files)}
    manifest.update(changes)
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return manifest


def make_bag(folder: Path, bots=BOTS, change_doc=None, extra=None) -> Path:
    """The package in ``folder``, sealed. ``change_doc(doc)`` edits bag.json before sealing; ``extra`` adds files
    ({relative path: bytes}), listed and sealed like the rest."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    strategies = [strategy(*b) for b in bots]
    contents = {}
    for s in strategies:
        contents.update(bot_files(s))
    doc = bag_doc(strategies)
    if change_doc:
        change_doc(doc)
    contents["bag.json"] = json.dumps(doc, indent=1).encode()
    contents["REPORT.md"] = f"# {TITLE}\n\nSynthetic report.\n".encode()
    contents.update(extra or {})
    for rel, data in contents.items():
        path = folder.joinpath(*rel.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    write_manifest(folder, {rel: sha256(data) for rel, data in contents.items()}, len(strategies))
    return folder


def manifest_of(folder: Path) -> dict:
    return json.loads((Path(folder) / "manifest.json").read_text(encoding="utf-8"))


def reseal(folder: Path, **changes) -> dict:
    """Writes the manifest again from the files as they are now (sha256 and seal), with ``changes``."""
    m = manifest_of(folder)
    files = {rel: sha256(Path(folder).joinpath(*rel.split("/")).read_bytes()) for rel in m["files"]}
    return write_manifest(folder, files, m["rows"], **changes)
