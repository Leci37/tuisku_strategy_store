# -*- coding: utf-8 -*-
"""Sirve Edgefolio en http://127.0.0.1:5206 para grabar el vídeo de producto
(vídeos de producto, pruebas/2026-11-29_videos_producto/BRIEF.md). Sale del servir.py de
pruebas/2026-11-24_edgefolio_video/scripts/. Todo de prueba: una carpeta de datos y una
base de datos nuevas (../datos/, borradas al empezar), el PayPal de prueba de la tienda
(PAYPAL_MODE=fake: «Pagar» va directo a Gracias, como si se hubiera pagado), la IA falsa
del núcleo (la tienda no llama a ninguna) y dos cuentas inventadas:

- usuario@pruebas.test: quien compra, con su sesión abierta (el recorrido termina en
  Mis estrategias, que pide sesión; entrar es del núcleo y no se graba);
- admin@pruebas.test: quien administra (ZLECITOOL_ADMINS), con su sesión abierta.

Las dos cookies van a ../datos/sesiones.json para el grabador. Los cambios de moneda del
día, los de ejemplo de las pruebas de la tienda (tests/conftest.py, real_app), para que en
español los precios salgan en euros con su «≈».

Los logs, en ../logs/ (el fichero del día del núcleo): al acabar se busca en ellos el
correo de las cuentas de prueba (no tiene que salir).

    ../../../../tuisku_strategy_store/.venv/Scripts/python -X utf8 servir.py

Antes de escuchar comprueba que el puerto está libre de verdad (en Windows, werkzeug
comparte un puerto ocupado sin decir nada).
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import sys
from pathlib import Path

REPO = Path(r"C:\Users\leci\Documents\tuisku\_wt_video_edgefolio")
HERE = Path(__file__).resolve().parent.parent
DATA, LOGS = HERE / "datos", HERE / "logs"
PORT = 5206
USER = "usuario@pruebas.test"
ADMIN = "admin@pruebas.test"
FX = {"base": "USD", "date": "2026-11-13", "source": "ECB via frankfurter.app",
      "rates": {"USD": 1, "EUR": 0.92, "INR": 83.5, "CNY": 7.2, "SAR": 3.75}}


def port_is_free(port: int) -> bool:
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    try:
        probe.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        probe.close()


def ours() -> dict:
    return {"ZLECITOOL_INSECURE_COOKIES": "1", "ZLECITOOL_ADMINS": ADMIN, "ZLECITOOL_LOG_DIR": str(LOGS),
            "PAYPAL_MODE": "fake", "PORT": str(PORT)}


def main() -> None:
    if not port_is_free(PORT):
        sys.exit(f"El puerto {PORT} está ocupado: no se arranca (podría ser el servidor de otra sesión).")
    shutil.rmtree(DATA, ignore_errors=True)
    DATA.mkdir(parents=True)
    LOGS.mkdir(exist_ok=True)
    sys.path.insert(0, str(REPO))
    os.chdir(REPO)
    env = ours()
    os.environ.update(env)

    from werkzeug.serving import make_server
    from zlecitool_core import testing
    from zlecitool_core.security.cookies import SESSION_COOKIE_NAME
    from zlecitool_core import current_tool

    with testing.isolated(DATA), testing.fake_ai({}):
        # testing.isolated() deja el entorno limpio al entrar: lo nuestro, otra vez.
        os.environ.update(env)
        from app import create_app
        app = testing.prepare(create_app())
        with app.app_context():
            fx = Path(current_tool().data_dir) / "fx.json"
        fx.parent.mkdir(parents=True, exist_ok=True)
        fx.write_text(json.dumps(FX), encoding="utf-8")

        buyer = testing.signed_in_client(app, email=USER)
        boss = testing.signed_in_client(app, email=ADMIN)
        (DATA / "sesiones.json").write_text(json.dumps({
            "user": USER, "admin": ADMIN,
            "user_cookie": {"name": SESSION_COOKIE_NAME, "value": buyer.get_cookie(SESSION_COOKIE_NAME).value},
            "admin_cookie": {"name": SESSION_COOKIE_NAME, "value": boss.get_cookie(SESSION_COOKIE_NAME).value},
        }), encoding="utf-8")

        server = make_server("127.0.0.1", PORT, app, threaded=True)
        print(f"listo: http://127.0.0.1:{PORT}/ (datos: {DATA})", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
