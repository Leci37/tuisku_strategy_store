# -*- coding: utf-8 -*-
"""Los logs de la tienda (la ronda de logs, 15-11-2026; docs/tecnico/LOGS.md): un error deja su línea, un cambio de
estado deja la suya, cada tarea dice lo que hizo y un rechazo deja una sola, con la regla de la ruta. Y ninguna lleva
el correo de una persona, lo que tecleó, un código de descuento ni el token de un enlace.

Con ``app.testing`` el núcleo no pone salidas: ``caplog`` recoge lo que llega a la raíz, de la tienda y del núcleo."""
import json
import logging
import re

import httpx
import pytest

from zlecitool_core import testing

from edgefolio import fx
from edgefolio.paypal import PayPalError
from edgefolio.shop import install
from tests.conftest import ROWS, cart_id, outbox, prove, signed, strategy_id, visitor
from tests.test_alerts import follow, republish
from tests.test_free import FREE_ID, claim, emailed_link, free_file  # noqa: F401  (la fixture)
from tests.test_mine import buy
from tests.test_tasks import TUESDAY_9, TUESDAY_17, Answer

AAPL, MSFT, TSLA = strategy_id(ROWS[0]), strategy_id(ROWS[1]), strategy_id(ROWS[3])
EMAIL = "logs-edgefolio@example.test"     # la cuenta de prueba de la ronda: se busca en los logs
NAME = "Zelda Logsprueba"                 # lo que teclea la persona


@pytest.fixture(autouse=True)
def _everything(caplog):
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="edgefolio")   # el núcleo pone el de la herramienta en INFO al arrancar


def said(caplog, level=None) -> list:
    """Lo que escribió la tienda (sus loggers: edgefolio.*), como sale: «Qué pasó | clave=valor»."""
    return [r.getMessage() for r in caplog.records
            if r.name.startswith("edgefolio") and (level is None or r.levelname == level)]


def one(caplog, start: str, level: str = "INFO") -> str:
    found = [m for m in said(caplog, level) if m.startswith(start)]
    assert len(found) == 1, (start, said(caplog))
    return found[0]


def everything(caplog) -> str:
    """Todas las líneas, de la tienda y del núcleo, con sus trazas."""
    return "\n".join(caplog.messages + [r.exc_text or "" for r in caplog.records])


# ── un cambio de estado deja su línea ────────────────────────────────────────

def test_an_order_says_it_was_created_paid_and_downloaded_without_the_code_or_the_links(client, caplog):
    order = client.post("/api/orders", json={"items": [AAPL], "code": "spring20"}).json
    created = one(caplog, "Order created")
    assert re.fullmatch(rf"Order created \| order={order['id']} user_id=- strategies=1 bundles=0 pack=no "
                        r"total=\d+\.\d\d currency=USD code=yes", created), created
    first = client.post(f"/api/orders/{order['id']}/capture").json
    client.post(f"/api/orders/{order['id']}/capture")              # otra vez: ni otro cobro ni otros enlaces
    assert one(caplog, "Order captured").startswith(f"Order captured | order={order['id']} user_id=- strategies=1")
    assert one(caplog, "Download links") == f"Download links | order={order['id']} new=1"
    assert client.get(first["downloads"][0]["url"]).status_code == 200
    assert client.get(first["downloads"][0]["zip"]).status_code == 200
    assert [m for m in said(caplog) if m.startswith("Download |")] == [
        f"Download | strategy={AAPL} kind=paid format=pine", f"Download | strategy={AAPL} kind=paid format=zip"]
    token = first["downloads"][0]["url"].rsplit("/", 1)[1]
    text = everything(caplog)
    assert "spring20" not in text and token not in text, "ni el código ni el enlace"


