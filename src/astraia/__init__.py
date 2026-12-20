"""Astraia: guided CSRD sustainability reporting for small and mid-sized companies."""

from __future__ import annotations

import os
from typing import Any

from flask import Flask
from markupsafe import Markup, escape
from werkzeug.wrappers import Response

from . import csrf
from .models import db
from .report import format_input, format_money, format_number

__version__ = "0.2.0"

_DEV_SECRET = "dev-only-change-me"


def nl2br(value: Any) -> Any:
    """Escape user text first, then turn newlines into <br>, so answers cannot inject HTML."""
    if not isinstance(value, str):
        return value
    return Markup(escape(value).replace("\n", Markup("<br>\n")))


def _security_headers(response: Response) -> Response:
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    return response


def create_app(config: dict[str, Any] | None = None, instance_path: str | None = None) -> Flask:
    """Build the app. Data lives in `./instance` unless `ASTRAIA_INSTANCE_PATH` says otherwise."""
    instance_path = (
        instance_path or os.environ.get("ASTRAIA_INSTANCE_PATH") or os.path.join(os.getcwd(), "instance")
    )
    app = Flask(__name__, instance_path=os.path.abspath(instance_path), instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.update(
        SECRET_KEY=os.environ.get("ASTRAIA_SECRET_KEY", _DEV_SECRET),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "ASTRAIA_DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "astraia.db")
        ),
        CSRF_ENABLED=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(config or {})
    if app.config["SECRET_KEY"] == _DEV_SECRET and not (app.debug or app.testing):
        app.logger.warning("ASTRAIA_SECRET_KEY is not set: using the development key.")

    app.json.sort_keys = False  # keep the export in ESRS order
    db.init_app(app)
    csrf.init_app(app)
    app.jinja_env.filters.update(nl2br=nl2br, number=format_number, money=format_money, input=format_input)
    app.after_request(_security_headers)

    from .cli import register as register_cli
    from .views import bp

    app.register_blueprint(bp)
    register_cli(app)

    with app.app_context():
        db.create_all()
    return app
