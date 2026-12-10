def login(client, email, password):
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},   # form data, not json=
    )


def test_login_success(client):
    r = login(client, "admin@example.com", "admin123")
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password(client):
    r = login(client, "admin@example.com", "wrong")
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = login(client, "nobody@example.com", "x")
    assert r.status_code == 401


def test_login_missing_fields(client):
    r = client.post("/auth/login", data={})
    assert r.status_code == 422

def test_first(client):
    r = client.post("/users", json={"email": "a@test.com"})
    assert r.status_code == 201

def test_second(client):      # same email again
    r = client.post("/users", json={"email": "a@test.com"})
    assert r.status_code == 201