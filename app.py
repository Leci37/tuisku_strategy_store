# -*- coding: utf-8 -*-
"""The tool's start-up. Only start-up: what is the tool's own lives in edgefolio/.

    python app.py                                   development, at http://localhost:5105
    gunicorn -c gunicorn.conf.py "app:create_app()"  production (Procfile)

The core goes first, with init_tool(app): shared session, accounts, languages, security. Then what is the
tool's own is registered. With each new core version, init_tool turns on more without this file changing.

Two kinds of instance run from this code: the shop (the default: tool.json) and, with EDGEFOLIO_BAG_DIR, bag
mode (tool.bag.json, invite-only): one buyer's private bag of bots on its own subdomain, with none of the
shop's routes or tasks (README, «Bag mode»).
"""

import os
import sys
from pathlib import Path

from flask import Flask

from zlecitool_core import init_tool
from zlecitool_core.config import load_env_file
from zlecitool_core.db import create_tables
from zlecitool_core.privacy import add_privacy
from zlecitool_core.security import MissingSecretError
from zlecitool_core.tasks import add_task

from edgefolio.settings import BAG_FICHA, bag_dir_setting


def create_app() -> Flask:
    app = Flask(__name__)
    bag_mode = bool(bag_dir_setting())
    init_tool(app, BAG_FICHA if bag_mode else None)  # reads tool.json (bag mode: tool.bag.json), here beside it

    from edgefolio import models, tasks, your_data  # noqa: F401  (models: registers the tables before creating them)

    if bag_mode:
        from edgefolio.bag_routes import bp as bag_bp
        app.register_blueprint(bag_bp)
    else:
        from edgefolio.routes import bp
        app.register_blueprint(bp)
    # «Your data» (core 0.30): how an account's data leaves in «Descargar mis datos» and goes with «Borrar mi
    # cuenta». keep: the orders, which tax law requires, stay without their email. In bag mode the shop's tables
    # are there but empty: the same registration says so.
    add_privacy(app, export=your_data.export, erase=your_data.erase, keep=your_data.KEEP)
    if not bag_mode:
        # What runs once a day, among all processes (tool.json's "schedule"; core 0.25): the ECB rates and the
        # favourite alerts. Before, cron. The bag has none (tool.bag.json has no "schedule")
        add_task(app, "fx_update", tasks.fx_update)
        add_task(app, "send_alerts", tasks.send_alerts)
        add_task(app, "purge", tasks.purge)
    create_tables(app)
    return app


if __name__ == "__main__":
    load_env_file(Path(__file__).with_name(".env"))
    # The development server speaks http: with the Secure flag, the browser would not keep the session cookie
    # and nobody could sign in.
    os.environ.setdefault("ZLECITOOL_INSECURE_COOKIES", "1")
    try:
        application = create_app()
    except MissingSecretError as exc:
        sys.exit(f"{exc}\n\n(In development, put it in the .env: cp .env.example .env)")
    application.run(debug=True, port=int(os.environ.get("PORT", "5105")))
