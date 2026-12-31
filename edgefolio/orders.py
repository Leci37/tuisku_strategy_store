# -*- coding: utf-8 -*-
"""Comprar: el precio de un carrito (sólo aquí, nunca en el navegador), el pedido de PayPal, el cobro
con la comprobación del importe y el recibo con sus enlaces.

Cobrar sólo toma el dinero que quien compra aprobó en PayPal, así que cualquiera con el id del pedido
puede pedirlo (va en la dirección de vuelta de PayPal). Los enlaces del recibo, en cambio, sólo van al
navegador que hizo el pedido (su cookie de quien compra), a la cuenta que lo hizo con la sesión abierta
o, si se compró sin cuenta, a una cuenta que ha demostrado que el correo del pedido es suyo. Cualquier
otro recibe el recibo sin ellos (``links_hidden``).

El primer cobro de un pedido manda además su recibo por correo (la «factura por correo» de la fila de
confianza bajo el botón de pagar) al correo del pedido: el de la cuenta, o el de quien pagó en PayPal.
"""
from __future__ import annotations

import hmac
import logging
import re
import secrets
from datetime import timedelta
from decimal import Decimal
from typing import Callable, Iterable, Optional
from urllib.parse import urlencode

from sqlalchemy import update

from zlecitool_core.db import db, utcnow
from zlecitool_core.privacy import closed

from . import pricing
from .models import Download, Order
from .paypal import PayPalError
from .web import Refusal, digest, json_object, list_field, text_field

log = logging.getLogger(__name__)

BUYER_DAYS = 30
BUYER_TOKEN = re.compile(r"^[A-Za-z0-9_-]{32,64}$")  # lo que da secrets.token_urlsafe(32)


def norm(email: str) -> str:
    return (email or "").strip().lower()


# ── el carrito ───────────────────────────────────────────────────────────────

def cart_of(body) -> dict:
    """Lo único que manda el navegador: ids, claves de lotes, el pack y el código tecleado."""
    body = json_object(body)
    return {"items": list_field(body, "items", 500), "bundles": list_field(body, "bundles", 50),
            "pack": list_field(body, "pack", 50), "code": text_field(body, "code", 64, default="")}


def strategies(catalogue, ids: list) -> list:
    """The cart's strategies. A buyer's collection (the catalogue's "collection" column) is not for sale: it is
    given to its accounts (``gift``), and with PayPal in fake mode a sale would give it to anyone. Nor is one that
    listed.json leaves out: whoever bought it before keeps it (downloads and Mis estrategias do not ask here)."""
    found, unknown = [], []
    for item_id in ids:
        s = catalogue.resolve(item_id)
        if s is not None and s.summary["collection"]:
            log.info("A collection's strategy is not sold | strategy=%s collection=%s", s.id, s.summary["collection"])
            s = None
        elif s is not None and not s.listed:
            log.info("A strategy taken off sale is not sold | strategy=%s", s.id)
            s = None
        (found if s else unknown).append(s or item_id)
    if unknown:
        raise Refusal("errUnknownItems", 400, items=unknown[:20])
    return found


def priced(shop, cart: dict, owned: Iterable[str] = ()) -> pricing.Quote:
    """El presupuesto del carrito. ``owned``: las claves de lo que ya tiene la cuenta con la sesión abierta (lo de
    Mis estrategias): una de ellas, suelta, no se cobra otra vez (409 ``errAlreadyOwned`` con sus ids, como los
    mandó el navegador, que las quita del carrito). En un lote o en el pack, sí: son otra oferta (decisión del
    dueño, E8)."""
    catalogue, settings = shop.catalogue, shop.settings
    unknown = [k for k in cart["bundles"] if k not in catalogue.bundles]
    if unknown:
        raise Refusal("errUnknownBundles", 400, bundles=unknown[:20])
    pack = strategies(catalogue, cart["pack"])
    if pack and (len({s.key for s in pack}) != settings.pack_size or any(s.price <= 0 for s in pack)):
        raise Refusal("errPackSize", 400, vars={"n": settings.pack_size})
    bundles = [catalogue.bundles[k] for k in cart["bundles"]]
    twice = pricing.overlap(bundles, pack)
    if twice:
        raise Refusal("errBundleOverlap", 400, items=[s.id for s in twice][:20])
    items = strategies(catalogue, cart["items"])
    if not (items or cart["bundles"] or pack):
        raise Refusal("errCartEmpty", 400)
    owned = set(owned)
    if owned:
        # la que va también en un lote o en el pack elegidos no se cobra suelta (pricing.quote): no cuenta
        covered = {s.key for b in bundles for s in b.items} | {s.key for s in pack}
        again = [raw for raw, s in zip(cart["items"], items) if s.key in owned and s.key not in covered]
        if again:
            raise Refusal("errAlreadyOwned", 409, items=list(dict.fromkeys(again)))
    return pricing.quote(items, cart["code"], settings, bundles, pack)


