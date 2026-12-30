# -*- coding: utf-8 -*-
"""Every format is compiled and validated before anyone gets it (edgefolio/formats_check.py): the good ones pass, a
damaged one is caught whatever the format, the import refuses it, a download does not hand it over, and the page
says where to ask for help."""
import logging
import re
import shutil
from dataclasses import replace

import pytest

from edgefolio import downloads, formats, formats_check
from tests.pine_sample import full_script
from tests.test_formats import ONE_TREE, TEMPLATE_2026, TWO_TREES
from tests.test_publish import ROWS, factory, package_of, private_file

# The 2026 template selling short, as a collection's strategies do
SHORT = (TEMPLATE_2026.replace("if strategy.position_size > 0", "if strategy.position_size < 0")
         .replace("input.float(0.6, title", "input.float(-0.2, title").replace("input.float(-0.9, title", "input.float(0.5, title")
         .replace("op_operation >= buyThreshold", "op_operation <= buyThreshold")
         .replace("op_operation <= sellThreshold", "op_operation >= sellThreshold")
         .replace("strategy.entry(\"x\", strategy.long", "strategy.entry(\"x\", strategy.short"))
SAMPLES = {"one tree": ONE_TREE, "two trees": TWO_TREES, "2026": TEMPLATE_2026, "short": SHORT, "smallest": full_script("x")}
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")


@pytest.mark.parametrize("name", SAMPLES)
def test_the_formats_of_a_good_script_pass(name):
    assert formats_check.problems(SAMPLES[name]) == {}


@needs_node
def test_node_compiles_and_runs_every_js():
    assert formats_check.node_problems(SAMPLES) == {}


@pytest.mark.parametrize("fmt,writer,damage", [
    ("py", "to_python", lambda t: t.replace("return 0.600000", "return 0.700000")),
    ("py", "to_python", lambda t: t.replace("BUY_AT = 0.55", "BUY_AT = 0.95")),
    ("py", "to_python", lambda t: t.replace("def score(x):", "def score(x)")),
    ("js", "to_javascript", lambda t: t.replace("return 0.600000;", "return 0.700000;")),
    ("js", "to_javascript", lambda t: t.replace("BUY_AT = 0.55", "BUY_AT = 0.95")),
    ("js", "to_javascript", lambda t: t.replace("} else {", "}", 1)),
    ("md", "to_markdown", lambda t: t.replace("(score 0.6)", "(score 0.7)")),
    ("md", "to_markdown", lambda t: t.replace("ema12 ≤ -30.33", "ema12 ≤ -30.32", 1)),
])
def test_a_damaged_format_is_caught(monkeypatch, fmt, writer, damage):
    good = getattr(formats, writer)
    assert damage(good(formats.parse(ONE_TREE), "t")) != good(formats.parse(ONE_TREE), "t")
    monkeypatch.setattr(formats, writer, lambda script, title: damage(good(script, title)))
    assert list(formats_check.problems(ONE_TREE)) == [fmt]


@needs_node
def test_node_catches_a_js_that_does_not_compile_or_decides_otherwise(monkeypatch):
    good = formats.to_javascript
    monkeypatch.setattr(formats, "to_javascript", lambda s, t: good(s, t) + ("\n}" if t == "a" else ""))
    assert "SyntaxError" in formats_check.node_problems({"a": ONE_TREE, "b": ONE_TREE})["a"]
    monkeypatch.setattr(formats, "to_javascript", lambda s, t: good(s, t).replace("s <= CLOSE_AT", "s < CLOSE_AT"))
    # nothing but Node runs signal(): the reader only reads its thresholds
    assert "decides otherwise" in formats_check.node_problems({"a": ONE_TREE.replace("<= -0.9)", "<= -0.95)")})["a"]


def test_a_cut_script_and_one_without_thresholds_fail():
    assert "branches" in formats_check.problems(ONE_TREE.replace("\t\t\tret := -0.950000 // sell\n", ""))["pine"][0]
    assert formats_check.problems('//@version=5\nstrategy("x")\n') == {"pine": ["no decision tree could be read"]}


def test_a_strategy_that_sells_short_says_so_in_every_format():
    script = formats.parse(SHORT)
    assert (script.short, script.buy, script.close, script.exits_always, script.dated) == (True, "-0.2", "0.5", True, True)
    md = formats.to_markdown(script, "t")
    assert "**-0.2 or less: Sell short.**" in md and "**0.5 or more: Cover.**" in md
    assert "It only ever sells short" in md and "never sells short" not in md and "→ Buy" not in md
    assert "a stop loss 2.92 % above the entry price and a take profit 3.91 % below it" in md
    assert "a stop 1.12 % below the entry price (that gain is kept)" in md
    scope = {}
    exec(formats.to_python(script, "t"), scope)
    low = {"ema3": 0, "ema12": 0, "histA_IsUpInt": 0}                   # its leaf gives -0.95
    assert scope["signal"](low) == "sell_short" and scope["signal"]({**low, "ema12": -31}) == "cover"
    assert scope["STAGES"][0] == {"stage": 1, "from_low_pct": None, "stop_pct": 2.92, "take_profit_pct": -3.91}
    assert scope["STAGES"][2] == {"stage": 3, "from_low_pct": -2.31, "stop_pct": -1.12, "take_profit_pct": -3.91}


def test_the_import_refuses_a_script_whose_formats_fail(app, settings, tmp_path):
    d_result, rows = factory(tmp_path)
    bad = d_result / "pine_TW_b" / private_file(ROWS[0])
    bad.write_text('//@version=5\nstrategy("x")\n', encoding="utf-8")
    package = package_of(d_result, rows)
    before = settings.catalogue.read_bytes()
    result = app.test_cli_runner().invoke(args=["edgefolio", "import", str(package), "--scripts", str(bad.parent)])
    assert result.exit_code == 1 and "fails its check" in result.output
    assert re.search(r"AAPL_1Day_1ADX_aaaa1111: \.pine script no decision tree", result.output)
    assert settings.catalogue.read_bytes() == before


def test_check_formats_goes_over_the_scripts_on_the_server(app, settings, caplog):
    run = lambda: app.test_cli_runner().invoke(args=["edgefolio", "check-formats"])  # noqa: E731
    with caplog.at_level(logging.INFO):
        good = run()
    assert good.exit_code == 0 and re.search(r"formats: (\d+) of \1 strategies pass", good.output)
    assert any(r.getMessage().startswith("Formats checked | strategies=") for r in caplog.records)
    next(iter(settings.strategies_dir.glob("*.pine"))).write_text("//@version=5\n", encoding="utf-8")
    bad = run()
    assert bad.exit_code == 1 and "not handed over until they pass" in bad.output


def test_a_zip_whose_formats_fail_is_not_handed_over_nor_spent(client, monkeypatch, caplog):
    from tests.test_mine import AAPL, buy
    receipt = buy(client, [AAPL])
    monkeypatch.setattr(downloads.formats_check, "failing", lambda src: ("js",))
    link = receipt["downloads"][0]
    r = client.get(link["zip"], headers={"Accept": "application/json"})
    assert r.status_code == 409 and r.get_json()["error"] == "errFormatCheck"
    assert any("Formats not delivered" in m.getMessage() and "formats=js" in m.getMessage() for m in caplog.records)
    assert client.get(link["url"]).status_code == 200                    # the .pine still downloads


def test_the_zip_tells_whoever_has_trouble_to_ask_support():
    text = formats.readme("s", "S", "help@example.com")
    assert "compiled and checked against the Pine script" in text and "ask support: help@example.com" in text
