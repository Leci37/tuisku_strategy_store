# -*- coding: utf-8 -*-
"""A buyer's collection (the catalogue's optional "collection" column, 2026-12-06: a private one): listed
only when asked for (?col=), and then only them; the accounts of COLLECTION_USERS start with it ticked."""
import csv
import logging
from dataclasses import replace

import pytest

from edgefolio.settings import _collection_users
from edgefolio.shop import install
from tests.conftest import ROWS, signed
from tests.pine_sample import full_script

PRIVATE_ROW = {"Price": "48", "ticker": "EURUSD", "interval": "1Hour", "key_techs": "2ST0", "id_model": "5f75f8e2",
          "Name": "Euro / US dollar", "Index": "ICMARKETS", "Release date": "2026-12-06", "collection": "private"}
PRIVATE_ID = "EURUSD_1Hour_2ST0_5f75f8e2"


@pytest.fixture
def with_private(app, settings, paypal):
    with open(settings.catalogue, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(PRIVATE_ROW), delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows([{**r, "collection": ""} for r in ROWS] + [PRIVATE_ROW])
    return lambda **values: install(app, replace(settings, **values), paypal)


def ids(client, query=""):
    r = client.get("/api/strategies?size=100" + query)
    assert r.status_code == 200, r.text
    return {row["id"] for row in r.json["rows"]}, r.json


def test_a_collection_is_listed_only_when_asked_for_and_then_alone(client, with_private):
    with_private()
    shown, body = ids(client)
    assert PRIVATE_ID not in shown and len(shown) == len(ROWS) == body["total"] == body["counts"]["all"]
    alone, body = ids(client, "&col=private")
    assert alone == {PRIVATE_ID} and body["total"] == body["counts"]["all"] == 1
    assert body["rows"][0]["collection"] == "private"
    assert PRIVATE_ID not in ids(client, "&paid=1&sort=hot")[0], "nor in the ticker tape"
    assert client.get("/api/strategies?col=nope").status_code == 400
    # its page still opens by its address, and the page's switch knows the collection
    assert client.get(f"/api/strategies/{PRIVATE_ID}").json["collection"] == "private"
    config = client.get("/api/config").json
    assert config["collections"] == ["private"] and config["strategies"] == len(ROWS)


def test_the_accounts_of_a_collection_start_with_it(app, with_private, caplog):
    holder, other = signed(app), signed(app)
    with_private(collection_users={holder.user_id: "private"})
    with caplog.at_level(logging.DEBUG, logger="edgefolio"):
        assert holder.get("/api/me").json["collection"] == "private"
    assert "Account with a collection of its own" in caplog.text and f"user_id={holder.user_id}" in caplog.text
    assert other.get("/api/me").json["collection"] is None
    assert app.test_client().get("/api/me").json == {"email": None, "collection": None}


def test_the_setting_is_an_id_and_a_name():
    assert _collection_users("42=private, 57=private") == {42: "private", 57: "private"} and _collection_users("") == {}
    for bad in ("private=42", "42", "42=pri vate"):
        with pytest.raises(ValueError):
            _collection_users(bad)


def test_an_hourly_cfd_is_not_an_intraday_stock():
    """The import leaves out intraday stocks (TradingView's free plan shows other stock data); a bag's CFD is not one."""
    import pandas as pd
    from edgefolio.release import publisher
    df = pd.DataFrame([{"interval": "1Hour", "Index": "ICMARKETS"}, {"interval": "1Hour", "Index": "NASDAQ"},
                       {"interval": "1Hour", "Index": "CRYPTO"}, {"interval": "1Day", "Index": "NYSE"}])
    assert list(publisher().intraday_stocks(df)) == [False, True, False, False]


def test_a_collection_is_not_for_sale(client, with_private):
    with_private()
    r = client.post("/api/quote", json={"items": [PRIVATE_ID]})
    assert r.status_code == 400 and r.json["error"] == "errUnknownItems" and r.json["items"] == [PRIVATE_ID]
    assert client.post("/api/orders", json={"items": [PRIVATE_ID]}).status_code == 400


def test_the_collection_is_given_to_its_accounts_and_downloads_without_paying(app, settings, with_private, caplog):
    from edgefolio.catalogue import Strategy
    from decimal import Decimal
    s = Strategy(PRIVATE_ROW["ticker"], PRIVATE_ROW["interval"], PRIVATE_ROW["key_techs"], PRIVATE_ROW["id_model"], Decimal("48"), PRIVATE_ROW)
    (settings.strategies_dir / s.private_file).write_text(full_script("Edgefolio_x"), encoding="utf-8")
    holder, other = signed(app), signed(app)
    with_private(collection_users={holder.user_id: "private"})
    with caplog.at_level(logging.INFO, logger="edgefolio"):
        result = app.test_cli_runner().invoke(args=["edgefolio", "grant", "private"])
    assert result.exit_code == 0 and f"GIFT-private-{holder.user_id}, 1 new" in result.output, result.output
    assert "Collection given" in caplog.text
    again = app.test_cli_runner().invoke(args=["edgefolio", "grant", "private"])
    assert "0 new" in again.output, "repeating it gives nothing twice"
    mine = holder.get("/api/mine").json
    entries = [e for e in mine["items"] if e["id"] == PRIVATE_ID]
    assert len(entries) == 1, mine
    f = holder.get(entries[0]["url"])
    assert f.status_code == 200 and f.get_data(as_text=True).startswith("//@version=5")
    assert PRIVATE_ID not in {e["id"] for e in other.get("/api/mine").json["items"]}
    assert app.test_cli_runner().invoke(args=["edgefolio", "grant", "nobody"]).exit_code != 0