# ── el pedido ────────────────────────────────────────────────────────────────

def buyer_token(cookie: Optional[str]) -> str:
    """La cookie de quien compra de este navegador, la misma para sus pedidos siguientes; una que no
    tiene la forma de las nuestras se cambia por otra."""
    return cookie if cookie and BUYER_TOKEN.match(cookie) else secrets.token_urlsafe(32)


def create(shop, cart: dict, buyer: str, return_url: str, cancel_url: str, user_id: Optional[int] = None,
           email: str = "", owned: Iterable[str] = ()) -> dict:
    """El pedido de PayPal por el total del servidor; ``buyer`` es la cookie del navegador (se guarda su
    hash) y ``user_id``/``email``/``owned``, la cuenta si se compra con la sesión abierta y lo que ya tiene."""
    q = priced(shop, cart, owned)
    if q.total <= 0:
        raise Refusal("errNothingToPay", 400)
    keys = [s.key for s in q.strategies]
    try:
        created = shop.paypal.create_order(q.total, shop.settings.currency, reference=f"edgefolio-{len(keys)}",
                                           return_url=return_url, cancel_url=cancel_url)
    except PayPalError as e:
        log.warning("PayPal did not create the order | strategies=%s total=%s currency=%s | %s", len(keys), q.total,
                    shop.settings.currency, e)
        raise Refusal("errPayPal", 502, detail=str(e)) from e
    db.session.add(Order(paypal_id=created.id, user_id=user_id, items=keys,
                         code=q.code if q.code_status == "applied" else "", total=str(q.total),
                         currency=shop.settings.currency, status="CREATED", payer="", email=norm(email),
                         lines=q.lines(), buyer_hash=digest(buyer)))
    db.session.commit()
    # el código, nunca: sólo si se aplicó
    log.info("Order created | order=%s user_id=%s strategies=%s bundles=%s pack=%s total=%s currency=%s code=%s",
             created.id, user_id or "-", len(keys), len(cart["bundles"]), "yes" if cart["pack"] else "no", q.total,
             shop.settings.currency, "yes" if q.code_status == "applied" else "no")
    return {"id": created.id, "approve_url": created.approve_url, **q.as_dict()}


def find(paypal_id: str) -> Optional[Order]:
    return db.session.get(Order, paypal_id)


def settled(shop, paypal_id: str):
    """Lo que PayPal dice que cobró de un pedido, o None si no cobró nada o no contesta."""
    try:
        return shop.paypal.settled(paypal_id)
    except PayPalError as e:
        log.warning("PayPal did not return the order | order=%s | %s", paypal_id, e)
        return None


