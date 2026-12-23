# app/tests/conftest.py
import os

os.environ["APP_ENV"] = "testing"      # MUST be first, before any app import

from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from alembic import command
from app.core.config.config import global_settings
from app.core.database import get_db
from app.main import app
from app.seeders.role_seeder import seed as role_seeder
from app.seeders.super_admin_seeder import seed

ROOT = Path(__file__).resolve().parents[2]      # gym-project/
TEST_URL = global_settings.DATABASE_URL

# safety: never wipe the real DB
assert TEST_URL.endswith("gym_test_db"), f"Refusing to run tests on {TEST_URL}"


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_URL)

    with eng.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))

    cfg = Config(str(ROOT / "alembic.ini"))
    command.upgrade(cfg, "head")

    with sessionmaker(bind=eng)() as s:
        role_seeder(s)
        seed(s)

    yield eng

    with eng.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    eng.dispose()


@pytest.fixture()
def db(engine):
    connection = engine.connect()
    transaction = connection.begin()
    session = sessionmaker(
        bind=connection,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app, base_url="https://testserver") as c:   # changed
        yield c
    app.dependency_overrides.clear()