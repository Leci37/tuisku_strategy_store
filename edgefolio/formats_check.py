# -*- coding: utf-8 -*-
"""Every format of a strategy, compiled and validated before anyone gets it (the owner, 2026-12-30).

The Pine script is the product and the reference. From it the shop writes three more files (formats.py), and each
one has to decide what the Pine decides:

    .pine   it is read whole: every tree complete, its thresholds and its exits
    .py     it compiles, and its score() and signal() are the Pine's
    .js     it compiles (with Node, where there is one) and its trees, read back from the file, are the Pine's
    .md     the forest rebuilt from its written rules alone decides as the Pine does

"The Pine's" is exact, the same double, on one bar inside every leaf of every tree and on the bars just across each
threshold of its path. Three places use it: ``edgefolio import`` refuses a package with a script that fails
(release.py), ``edgefolio check-formats`` goes over the scripts already on the server, and a download is checked the
first time it is asked for (downloads.py): a file that fails is not handed over and the buyer is sent to support.

No Flask here: it can be tested alone.
"""
from __future__ import annotations

import functools
import hashlib
import json
import logging
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import formats as F

log = logging.getLogger(__name__)

MIXED_BARS = 60   # bars mixing values at and next to the thresholds, on top of each leaf's own
NODE_TIMEOUT = 120


# ── the Pine: its trees walked as TradingView does ──────────────────────────

def _walk(node, x):
    while isinstance(node, F.Split):
        node = node.le if x[node.feat] <= float(node.raw) else node.gt
    return node.value


def _combined(values: list, how: str) -> float:
    """Added left to right, as Pine, the .py and the .js do (sum() compensates since Python 3.12: another last bit)."""
    total = values[0]
    for v in values[1:]:
        total = total + v
    return total if how == "sum" else total / len(values)


def _signal(script: F.Script, score: float) -> str:
    rules = (("sell_short", script.buy, False), ("cover", script.close, True)) if script.short else \
        (("buy", script.buy, True), ("close", script.close, False), ("arm_exits", script.arm, False))
    for name, at, up in rules:
        if at is not None and (score >= float(at) if up else score <= float(at)):
            return name
    return "none"


def _nodes(root):
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        if isinstance(node, F.Split):
            stack += [node.le, node.gt]


def bars(script: F.Script) -> list:
    """The indicator values the formats are compared on: always the same ones for a script."""
    cuts = {}
    for tree in script.trees:
        for node in _nodes(tree.root):
            if isinstance(node, F.Split):
                cuts.setdefault(node.feat, set()).add(float(node.raw))
    near = {f: [w for v in sorted(vs) for w in (v, math.nextafter(v, math.inf), math.nextafter(v, -math.inf))]
            for f, vs in cuts.items()}
    for f, vs in near.items():
        vs += [min(vs) - 1 - abs(min(vs)), max(vs) + 1 + abs(max(vs))]
    out = []
    for tree in script.trees:
        for k, (path, _) in enumerate(F.leaves(tree.root)):
            x = {f: vs[(k * 7 + i) % len(vs)] for i, (f, vs) in enumerate(near.items())}
            low, high = {}, {}
            for feat, raw, way in path:
                v = float(raw)
                if way == "le":
                    high[feat] = min(v, high.get(feat, math.inf))
                else:
                    low[feat] = max(v, low.get(feat, -math.inf))
            for feat in {**low, **high}:
                # on its upper cut, or just over its lower one: the leaf's own corner
                x[feat] = high[feat] if feat in high else math.nextafter(low[feat], math.inf)
            out.append(x)
            # and that bar on the other side of each cut of its path, one at a time: a cut moved in one rule shows here
            out += [{**x, feat: math.nextafter(v, math.inf)} for feat, v in high.items()]
            out += [{**x, feat: v} for feat, v in low.items()]
            out += [{**x, feat: math.nextafter(v, math.inf)} for feat, v in low.items() if feat in high]
    for k in range(MIXED_BARS if near else 0):
        # a fixed mix: every value of every indicator comes up, each indicator at its own pace
        out.append({f: vs[(k * (2 * i + 1) + i * i) % len(vs)] for i, (f, vs) in enumerate(near.items())})
    return out


# ── each format ─────────────────────────────────────────────────────────────

def _pine_problems(script: F.Script) -> list:
    if not script.trees:
        return ["no decision tree could be read"]
    out = []
    missing = sum(1 for t in script.trees for n in _nodes(t.root) if n is None)
    if missing:
        out.append(f"{missing} branches of its trees are missing")
    if script.buy is None:
        out.append("no buy threshold")
    if script.close is None and script.arm is None:
        out.append("no close threshold nor exits")
    return out


