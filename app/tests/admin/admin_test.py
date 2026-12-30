import json

import pytest
from faker import Faker
from sqlalchemy import func, select

from app.modules.admin.schema import Gym
from app.modules.auth.models import Gym as GymModel
from app.modules.auth.models import User

from ..utils.helper import get_admin_headers

fake = Faker("en_IN")
URL = "/admin/gyms/"
GRAPHQL_URL = "/graphql"

# ---------- helpers ----------
def build_gym(**overrides):
    """Fresh form data on every call"""
    data = {
        "name": fake.company() + " Gym",
        "address": fake.address().replace("\n", ", "),
        "mobile_number": fake.unique.numerify("9#########"),
        "email": fake.unique.email(),
    }
    data.update(overrides)
    return data


def build_update(gym_uuid, **overrides):
    """Form data for update (no email)"""
    data = build_gym(uuid=str(gym_uuid), **overrides)
    del data["email"]
    return data


def parse_gym(response, status_code):
    assert response.status_code == status_code, response.text
    return Gym.model_validate(response.json()["data"])


# ---------- fixtures ----------
@pytest.fixture
def headers(client):
    return get_admin_headers(client)


@pytest.fixture
def create_gym(client, headers):
    def _create():
        data = build_gym()
        response = client.post(URL, data=data, headers=headers)
        return parse_gym(response, 201), data

    return _create


# ---------- positive ----------
def test_create_gym(create_gym):
    gym, data = create_gym()
    assert gym.name == data["name"]


def test_update_gym(client, headers, create_gym, db):
    gym, created = create_gym()
    data = build_update(gym.uuid)

    response = client.put(URL, data=data, headers=headers)

    updated = parse_gym(response, 200)
    assert updated.uuid == gym.uuid
    assert updated.name == data["name"]

    # gym table
    row = db.scalar(select(GymModel).where(GymModel.uuid == gym.uuid))
    assert row.name == data["name"]
    assert row.address == data["address"]
    assert row.mobile_number == data["mobile_number"]

    # users table: owner's email stays the same
    owner = db.scalar(select(User).where(User.gym_id == row.id))
    assert owner.email == created["email"]


# ---------- negative ----------
@pytest.mark.parametrize("field", ["mobile_number", "email"])
def test_create_duplicate(client, headers, create_gym, field):
    _, first = create_gym()
    data = build_gym(**{field: first[field]})

    response = client.post(URL, data=data, headers=headers)

    assert response.status_code == 409, response.text


def test_update_duplicate_mobile(client, headers, create_gym):
    _, first = create_gym()
    second, _ = create_gym()
    data = build_update(second.uuid, mobile_number=first["mobile_number"])

    response = client.put(URL, data=data, headers=headers)

    assert response.status_code == 409, response.text


@pytest.mark.parametrize("field", ["name", "address", "mobile_number", "email"])
def test_create_missing_field(client, headers, field):
    data = build_gym()
    del data[field]

    response = client.post(URL, data=data, headers=headers)

    assert response.status_code == 422, response.text

# Cache check
def test_cache_check(client, headers, db, create_gym):
    # 1. Get initial DB count
    initial_count = db.scalar(
        select(func.count()).select_from(GymModel)
    )

    # 2. First GraphQL request - cache miss
    query = {
        "query": """
            query {
                gyms {
                    uuid
                    name
                    mobileNumber
                }
            }
        """
    }

    response1 = client.post(
        GRAPHQL_URL,
        json=query,
        headers=headers,
    )

    assert response1.status_code == 200, response1.text
    assert "errors" not in response1.json(), response1.text

    first_gyms = response1.json()["data"]["gyms"]
    assert len(first_gyms) == initial_count

    # 3. Create another gym
    create_gym()

    # 4. Get updated DB count
    updated_count = db.scalar(
        select(func.count()).select_from(GymModel)
    )

    assert updated_count == initial_count + 1

    # 5. Second GraphQL request - should return cached data
    response2 = client.post(
        GRAPHQL_URL,
        json=query,
        headers=headers,
    )

    assert response2.status_code == 200, response2.text

    second_gyms = response2.json()["data"]["gyms"]

    # 6. Cache should return the old count
    assert len(second_gyms) == initial_count

    # New gym should not appear in cached response
    assert len(second_gyms) < updated_count

