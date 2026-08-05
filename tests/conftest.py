# Provides async PostgreSQL fixtures for StackFlow API tests.
import asyncio
import os
from urllib.parse import urlparse
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
import asyncpg
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from app.database import Base, get_db
from app.main import app
from app.models import *  # noqa: F401,F403

MAIN_DB_URL = os.getenv('DATABASE_URL', '')
_parts = MAIN_DB_URL.rsplit('/', 1)
TEST_DB_URL = (_parts[0] + '/' + _parts[1] + '_test') if len(_parts) == 2 else MAIN_DB_URL

def _asyncpg_url(url: str, database: str | None = None) -> str:
    parsed = urlparse(url.replace('postgresql+asyncpg://', 'postgresql://'))
    db = database if database is not None else parsed.path.lstrip('/')
    auth = ''
    if parsed.username:
        auth = parsed.username
        if parsed.password:
            auth += ':' + parsed.password
        auth += '@'
    return f'postgresql://{auth}{parsed.hostname}:{parsed.port or 5432}/{db}'

async def _ensure_database(url: str) -> None:
    parsed = urlparse(url.replace('postgresql+asyncpg://', 'postgresql://'))
    dbname = parsed.path.lstrip('/')
    admin_url = _asyncpg_url(url, 'postgres')
    try:
        conn = await asyncpg.connect(admin_url)
    except Exception:
        return
    try:
        exists = await conn.fetchval('SELECT 1 FROM pg_database WHERE datname=$1', dbname)
        if not exists:
            await conn.execute(f'CREATE DATABASE "{dbname}"')
    finally:
        await conn.close()

@pytest.fixture(scope='session')
async def db_engine():
    await _ensure_database(MAIN_DB_URL)
    await _ensure_database(TEST_DB_URL)
    main_engine = create_async_engine(MAIN_DB_URL, poolclass=NullPool)
    async with main_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await main_engine.dispose()
    engine = create_async_engine(TEST_DB_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()

@pytest.fixture
async def db_session(db_engine):
    factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as c:
        yield c
    app.dependency_overrides.clear()