def _python_problems(text: str, script, xs, want) -> list:
    scope = {"__name__": "strategy"}
    try:
        exec(compile(text, "strategy.py", "exec"), scope)   # our own file, just written from the Pine
        bad = sum(1 for x, (score, signal) in zip(xs, want) if scope["score"](x) != score or scope["signal"](x) != signal)
    except Exception as e:  # noqa: BLE001 - whatever it raises, it is not a file to sell
        return [f"does not run: {type(e).__name__}: {e}"]
    return [f"decides otherwise on {bad} of {len(xs)} bars"] if bad else []


_JS_IF = re.compile(r'^if \(x\["(\w+)"\] <= (' + F.NUM[1:-1] + r")\) \{$")
_JS_RETURN = re.compile(r"^return (" + F.NUM[1:-1] + r");$")
_JS_CONST = re.compile(r"^export const (\w+) = (null|" + F.NUM[1:-1] + r");")


def _js_tree(lines):
    line = next(lines).strip()
    leaf = _JS_RETURN.match(line)
    if leaf:
        return F.Leaf(leaf.group(1), "")
    split = _JS_IF.match(line)
    if not split:
        raise ValueError(f"unread line: {line[:60]}")
    le = _js_tree(lines)
    if next(lines).strip() != "} else {":
        raise ValueError("an if without its else")
    gt = _js_tree(lines)
    if next(lines).strip() != "}":
        raise ValueError("an open brace")
    return F.Split(split.group(1), split.group(2), le, gt)


def _javascript_problems(text: str, script, xs, want) -> list:
    """The .js read back with a reader of its own (not the code that wrote it): its trees, how it joins them and its
    thresholds. Whether it compiles is Node's to say (node_problems)."""
    try:
        trees, lines = [], iter(text.splitlines())
        constants, joined = {}, ""
        for line in lines:
            const = _JS_CONST.match(line)
            if const:
                constants[const.group(1)] = None if const.group(2) == "null" else const.group(2)
            elif re.match(r"^export function tree\d+\(x\) \{$", line):
                trees.append(_js_tree(lines))
            elif line.startswith("export function score(x)"):
                joined = next(lines).strip()
        if len(trees) != len(script.trees):
            return [f"has {len(trees)} trees, the Pine {len(script.trees)}"]
        calls = " + ".join(f"tree{t.index}(x)" for t in script.trees)
        if joined not in (f"return {calls};", f"return ({calls}) / {len(trees)};"):
            return ["does not join its trees as the Pine does"]
        short = "SELL_SHORT_AT" in constants
        read = F.Script(name=script.name, short=short, buy=constants.get("SELL_SHORT_AT" if short else "BUY_AT"),
                        close=constants.get("COVER_AT" if short else "CLOSE_AT"), arm=constants.get("ARM_EXITS_AT"),
                        combine="mean" if "/" in joined else "sum")
        bad = 0
        for x, (score, signal) in zip(xs, want):
            mine = _combined([_walk(t, x) for t in trees], read.combine)
            bad += mine != score or _signal(read, mine) != signal
    except (ValueError, KeyError, StopIteration) as e:
        return [f"cannot be read back: {type(e).__name__}: {e}"]
    return [f"decides otherwise on {bad} of {len(xs)} bars"] if bad else []


_MD_RULE = re.compile(r"^\d+\. If (.+) → .+ \(score (" + F.NUM[1:-1] + r")\)$")
_MD_RANGE = re.compile(r"^(" + F.NUM[1:-1] + r") < (\w+) ≤ (" + F.NUM[1:-1] + r")$")
_MD_ONE = re.compile(r"^(\w+) (≤|>|=) (" + F.NUM[1:-1] + r")$")


def _md_rules(text: str) -> list:
    """[(conditions, score), ...] of each tree, only from what the .md says."""
    trees = []
    for line in text.splitlines():
        if line == "## The tree" or line.startswith("## Tree "):
            trees.append([])
        rule = _MD_RULE.match(line)
        if not rule or not trees:
            continue
        conditions = []
        for part in [] if rule.group(1) == "always" else rule.group(1).split(" and "):
            both, one = _MD_RANGE.match(part), _MD_ONE.match(part)
            if both:
                conditions += [(both.group(2), ">", float(both.group(1))), (both.group(2), "≤", float(both.group(3)))]
            elif one:
                conditions.append((one.group(1), one.group(2), float(one.group(3))))
            else:
                raise ValueError(f"unread condition: {part[:60]}")
        trees[-1].append((conditions, float(rule.group(2))))
    return trees