def capture(shop, paypal_id: str, on_paid: Optional[Callable[[Order], None]] = None) -> Order:
    """Cobrar en PayPal y comprobar que se pagó el total del pedido, en su moneda. Repetirlo (un fallo de
    red) no cobra otra vez: un pedido pagado se devuelve tal cual. ``on_paid(order)`` corre una sola vez
    por pedido, en el cobro que lo pasó a pagado (el recibo por correo). El de una cuenta borrada no se
    cobra (409 ``errAccountClosed``).

    Si el cobro falla, antes de decir nada se pregunta a PayPal por el pedido: pudo cobrar sin que llegara su
    respuesta, y entonces cada intento siguiente contesta «ya cobrado» (hasta el 14-11-2026, el pedido se
    quedaba sin pagar para siempre, con «No se te ha cobrado nada»). Si no cobró, 502 ``errPayPalCapture``,
    que pide recargar la página en vez de pagar otra vez. Un cobro que PayPal deja pendiente (lo revisa)
    deja el pedido en PENDING, no en FAILED: 402 ``errPaymentPending``, y abrir otra vez la página lo pasa
    a pagado cuando PayPal lo complete."""
    order = find(paypal_id)
    if order is None:
        raise Refusal("errUnknownOrder", 404)
    if order.status == "PAID":
        # abrir otra vez la página de gracias (el historial, otro navegador): no se cobra otra vez
        log.info("Capture repeated: the order was already paid | order=%s", paypal_id)
        return order
    if order.user_id is not None and closed([order.user_id]):
        # La cuenta que lo pidió se borró mientras pagaba en PayPal: no se cobra (el dinero no se mueve y
        # PayPal deja caducar lo aprobado), y su pedido, que se queda sin correo, no vuelve a tenerlo.
        log.info("Order not captured: the account that placed it was deleted | order=%s user_id=%s", paypal_id, order.user_id)
        raise Refusal("errAccountClosed", 409)
    gone = [k for k in order.items if k not in shop.catalogue.items] if order.status == "CREATED" else []
    if gone:
        # Una estrategia del pedido salió del catálogo mientras se pagaba en PayPal: no hay script que entregar, así
        # que no se cobra (lo aprobado caduca en PayPal). Hasta el 14-11-2026 se cobraba el total y no se entregaba.
        log.warning("Order not captured: strategies left the catalogue during payment | order=%s missing=%s "
                    "of=%s", paypal_id, len(gone), len(order.items))
        raise Refusal("errStrategyGone", 409)
    try:
        cap = shop.paypal.capture(paypal_id)
    except PayPalError as e:
        cap = settled(shop, paypal_id)
        if cap is None:
            log.warning("Capture unconfirmed | order=%s | %s", paypal_id, e)
            raise Refusal("errPayPalCapture", 502, detail=str(e)) from e
        log.info("Capture PayPal had already made: taken as is | order=%s status=%s", paypal_id, cap.status)
    right = cap.amount == Decimal(order.total) and cap.currency == order.currency
    if cap.status == "PENDING" and right:
        order.status, order.payer = "PENDING", cap.payer or ""
        db.session.commit()
        log.info("Capture pending at PayPal | order=%s", paypal_id)
        raise Refusal("errPaymentPending", 402, paid=f"{cap.amount} {cap.currency} {cap.status}")
    if cap.status != "COMPLETED" or not right:
        order.status, order.payer = "FAILED", cap.payer or ""
        db.session.commit()
        log.warning("Capture mismatch: the order is FAILED | order=%s status=%s amount=%s", paypal_id,
                    cap.status, "ok" if right else "different")
        raise Refusal("errPayment", 402, paid=f"{cap.amount} {cap.currency} {cap.status}")
    # Una sola vez de CREATED a PAID, aunque lleguen dos cobros a la vez.
    paid = db.session.execute(update(Order).where(Order.paypal_id == paypal_id, Order.status != "PAID")
                              .values(status="PAID", payer=cap.payer or "")).rowcount
    if not order.email and "@" in (cap.payer or ""):
        # Sin cuenta: el correo de PayPal es con el que una cuenta podrá demostrar que el pedido es suyo.
        db.session.execute(update(Order).where(Order.paypal_id == paypal_id).values(email=norm(cap.payer)))
    db.session.commit()
    db.session.refresh(order)
    if paid:
        # sólo el cobro que lo pasó a pagado: dos a la vez dan una línea
        log.info("Order captured | order=%s user_id=%s strategies=%s total=%s currency=%s", paypal_id,
                 order.user_id or "-", len(order.items), order.total, order.currency)
    if paid and on_paid is not None:
        on_paid(order)
    return order


def money(value, currency: str) -> str:
    return f"{Decimal(value):,.2f} {currency}"


def email_receipt(shop, order: Order, lang: str, mine: str, mail) -> None:
    """El recibo: el pedido línea a línea, el total y dónde están las descargas (``mine``, la dirección
    de Mis estrategias). ``mail`` lo manda (el ``mail.send`` del núcleo, que nunca lanza): un correo que
    no sale no deshace el pago, la página de gracias y Mis estrategias lo tienen todo."""
    if not order.email:
        return  # sin log: un pedido sin correo (quien pagó no lo dio) no tiene a quién mandarlo; la página lo enseña
    settings, texts, catalogue, cur = shop.settings, shop.texts, shop.catalogue, order.currency
    lines = order.lines or {}
    out = []
    for item in lines.get("items") or []:
        s = catalogue.resolve(item["id"])
        name = f"{s.row.get('Name') or s.ticker} ({s.ticker} · {s.key_techs} · {s.interval})" if s else item["id"]
        out.append(f"{name}: {money(item['price'], cur)}")
    for b in lines.get("bundles") or []:
        bundle = catalogue.bundles.get(b["key"])
        name = f"{texts.get(bundle.name_key, lang)} ({len(bundle.items)})" if bundle else b["key"]
        out.append(f"{name}: {money(b['price'], cur)}")
    pack = lines.get("pack")
    if pack:
        out.append(f"{texts.get('packTitle', lang)} ({len(pack['ids'])}): {money(pack['price'], cur)}")
    # los días y las descargas de un enlace son ajustes: cada cuenta, con la forma que pide su número
    body = texts.get("mailReceiptBody", lang, id=order.paypal_id, lines="\n".join("- " + line for line in out),
                     total=money(order.total, cur), mine=mine, days=texts.get("linkDays", lang, n=settings.download_days),
                     downloads=texts.get("linkDownloads", lang, n=settings.max_downloads), contact=settings.contact_email)
    mail(order.email, texts.get("mailOrderSubject", lang, id=order.paypal_id), body, kind="edgefolio-receipt")


# ── los enlaces ──────────────────────────────────────────────────────────────

