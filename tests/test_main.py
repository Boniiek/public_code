import pytest
from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "v0.1.0")

    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "v0.1.0"}


@pytest.mark.parametrize(
    ("release", "expected_quote"),
    [
        ("v0.1.0", {"total": 1250}),
        ("v0.2.0", {"amount": 1250}),
        ("v0.3.0", {"total": 1250, "amount": 1250}),
    ],
)
def test_quote_matches_its_release(monkeypatch, release, expected_quote):
    monkeypatch.setenv("APP_VERSION", release)

    response = client.get("/quote")

    assert response.status_code == 200
    assert response.json() == expected_quote