def test_an_account_s_changes_each_leave_a_line_with_its_id_and_never_its_email(app, caplog):
    ana = signed(app, EMAIL)
    prove(ana)
    assert one(caplog, "Email proof requested").startswith(f"Email proof requested | user_id={ana.user_id} proof=")
    assert one(caplog, "Email proven").startswith(f"Email proven | user_id={ana.user_id} proof=")
    ana.post("/api/mine/proofs", json={"email": EMAIL})            # ya demostrado: no sale nada, y el log dice por qué
    assert one(caplog, "Email proof not sent").startswith(
        f"Email proof not sent | user_id={ana.user_id} reason=proven")
    follow(ana, AAPL, nv=True, pd=True)
    follow(ana, AAPL, nv=True)
    assert [m for m in said(caplog) if m.startswith("Favourite saved")] == [
        f"Favourite saved | user_id={ana.user_id} strategy={AAPL} new=yes alerts=nv,pd",
        f"Favourite saved | user_id={ana.user_id} strategy={AAPL} new=no alerts=nv"]
    ana.delete(f"/api/favourites/{AAPL}")
    assert one(caplog, "Favourite removed") == f"Favourite removed | user_id={ana.user_id} strategy={AAPL} deleted=1"
    assert EMAIL not in everything(caplog)


def test_a_free_download_and_the_news_leave_their_lines_without_the_address(app, client, free_file, caplog):  # noqa: F811
    assert claim(client, EMAIL, news=True).status_code == 200
    assert one(caplog, "Free strategy sent") == f"Free strategy sent | strategy={FREE_ID} user_id=- newsletter=pending"
    assert one(caplog, "Newsletter awaiting confirmation") == "Newsletter awaiting confirmation | source=free"
    link = emailed_link(EMAIL)
    assert client.get(link).status_code == 200
    assert one(caplog, "Download |") == f"Download | strategy={FREE_ID} kind=free format=pine"
    confirm = re.search(r"/api/news/confirm\?token=([\w-]+)", outbox(EMAIL)[-1]["body"]).group(1)
    client.get(f"/api/news/confirm?token={confirm}")
    client.get(f"/api/news/confirm?token={confirm}")               # otra vez: ya usado
    assert [m for m in said(caplog) if m.startswith("Newsletter")][-2:] == [
        "Newsletter confirmed", "Newsletter not confirmed: link used, old or made up"]
    text = everything(caplog)
    assert EMAIL not in text and link.rsplit("/", 1)[1] not in text and confirm not in text


def test_deleting_an_account_says_how_many_rows_went(app, free_file, caplog):  # noqa: F811
    ana = signed(app, EMAIL)
    prove(ana)
    claim(ana, EMAIL)
    follow(ana, AAPL, nv=True)
    assert not testing.close_account(app, ana.user_id)
    line = one(caplog, "Your data: the shop's part erased")
    assert line.startswith(f"Your data: the shop's part erased | user_id={ana.user_id} orders_anonymised=0 free=1 "
                           "favourites=1 "), line
    assert EMAIL not in everything(caplog)


# ── un rechazo, una línea: la regla de la ruta, nunca su token ───────────────

def test_a_refusal_leaves_one_line_with_the_route_rule_and_not_its_token(client, caplog):
    secret = "UnTokenQueNoEsDeNadie1234567890ab"
    assert client.get(f"/api/download/{secret}", headers={"Accept": "application/json"}).status_code == 404
    assert one(caplog, "Refused") == ("Refused | method=GET route=/api/download/<token> key=errLinkNotFound status=404 "
                                      "user_id=-")
    assert client.get("/api/strategies?size=abc").status_code == 400
    assert said(caplog)[-1] == "Refused | method=GET route=/api/strategies key=errRequest status=400 user_id=- field=size"
    assert client.get(f"/api/strategies?q={NAME}").status_code == 200   # una búsqueda no es un rechazo
    text = everything(caplog)
    assert secret not in text and NAME not in text


def test_a_refusal_opened_in_the_tab_is_logged_before_going_back_to_the_shop(client, caplog):
    r = client.get("/api/download/no-es-de-nadie", headers={"Sec-Fetch-Dest": "document"})
    assert r.status_code == 303
    assert one(caplog, "Refused").startswith("Refused | method=GET route=/api/download/<token> key=errLinkNotFound")


# ── un error deja su línea ───────────────────────────────────────────────────

def test_paypal_failing_to_create_the_order_is_a_warning(client, paypal, monkeypatch, caplog):
    def down(*a, **k):
        raise PayPalError("PayPal did not answer: ConnectError")

    monkeypatch.setattr(paypal, "create_order", down)
    assert client.post("/api/orders", json={"items": [AAPL]}).status_code == 502
    assert one(caplog, "PayPal did not create the order", "WARNING").startswith(
        "PayPal did not create the order | strategies=1 total=")
    assert one(caplog, "Refused", "WARNING").startswith("Refused | method=POST route=/api/orders key=errPayPal status=502")
    assert not [m for m in said(caplog) if m.startswith("Order created")]


def test_a_payment_that_does_not_match_is_a_warning(client, paypal, monkeypatch, caplog):
    order = client.post("/api/orders", json={"items": [AAPL]}).json["id"]
    real = paypal.capture

    def less(order_id):
        cap = real(order_id)
        return type(cap)(cap.status, cap.amount - 1, cap.currency, cap.payer)

    monkeypatch.setattr(paypal, "capture", less)
    assert client.post(f"/api/orders/{order}/capture").status_code == 402
    assert one(caplog, "Capture mismatch", "WARNING") == (
        f"Capture mismatch: the order is FAILED | order={order} status=COMPLETED amount=different")


def test_unreadable_levels_are_an_error(app, settings, paypal, caplog):
    settings.levels.write_text("{ esto no es json")
    install(app, settings, paypal)
    assert one(caplog, "Levels unreadable", "ERROR").startswith("Levels unreadable: the tree shows the score | "
                                                                 "file=levels.json | ")


def test_the_catalogue_says_what_it_loaded_and_what_it_misses(app, settings, paypal, caplog):
    rows = [dict(r) for r in ROWS]
    rows[0]["path_stra"] = "assets/charts/NO_ESTA.png"
    republish(app, settings, paypal, rows, [])
    line = one(caplog, "Catalogue loaded", "WARNING")
    assert line == "Catalogue loaded | strategies=4 bundles=0 levels=0 previews_missing=0 charts_missing=1"
    assert one(caplog, "Shop started") == "Shop started | paypal=fake strategies=4 on_sale=4 bundles=0"


# ── cada tarea dice lo que hizo ──────────────────────────────────────────────

def test_fx_update_says_which_day_and_how_many_and_a_repeat_says_it_did_nothing(app, monkeypatch, caplog):
    monkeypatch.setattr(fx.httpx, "get", lambda *a, **k: Answer())
    testing.run_task(app, "fx_update", at=TUESDAY_17)
    assert one(caplog, "ECB rates saved") == "ECB rates saved | day=2026-11-03 rates=4"
    testing.run_task(app, "fx_update", at=TUESDAY_17)
    assert one(caplog, "Task already done") == "Task already done: nothing to do | task=fx_update run=edgefolio:fx_update:2026-11-03"


def test_the_ecb_failing_is_a_warning_and_the_task_fails(app, monkeypatch, caplog):
    def down(*a, **k):
        raise httpx.ConnectError("sin red")

    monkeypatch.setattr(fx.httpx, "get", down)
    assert testing.run_task(app, "fx_update", at=TUESDAY_17, raise_errors=False).status == "failed"
    assert one(caplog, "No new ECB rates", "WARNING") == (
        "No new ECB rates: fx-today.json left as it was | error=ConnectError: sin red")


def test_send_alerts_says_what_it_sent(app, settings, paypal, monkeypatch, caplog):
    monkeypatch.setenv("ZLECITOOL_PUBLIC_URL", "https://shop.example")
    ana = signed(app, EMAIL)
    prove(ana)
    follow(ana, TSLA, pd=True)
    testing.run_task(app, "send_alerts", at=TUESDAY_9)
    assert one(caplog, "Favourite alerts: first run") == (
        "Favourite alerts: first run, snapshot only | strategies=4")
    rows = [dict(r) for r in ROWS]
    rows[3]["Price"] = "40"
    republish(app, settings, paypal, rows, [])
    testing.run_task(app, "send_alerts", at=TUESDAY_9.replace(day=4))
    assert one(caplog, "Favourite alerts |") == (
        "Favourite alerts | changes=1 mails=1 unproven=0 closed=0")
    assert EMAIL not in everything(caplog)


def test_purge_says_what_it_deleted(app, caplog):
    testing.run_task(app, "purge", at=TUESDAY_9)
    assert one(caplog, "Purge of what is no longer kept") == (
        "Purge of what is no longer kept | unconfirmed=0 free=0 mailboxes=0")


# ── los comandos ─────────────────────────────────────────────────────────────

def test_the_subscribers_command_leaves_how_many_and_not_who(app, client, free_file, caplog):  # noqa: F811
    claim(client, EMAIL, news=True)
    confirm = re.search(r"/api/news/confirm\?token=([\w-]+)", outbox(EMAIL)[-1]["body"]).group(1)
    client.get(f"/api/news/confirm?token={confirm}")
    out = app.test_cli_runner().invoke(args=["edgefolio", "subscribers"])
    assert EMAIL in out.output, "la salida del comando, sí: es la lista"
    assert one(caplog, "Newsletter list exported") == "Newsletter list exported | addresses=1"
    assert EMAIL not in everything(caplog)


def test_every_line_of_the_shop_follows_the_format(app, client, free_file, caplog):  # noqa: F811
    """«Qué pasó | clave=valor clave=valor», y después de un segundo «|», si acaso, el error tal cual."""
    claim(client, EMAIL, news=True)
    order = client.post("/api/orders", json={"items": [AAPL, MSFT], "code": "nope"}).json
    client.post(f"/api/orders/{order['id']}/capture")
    client.get("/api/download/nada", headers={"Accept": "application/json"})
    pair = r"[a-z0-9_]+=[^\s|]+"
    for line in said(caplog):
        assert re.fullmatch(rf"[^|]+(\| {pair}( {pair})*( \| .+)?)?", line), line
    assert json.dumps(said(caplog), ensure_ascii=False).count(EMAIL) == 0


# ── la segunda vuelta (+25 %, 16-11-2026) ────────────────────────────────────

def test_capturing_again_and_from_another_browser_says_so(app, client, caplog):
    order = client.post("/api/orders", json={"items": [AAPL]}).json["id"]
    client.post(f"/api/orders/{order}/capture")
    other = visitor(app)                                            # con el id del pedido, sin su cookie
    r = other.post(f"/api/orders/{order}/capture").json
    assert r["links_hidden"] is True
    assert one(caplog, "Capture repeated") == f"Capture repeated: the order was already paid | order={order}"
    assert one(caplog, "Receipt without links") == (
        f"Receipt without links: neither the buying browser nor its account | order={order} user_id=-")


def test_a_strategy_leaving_the_catalogue_while_paying_is_not_charged_and_says_so(app, client, settings, paypal,
                                                                                    caplog):
    order = client.post("/api/orders", json={"items": [AAPL, TSLA]}).json["id"]
    republish(app, settings, paypal, [r for r in ROWS if r is not ROWS[0]], [])
    assert client.post(f"/api/orders/{order}/capture").status_code == 409
    assert one(caplog, "Order not captured", "WARNING") == (
        f"Order not captured: strategies left the catalogue during payment | order={order} missing=1 of=2")


def test_a_paid_script_missing_on_the_server_is_a_warning(app, client, settings, caplog):
    first = buy(client, [AAPL])["downloads"][0]
    for script in settings.strategies_dir.glob("*.pine"):
        script.unlink()
    assert client.get(first["url"], headers={"Accept": "application/json"}).status_code == 404
    assert one(caplog, "Paid script missing", "WARNING") == (
        f"Paid script missing from STRATEGIES_DIR | strategy={AAPL}")


def test_a_head_only_looks_and_too_many_links_are_cut(client, caplog):
    first = buy(client, [AAPL])["downloads"][0]
    assert client.head(first["url"]).status_code == 200
    assert one(caplog, "Link checked without spending") == (
        "Link checked without spending it (HEAD: a mail scanner, a preview) | links=1")
    many = "&".join(f"t=nada{i}" for i in range(101))
    assert client.get(f"/api/download/all?{many}", headers={"Accept": "application/json"}).status_code == 404
    assert one(caplog, "More links than are checked", "WARNING") == (
        "More links than are checked: the first 100 | links=101")


def test_the_free_daily_limit_says_which_one(client, free_file, caplog):  # noqa: F811
    for _ in range(10):
        assert claim(client, EMAIL).status_code == 200
    assert claim(client, EMAIL).status_code == 429
    assert one(caplog, "Free strategy: daily cap") == "Free strategy: daily cap | by=requester cap=10"


def test_an_old_or_unknown_strategy_address_leaves_its_line_without_what_was_typed(client, caplog):
    assert client.get(f"/s/{cart_id(ROWS[0])}").status_code == 301
    assert one(caplog, "Strategy page by its old address") == (
        f"Strategy page by its old address (the old shop's base64): to the new one | strategy={AAPL}")
    assert client.get(f"/s/{NAME.replace(' ', '_')}/tree").status_code == 302
    assert one(caplog, "Unknown strategy page") == "Unknown strategy page: to the shop | tab=tree"
    assert NAME.replace(" ", "_") not in everything(caplog)


def test_reaching_the_limit_of_wrong_codes_is_a_warning_once(client, caplog):
    for i in range(20):
        assert client.post("/api/quote", json={"items": [AAPL], "code": f"nope{i}"}).json["code_status"] == "invalid"
    assert one(caplog, "Discount codes", "WARNING") == (
        "Discount codes: a network hit the cap of invalid codes (guessing them?) | cap=20 window_s=3600")
    assert client.post("/api/quote", json={"items": [AAPL], "code": "nope20"}).status_code == 429
    assert len([m for m in said(caplog, "WARNING") if m.startswith("Discount codes")]) == 1
    assert "nope1" not in everything(caplog)


def test_a_proof_link_of_nobody_and_the_owner_s_script_leave_their_lines(app, caplog):
    ana = signed(app, EMAIL)
    ana.post("/api/mine/proofs/peek", json={"token": "no-es-de-nadie"})
    assert one(caplog, "Email proof: the link is not valid") == (
        f"Email proof: the link is not valid for this account | user_id={ana.user_id}")
    ana.get("/api/mine")                                             # sin demostrar su correo
    assert one(caplog, "My strategies without guest purchases", "DEBUG").endswith(f"user_id={ana.user_id}")
    buy(ana, [AAPL])
    assert ana.get(f"/api/mine/{AAPL}/script").status_code == 200
    assert one(caplog, "Full script") == f"Full script, to its owner | user_id={ana.user_id} strategy={AAPL}"


def test_exporting_an_account_says_how_many_parts(app, free_file, caplog):  # noqa: F811
    ana = signed(app, EMAIL)
    prove(ana)
    claim(ana, EMAIL)
    testing.export_account(app, ana.user_id)
    assert one(caplog, "Your data: the shop's part exported") == (
        f"Your data: the shop's part exported | user_id={ana.user_id} parts=7 left_out=0")
    assert EMAIL not in everything(caplog)


def test_the_page_logs_its_views_and_its_failures_with_fixed_names(real_app, chromium):
    """Cliente (static/js/lib/log.js): sin zt.log (la 0.36), a la consola, «[edgefolio] nivel Qué | k=v»; los cambios
    de pantalla, de pestaña y de diálogo, sólo cuando cambian y con su nombre fijo; un servicio que falla, warn."""
    from zlecitool_core.testing import mobile

    from tests.test_strategy_page import TOUR_SEEN, UI, pick
    _, paid, _ = pick(real_app)
    with mobile.serve(real_app) as live:
        tab = mobile.open_page(chromium, live, "laptop")
        page = tab.page
        try:
            lines = []
            page.on("console", lambda m: lines.append(m.text) if m.text.startswith("[edgefolio]") else None)
            page.add_init_script(TOUR_SEEN + "try { localStorage.setItem('tuisku-sf-mode', 'lite'); } catch (e) {}")
            page.route("**/api/fx", lambda route: route.fulfill(status=500, content_type="application/json",
                                                               body='{"error": "errLater"}'))
            tab.goto(f"/s/{paid['id']}")
            page.get_by_role("tab", name=UI["howItDecides"]["es"]).click()
            page.wait_for_function("() => location.pathname.endsWith('/tree')")
            page.get_by_role("radio", name="Pro").click()
            page.wait_for_function("() => location.pathname === '/'")
            page.wait_for_timeout(300)
            assert "[edgefolio] warn FX rates not loaded: prices in dollars | status=500" in lines
            # con el núcleo de la etiqueta (0.35), el respaldo: «[edgefolio] info View | type=tab name=pro»; con uno
            # que ya trae zt.log (la CI prueba contra el _ztool_dev del núcleo), el suyo: «[edgefolio] debug tab pro»
            view = re.compile(r"^\[edgefolio\] \w+ (?:View \| type=)?(screen|tab|dialog)(?: name=| )(\S+)$")
            views = [m.groups() for m in map(view.match, lines) if m]
            assert views == [("tab", "detail.tree"), ("screen", "shop"), ("tab", "pro")], lines
            assert not [x for x in lines if paid["id"] in x and view.match(x)], "una vista no lleva la estrategia"
        finally:
            tab.close()


# ── el endpoint hasta 30 (24-11-2026): lo que la ruta sabe y el servicio no ───

def test_a_receipt_says_why_it_shows_its_links_and_that_it_was_mailed(client, caplog):
    r = buy(client, [AAPL])
    order = r["order_id"]
    assert one(caplog, "Receipt with links") == f"Receipt with links | order={order} by=cookie user_id=-"
    assert one(caplog, "Receipt mailed").startswith(f"Receipt mailed | order={order} lang=")
    assert "buyer@example.com" not in everything(caplog)


def test_a_list_says_how_many_and_never_what_was_searched(client, caplog):
    assert client.get(f"/api/strategies?free=1&q={NAME}").status_code == 200
    assert one(caplog, "List |", "DEBUG") == "List | results=0 rows=0 page=1 per_page=25 filters=1 search=yes"
    client.get("/api/strategies?ind_lang=xx")
    assert one(caplog, "Explanations in a language we lack", "DEBUG")
    client.get(f"/api/strategies/{cart_id(ROWS[0])}")
    assert one(caplog, "Strategy asked for by its old alias", "DEBUG") == (
        f"Strategy asked for by its old alias: served by its id | strategy={AAPL}")
    assert NAME not in everything(caplog) and "xx" not in " ".join(said(caplog))


def test_a_quote_says_what_it_priced_without_the_code(client, caplog):
    client.post("/api/quote", json={"items": [AAPL, TSLA], "code": "spring20"})
    assert one(caplog, "Quote", "DEBUG").startswith("Quote | strategies=2 bundles=0 pack=no code=applied total=")
    assert "spring20" not in everything(caplog)


def test_the_example_rates_are_said_once_per_process(client, caplog):
    from edgefolio import routes
    routes._said.pop("fx_example", None)
    client.get("/api/fx")
    client.get("/api/fx")
    assert one(caplog, "FX rates: the repo's sample") == (
        "FX rates: the repo's sample, no daily rates yet (the fx_update task)")


def test_the_route_limit_says_which_one(client, free_file, caplog):  # noqa: F811
    for i in range(20):
        claim(client, f"otra{i}@example.test")
    assert claim(client, EMAIL).status_code == 429
    assert one(caplog, "Rate limit hit") == "Rate limit hit | limit=free cap=20 window_s=3600"


def test_an_unknown_download_format_gets_the_pine_and_says_so(client, caplog):
    first = buy(client, [AAPL])["downloads"][0]
    assert client.get(first["url"] + "?format=docx").status_code == 200
    assert one(caplog, "Download: a format that is neither") == (
        "Download: a format that is neither pine nor zip, serving the .pine")
    assert "docx" not in " ".join(said(caplog))