def issue_links(paypal_id: str, strategies_bought: Iterable, days: int) -> dict:
    """Un enlace por estrategia; otra vez para el mismo pedido, los mismos enlaces: el más nuevo de cada una
    («Conseguir un enlace nuevo» en Mis estrategias añade otro al mismo pedido, y el de antes caducó)."""
    existing, new = {}, 0
    for d in Download.query.filter_by(paypal_id=paypal_id).order_by(Download.expires_at):
        existing[d.item_key] = d.token
    for s in strategies_bought:
        if s.key not in existing:
            existing[s.key] = secrets.token_urlsafe(24)
            db.session.add(Download(token=existing[s.key], paypal_id=paypal_id, item_key=s.key,
                                    expires_at=utcnow() + timedelta(days=days), count=0, version=s.version))
            new += 1
    db.session.commit()
    if new:
        log.info("Download links | order=%s new=%s", paypal_id, new)   # los tokens, nunca
    return existing


def gift(shop, user_id: int, collection: str, days: int = 365) -> tuple:
    """A collection's strategies, given to an account (the owner, 2026-12-06: its buyer downloads them without paying):
    one PAID order of 0 per account and collection, GIFT-<collection>-<id>, so Mis estrategias lists them and their
    links download as a purchase's do. Again, the same order with the strategies added since. (order id, new)"""
    keys = [s.key for s in shop.catalogue if s.summary["collection"] == collection]
    if not keys:
        raise ValueError(f"no strategy of the collection {collection!r} in the catalogue")
    paypal_id = f"GIFT-{collection}-{user_id}"[:64]
    order = db.session.get(Order, paypal_id)
    if order is None:
        order = Order(paypal_id=paypal_id, user_id=user_id, items=[], code="", total="0.00",
                      currency=shop.settings.currency, status="PAID", payer="", email="", lines={"items": []},
                      buyer_hash="")
        db.session.add(order)
    added = [k for k in keys if k not in (order.items or [])]
    order.items = list(order.items or []) + added
    order.lines = {"items": [{"key": k, "price": "0.00", "gift": collection} for k in order.items]}
    db.session.commit()
    issue_links(paypal_id, [shop.catalogue.items[k] for k in order.items if k in shop.catalogue.items], days)
    log.info("Collection given | order=%s user_id=%s collection=%s strategies=%s new=%s", paypal_id, user_id,
             collection, len(order.items), len(added))
    return paypal_id, len(added)


def masked(email: str) -> str:
    """a•••@example.com: basta para que quien compró reconozca la dirección, y poco para los demás."""
    local, at, domain = (email or "").strip().partition("@")
    return f"{local[0]}•••@{domain}" if at and local and domain else ""


def link_access(order: Order, buyer_cookie: Optional[str], user_id: Optional[int], proven: Iterable[str]) -> str:
    """Why the receipt's links can be seen: ``"cookie"`` (the browser that bought), ``"account"`` (the account that
    placed it while signed in) or ``"email"`` (an account that proved the email of a guest order); or ``""``: they
    cannot."""
    if buyer_cookie and order.buyer_hash and hmac.compare_digest(digest(buyer_cookie), order.buyer_hash):
        return "cookie"
    if user_id is None:
        return ""
    if order.user_id is not None:
        return "account" if order.user_id == user_id else ""
    emails = set(proven)
    return "email" if emails and {order.email, norm(order.payer)} & emails else ""


def may_see_links(order: Order, buyer_cookie: Optional[str], user_id: Optional[int], proven: Iterable[str]) -> bool:
    return bool(link_access(order, buyer_cookie, user_id, proven))


def receipt(shop, order: Order, may_see: bool) -> dict:
    """La página de gracias: una fila por estrategia con sus enlaces; pedirla otra vez da los mismos."""
    settings, catalogue = shop.settings, shop.catalogue
    bought = [catalogue.items[k] for k in order.items if k in catalogue.items]
    # se hacen aunque no se enseñen aquí: Mis estrategias lista los enlaces del pedido
    links = issue_links(order.paypal_id, bought, settings.download_days)
    # quien pagó, enmascarado (b•••@empresa.com), sólo a quien puede ver los enlaces: a cualquiera con el id del
    # pedido (va en la dirección de vuelta de PayPal) le daba el dominio entero, que puede ser el de su empresa
    out = {"order_id": order.paypal_id, "status": "PAID", "total": order.total, "currency": order.currency,
           "payer": masked(order.payer) if may_see else "", "valid_days": settings.download_days,
           "max_downloads": settings.max_downloads}
    if not may_see:
        return {**out, "download_all": None, "downloads": [], "links_hidden": True}
    downloads = [{**s.as_row(), "url": f"/api/download/{links[s.key]}",
                  "zip": f"/api/download/{links[s.key]}?format=zip"} for s in bought]
    return {**out, "download_all": "/api/download/all?" + urlencode([("t", links[s.key]) for s in bought]),
            "downloads": downloads, "links_hidden": False}