def _markdown_problems(text: str, script, xs, want) -> list:
    # «name = 1» / «= 0» is a yes/no indicator: over or not over its cut
    flags = {n.feat: float(n.raw) for t in script.trees for n in _nodes(t.root)
             if isinstance(n, F.Split) and F.is_flag(n.feat, n.raw)}

    def holds(x, feat, op, v):
        if op == "=":
            return (x[feat] > flags[feat]) == (v == 1)
        return x[feat] <= v if op == "≤" else x[feat] > v

    try:
        trees = _md_rules(text)
        if len(trees) != len(script.trees):
            return [f"has {len(trees)} trees, the Pine {len(script.trees)}"]
        bad = 0
        for x, (score, signal) in zip(xs, want):
            hits = [[s for conditions, s in rules if all(holds(x, *c) for c in conditions)] for rules in trees]
            if any(len(h) != 1 for h in hits):
                bad += 1
                continue
            mine = _combined([h[0] for h in hits], script.combine)
            bad += mine != score or _signal(script, mine) != signal
    except (ValueError, KeyError) as e:
        return [f"cannot be read back: {type(e).__name__}: {e}"]
    return [f"decides otherwise on {bad} of {len(xs)} bars"] if bad else []


# ── a whole script ──────────────────────────────────────────────────────────

def problems(src: str, title: str = "strategy") -> dict:
    """{format: [what is wrong]} of a full Pine script and the files the shop writes from it; {} if all of them are
    good to hand over. Without Node: see ``node_problems``."""
    script = F.parse(src)
    found = {"pine": _pine_problems(script)}
    if not found["pine"]:
        xs = bars(script)
        want = []
        for x in xs:
            score = _combined([_walk(t.root, x) for t in script.trees], script.combine)
            want.append((score, _signal(script, score)))
        for name, write, check in (("py", F.to_python, _python_problems), ("js", F.to_javascript, _javascript_problems),
                                   ("md", F.to_markdown, _markdown_problems)):
            found[name] = check(write(script, title), script, xs, want)
    return {name: said for name, said in found.items() if said}


_NODE = """
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
const out = {};
for (const job of JSON.parse(readFileSync(process.argv[2], 'utf8'))) {
  try {
    const m = await import(pathToFileURL(job.file).href);
    let bad = 0;
    job.xs.forEach((x, i) => { if (m.score(x) !== job.want[i][0] || m.signal(x) !== job.want[i][1]) bad++; });
    if (bad) out[job.name] = `decides otherwise on ${bad} of ${job.xs.length} bars`;
  } catch (e) { out[job.name] = `does not run: ${e.name}: ${e.message}`; }
}
console.log(JSON.stringify(out));
"""


def node_problems(scripts: dict) -> dict | None:
    """{name: what is wrong} of the .js of each {name: Pine script}, compiled and run by Node, all in one go; None
    where there is no Node (a server has none: the import runs on the computer that publishes)."""
    node = shutil.which("node")
    if node is None:
        return None
    with tempfile.TemporaryDirectory() as folder:
        jobs = []
        for k, (name, src) in enumerate(scripts.items()):
            script = F.parse(src)
            file = Path(folder) / f"s{k}.mjs"
            file.write_text(F.to_javascript(script, name), encoding="utf-8")
            xs = bars(script)
            scores = [_combined([_walk(t.root, x) for t in script.trees], script.combine) for x in xs]
            jobs.append({"name": name, "file": str(file), "xs": xs, "want": [[s, _signal(script, s)] for s in scores]})
        listed, runner = Path(folder) / "jobs.json", Path(folder) / "run.mjs"
        listed.write_text(json.dumps(jobs), encoding="utf-8")
        runner.write_text(_NODE, encoding="utf-8")
        done = subprocess.run([node, str(runner), str(listed)], capture_output=True, text=True, encoding="utf-8",
                              timeout=NODE_TIMEOUT)
    if done.returncode:
        raise RuntimeError(f"Node could not check the .js files: {done.stderr[-500:]}")
    return json.loads(done.stdout)


def check_all(scripts) -> dict:
    """What ``import`` and ``check-formats`` say about (id, Pine text or None) pairs: ``checked`` (how many),
    ``without`` (ids with no script here), ``node`` (whether Node ran the .js) and ``bad`` {id: {format: [...]}}."""
    good, bad, without, checked = {}, {}, [], 0
    for name, src in scripts:
        if src is None:
            without.append(name)
            continue
        checked += 1
        said = problems(src, name)
        if said:
            bad[name] = said
        else:
            good[name] = src
    ran = node_problems(good) if good else None
    for name, said in (ran or {}).items():
        bad[name] = {"js": [said]}
    log.info("Formats checked | strategies=%s failed=%s without_script=%s node=%s", checked, len(bad), len(without),
             "yes" if ran is not None else "no")
    return {"checked": checked, "without": without, "node": ran is not None, "bad": bad}


def lines(bad: dict) -> list:
    """The failures as an operator reads them: one line per strategy and format."""
    return [f"{name}: .{kind.replace('pine', 'pine script')} {'; '.join(said)}" for name, found in bad.items()
            for kind, said in found.items()]


@functools.lru_cache(maxsize=512)
def _deliverable(digest: str, src: str) -> tuple:
    return tuple(problems(src))


def failing(src: str) -> tuple:
    """The formats of this script that must not be handed over. Checked once per script and process."""
    return _deliverable(hashlib.sha256(src.encode("utf-8")).hexdigest(), src)
