# app/tests/conftest.py
import os

os.environ["APP_ENV"] = "testing"  # must be before any app import

from pathlib import Path

import pytest
import redis
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from redis.asyncio import Redis as AsyncRedis
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.core.config.config import global_settings
from app.core.database import get_db
from app.core.services.cache_service import redis_cache
from app.main import app
from app.seeders.role_seeder import seed as seed_roles
from app.seeders.super_admin_seeder import seed as seed_super_admin

ROOT = Path(__file__).resolve().parents[2]
TEST_URL = global_settings.DATABASE_URL

# never wipe the real database
assert TEST_URL.endswith("gym_test_db"), "Not the test database"


# ---------- 1. Empty the cache for every test ----------
@pytest.fixture(autouse=True)
def clear_cache():
    r = redis.from_url(global_settings.REDIS_URL)
    r.flushdb()
    yield
    r.flushdb()
    r.close()


# ---------- 2. Create tables once for the whole run ----------
def reset_database(engine):
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(TEST_URL)
    reset_database(engine)
    command.upgrade(Config(str(ROOT / "alembic.ini")), "head")

    with Session(engine) as session:
        seed_roles(session)
        seed_super_admin(session)

    yield engine

    reset_database(engine)
    engine.dispose()


# ---------- 3. API client, changes are undone after each test ----------
@pytest.fixture()
def client(engine):
    async_engine = create_async_engine(
        TEST_URL,
        poolclass=NullPool,
        connect_args={"options": "-c timezone=utc"},
    )

    with TestClient(app, base_url="https://testserver") as c:

        async def start():
            conn = await async_engine.connect()
            await conn.begin()
            session = AsyncSession(
                bind=conn,
                autoflush=False,
                expire_on_commit=False,
                join_transaction_mode="create_savepoint",
            )
            return conn, session

        conn, session = c.portal.call(start)

        async def get_test_db():
            yield session

        app.dependency_overrides[get_db] = get_test_db
        c.db_session = session

        yield c  # the test runs here

        async def stop():
            await session.close()
            await conn.rollback()  # undo everything
            await conn.close()
            await async_engine.dispose()

            # close the app's Redis connections
            for value in vars(redis_cache).values():
                if isinstance(value, AsyncRedis):
                    await value.connection_pool.disconnect()

        c.portal.call(stop)

    app.dependency_overrides.clear()


# ---------- 4. Use the database in tests without await ----------
class SyncDB:
    def __init__(self, session, portal):
        self.session = session
        self.run = portal.call

    def add(self, obj):
        self.session.add(obj)

    def execute(self, query):
        return self.run(self.session.execute, query)

    def scalar(self, query):
        return self.run(self.session.scalar, query)

    def get(self, model, id):
        return self.run(self.session.get, model, id)

    def commit(self):
        self.run(self.session.commit)

    def refresh(self, obj):
        self.run(self.session.refresh, obj)


@pytest.fixture()
def db(client):
    return SyncDB(client.db_session, client.portal)