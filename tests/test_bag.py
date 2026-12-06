# -*- coding: utf-8 -*-
"""Bag mode (EDGEFOLIO_BAG_DIR): one buyer's private bag of bots on its own instance. The import checks every sha256,
the seal and every path before writing anything and publishes in one step into a private folder; the pages need a
session and a company with the tool (tool.bag.json, the core's door), there is no sign-up, and every file leaves only
as it was sealed. With the setting off, the shop is the shop. The bag is synthetic (tests/bagpkg.py)."""
import hashlib
import io
import json
import os
import zipfile
from pathlib import Path

import pytest

from zlecitool_core import install, load_ficha, testing

from edgefolio import bag, bag_import
from edgefolio.bag_routes import EXTENSION
from edgefolio.settings import BAG_FICHA, ROOT, STATIC, bag_dir, bag_dir_setting
from tests.bagpkg import BOTS, CUTOFF, TITLE, make_bag, manifest_of, reseal, sha256, write_manifest

NT8_BOT, CFD_BOT = "US500_1Hour_rf02", "EURUSD_15Min_rf01"
PAGES = ["/bots/" + NT8_BOT, f"/bots/{NT8_BOT}/files/mq5", f"/bots/{NT8_BOT}/equity.png", f"/bots/{NT8_BOT}/zip",
         "/seal", "/seal/manifest.json", "/seal/report.md", "/seal/package.zip"]


def folder_of(app) -> Path:
    return app.extensions[EXTENSION]


def refused(package, target) -> str:
    with pytest.raises(bag_import.Refused) as e:
        bag_import.publish(package, target)
    return "\n".join(e.value.problems)


def nothing_published(target: Path) -> bool:
    return not (target / bag_import.POINTER).exists() and not [
        p for p in (target / bag_import.RELEASES).glob("*") if p.is_dir()] if target.exists() else True


# ── the import: everything checked before anything is written ──────────────

def test_a_good_package_is_published_in_the_private_folder_and_read(tmp_path, bag_package):
    target = tmp_path / "private"
    done = bag_import.publish(bag_package, target)
    manifest = manifest_of(bag_package)
    assert done["bots"] == 3 and done["files"] == len(manifest["files"]) and done["seal"] == manifest["seal"]
    assert done["previous"] is None and done["cutoff"] == CUTOFF
    pointer = json.loads((target / "current.json").read_text(encoding="utf-8"))
    release = target / "releases" / pointer["release"]
    assert pointer["seal"] == manifest["seal"] and (release / "manifest.json").read_bytes() == \
        (bag_package / "manifest.json").read_bytes()
    for rel, digest in manifest["files"].items():
        assert sha256(release.joinpath(*rel.split("/")).read_bytes()) == digest
    published = bag.load(target)
    assert [b.id for b in published.bots] == [b[0] for b in BOTS] and published.seal == manifest["seal"]
    assert published.recomputed_seal() == manifest["seal"]


def test_a_file_changed_after_sealing_is_refused_and_nothing_is_written(tmp_path, bag_package):
    (bag_package / "bots" / NT8_BOT / f"{NT8_BOT}.mq5").write_bytes(b"// changed after the seal\n")
    problems = refused(bag_package, tmp_path / "private")
    assert f"bots/{NT8_BOT}/{NT8_BOT}.mq5" in problems and "sha256" in problems
    assert nothing_published(tmp_path / "private")


def test_a_seal_that_is_not_the_seal_of_the_list_is_refused(tmp_path, bag_package):
    m = manifest_of(bag_package)
    write_manifest(bag_package, m["files"], m["rows"], seal="0" * 64)
    assert "the seal is not the sha256 of its file list" in refused(bag_package, tmp_path / "private")
    assert nothing_published(tmp_path / "private")


def test_a_list_changed_after_sealing_is_refused(tmp_path, bag_package):
    """A file replaced and its line updated, but not the seal: the seal is what the buyer kept."""
    rules = bag_package / "bots" / NT8_BOT / "rules.md"
    rules.write_bytes(b"# other rules\n")
    m = manifest_of(bag_package)
    files = {**m["files"], f"bots/{NT8_BOT}/rules.md": sha256(rules.read_bytes())}
    write_manifest(bag_package, files, m["rows"], seal=m["seal"])
    problems = refused(bag_package, tmp_path / "private")
    assert "seal" in problems and "sha256" not in problems.split("seal")[0]


