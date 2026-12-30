from ..auth.auth_test import login


def get_admin_headers(client):
    response = login(client)

    assert response.status_code == 200

    token = response.json()["data"]["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }