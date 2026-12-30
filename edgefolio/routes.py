# -*- coding: utf-8 -*-
"""Las páginas y la API de la tienda. Finas: el trabajo lo hacen los módulos de al lado, sin Flask.

Todo pide sesión sin hacer nada (el núcleo protege cada ruta); lo que usa quien entra sin cuenta (mirar
el catálogo, comprar, descargar con un enlace, la descarga gratis) va marcado con @public. Mis
estrategias y las favoritas, no: el núcleo manda a un navegador a /login?next=/mine y contesta 401
{"error": "errLoginRequired"} a un script.

Las páginas (/, /mine, /thanks, /s/<id>, /s/<id>/tree) son una sola plantilla: la página lee la ruta en
el navegador. Un rechazo es {"error": "<clave>"} (con "vars", "field", "items"… si hace falta), y la
página lo enseña traducido.
"""
from __future__ import annotations

import ipaddress
import logging

from flask import Blueprint, Response, current_app, jsonify, redirect, render_template, request, send_file

from zlecitool_core import current_tool
from zlecitool_core.accounts import current_user
from zlecitool_core.http import external_url, public_base
from zlecitool_core.i18n import request_language
from zlecitool_core.mail import send as send_mail
from zlecitool_core.security import email_problem, public

from . import cli, downloads, free, media, mine, orders, proofs, search
from .settings import Settings
from .shop import install, of
from .web import Refusal, json_object, text_field, valid_email

log = logging.getLogger(__name__)

bp = Blueprint("edgefolio", __name__)
cli.register(bp)

BUYER_COOKIE = "edgefolio_buyer"
PRIVATE = {"Cache-Control": "private, no-store"}
_said = {}   # lo que se dice una vez por proceso
FOREVER = {"Cache-Control": "public, max-age=31536000, immutable"}


@bp.record_once
def _start(state):
    """La tienda de esta instalación, con la configuración del entorno, al registrar el blueprint."""
    app = state.app
    with app.app_context():
        data_dir = current_tool().data_dir
    install(app, Settings.from_env(data_dir, public_url=public_base()))


def shop():
    return of(current_app)


def _log_refusal(refusal: Refusal) -> None:
    """La línea de un rechazo: la ruta por su regla (``/api/download/<token>``, nunca con su token), la clave, el código
    y la cuenta; del cuerpo, sólo el nombre del campo que no valía. INFO (la persona se equivocó, o el tope del día);
    WARNING si es un 5xx (PayPal o la dirección pública fallan: lo arregla quien la lleva)."""
    rule = request.url_rule.rule if request.url_rule is not None else "-"
    field = refusal.extra.get("field")
    said = ("Refused | method=%s route=%s key=%s status=%s user_id=%s%s", request.method, rule, refusal.key,
            refusal.status, user_id() or "-", f" field={field}" if isinstance(field, str) else "")
    if refusal.status >= 500:
        log.warning(*said)
    else:
        log.info(*said)


@bp.errorhandler(Refusal)
def _refused(refusal: Refusal):
    _log_refusal(refusal)
    return jsonify(refusal.body()), refusal.status


def body() -> dict:
    return json_object(request.get_json(silent=True))


def signed_in():
    return current_user if current_user.is_authenticated else None


def user_id():
    user = signed_in()
    return user.id if user is not None else None


def link(endpoint: str, **values) -> str:
    """La dirección de un enlace que sale de la tienda (un correo, la vuelta de PayPal): con
    ZLECITOOL_PUBLIC_URL, nunca con la cabecera Host (sólo en desarrollo, sin ella)."""
    url = external_url(endpoint, trusted_host_ok=False, **values)
    if url is None:
        log.warning("Link not built: ZLECITOOL_PUBLIC_URL missing | endpoint=%s", endpoint)
        raise Refusal("errLater", 503)
    return url


def client_key() -> str:
    """De quién es la petición para los límites: su IP o, si es IPv6, su red /64 (la de una casa o un servidor, que
    cambia de dirección dentro de ella cuando quiere; el núcleo agrupa igual). Hasta el 14-11-2026, la IPv6 entera."""
    ip = request.remote_addr or "unknown"
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return ip  # sin log: no es una IP (un socket), y como clave del límite vale igual
    if addr.version == 6 and addr.ipv4_mapped is None:
        return str(ipaddress.ip_network(f"{addr}/64", strict=False))
    return ip


def limited(name: str):
    """429 cuando esta IP ha gastado el límite ``name`` (shop.limits)."""
    limit = shop().limits[name]
    if not limit.hit(client_key()):
        # el rechazo dice errTooMany; cuál de los topes y cuánto es, sólo aquí (sin la IP)
        log.info("Rate limit hit | limit=%s cap=%s window_s=%s", name, limit.limit, limit.window)
        raise Refusal("errTooMany", 429)


def email_of(raw) -> str:
    return valid_email(raw, problem=email_problem)


# ── las páginas: una plantilla, la página lee la ruta ───────────────────────

def _page(strategy=None, tree: bool = False):
    """La plantilla. En la página de una estrategia, el título de la pestaña dice cuál es (un ticker tiene
    hasta 17), como su cabecera y sus etiquetas: el mismo que pone static/js/app.js (tabTitle) al moverse
    por la tienda o cambiar de idioma. Así sale bien también antes de que corra la página y en la vista
    previa de un enlace (og:title, de la carcasa)."""
    name = ""
    if strategy is not None:
        name = " · ".join((strategy.summary["name"], strategy.ticker, strategy.key_techs, strategy.interval))
    return render_template("edgefolio/shop.html", strategy_name=name, tree_tab=tree)


@bp.get("/")
@public
def index():
    return _page()


@bp.get("/thanks")
@public
def thanks():
    return _page()


def _strategy_page(strategy_id: str, tail: str = ""):
    """La página de una estrategia. Un id que no existe va a la tienda (el navegador no pide nada que dé
    404); un alias (el base64 de la tienda de antes), a la dirección de su id."""
    s = shop().catalogue.resolve(strategy_id)
    if s is None:
        # sin el id: es lo que trae la dirección, y puede ser cualquier cosa
        log.info("Unknown strategy page: to the shop | tab=%s", "tree" if tail else "overview")
        return redirect("/", code=302)
    if s.id != strategy_id:
        log.info("Strategy page by its old address (the old shop's base64): to the new one | strategy=%s", s.id)
        return redirect(f"/s/{s.id}{tail}", code=301)
    return _page(s, tree=bool(tail))


@bp.get("/s/<strategy_id>")
@public
def strategy_page(strategy_id):
    return _strategy_page(strategy_id)


@bp.get("/s/<strategy_id>/tree")
@public
def tree_page(strategy_id):
    return _strategy_page(strategy_id, "/tree")


@bp.get("/mine")
def mine_page():
    return _page()


# ── el catálogo ──────────────────────────────────────────────────────────────

@bp.get("/api/config")
@public
def config():
    """Lo que la página necesita para pintar precios y enlaces: nunca un secreto ni un código. Y lo que dice del
    catálogo: entre cuántas probadas se eligieron sus estrategias (``tried``, null si no se sabe), cuántas tienen
    cifra desde su publicación (``since_release``: con 0 la página no habla de ello) y los cortes de la nota."""
    s, catalogue = shop().settings, shop().catalogue
    return jsonify({"mode": s.paypal_mode, "currency": s.currency, "max_discount": str(s.max_discount),
                    "tiers": [{"over": str(o), "rate": str(r)} for o, r in s.tiers],
                    "pack": {"size": s.pack_size, "price": str(s.pack_price)},
                    "download_days": s.download_days, "max_downloads": s.max_downloads,
                    "new_days": s.new_days, "contact_email": s.contact_email,
                    "strategies": len(catalogue.on_sale), "rule": catalogue.rule, "npp_max": catalogue.best_npp,
                    "npp_max_of": catalogue.best_npp_of, "tried": catalogue.tried,
                    "since_release": catalogue.since_release, "grade_cutoffs": list(s.grade_cutoffs),
                    "collections": catalogue.collections})


def text_language() -> str:
    """El idioma de la explicación del indicador de cada fila (API #2 y #3): el que pide la página (?ind_lang=, el
    suyo) o, sin él, el de la petición. No ?lang=: el núcleo lo toma por la dirección de una página en un idioma y lo
    guarda en la cookie zt_lang, y cada lista que pedía una pestaña en otro idioma cambiaba el de la próxima visita."""
    asked = request.args.get("ind_lang", "")
    if asked in shop().texts.data.get("_languages", ()):
        return asked
    if asked:   # sin el valor: es de la dirección
        log.debug("Explanations in a language we lack: the request language's instead")
    return request_language()


@bp.get("/api/strategies")
@public
def strategies():
    out = search.strategies(shop().catalogue, shop().settings, request.args, text_language())
    # cuántos y con cuántos filtros, nunca cuáles ni lo buscado (debug: es cada lista que pide la página)
    filters = {k for k in request.args if k not in ("page", "size", "sort", "ind_lang", "facets", "q")}
    log.debug("List | results=%s rows=%s page=%s per_page=%s filters=%s search=%s", out.get("total"),
              len(out.get("rows") or ()), out.get("page"), out.get("size"), len(filters),
              "yes" if request.args.get("q", "").strip() else "no")
    return jsonify(out)


@bp.get("/api/strategies/<strategy_id>")
@public
def strategy(strategy_id):
    out = search.strategy(shop().catalogue, strategy_id, text_language())
    if out.get("id") != strategy_id:   # un carrito o una dirección de la tienda de antes: la página la cambia
        log.debug("Strategy asked for by its old alias: served by its id | strategy=%s", out.get("id"))
    return jsonify(out)


@bp.get("/api/bundles")
@public
def bundles():
    return jsonify(search.bundles(shop().catalogue, shop().settings))


@bp.get("/api/fx")
@public
def fx():
    out = media.fx(shop().settings)
    if out.get("source") == "example" and not _said.get("fx_example"):
        # una vez por proceso: el «≈» sale con los de ejemplo del repo hasta que corra la tarea fx_update
        _said["fx_example"] = True
        log.info("FX rates: the repo's sample, no daily rates yet (the fx_update task)")
    return jsonify(out)


@bp.get("/thumbs/<stem>.webp")
@public
def thumb(stem):
    try:
        path = media.thumb(shop().settings, stem)
    except KeyError:
        # sin log: no es un gráfico del catálogo (un enlace viejo, un robot), y la respuesta lo dice
        return jsonify({"error": "errNotFound"}), 404
    except OSError as e:
        # su gráfico ya no está (un import --prune con la tienda en marcha) o está roto: hasta el 14-11-2026, un 500
        log.warning("Thumbnail not made | chart=%s | %s: %s", stem, type(e).__name__, e.strerror or e)
        return jsonify({"error": "errNotFound"}), 404
    if path is None:
        return redirect(f"/static/assets/charts/{stem}.png", code=307)
    response = send_file(path, mimetype="image/webp", conditional=True)
    response.headers.update(FOREVER)
    return response


# ── comprar ──────────────────────────────────────────────────────────────────

def owned_now() -> set:
    """Las claves de lo que ya tiene la cuenta con la sesión abierta, lo de Mis estrategias (sus compras y sus
    gratis, y las de sus correos demostrados): suelta, no se vende otra vez (E8). Sin sesión, nada. Una que sólo tiene
    gratis y ya es de pago es suya mientras su enlace sirve; después, no (no se renueva: errNoLongerFree), y se puede
    comprar (2026-11-15; hasta entonces se quedaba sin poder comprarla)."""
    uid = user_id()
    return mine.held(shop(), uid, proofs.proven(uid), own=current_user.email) if uid is not None else set()


def _guarded(cart: dict, price):
    """El presupuesto (o el pedido) de un carrito con su código, sin que sirva para adivinar códigos: una IP que ya
    probó CODE_LIMIT códigos que no valen recibe 429 con cualquier código, también uno que vale, hasta que corre la
    ventana; sin código, el presupuesto sale igual."""
    ip = client_key()
    if cart["code"] and shop().limits["code"].full(ip):
        raise Refusal("errTooMany", 429)
    out = price()
    status = out.code_status if hasattr(out, "code_status") else out.get("code_status")
    if status == "invalid":
        shop().limits["code"].hit(ip)
        if shop().limits["code"].full(ip):
            # una vez por ventana (después, el 429 de arriba): sin la IP, y nunca el código
            log.warning("Discount codes: a network hit the cap of invalid codes (guessing them?) | cap=%s "
                        "window_s=%s", shop().limits["code"].limit, shop().limits["code"].window)
    return out


@bp.post("/api/quote")
@public
def quote():
    cart = orders.cart_of(request.get_json(silent=True))
    out = _guarded(cart, lambda: orders.priced(shop(), cart, owned_now())).as_dict()
    # debug: corre con cada cambio del carrito; el código, nunca (sólo si se aplicó)
    log.debug("Quote | strategies=%s bundles=%s pack=%s code=%s total=%s", len(out.get("items") or ()),
              len(out.get("bundles") or ()), "yes" if out.get("pack") else "no", out.get("code_status") or "none",
              out.get("total"))
    return jsonify(out)


@bp.post("/api/orders")
@public
def create_order():
    """El pedido de PayPal. El navegador recibe (o conserva) la cookie de quien compra: sólo él ve los
    enlaces del recibo, además de la cuenta que compra con la sesión abierta."""
    cart = orders.cart_of(request.get_json(silent=True))
    buyer = orders.buyer_token(request.cookies.get(BUYER_COOKIE))
    if buyer != request.cookies.get(BUYER_COOKIE):
        log.debug("Buyer cookie, new in this browser")
    user = signed_in()
    created = _guarded(cart, lambda: orders.create(
        shop(), cart, buyer, return_url=link("edgefolio.thanks"), cancel_url=link("edgefolio.index", checkout="cancel"),
        user_id=user.id if user else None, email=user.email if user else "", owned=owned_now()))
    response = jsonify(created)
    response.set_cookie(BUYER_COOKIE, buyer, max_age=orders.BUYER_DAYS * 86400, path="/", httponly=True,
                        samesite="Lax", secure=bool(current_app.config.get("SESSION_COOKIE_SECURE", True)))
    return response


@bp.post("/api/orders/<paypal_id>/capture")
@public
def capture(paypal_id):
    """El cobro, y el recibo. ``paid_now``: este cobro es el que pagó el pedido (el navegador que vuelve de
    PayPal vacía entonces su carrito); abrir otra vez la página de gracias, o en otro navegador, no lo toca."""
    paid_now = []

    def on_paid(order):
        paid_now.append(order)
        _email_receipt(order)

    order = orders.capture(shop(), paypal_id, on_paid=on_paid)
    uid = user_id()
    why = orders.link_access(order, request.cookies.get(BUYER_COOKIE), uid, proofs.proven(uid))
    see = bool(why)
    if see:
        log.info("Receipt with links | order=%s by=%s user_id=%s", paypal_id, why, uid or "-")
    else:
        # quien tiene el id del pedido (va en la dirección de vuelta de PayPal) ve el recibo, no los enlaces
        log.info("Receipt without links: neither the buying browser nor its account | order=%s user_id=%s", paypal_id,
                 uid or "-")
    return jsonify({**orders.receipt(shop(), order, see), "paid_now": bool(paid_now)})


def _email_receipt(order):
    """En el idioma de la página que cobra. Sin dirección pública que dar (producción sin
    ZLECITOOL_PUBLIC_URL) no sale: lo pagado ya está pagado, y la página de gracias lo enseña igual."""
    mine = external_url("edgefolio.mine_page", trusted_host_ok=False)
    if mine is None:
        log.warning("Receipt not sent: ZLECITOOL_PUBLIC_URL missing | order=%s", order.paypal_id)
        return
    orders.email_receipt(shop(), order, request_language(), mine, send_mail)
    if order.email:   # sin correo en el pedido no sale ninguno (orders.email_receipt)
        log.info("Receipt mailed | order=%s lang=%s", order.paypal_id, request_language())


# ── descargar ────────────────────────────────────────────────────────────────

def _attachment(data: bytes, mimetype: str, name: str) -> Response:
    return Response(data, mimetype=mimetype,
                    headers={**PRIVATE, "Content-Disposition": f'attachment; filename="{name}"'})


# Antes que /<token>: "all" nunca es un token.
def _opened_in_the_browser() -> bool:
    """Un enlace de descarga abierto en la pestaña (un clic en la página, el enlace de un correo), no pedido
    por un script: entonces un rechazo vuelve a la tienda, no a una página con el JSON."""
    if request.headers.get("Sec-Fetch-Dest") == "document":
        return True
    return request.accept_mimetypes.best_match(["application/json", "text/html"]) == "text/html"


def _download(make):
    try:
        return make()
    except Refusal as refusal:
        if not _opened_in_the_browser():
            raise
        _log_refusal(refusal)   # no pasa por el manejador: redirige
        # a Mis estrategias, que da un enlace nuevo; sin sesión, a la tienda: el aviso, traducido allí
        where = "/mine" if signed_in() else "/"
        return redirect(f"{where}?link={refusal.key}", code=303)