@pytest.mark.parametrize("key", ["../outside.txt", "/etc/passwd", "bots\\x.txt", "C:/outside.txt", "bots/../../x.txt",
                                 "bots/.hidden", "bots//x.txt", "./bag.json"])
def test_paths_that_escape_the_package_are_refused(tmp_path, bag_package, key):
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"not the package's")
    m = manifest_of(bag_package)
    files = {**m["files"], key: sha256(outside.read_bytes())}
    write_manifest(bag_package, files, m["rows"])   # sealed with the bad key: the seal is right, the path is not
    problems = refused(bag_package, tmp_path / "private")
    assert repr(key) in problems and ("escapes" in problems or "not a plain path" in problems)
    assert nothing_published(tmp_path / "private")


def test_a_symlink_in_the_package_is_refused(tmp_path, bag_package):
    outside = tmp_path / "secret.txt"
    outside.write_bytes(b"outside the package")
    link = bag_package / "bots" / "link.txt"
    try:
        os.symlink(outside, link)
    except (OSError, NotImplementedError):
        pytest.skip("this system does not let the tests make symlinks")
    m = manifest_of(bag_package)
    write_manifest(bag_package, {**m["files"], "bots/link.txt": sha256(outside.read_bytes())}, m["rows"])
    assert "not regular files of the package" in refused(bag_package, tmp_path / "private")


def test_a_file_the_manifest_does_not_list_is_refused(tmp_path, bag_package):
    (bag_package / "bots" / NT8_BOT / "extra.txt").write_bytes(b"not sealed")
    problems = refused(bag_package, tmp_path / "private")
    assert "not in the manifest" in problems and f"bots/{NT8_BOT}/extra.txt" in problems


def test_another_kind_or_contract_is_refused(tmp_path, bag_package):
    m = manifest_of(bag_package)
    write_manifest(bag_package, m["files"], m["rows"], kind="catalogue")
    assert "kind is 'catalogue'" in refused(bag_package, tmp_path / "private")
    write_manifest(bag_package, m["files"], m["rows"], contract=2)
    assert "bag of contract 2" in refused(bag_package, tmp_path / "private")
    (bag_package / "manifest.json").unlink()
    assert "no manifest.json" in refused(bag_package, tmp_path / "private")


def _late_trade(doc):
    doc["strategies"][0]["metrics"]["mt5"]["by_year"]["2024"] = 5.0


def _late_test(doc):
    doc["periods"]["test"][1] = "2024-03-01"
    doc["periods"]["buyer"][0] = "2024-03-01"


@pytest.mark.parametrize("change, says", [
    (_late_trade, "by_year has a year at or after the cutoff"),
    (_late_test, "periods.test ends after the cutoff"),
])
def test_nothing_from_the_buyers_period_gets_in(tmp_path, change, says):
    package = make_bag(tmp_path / "package", change_doc=change)
    assert says in refused(package, tmp_path / "private")


def test_a_trade_dated_at_the_cutoff_is_refused(tmp_path, bag_package):
    from tests.bagpkg import trades
    (bag_package / "bots" / CFD_BOT / "trades.csv").write_text(trades(last="2024-01-02 10:00"), encoding="utf-8")
    reseal(bag_package)
    assert f"bots/{CFD_BOT}/trades.csv: 1 dates at or after the cutoff" in refused(bag_package, tmp_path / "private")


def _no_mq5(doc):
    del doc["strategies"][0]["files"]["mq5"]


def _someone_elses_file(doc):
    doc["strategies"][0]["files"]["rules"] = f"bots/{NT8_BOT}/rules.md"


def _bad_id(doc):
    doc["strategies"][0]["id"] = "../up"


def _nt8_without_contracts(doc):
    doc["strategies"][1]["contracts"] = []


@pytest.mark.parametrize("change, says", [
    (_no_mq5, "no mq5 file"),
    (_someone_elses_file, f"files.rules is not a .md in bots/{CFD_BOT}/"),
    (_bad_id, "is not a plain name"),
    (_nt8_without_contracts, "NinjaTrader bots name their contracts"),
])
def test_bag_json_must_be_what_the_pages_read(tmp_path, change, says):
    package = make_bag(tmp_path / "package", change_doc=change)
    assert says in refused(package, tmp_path / "private")


