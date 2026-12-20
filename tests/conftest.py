import re

import pytest

from astraia import create_app
from astraia.models import db


@pytest.fixture
def app(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
        },
        instance_path=str(tmp_path / "instance"),
    )
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


_TOKEN = re.compile(r'name="csrf_token" value="([^"]+)"')


def csrf_token(client, number: int = 1) -> str:
    page = client.get(f"/step/{number}").get_data(as_text=True)
    match = _TOKEN.search(page)
    assert match, "form has no CSRF token"
    return match.group(1)


@pytest.fixture
def submit(client):
    """POST a step the way a browser would: fetch the form first, then send its token back."""

    def _submit(number: int, **fields: str):
        token = csrf_token(client, number)
        return client.post(f"/step/{number}", data={"csrf_token": token, **fields})

    return _submit
