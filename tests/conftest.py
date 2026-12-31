# -*- coding: utf-8 -*-
"""La tienda aislada: datos, base de datos y secreto temporales (testing.isolated() del núcleo), sobre un
catálogo pequeño de cuatro estrategias, con PayPal de prueba y sin un solo correo de verdad.

``app`` es la tienda con ese catálogo; ``client``, alguien sin cuenta (con su token CSRF, como lo pone
csrf.js en el navegador); ``signed(app, email)``, una cuenta del núcleo con la sesión abierta; y
``real_client``, la tienda con el catálogo de verdad (``catalogue/``: 94 estrategias en el de 2026-10),
sus lotes y sus gráficos.
"""
import csv
import json
import re
from datetime import date
from decimal import Decimal

import pytest

from zlecitool_core import testing
from zlecitool_core.testing import mobile

from edgefolio.catalogue import Strategy, b64url
from edgefolio.paypal import FakePayPal
from edgefolio.settings import ROOT, Settings
from edgefolio.shop import install
from tests.pine_sample import full_script

TODAY = date.today().isoformat()

ROWS = [  # tres de pago y una gratis
    {"Price": "79", "ticker": "AAPL", "interval": "1Day", "key_techs": "1ADX", "id_model": "aaaa1111", "Name": "Apple",
     "Release date": "2024-09-27"},
    {"Price": "93", "ticker": "MSFT", "interval": "1Hour", "key_techs": "2BB0", "id_model": "bbbb2222",
     "Name": "Microsoft", "Release date": "2024-09-27"},
    {"Price": "0", "ticker": "NVDA", "interval": "1Day", "key_techs": "1ULT", "id_model": "cccc3333", "Name": "Nvidia",
     "Release date": TODAY},
    {"Price": "50", "ticker": "TSLA", "interval": "1Day", "key_techs": "1C00", "id_model": "dddd4444", "Name": "Tesla",
     "Release date": "2024-10-14"},
]
# "duo": AAPL + MSFT (172 $) por 150 $
BUNDLES = [{"key": "duo", "name_key": "bundleTop", "ids": ["AAPL_1Day_1ADX_aaaa1111", "MSFT_1Hour_2BB0_bbbb2222"],
            "price": 150}]


def cart_id(row: dict) -> str:
    """El id que ponía en el carrito la tienda de antes: el base64url de 'TICKER - INTERVAL - KEY - ID'."""
    return b64url(f"{row['ticker']} - {row['interval']} - {row['key_techs']} - {row['id_model']}")


def strategy_id(row: dict) -> str:
    """El id de la tienda nueva y de /s/<id>."""
    return f"{row['ticker']}_{row['interval']}_{row['key_techs']}_{row['id_model']}"


def visitor(app, ip=None):
    """Alguien sin cuenta, con el token CSRF de la página (csrf.js lo pone en cada POST del navegador)."""
    client = app.test_client()
    if ip:
        client.environ_base["REMOTE_ADDR"] = ip
    client.environ_base["HTTP_X_CSRFTOKEN"] = testing.csrf_token_of(client.get("/"))
    return client


def signed(app, email=""):
    """Una cuenta del núcleo con la sesión abierta y su token CSRF (la crea si no existe)."""
    return testing.signed_in_client(app, email=email)


def prove(client, email=None) -> str:
    """Lo que hace una persona para que su cuenta vea lo que compró sin ella: pide el enlace, lo abre desde
    su correo (la página dice de qué correo es) y lo confirma. Da el correo demostrado."""
    email = (email or client.email).strip().lower()
    assert client.post("/api/mine/proofs", json={"email": email}).json == {"sent": True}
    token = proof_token(email)
    assert client.post("/api/mine/proofs/peek", json={"token": token}).json == {"email": email}
    r = client.post("/api/mine/proofs/confirm", json={"token": token})
    assert r.status_code == 200 and r.json == {"email": email}, r.get_data(as_text=True)
    return email


def proof_token(email: str) -> str:
    """El token del último enlace de confirmación mandado a ``email``."""
    body = outbox(email)[-1]["body"]
    return re.search(r"/mine\?proof=([\w-]+)", body).group(1)


def outbox(to=None) -> list:
    """Los correos que la tienda «mandó» (no sale ninguno): {to, subject, body}. De uno con su versión en HTML
    (los del núcleo, como el adiós de una cuenta borrada), su texto."""
    out = [{"to": str(m["To"]), "subject": str(m["Subject"]),
            "body": m.get_body(preferencelist=("plain",)).get_content()} for m in testing.mail_outbox()]
    return [m for m in out if to is None or m["to"] == to]


def link_in(body: str, pattern: str) -> str:
    """El primer enlace del correo que encaja con ``pattern``."""
    return re.search(r"https?://\S*" + pattern + r"\S*", body).group(0)


