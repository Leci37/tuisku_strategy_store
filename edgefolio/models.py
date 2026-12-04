# -*- coding: utf-8 -*-
"""Las tablas de la tienda, en la base de datos común (la del núcleo), todas con el prefijo edgefolio_.

Las cuentas son las del núcleo (core_user): una fila que es de alguien apunta a core_user.id y nunca
lee ni escribe esa tabla. Quien compra sin cuenta deja su pedido sin user_id; ese pedido se le enseña a
una cuenta sólo cuando la cuenta ha demostrado que el correo del pedido es suyo (EmailProof): el núcleo
no comprueba el correo de quien se da de alta, y cualquiera podría registrarse con el de otra persona.

Los enlaces de un solo uso (la confirmación de las novedades, la de un correo) se guardan sólo como hash.
"""
from __future__ import annotations

from zlecitool_core.db import db, utcnow


class Order(db.Model):
    """A PayPal order: what was bought, the total the server worked out and how it ended."""

    __tablename__ = "edgefolio_order"

    paypal_id = db.Column(db.String(64), primary_key=True)
    #: La cuenta que compró con la sesión abierta; vacío si se compró sin cuenta.
    user_id = db.Column(db.Integer, db.ForeignKey("core_user.id"), nullable=True, index=True)
    items = db.Column(db.JSON, nullable=False)                    # las claves de las estrategias
    code = db.Column(db.String(64), nullable=False, default="")   # el código aplicado
    total = db.Column(db.String(20), nullable=False)
    currency = db.Column(db.String(3), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="CREATED")   # CREATED, PAID, FAILED
    payer = db.Column(db.String(254), nullable=False, default="")          # lo que dice PayPal
    #: El correo de la cuenta que compró o, sin cuenta, el de PayPal (en minúsculas).
    email = db.Column(db.String(254), nullable=False, default="", index=True)
    lines = db.Column(db.JSON, nullable=False)                    # lo cobrado, línea a línea
    #: SHA-256 de la cookie del navegador que hizo el pedido: sólo él ve los enlaces del recibo.
    buyer_hash = db.Column(db.String(64), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class Download(db.Model):
    """A download link for one strategy of a paid order (and the ones that renew it)."""

    __tablename__ = "edgefolio_download"

    token = db.Column(db.String(64), primary_key=True)
    paypal_id = db.Column(db.String(64), db.ForeignKey("edgefolio_order.paypal_id"), nullable=False, index=True)
    item_key = db.Column(db.String(200), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    count = db.Column(db.Integer, nullable=False, default=0)
    version = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class FreeClaim(db.Model):
    """A free strategy sent to an email: the link goes in the mail, never in the response."""

    __tablename__ = "edgefolio_free_claim"

    token = db.Column(db.String(64), primary_key=True)
    #: La cuenta que la pidió con la sesión abierta; vacío si se pidió sin cuenta.
    user_id = db.Column(db.Integer, db.ForeignKey("core_user.id"), nullable=True, index=True)
    email = db.Column(db.String(254), nullable=False, index=True)
    item_key = db.Column(db.String(200), nullable=False)
    news = db.Column(db.Boolean, nullable=False, default=False)   # si marcó la casilla de novedades
    consent_at = db.Column(db.DateTime, nullable=False)          # cuándo la pidió
    expires_at = db.Column(db.DateTime, nullable=False)
    count = db.Column(db.Integer, nullable=False, default=0)
    version = db.Column(db.Integer, nullable=False, default=1)
    lang = db.Column(db.String(8), nullable=False, default="")
    #: Quién la pidió (el hash de «u:<cuenta>» o de «ip:<IP o red /64>»): el tope del día de una dirección se cuenta
    #: por quien pide, y así nadie deja a otro sin las suyas (2026-11-15). Vacío en las de antes. Admite vacío: el
    #: núcleo (0.35) la añade a la tabla al arrancar.
    requester_hash = db.Column(db.String(64), nullable=True)


class Subscriber(db.Model):
    """Someone who asked for the newsletter: it only counts once confirmed from the mail (double opt-in)."""

    __tablename__ = "edgefolio_subscriber"

    email = db.Column(db.String(254), primary_key=True)
    news = db.Column(db.Boolean, nullable=False, default=True)
    consent_at = db.Column(db.DateTime, nullable=False)          # cuándo marcó la casilla
    source = db.Column(db.String(20), nullable=False)
    lang = db.Column(db.String(8), nullable=False, default="")
    token_hash = db.Column(db.String(64), nullable=False, default="", index=True)
    confirmed_at = db.Column(db.DateTime, nullable=True)         # vacío hasta que confirma


class Favourite(db.Model):
    """An account's favourites, with their alerts (new version, price drop, in a bundle)."""

    __tablename__ = "edgefolio_favourite"

    user_id = db.Column(db.Integer, db.ForeignKey("core_user.id"), primary_key=True)
    item_key = db.Column(db.String(200), primary_key=True)
    alerts = db.Column(db.JSON, nullable=False)
    #: El correo de la cuenta y el idioma de la página al guardarla: a dónde y en qué idioma van sus avisos
    #: (el trabajo diario no tiene petición ni puede leer core_user).
    email = db.Column(db.String(254), nullable=False, default="")
    lang = db.Column(db.String(8), nullable=False, default="en")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class AlertState(db.Model):
    """Each strategy as it was at the last alerts run: a change is alerted once."""

    __tablename__ = "edgefolio_alert_state"

    item_key = db.Column(db.String(200), primary_key=True)
    version = db.Column(db.Integer, nullable=False)
    price = db.Column(db.String(20), nullable=False)
    bundles = db.Column(db.JSON, nullable=False)                  # las claves de los lotes en que está
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class TaskDone(db.Model):
    """Each run of the core's clock that a shop task already did (``"schedule"`` in tool.json: fx_update,
    send_alerts, purge). A run can repeat (a process that dies as it ends, ``flask zt task run``): the repeat finds
    it here and does nothing. It is written in the same transaction as what the task changes."""

    __tablename__ = "edgefolio_task_done"

    #: ``run.key``: «edgefolio:<tarea>:<vez>», la misma en cada repetición de la misma vez.
    run_key = db.Column(db.String(80), primary_key=True)
    task = db.Column(db.String(32), nullable=False)
    #: Cuándo tocaba (``run.scheduled_for``), no cuándo corrió.
    scheduled_for = db.Column(db.DateTime, nullable=False)
    #: Lo que hizo, en cifras (cuántos correos, de qué día son los cambios): nunca un correo ni un nombre.
    result = db.Column(db.JSON, nullable=False)
    done_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class EmailProof(db.Model):
    """That an account has proven an email is its own: it opened the link it was sent and confirmed it.

    Until then the row waits with that link's hash (``verified_at`` empty). An account sees the guest
    orders and free downloads made with an email only when that email is here, confirmed, and its own.
    """

    __tablename__ = "edgefolio_email_proof"
    __table_args__ = (db.UniqueConstraint("user_id", "email", name="edgefolio_email_proof_user_email"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("core_user.id"), nullable=False, index=True)
    email = db.Column(db.String(254), nullable=False, index=True)
    token_hash = db.Column(db.String(64), nullable=False, default="", index=True)
    requested_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    verified_at = db.Column(db.DateTime, nullable=True)


class Mailbox(db.Model):
    """One row per address the shop writes to. It keeps nothing but when: so that what is counted per
    address (a day's free downloads) is counted and written at once, also with concurrent requests and
    several processes (its row is locked, in SQLite and in Postgres)."""

    __tablename__ = "edgefolio_mailbox"

    email = db.Column(db.String(254), primary_key=True)
    first_seen_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    last_seen_at = db.Column(db.DateTime, nullable=False, default=utcnow)