def test_publishing_again_swaps_in_one_step_and_prune_keeps_only_the_new(tmp_path, bag_package):
    target = tmp_path / "private"
    first = bag_import.publish(bag_package, target)
    second_package = make_bag(tmp_path / "second", change_doc=lambda d: d.update(title="Second synthetic bag"))
    second = bag_import.publish(second_package, target)
    assert second["previous"] == first["seal"] and not second["same"]
    assert bag.load(target).doc["title"] == "Second synthetic bag"
    assert len([p for p in (target / "releases").iterdir()]) == 2          # the old one stays until --prune
    third = bag_import.publish(second_package, target, prune=True)
    assert third["same"] and third["pruned"] == 2
    assert [p.name for p in (target / "releases").iterdir()] == [third["release"]]


def test_a_failed_import_leaves_the_bag_shown_as_it_was(tmp_path, bag_package):
    target = tmp_path / "private"
    bag_import.publish(bag_package, target)
    before = (target / "current.json").read_bytes()
    broken = make_bag(tmp_path / "broken")
    (broken / "bag.json").write_bytes(b"{}")
    refused(broken, target)
    assert (target / "current.json").read_bytes() == before and bag.load(target).doc["title"] == TITLE
    assert not [p for p in (target / "releases").iterdir() if p.name.startswith(".staging")]


# ── who sees it: nobody without a session, nobody outside the company ───────

def test_nothing_of_the_bag_is_visible_without_signing_in(published):
    anonymous = published.test_client()
    landing = anonymous.get("/")
    page = landing.get_data(as_text=True)
    assert landing.status_code == 200 and TITLE not in page and NT8_BOT not in page and "contacto" in page
    for path in PAGES:
        r = anonymous.get(path)
        assert r.status_code == 302 and r.headers["Location"].startswith("/login"), path
        assert anonymous.get(path, headers={"Accept": "application/json"}).json == {"error": "errLoginRequired"}, path


def test_there_is_no_sign_up_in_bag_mode(published):
    """tool.bag.json is a business tool: the core closes /register («el acceso es por invitación»)."""
    client = published.test_client()
    assert client.get("/register").status_code == 403
    assert client.get("/register", headers={"Accept": "application/json"}).json["error"] == "errInviteOnly"


def test_an_account_outside_the_company_does_not_get_in(published):
    stranger = testing.signed_in_client(published, org=False)
    for path in ["/"] + PAGES:
        r = stranger.get(path, headers={"Accept": "application/json"})
        assert r.status_code == 403 and r.json["error"] == "errNoAccess", path


def test_the_shops_routes_are_not_there(member):
    for path in ("/api/config", "/api/strategies", "/mine", "/thanks", "/api/me"):
        assert member.get(path, headers={"Accept": "application/json"}).status_code == 404, path


# ── the pages ────────────────────────────────────────────────────────────────

def test_the_home_shows_the_periods_the_honest_numbers_and_the_bots(member):
    page = member.get("/?lang=es").get_data(as_text=True)
    assert TITLE in page and "2024-01-01 → …" in page and "no usado: es tuyo para medir" in page
    assert "Nada desde el 2024-01-01 se usó para minar" in page
    assert "Los números honestos" in page and ">240<" in page and "42 %" in page and "0,97" in page
    assert "4 de 20 superan al 90 % de sus copias" in page and "unas 2,0" in page
    assert page.index("EURUSD_15Min_rf01") < page.index("US500_15Min_rf03") < page.index("US500_1Hour_rf02")
    english = member.get("/?lang=en").get_data(as_text=True)
    assert "The honest numbers" in english and "0.97" in english and "−1,530 USD" in english


@pytest.mark.parametrize("query, shown", [
    ("", {"EURUSD_15Min_rf01", "US500_15Min_rf03", "US500_1Hour_rf02"}),
    ("?platform=nt8", {"US500_15Min_rf03", "US500_1Hour_rf02"}),
    ("?platform=mt5&direction=long", {"EURUSD_15Min_rf01", "US500_15Min_rf03"}),
    ("?direction=short", {"US500_1Hour_rf02"}),
    ("?platform=nt8&direction=short", {"US500_1Hour_rf02"}),
    ("?platform=pine&direction=sideways", {"EURUSD_15Min_rf01", "US500_15Min_rf03", "US500_1Hour_rf02"}),
])
def test_the_bots_filter_by_platform_and_direction(member, query, shown):
    page = member.get("/" + query).get_data(as_text=True)
    assert {b[0] for b in BOTS if f'href="/bots/{b[0]}"' in page} == shown