@pytest.fixture
def settings(tmp_path):
    cat = tmp_path / "catalogue"
    cat.mkdir()
    with open(cat / "catalogue.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ROWS[0]), delimiter="\t")
        w.writeheader()
        w.writerows(ROWS)
    (cat / "indicators.csv").write_text("key\texplanation\n")
    (cat / "bundles.json").write_text(json.dumps(BUNDLES))
    (cat / "fx.json").write_text((ROOT / "catalogue" / "fx.json").read_text())
    private = tmp_path / "strategies"
    private.mkdir()
    for row in ROWS:  # los de pago, con el nombre que les da la fábrica
        if Decimal(row["Price"]) > 0:
            s = Strategy(row["ticker"], row["interval"], row["key_techs"], row["id_model"], Decimal(row["Price"]), row)
            (private / s.private_file).write_text(full_script(s.key))
    return Settings(catalogue=cat / "catalogue.csv", indicators=cat / "indicators.csv", bundles=cat / "bundles.json",
                    fx=cat / "fx.json", fx_today=tmp_path / "fx-today.json", since_release=cat / "since_release.csv",
                    levels=cat / "levels.json", listed=cat / "listed.json",
                    strategies_dir=private, thumbs_dir=tmp_path / "thumbs",
                    discount_codes={"spring20": Decimal("0.20"), "big60": Decimal("0.60")},
                    flat_price_codes={"launch": Decimal("0.99")})


@pytest.fixture
def paypal():
    return FakePayPal()


@pytest.fixture
def app(tmp_path, settings, paypal):
    with testing.isolated(tmp_path / "zt"):
        from app import create_app
        application = testing.prepare(create_app())
        install(application, settings, paypal)
        yield application


@pytest.fixture
def shop(app):
    from edgefolio.shop import of
    return of(app)


@pytest.fixture
def client(app):
    return visitor(app)


@pytest.fixture
def ids():
    return [cart_id(r) for r in ROWS]


@pytest.fixture(scope="session")
def real_app(tmp_path_factory):
    """The shop with the real catalogue (``catalogue/``), its bundles and charts, and all of it on sale, as without
    listed.json: search, pages and filters are checked over its 94, not over the 11 the owner sells (2026-12-30)."""
    tmp = tmp_path_factory.mktemp("real")
    yield from real_shop(tmp, listed=tmp / "listed.json")


@pytest.fixture(scope="session")
def shipped_app(tmp_path_factory):
    """The shop as it is published: the real catalogue with only what listed.json puts on sale."""
    yield from real_shop(tmp_path_factory.mktemp("shipped"))


def real_shop(tmp, **settings):
    with testing.isolated(tmp / "zt"):
        from app import create_app
        application = testing.prepare(create_app())
        settings = Settings.for_data_dir(tmp / "data", **settings)
        # un cambio del día, como en producción (el del BCE, con su fecha): con sólo el de ejemplo del repo, la página
        # no enseña «≈» (2026-11-15)
        settings.fx_today.parent.mkdir(parents=True, exist_ok=True)
        settings.fx_today.write_text(json.dumps({"base": "USD", "date": "2026-11-13", "source": "ECB via frankfurter.app",
                                                 "rates": {"USD": 1, "EUR": 0.92, "INR": 83.5, "CNY": 7.2, "SAR": 3.75}}),
                                     encoding="utf-8")
        install(application, settings, FakePayPal())
        yield application


@pytest.fixture
def real_client(real_app):
    return visitor(real_app)


@pytest.fixture
def shipped_client(shipped_app):
    return visitor(shipped_app)


# ── bag mode (EDGEFOLIO_BAG_DIR) ────────────────────────────────────────────

@pytest.fixture
def bag_app(tmp_path, monkeypatch):
    """An instance in bag mode (tool.bag.json: business, invite-only; the bag's blueprint), its private bag folder in
    ``tmp_path/bag``, with no bag published yet."""
    monkeypatch.setenv("EDGEFOLIO_BAG_DIR", str(tmp_path / "bag"))
    with testing.isolated(tmp_path / "zt"):
        from app import create_app
        yield testing.prepare(create_app())


@pytest.fixture
def bag_package(tmp_path):
    """A small synthetic bag package (tests/bagpkg.py), sealed."""
    from tests.bagpkg import make_bag
    return make_bag(tmp_path / "package")


@pytest.fixture
def published(bag_app, bag_package):
    """The bag instance with the synthetic bag published."""
    from edgefolio import bag_import
    from edgefolio.bag_routes import EXTENSION
    bag_import.publish(bag_package, bag_app.extensions[EXTENSION])
    return bag_app


@pytest.fixture
def member(published):
    """A member of a company with the tool (the core's door lets them in), signed in."""
    return testing.signed_in_client(published)


# ── el navegador ────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def chromium():
    """UN Chromium para toda la sesión de pytest; cada prueba abre su contexto (``mobile.open_page``: sus cookies y su
    almacenamiento) y lo cierra. Nunca uno por prueba: lanzarlo cuesta 1-2 s y un contexto, 0,2 s, y los minutos de
    la CI se pagan (regla del dueño, 2026-11-15; tests/test_layout.py lo vigila). Sin Playwright o sin Chromium, las
    pruebas que lo piden se saltan."""
    with mobile.browser() as browser:
        yield browser


@pytest.fixture(autouse=True)
def _each_test_closes_its_contexts(request):
    """Lo que una prueba con el navegador deja abierto (un contexto sin cerrar tras un fallo) no pasa a la siguiente."""
    yield
    if "chromium" in request.fixturenames:
        for context in list(request.getfixturevalue("chromium").contexts):
            context.close()