def test_an_account_asking_for_another_address_and_opening_its_link(app, free_file, caplog):  # noqa: F811
    ana = signed(app, EMAIL)
    claim(ana, "compras@example.test")
    assert one(caplog, "Free strategy to an address other") == (
        f"Free strategy to an address other than the account's | user_id={ana.user_id} strategy={FREE_ID}")
    prove(ana, "compras@example.test")
    assert one(caplog, "Email proof for an address other") == (
        f"Email proof for an address other than the account's | user_id={ana.user_id}")
    assert one(caplog, "Email proof: link opened") == (
        f"Email proof: link opened, not confirmed yet | user_id={ana.user_id}")
    ana.get("/api/mine")
    assert one(caplog, "My strategies |", "DEBUG") == (
        f"My strategies | user_id={ana.user_id} strategies=1 favourites=0 proven_emails=1")
    text = everything(caplog)
    assert "compras@example.test" not in text and EMAIL not in text



# ── bag mode (2026-12-05) ────────────────────────────────────────────────────

def test_a_bag_import_says_what_it_checked_and_published_by_its_seal(bag_app, bag_package, caplog):
    """By counts and the seal's first characters: never the bag's title or name, nor the package's path (either could
    carry the buyer's name)."""
    from tests.bagpkg import TITLE, manifest_of
    result = bag_app.test_cli_runner().invoke(args=["edgefolio", "bag-import", str(bag_package)])
    assert result.exit_code == 0, result.output
    seal = manifest_of(bag_package)["seal"][:12]
    assert one(caplog, "Bag package checked") == f"Bag package checked | bots=3 files=22 seal={seal}"
    assert one(caplog, "Bag published").startswith("Bag published | release=") and f"seal={seal} replaced=none" in \
        one(caplog, "Bag published")
    text = everything(caplog)
    assert TITLE not in text and str(bag_package) not in text


def test_a_refused_bag_import_is_one_warning_with_how_many_problems(bag_app, bag_package, caplog):
    (bag_package / "REPORT.md").write_text("changed", encoding="utf-8")
    bag_app.test_cli_runner().invoke(args=["edgefolio", "bag-import", str(bag_package)])
    assert one(caplog, "Bag import refused", "WARNING") == "Bag import refused | problems=2"


def test_the_bag_pages_log_by_ids_and_never_the_email(member, caplog):
    member.get("/bots/US500_1Hour_rf02")
    member.get("/bots/US500_1Hour_rf02/files/mq5")
    member.get("/bots/US500_1Hour_rf02/zip")
    member.get("/seal/package.zip")
    member.get("/bots/NOPE")
    uid = member.user_id
    assert one(caplog, "Bot page") == f"Bot page | user_id={uid} bot=US500_1Hour_rf02"
    assert one(caplog, "Bot file downloaded") == f"Bot file downloaded | user_id={uid} bot=US500_1Hour_rf02 kind=mq5"
    assert one(caplog, "Bot zip downloaded") == f"Bot zip downloaded | user_id={uid} bot=US500_1Hour_rf02 files=7"
    assert one(caplog, "Bag package downloaded").startswith(f"Bag package downloaded | user_id={uid} seal=")
    assert one(caplog, "Bot not in the bag") == f"Bot not in the bag: 404 | user_id={uid} published=yes"
    pair = r"[a-z0-9_]+=[^\s|]+"
    for line in said(caplog):
        assert re.fullmatch(rf"[^|]+(\| {pair}( {pair})*( \| .+)?)?", line), line
    assert member.email not in everything(caplog) and "NOPE" not in "\n".join(said(caplog))


def test_a_bag_file_changed_on_the_server_is_an_error_line(member, published, caplog):
    from edgefolio.bag_routes import EXTENSION
    folder = published.extensions[EXTENSION]
    release = folder / "releases" / json.loads((folder / "current.json").read_text(encoding="utf-8"))["release"]
    (release / "REPORT.md").write_text("swapped", encoding="utf-8")
    published.testing = False
    assert member.get("/seal/report.md").status_code == 500
    assert one(caplog, "Bag file changed since its import", "ERROR") == \
        f"Bag file changed since its import: not handed over | release={release.name} file=REPORT.md"
