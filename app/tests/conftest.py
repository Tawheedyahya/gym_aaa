# app/tests/conftest.py
import os

os.environ["APP_ENV"] = "testing"  # MUST be first, before any app import

import inspect
from functools import partial
from pathlib import Path

import pytest
import redis
from alembic.config import Config
from fastapi.testclient import TestClient
from redis.asyncio import Redis as AsyncRedis
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from alembic import command
from app.core.config.config import global_settings
from app.core.database import get_db
from app.core.services.cache_service import redis_cache
from app.main import app
from app.seeders.role_seeder import seed as role_seeder
from app.seeders.super_admin_seeder import seed

ROOT = Path(__file__).resolve().parents[2]  # gym-project/
TEST_URL = global_settings.DATABASE_URL

# safety: never wipe the real DB
assert TEST_URL.endswith("gym_test_db"), f"Refusing to run tests on {TEST_URL}"


@pytest.fixture(autouse=True)
def clear_cache():
    r = redis.from_url(global_settings.REDIS_URL)
    r.flushdb()
    yield
    r.flushdb()
    r.close()


def reset_schema(eng):
    with eng.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_URL)
    reset_schema(eng)

    command.upgrade(Config(str(ROOT / "alembic.ini")), "head")

    with sessionmaker(bind=eng)() as s:
        role_seeder(s)
        seed(s)

    yield eng

    reset_schema(eng)
    eng.dispose()


async def disconnect_redis():
    """Drop Redis connections while their event loop is still open."""
    clients = [v for v in vars(redis_cache).values() if isinstance(v, AsyncRedis)]
    assert clients, "no async Redis client found on redis_cache"
    for redis_client in clients:
        await redis_client.connection_pool.disconnect()


@pytest.fixture()
def client(engine):
    async_engine = create_async_engine(
        TEST_URL,
        poolclass=NullPool,
        connect_args={"options": "-c timezone=utc"},
    )

    with TestClient(app, base_url="https://testserver") as c:

        async def open_session():
            conn = await async_engine.connect()
            trans = await conn.begin()
            session = AsyncSession(
                bind=conn,
                autoflush=False,
                expire_on_commit=False,
                join_transaction_mode="create_savepoint",
            )
            return conn, trans, session

        conn, trans, session = c.portal.call(open_session)

        async def override_get_db():
            yield session

        app.dependency_overrides[get_db] = override_get_db
        c.db_session = session

        yield c  # this gives the tests their client

        async def close_session():
            await session.close()
            await trans.rollback()
            await conn.close()
            await async_engine.dispose()
            await disconnect_redis()

        c.portal.call(close_session)

    app.dependency_overrides.clear()


class SyncDB:
    """Lets sync tests call AsyncSession methods without await."""

    def __init__(self, session, portal):
        self._session = session
        self._portal = portal

    def __getattr__(self, name):
        attr = getattr(self._session, name)
        if not inspect.iscoroutinefunction(attr):
            return attr
        return lambda *args, **kwargs: self._portal.call(
            partial(attr, *args, **kwargs)
        )


@pytest.fixture()
def db(client):
    return SyncDB(client.db_session, client.portal)