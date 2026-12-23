# app/tests/test_auth.py
import pytest

EMAIL = "admin@example.com"      # must match your seeder
PASSWORD = "admin123"
MOBILE = {"X-Client": "mobile"}


def login(client, email=EMAIL, password=PASSWORD, headers=None):
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},   # form data
        headers=headers,
    )


def test_login_web(client):
    r = login(client)

    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert "access_token" in body["data"]
    assert "refresh_token" not in body["data"]
    assert "refresh_token" in r.cookies


def test_login_mobile(client):
    r = login(client, headers=MOBILE)

    assert r.status_code == 200
    data = r.json()["data"]
    assert "access_token" in data
    assert "refresh_token" in data
    assert "refresh_token" not in r.cookies


@pytest.mark.parametrize(
    "email, password",
    [(EMAIL, "wrong"), ("nobody@example.com", "x")],
)
def test_login_invalid_credentials(client, email, password):
    r = login(client, email, password)

    assert r.status_code == 401
    assert r.json()["message"] == "Invalid email or password"


def test_login_missing_fields(client):
    r = client.post("/auth/login", data={})

    assert r.status_code == 422
    assert {"username", "password"} <= r.json()["errors"].keys()


def test_refresh_web(client):
    login(client)                          # client keeps the cookie

    r = client.post("/auth/refresh")

    assert r.status_code == 200
    assert "access_token" in r.json()["data"]
    assert "refresh_token" not in r.json()["data"]


def test_refresh_mobile_rotates_token(client):
    old = login(client, headers=MOBILE).json()["data"]["refresh_token"]
    headers = {**MOBILE, "refresh_token": old}

    first = client.post("/auth/refresh", headers=headers)
    reused = client.post("/auth/refresh", headers=headers)

    assert first.status_code == 200
    assert first.json()["data"]["refresh_token"] != old
    assert reused.status_code == 401


def test_refresh_without_token(client):
    r = client.post("/auth/refresh")

    assert r.status_code == 401
    assert r.json()["message"] == "Refresh token missing"