def test_a_bot_page_has_its_rules_numbers_years_robustness_equity_and_files(member):
    page = member.get(f"/bots/{NT8_BOT}?lang=es").get_data(as_text=True)
    assert "Entry: when flat and op &gt;= 0.31" in page                              # its rules.md, escaped
    assert "MetaTrader 5 · US500" in page and "NinjaTrader 8 · ES" in page and "NinjaTrader 8 · MES" in page
    assert page.count('data-i18n="bagInSample"') == 3                              # 2019, 2020 and 2021
    assert "+1.200 USD" in page and "−80 USD" in page
    assert "Suerte" in page and "4 %" in page and "USTEC" in page and "1,21" in page
    assert f'src="/bots/{NT8_BOT}/equity.png"' in page
    for kind in ("mq5", "cs", "py", "spec", "rules", "trades", "equity"):
        assert f'href="/bots/{NT8_BOT}/files/{kind}"' in page, kind
    # the bot itself: one card per platform with its official logo, the files to download, the trademark notice
    assert "Descarga el bot para tu plataforma:" in page and page.count('class="ef-format"') == 3
    for logo in ("metatrader5.svg", "ninjatrader.png", "python.png"):
        assert f'src="/static/img/platforms/{logo}"' in page, logo
    assert "compílalo en MetaEditor" in page and "Strategies y compílala (F5)" in page
    assert "MetaTrader es una marca registrada de MetaQuotes Ltd." in page
    assert page.count('class="ef-beta"') == 1                                      # the .mq5 card only
    cfd = member.get(f"/bots/{CFD_BOT}").get_data(as_text=True)
    assert f'href="/bots/{CFD_BOT}/files/cs"' not in cfd and "NinjaTrader 8 ·" not in cfd
    assert cfd.count('class="ef-format"') == 2 and "ninjatrader.png" not in cfd
    assert member.get("/bots/NOPE").status_code == 404


def test_downloads_are_the_sealed_files_through_the_session(member, bag_package):
    for kind, rel in json.loads((bag_package / "bag.json").read_text(encoding="utf-8"))["strategies"][1]["files"].items():
        r = member.get(f"/bots/{NT8_BOT}/files/{kind}")
        assert r.status_code == 200 and r.data == bag_package.joinpath(*rel.split("/")).read_bytes(), kind
        assert r.headers["Content-Disposition"].startswith("attachment;") and "no-store" in r.headers["Cache-Control"]
    image = member.get(f"/bots/{NT8_BOT}/equity.png")
    assert image.mimetype == "image/png" and image.headers["Content-Disposition"].startswith("inline;")
    assert member.get(f"/bots/{NT8_BOT}/files/exe").status_code == 404
    assert member.get(f"/bots/{CFD_BOT}/files/cs").status_code == 404


def test_the_bot_zip_carries_its_files_and_their_sha256(member, bag_package):
    r = member.get(f"/bots/{NT8_BOT}/zip")
    assert r.headers["Content-Disposition"] == f'attachment; filename="{NT8_BOT}.zip"'
    with zipfile.ZipFile(io.BytesIO(r.data)) as z:
        names = set(z.namelist())
        assert {f"{NT8_BOT}/{n}" for n in (f"{NT8_BOT}.mq5", f"{NT8_BOT}.cs", f"{NT8_BOT}.py", "spec.json", "rules.md", "equity.png",
                                            "trades.csv", "SHA256SUMS", "SEAL.txt")} == names
        for line in z.read(f"{NT8_BOT}/SHA256SUMS").decode().splitlines():
            digest, name = line.split("  ")
            assert hashlib.sha256(z.read(f"{NT8_BOT}/{name}")).hexdigest() == digest
        assert manifest_of(bag_package)["seal"] in z.read(f"{NT8_BOT}/SEAL.txt").decode()


