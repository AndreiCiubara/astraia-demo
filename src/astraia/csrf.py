"""Minimal CSRF protection: a per-session token that every unsafe request must echo back.

Small enough to read in one sitting, so it needs no extra dependency.
"""

from __future__ import annotations

import hmac
import secrets

from flask import Flask, abort, current_app, request, session

FIELD = "csrf_token"
_SESSION_KEY = "_csrf"
_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def token() -> str:
    if _SESSION_KEY not in session:
        session[_SESSION_KEY] = secrets.token_urlsafe(32)
    return session[_SESSION_KEY]


def _protect() -> None:
    if request.method in _SAFE_METHODS or not current_app.config.get("CSRF_ENABLED", True):
        return
    sent = request.form.get(FIELD, "")
    expected = session.get(_SESSION_KEY, "")
    if not expected or not hmac.compare_digest(sent, expected):
        abort(400, description="Sessione scaduta o richiesta non valida. Ricarica la pagina e riprova.")


def init_app(app: Flask) -> None:
    app.jinja_env.globals["csrf_token"] = token
    app.before_request(_protect)