def _looked_at(tokens: list):
    """Un HEAD: Flask lo contesta con la vista del GET, que gasta una descarga, y los escáneres de correo y las
    vistas previas de un enlace piden así: tres HEAD dejaban 7 de las 10 antes del primer clic. Sólo mira."""
    downloads.usable(shop(), tokens)
    log.info("Link checked without spending it (HEAD: a mail scanner, a preview) | links=%s", len(tokens))
    response = current_app.response_class(status=200)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@bp.get("/api/download/all")
@public
def download_all():
    def make():
        if request.method == "HEAD":
            return _looked_at(request.args.getlist("t"))
        data, name = downloads.all_in_one(shop(), request.args.getlist("t"))
        return _attachment(data, "application/zip", name)
    return _download(make)


@bp.get("/api/download/<token>")
@public
def download(token):
    def make():
        if request.method == "HEAD":
            return _looked_at([token])
        fmt = request.args.get("format", "pine")
        if fmt not in ("pine", "zip"):   # sin el valor: es de la dirección
            log.info("Download: a format that is neither pine nor zip, serving the .pine")
        data, mimetype, name = downloads.one(shop(), token, fmt)
        return _attachment(data, mimetype, name)
    return _download(make)


# ── gratis, por correo ───────────────────────────────────────────────────────

@bp.post("/api/free")
@public
def free_claim():
    b = body()
    item = text_field(b, "id", 200)
    s = shop().catalogue.resolve(item)
    if not s:
        raise Refusal("errUnknownStrategy", 400)
    if s.price != 0:
        raise Refusal("errNotFree", 400)
    if not s.for_sale:   # taken off the shop (listed.json): whoever has it renews it in Mis estrategias
        log.info("A free strategy taken off sale is not given | strategy=%s", s.id)
        raise Refusal("errUnknownStrategy", 400)
    email = email_of(b.get("email"))
    news = b.get("news", False)
    if not isinstance(news, bool):
        raise Refusal("errRequest", 400, field="news")
    limited("free")
    uid = user_id()
    if uid is not None and email != (current_user.email or "").strip().lower():
        # regla 11: no sale en Mis estrategias hasta que la cuenta demuestre esa dirección (sin ella en el log)
        log.info("Free strategy to an address other than the account's | user_id=%s strategy=%s", uid, s.id)
    who = f"u:{uid}" if uid is not None else f"ip:{client_key()}"
    return jsonify(free.claim(shop(), s, email, news, request_language(), link, send_mail, user_id=uid, requester=who,
                              secret=current_app.secret_key))


@bp.get("/api/news/confirm")
@public
def confirm_news():
    """El enlace del correo de la descarga gratis: desde ahora, a esa dirección se le pueden mandar novedades."""
    token = request.args.get("token", "")
    if not 0 < len(token) <= 200:
        log.info("Newsletter not confirmed: the link is not shaped like ours")
    done = free.confirm_news(token) if 0 < len(token) <= 200 else None
    return redirect("/?news=confirmed" if done else "/?news=expired", code=303)


@bp.get("/api/news/unsubscribe")
@public
def unsubscribe_news():
    """El enlace de baja de cada correo de novedades: la dirección deja de estar en la lista (se borra su fila). Va por
    GET, como en cualquier correo: un escáner que lo abra sólo puede dar de baja, nunca de alta."""
    free.unsubscribe(request.args.get("t", ""), current_app.secret_key)
    return redirect("/?news=unsubscribed", code=303)


# ── quién es ─────────────────────────────────────────────────────────────────

@bp.get("/api/me")
@public
def me():
    user = signed_in()
    collection = shop().settings.collection_users.get(user.id) if user else None
    if collection and collection not in shop().catalogue.collections:
        # a name COLLECTION_USERS kept and the catalogue no longer has: its list would be a 400
        log.warning("COLLECTION_USERS names a collection the catalogue lacks | user_id=%s", user.id)
        collection = None
    if collection:
        log.debug("Account with a collection of its own: the shop starts with it | user_id=%s collection=%s",
                  user.id, collection)
    return jsonify({"email": user.email if user else None, "collection": collection})


# ── Mis estrategias (con sesión) ─────────────────────────────────────────────

def _proven():
    return proofs.proven(current_user.id)