def test_the_seal_page_and_the_sealed_package(member, bag_package):
    seal = manifest_of(bag_package)["seal"]
    page = member.get("/seal?lang=es").get_data(as_text=True)
    assert seal in page and "sha256sum -c edgefolio-bag-" in page and "sort_keys=True" in page
    assert "2026-12-05T10:00:00+00:00" in page and "Leci37/tuisku_strategy_generator" in page
    assert member.get("/seal/manifest.json").data == (bag_package / "manifest.json").read_bytes()
    assert member.get("/seal/report.md").data == (bag_package / "REPORT.md").read_bytes()
    r = member.get("/seal/package.zip")
    top = f"edgefolio-bag-{seal[:12]}"
    with zipfile.ZipFile(io.BytesIO(r.data)) as z:
        manifest = json.loads(z.read(f"{top}/manifest.json"))
        assert hashlib.sha256(json.dumps(manifest["files"], sort_keys=True, separators=(",", ":")).encode()
                              ).hexdigest() == seal
        sums = z.read(f"{top}.sha256").decode().splitlines()
        assert len(sums) == len(manifest["files"])
        for line in sums:
            digest, name = line.split("  ")
            assert hashlib.sha256(z.read(name)).hexdigest() == digest


def test_a_file_changed_on_the_server_after_the_import_is_not_handed_over(member, published):
    pointer = json.loads((folder_of(published) / "current.json").read_text(encoding="utf-8"))
    release = folder_of(published) / "releases" / pointer["release"]
    (release / "bots" / NT8_BOT / f"{NT8_BOT}.mq5").write_bytes(b"// swapped on the server\n")
    published.testing = False             # the core's 500 page, not the exception
    r = member.get(f"/bots/{NT8_BOT}/files/mq5")
    assert r.status_code == 500 and b"swapped" not in r.data
    assert member.get(f"/bots/{NT8_BOT}/zip").status_code == 500
    assert member.get(f"/bots/{NT8_BOT}/files/cs").status_code == 200   # the others are still the sealed ones


def test_without_a_bag_the_pages_say_so(bag_app):
    client = testing.signed_in_client(bag_app)
    for path in ("/?lang=en", "/seal?lang=en"):
        r = client.get(path)
        assert r.status_code == 200 and "No bag yet" in r.get_data(as_text=True), path
    for path in ("/bots/" + NT8_BOT, "/seal/manifest.json", "/seal/package.zip"):
        assert client.get(path).status_code == 404, path


def test_a_new_import_is_shown_without_restarting(member, published, tmp_path):
    second = make_bag(tmp_path / "second", change_doc=lambda d: d.update(title="Republished synthetic bag"))
    bag_import.publish(second, folder_of(published))
    assert "Republished synthetic bag" in member.get("/").get_data(as_text=True)


def test_the_bag_instance_meets_the_core_contract(published):
    """The core's contract, as a business tool: the door, no sign-up, its brand, no ads or cookie notice, a landing
    that asks for a demo. The shop's tables are there (empty in bag mode), so «Your data» is checked as in the shop."""
    from tests.test_privacy import sample
    testing.check_tool(published, privacy_sample=sample)


# ── the command ──────────────────────────────────────────────────────────────

def test_the_command_publishes_and_says_the_seal(bag_app, bag_package):
    result = bag_app.test_cli_runner().invoke(args=["edgefolio", "bag-import", str(bag_package)])
    assert result.exit_code == 0, result.output
    assert manifest_of(bag_package)["seal"] in result.output and "3 bots" in result.output
    assert bag.load(folder_of(bag_app)).doc["title"] == TITLE


def test_the_command_refuses_with_every_problem(bag_app, bag_package):
    (bag_package / "REPORT.md").write_text("changed", encoding="utf-8")
    (bag_package / "stray.txt").write_text("unlisted", encoding="utf-8")
    result = bag_app.test_cli_runner().invoke(args=["edgefolio", "bag-import", str(bag_package)])
    assert result.exit_code == 1 and "not imported" in result.output
    assert "REPORT.md" in result.output and "stray.txt" in result.output and "nothing was published" in result.output
    assert bag.load(folder_of(bag_app)) is None


# ── bag mode off: the shop, unchanged ────────────────────────────────────────

def test_without_the_setting_the_instance_is_the_shop(app, monkeypatch):
    from zlecitool_core import current_tool
    monkeypatch.delenv("EDGEFOLIO_BAG_DIR", raising=False)
    with app.app_context():
        ficha = current_tool().ficha
    assert not ficha.is_business and tuple(ficha.wordmark) == ("Edge", "folio") and ficha.source.name == "tool.json"
    assert "edgefolio" in app.blueprints and "edgefolio_bag" not in app.blueprints
    assert "edgefolio" in app.extensions and EXTENSION not in app.extensions
    assert {t.name for t in ficha.schedule} == {"fx_update", "send_alerts", "purge"}
    help_text = app.test_cli_runner().invoke(args=["edgefolio", "--help"]).output
    assert "import" in help_text and "bag-import" not in help_text
    anonymous = app.test_client()
    assert anonymous.get("/seal").status_code == 404 and anonymous.get("/api/config").status_code == 200


