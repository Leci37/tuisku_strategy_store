# -*- coding: utf-8 -*-
"""A buyer's collection (the catalogue's optional "collection" column, 2026-12-06: Guille's strategies): listed
only when asked for (?col=), and then only them; the accounts of COLLECTION_USERS start with it ticked."""
import csv
import logging
from dataclasses import replace

import pytest

from edgefolio.settings import _collection_users
from edgefolio.shop import install
from tests.conftest import ROWS, signed

GUILLE = {"Price": "48", "ticker": "EURUSD", "interval": "1Hour", "key_techs": "2ST0", "id_model": "5f75f8e2",
          "Name": "Euro / US dollar", "Index": "ICMARKETS", "Release date": "2026-12-06", "collection": "guille"}
GUILLE_ID = "EURUSD_1Hour_2ST0_5f75f8e2"


@pytest.fixture
def with_guille(app, settings, paypal):
    with open(settings.catalogue, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(GUILLE), delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows([{**r, "collection": ""} for r in ROWS] + [GUILLE])
    return lambda **values: install(app, replace(settings, **values), paypal)


def ids(client, query=""):
    r = client.get("/api/strategies?size=100" + query)
    assert r.status_code == 200, r.text
    return {row["id"] for row in r.json["rows"]}, r.json


def test_a_collection_is_listed_only_when_asked_for_and_then_alone(client, with_guille):
    with_guille()
    shown, body = ids(client)
    assert GUILLE_ID not in shown and len(shown) == len(ROWS) == body["total"] == body["counts"]["all"]
    alone, body = ids(client, "&col=guille")
    assert alone == {GUILLE_ID} and body["total"] == body["counts"]["all"] == 1
    assert body["rows"][0]["collection"] == "guille"
    assert GUILLE_ID not in ids(client, "&paid=1&sort=hot")[0], "nor in the ticker tape"
    assert client.get("/api/strategies?col=nope").status_code == 400
    # its page still opens by its address, and the page's switch knows the collection
    assert client.get(f"/api/strategies/{GUILLE_ID}").json["collection"] == "guille"
    config = client.get("/api/config").json
    assert config["collections"] == ["guille"] and config["strategies"] == len(ROWS)


def test_the_accounts_of_a_collection_start_with_it(app, with_guille, caplog):
    guille, other = signed(app), signed(app)
    with_guille(collection_users={guille.user_id: "guille"})
    with caplog.at_level(logging.DEBUG, logger="edgefolio"):
        assert guille.get("/api/me").json["collection"] == "guille"
    assert "Account with a collection of its own" in caplog.text and f"user_id={guille.user_id}" in caplog.text
    assert other.get("/api/me").json["collection"] is None
    assert app.test_client().get("/api/me").json == {"email": None, "collection": None}


def test_the_setting_is_an_id_and_a_name():
    assert _collection_users("42=guille, 57=guille") == {42: "guille", 57: "guille"} and _collection_users("") == {}
    for bad in ("guille=42", "42", "42=gui lle"):
        with pytest.raises(ValueError):
            _collection_users(bad)


def test_an_hourly_cfd_is_not_an_intraday_stock():
    """The import leaves out intraday stocks (TradingView's free plan shows other stock data); a bag's CFD is not one."""
    import pandas as pd
    from edgefolio.release import publisher
    df = pd.DataFrame([{"interval": "1Hour", "Index": "ICMARKETS"}, {"interval": "1Hour", "Index": "NASDAQ"},
                       {"interval": "1Hour", "Index": "CRYPTO"}, {"interval": "1Day", "Index": "NYSE"}])
    assert list(publisher().intraday_stocks(df)) == [False, True, False, False]
