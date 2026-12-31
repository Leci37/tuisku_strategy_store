# -*- coding: utf-8 -*-
"""La configuración de la tienda, del entorno: ni un secreto ni un código de descuento en el código.

Lo común (la sesión, la base de datos, el correo, la dirección pública, los idiomas) es del núcleo y
se configura con sus variables (CONTRATO.md del núcleo, §3). Lo propio de la tienda:

PAYPAL_MODE           fake (por defecto: sin PayPal, para trabajar en local y en las pruebas) | sandbox | live
PAYPAL_CLIENT_ID      el id público de la app REST de PayPal
PAYPAL_CLIENT_SECRET  sólo en el servidor
STRATEGIES_DIR        la carpeta privada con los .pine de pago (por defecto <datos>/edgefolio/strategies)
DISCOUNT_CODES        pares código=porcentaje: "spring20=0.20,partner40=0.40"
FLAT_PRICE_CODES      pares código=precio que ponen un mismo precio a cada estrategia suelta: "launch=0.99"
MAX_DISCOUNT          el tope del descuento por importe más el del código juntos (0.70)
DOWNLOAD_DAYS         lo que vale un enlace de descarga, en días (7)
MAX_DOWNLOADS         las descargas de cada enlace (10)
PACK_SIZE, PACK_PRICE «Crea tu pack»: cuántas estrategias y por cuánto (5 por 249)
NEW_DAYS              los días que una estrategia sale en «Nuevas» desde que se publicó (30)
CONTACT_EMAIL         la dirección que la página da para los problemas (sales@tuisku.ai)
GRADE_CUTOFFS         las operaciones cerradas de las notas A, B y C (100,50,25); con menos, D
LIST_INTRADAY_STOCKS  1: el import publica también las estrategias intradía de acciones (por defecto, no)
COLLECTION_USERS      accounts that start with a collection ticked (the catalogue's "collection" column: a buyer's
                      strategies, hidden unless asked for): "<user id>=<collection>", comma separated ("42=private")
EDGEFOLIO_BAG_DIR     bag mode: the private folder of one buyer's bag of bots (relative: inside the tool's data
                      folder; never static/). Set, this instance is not the shop: it runs tool.bag.json (a
                      business ficha, invite-only) and serves only the bag (edgefolio/bag.py). Unset (the
                      default), the shop, unchanged

Con PayPal de verdad (sandbox o live) hace falta ZLECITOOL_PUBLIC_URL: el enlace de vuelta de PayPal se
hace con ella y nunca con la cabecera Host, que la escribe quien pide.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Mapping, Optional

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
CATALOGUE = ROOT / "catalogue"

# El descuento por importe del pedido, como lo aplicaba la página de antes: más de 2.500 $ → 70 %…
DEFAULT_TIERS = ((Decimal("2500"), Decimal("0.70")), (Decimal("1000"), Decimal("0.40")),
                 (Decimal("500"), Decimal("0.25")), (Decimal("290"), Decimal("0.20")),
                 (Decimal("160"), Decimal("0.15")))
PAYPAL_MODES = ("fake", "sandbox", "live")
# Bag mode (one buyer's bag of bots on its own instance): the setting, and the ficha that instance runs with
BAG_DIR_VAR = "EDGEFOLIO_BAG_DIR"
BAG_FICHA = ROOT / "tool.bag.json"
# La nota dice cuánta prueba respalda el backtest, hecho con datos que el modelo no vio (cerca de año y medio):
# A desde 100 operaciones cerradas, B desde 50, C desde 25; D, menos. Con los de antes (300, 100, 30), las 5–63
# operaciones del catálogo de 2026-10 sólo daban C y D
GRADE_CUTOFFS = (100, 50, 25)
YES, NO = ("1", "true", "yes", "on"), ("0", "false", "no", "off", "")


def _pairs(raw: str) -> dict:
    out = {}
    for part in (raw or "").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            if k.strip():
                out[k.strip().lower()] = Decimal(v.strip())
    return out


def _cutoffs(raw: str) -> tuple:
    try:
        cuts = tuple(int(x) for x in raw.split(","))
    except ValueError:
        cuts = ()
    if len(cuts) != 3 or not cuts[0] > cuts[1] > cuts[2] > 0:
        raise ValueError(f"GRADE_CUTOFFS are the trade counts of grades A, B and C, highest first: «100,50,25», "
                         f"not {raw!r}")
    return cuts


def _flag(name: str, raw: str) -> bool:
    if raw.strip().lower() in YES:
        return True
    if raw.strip().lower() in NO:
        return False
    raise ValueError(f"{name} is 1 or 0, not {raw!r}")


@dataclass
class Settings:
    paypal_mode: str = "fake"
    paypal_client_id: str = ""
    paypal_client_secret: str = ""
    currency: str = "USD"
    # Lo privado y lo que se hace solo, dentro de la carpeta de datos de la herramienta.
    strategies_dir: Path = Path("data") / "edgefolio" / "strategies"
    thumbs_dir: Path = Path("data") / "edgefolio" / "thumbs"
    fx_today: Path = Path("data") / "edgefolio" / "fx.json"  # lo escribe flask edgefolio fx-update
    # Lo publicado, en el repo.
    catalogue: Path = CATALOGUE / "catalogue.csv"
    indicators: Path = CATALOGUE / "indicators.csv"
    bundles: Path = CATALOGUE / "bundles.json"
    fx: Path = CATALOGUE / "fx.json"           # cambios de ejemplo, hasta que haya los del día
    since_release: Path = CATALOGUE / "since_release.csv"
    levels: Path = CATALOGUE / "levels.json"   # los niveles de cada script, para el árbol (levels.py)
    listed: Path = CATALOGUE / "listed.json"   # which strategies are on sale; without it, the whole catalogue
    static: Path = STATIC
    discount_codes: dict = field(default_factory=dict)
    flat_price_codes: dict = field(default_factory=dict)
    max_discount: Decimal = Decimal("0.70")
    tiers: tuple = DEFAULT_TIERS
    download_days: int = 7
    max_downloads: int = 10
    pack_size: int = 5
    pack_price: Decimal = Decimal("249")
    new_days: int = 30
    contact_email: str = "sales@tuisku.ai"
    grade_cutoffs: tuple = GRADE_CUTOFFS
    # El plan gratis de TradingView enseña otros datos intradía de las acciones (sólo Cboe BZX): sus
    # estrategias intradía operan allí distinto que en su backtest, y el import las deja fuera
    list_intraday_stocks: bool = False
    # {account id: collection}: that account's shop starts with only that collection's strategies (2026-12-06)
    collection_users: dict = field(default_factory=dict)

    @classmethod
    def for_data_dir(cls, data_dir: Path, **values) -> "Settings":
        """Los de por defecto con las carpetas privadas dentro de ``data_dir``."""
        data_dir = Path(data_dir)
        values.setdefault("strategies_dir", data_dir / "strategies")
        values.setdefault("thumbs_dir", data_dir / "thumbs")
        values.setdefault("fx_today", data_dir / "fx.json")
        return cls(**values)

    @classmethod
    def from_env(cls, data_dir: Path, environ: Optional[Mapping[str, str]] = None,
                 public_url: Optional[str] = None) -> "Settings":
        """La de esta instalación. ``public_url`` es ``ZLECITOOL_PUBLIC_URL`` (la lee el núcleo)."""
        e = (environ if environ is not None else os.environ).get
        s = cls.for_data_dir(
            data_dir,
            paypal_mode=(e("PAYPAL_MODE") or "fake").strip().lower(),
            paypal_client_id=e("PAYPAL_CLIENT_ID") or "",
            paypal_client_secret=e("PAYPAL_CLIENT_SECRET") or "",
            discount_codes=_pairs(e("DISCOUNT_CODES") or ""),
            flat_price_codes=_pairs(e("FLAT_PRICE_CODES") or ""),
            max_discount=Decimal(e("MAX_DISCOUNT") or "0.70"),
            download_days=int(e("DOWNLOAD_DAYS") or "7"),
            max_downloads=int(e("MAX_DOWNLOADS") or "10"),
            pack_size=int(e("PACK_SIZE") or "5"),
            pack_price=Decimal(e("PACK_PRICE") or "249"),
            new_days=int(e("NEW_DAYS") or "30"),
            contact_email=(e("CONTACT_EMAIL") or "sales@tuisku.ai").strip(),
            grade_cutoffs=_cutoffs(e("GRADE_CUTOFFS") or "100,50,25"),
            list_intraday_stocks=_flag("LIST_INTRADAY_STOCKS", e("LIST_INTRADAY_STOCKS") or ""),
            collection_users=_collection_users(e("COLLECTION_USERS") or ""),
        )
        if e("STRATEGIES_DIR"):
            s.strategies_dir = Path(e("STRATEGIES_DIR"))
        if s.paypal_mode not in PAYPAL_MODES:
            raise ValueError(f"PAYPAL_MODE is fake, sandbox or live, not {s.paypal_mode!r}")
        # Los de dinero, como PAYPAL_MODE: uno mal escrito no arranca. Hasta el 14-11-2026, «spring20=20» (un 2000 %)
        # arrancaba y daba el tope, un MAX_DISCOUNT de 1 o más regalaba todo y un código negativo subía el precio.
        for code, rate in s.discount_codes.items():
            if not Decimal("0") < rate < Decimal("1"):
                raise ValueError(f"DISCOUNT_CODES: {code}={rate} is not a fraction between 0 and 1 (20 % is 0.20)")
            if rate != rate.quantize(Decimal("0.01")):
                # con tres decimales (0.125), cada línea se redondea por su cuenta y no suman el total (2026-11-15)
                raise ValueError(f"DISCOUNT_CODES: {code}={rate} has more than two decimals (not 12.5 %: 0.12 or 0.13)")
        for code, price in s.flat_price_codes.items():
            if not price > 0:
                raise ValueError(f"FLAT_PRICE_CODES: {code}={price} is not a price above 0")
        if not Decimal("0") <= s.max_discount < Decimal("1"):
            raise ValueError(f"MAX_DISCOUNT is a fraction between 0 and 1 (0.70 is 70 %), not {s.max_discount}")
        if s.paypal_mode != "fake" and not (s.paypal_client_id and s.paypal_client_secret):
            raise ValueError("outside PAYPAL_MODE=fake, PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET are required")
        if s.paypal_mode != "fake" and not public_url:
            # Sin ella, el enlace de vuelta de PayPal se haría con la cabecera Host, que elige quien pide.
            raise ValueError("PAYPAL_MODE=sandbox or live needs ZLECITOOL_PUBLIC_URL, the shop's address: "
                             "ZLECITOOL_PUBLIC_URL=https://edgefolio.tuisku.ai")
        return s


def _collection_users(raw: str) -> dict:
    """"42=private,57=private" -> {42: "private", 57: "private"}; a pair that is not an id and a name stops the start."""
    out = {}
    for pair in filter(None, (p.strip() for p in raw.split(","))):
        user, _, name = pair.partition("=")
        if not user.strip().isdigit() or not name.strip().isidentifier():
            raise ValueError(f"COLLECTION_USERS: {pair!r} is not <account id>=<collection> (42=private)")
        out[int(user)] = name.strip()
    return out


def bag_dir_setting(environ: Optional[Mapping[str, str]] = None) -> str:
    """``EDGEFOLIO_BAG_DIR`` as this process will run with it; "" when it is not set (bag mode off).

    app.py reads it before the core starts, to pick the ficha, and on a server the core only fills the environment
    from the install file (``ZLECITOOL_INSTALL``: ``tools.edgefolio.env`` and its ``env_files``) inside ``init_tool``:
    so, when the process environment does not have it, it is looked up there with the core's
    ``install.environment`` (which changes nothing). ``environ`` (tests) is read alone."""
    raw = ((os.environ if environ is None else environ).get(BAG_DIR_VAR) or "").strip()
    if raw or environ is not None:
        return raw
    from zlecitool_core import install, load_ficha
    installation = install.current()
    if installation is None:
        return ""
    found, _ = install.environment(installation, load_ficha(ROOT))
    return (found.get(BAG_DIR_VAR) or "").strip()


def bag_dir(data_dir: Path, raw: str) -> Path:
    """The private folder of the bag: ``raw`` as given if absolute, else inside the tool's data folder. Never under
    static/, which anyone can read: the bots are the buyer's (ValueError, so the instance does not start)."""
    folder = Path(raw)
    if not folder.is_absolute():
        folder = Path(data_dir) / folder
    folder = folder.resolve()
    try:
        folder.relative_to(STATIC.resolve())
    except ValueError:
        return folder   # not under static/: as it must be (relative_to says so by raising)
    raise ValueError(f"{BAG_DIR_VAR} is inside static/, which is public: the bots are the buyer's. Put it in the "
                     f"data folder ({BAG_DIR_VAR}=bag is <data>/edgefolio/bag)")