def test_in_bag_mode_only_the_bag(bag_app):
    from zlecitool_core import current_tool
    with bag_app.app_context():
        ficha = current_tool().ficha
    assert ficha.is_business and ficha.door == "members" and not ficha.ads and ficha.schedule == ()
    assert ficha.slug == "edgefolio" and ficha.brand.name == "Edgefolio"
    assert "edgefolio_bag" in bag_app.blueprints and "edgefolio" not in bag_app.blueprints
    help_text = bag_app.test_cli_runner().invoke(args=["edgefolio", "--help"]).output
    assert "bag-import" in help_text and "restore-scripts" not in help_text


def test_the_bag_ficha_is_invite_only_and_the_shops_stays_public():
    shop, bag_ficha = load_ficha(ROOT), load_ficha(BAG_FICHA)
    assert not shop.is_business and bag_ficha.is_business and bag_ficha.slug == shop.slug
    assert bag_ficha.open_door is False and not bag_ficha.prices and bag_ficha.min_age == 0


# ── the setting ──────────────────────────────────────────────────────────────

def test_the_bag_folder_is_private(tmp_path):
    assert bag_dir(tmp_path, "bag") == (tmp_path / "bag").resolve()
    assert bag_dir(tmp_path, str(tmp_path / "elsewhere")) == (tmp_path / "elsewhere").resolve()
    with pytest.raises(ValueError, match="static/"):
        bag_dir(tmp_path, str(STATIC / "bag"))


def test_an_instance_with_its_bag_in_static_does_not_start(tmp_path, monkeypatch):
    monkeypatch.setenv("EDGEFOLIO_BAG_DIR", str(STATIC / "bag"))
    with testing.isolated(tmp_path / "zt"):
        from app import create_app
        with pytest.raises(ValueError, match="static/"):
            create_app()


def test_an_instance_sharing_its_cookie_with_the_family_does_not_start(tmp_path, monkeypatch):
    monkeypatch.setenv("EDGEFOLIO_BAG_DIR", str(tmp_path / "bag"))
    with testing.isolated(tmp_path / "zt"):
        monkeypatch.setenv("ZLECITOOL_COOKIE_DOMAIN", ".tuisku.ai")   # isolated() clears it: set inside
        from app import create_app
        with pytest.raises(RuntimeError, match="ZLECITOOL_COOKIE_DOMAIN"):
            create_app()


def test_the_setting_comes_from_the_environment_or_the_install_file(tmp_path, monkeypatch):
    assert bag_dir_setting({"EDGEFOLIO_BAG_DIR": " bag "}) == "bag" and bag_dir_setting({}) == ""
    monkeypatch.delenv("EDGEFOLIO_BAG_DIR", raising=False)
    monkeypatch.setattr(install, "current", lambda: None)
    assert bag_dir_setting() == ""
    path = tmp_path / "instalacion.json"
    path.write_text(json.dumps({"version": 1, "name": "bag-test", "mode": "saas",
                                "paths": {"tools": "/srv/t", "data": "/var/lib/t", "logs": "/var/log/t"},
                                "tools": {"edgefolio": {"port": 5197, "env": {"EDGEFOLIO_BAG_DIR": "bag"}}}}),
                    encoding="utf-8")
    monkeypatch.setattr(install, "current", lambda: install.load(path))
    assert bag_dir_setting() == "bag"            # what the core applies only inside init_tool, read before it
    monkeypatch.setenv("EDGEFOLIO_BAG_DIR", "/elsewhere")
    assert bag_dir_setting() == "/elsewhere"     # the process environment wins, as in the core


def test_numbers_in_the_readers_language():
    assert bag.number(1234.5, "es") == "1.234,50" and bag.number(1234.5, "en") == "1,234.50"
    assert bag.number(-0.004, "en") == "0.00" and bag.number(None) == "–" and bag.number(float("nan")) == "–"
    assert bag.number(12, "es", 0, sign=True, suffix=" USD") == "+12 USD" and bag.number(-3, "de", 0) == "−3"