@bp.get("/api/mine")
def my_strategies():
    emails = _proven()
    if current_user.email not in emails:
        # regla 11: lo hecho sin cuenta con ese correo no sale hasta demostrarlo (la página ofrece hacerlo)
        log.debug("My strategies without guest purchases: the account's email is unproven | user_id=%s",
                  current_user.id)
    out = mine.listing(shop(), current_user.id, current_user.email, emails,
                       proof_needed=current_user.email not in emails)
    log.debug("My strategies | user_id=%s strategies=%s favourites=%s proven_emails=%s", current_user.id,
              len(out["items"]), len(out["favourites"]), len(emails))
    return jsonify(out)


@bp.post("/api/mine/renew")
def renew():
    item = text_field(body(), "id", 200)
    return jsonify(mine.renew(shop(), current_user.id, _proven(), item, own=current_user.email))


@bp.get("/api/mine/<item_id>/script")
def script(item_id):
    path = mine.script_path(shop(), current_user.id, _proven(), item_id, own=current_user.email)
    # el script de pago entero, como una descarga (sin gastar ninguna): el árbol del propietario
    log.info("Full script, to its owner | user_id=%s strategy=%s", current_user.id,
             shop().catalogue.resolve(item_id).id)
    return Response(path.read_text(encoding="utf-8", errors="replace"), mimetype="text/plain",
                    headers=PRIVATE)


@bp.post("/api/mine/proofs")
def ask_proof():
    """Manda el enlace que demuestra que un correo es de esta cuenta. La misma respuesta siempre: no dice
    si con ese correo se compró algo."""
    b = body()
    email = email_of(b.get("email") or current_user.email)
    limited("proof")
    if email != (current_user.email or "").strip().lower():
        # la de una compra sin cuenta, normalmente; sin ninguna de las dos en el log
        log.info("Email proof for an address other than the account's | user_id=%s", current_user.id)
    # y por dirección, de cualquier cuenta: la misma respuesta, sin correo, si esa dirección ya recibió los suyos
    capped = shop().limits["proof_to"].full(email)
    token = proofs.request(current_user.id, email) if not capped else None
    if capped:
        log.info("Email proof not sent | user_id=%s reason=address_cap", current_user.id)
    if token:
        shop().limits["proof_to"].hit(email)
    if token:
        texts, lang = shop().texts, request_language()
        url = external_url("edgefolio.mine_page", trusted_host_ok=False, proof=token)
        if url is None:
            log.warning("Email proof not sent: ZLECITOOL_PUBLIC_URL missing | user_id=%s", current_user.id)
            proofs.forget(current_user.id, token)
            raise Refusal("errLater", 503)
        send_mail(email, texts.get("mailProofSubject", lang),
                  texts.get("mailProofBody", lang, link=url, account=current_user.email, hours=proofs.PROOF_HOURS),
                  kind="edgefolio-proof")
    return jsonify({"sent": True})


@bp.post("/api/mine/proofs/peek")
def peek_proof():
    """De qué correo es el enlace, para que la página pregunte; el enlace sigue valiendo. Uno usado,
    caducado o de otra cuenta no es de nadie ({"email": null}): una respuesta, no un error."""
    token = text_field(body(), "token", 200, default="")
    email = proofs.peek(current_user.id, token)
    if email is None:
        # la respuesta es {"email": null}, no un error: de otra cuenta, usado o caducado
        log.info("Email proof: the link is not valid for this account | user_id=%s", current_user.id)
    else:
        # abrir el enlace no lo gasta: lo gasta «Sí, es mío» (un lector de correo también lo abre)
        log.info("Email proof: link opened, not confirmed yet | user_id=%s", current_user.id)
    return jsonify({"email": email})


@bp.post("/api/mine/proofs/confirm")
def confirm_proof():
    token = text_field(body(), "token", 200, default="")
    email = proofs.confirm(current_user.id, token)
    if not email:
        raise Refusal("errProofExpired", 400)
    return jsonify({"email": email})


@bp.put("/api/favourites/<item_id>")
def put_favourite(item_id):
    raw = request.get_json(silent=True)
    alerts_on = mine.alerts_of(json_object({} if raw is None and not request.data else raw))
    return jsonify(mine.set_favourite(shop(), current_user.id, current_user.email, request_language(), item_id,
                                      alerts_on))


@bp.delete("/api/favourites/<item_id>")
def delete_favourite(item_id):
    return jsonify(mine.delete_favourite(shop(), current_user.id, item_id))
