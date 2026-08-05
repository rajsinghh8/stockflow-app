# Configures asynchronous SQLAlchemy database access for StackFlow.
import os
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

DEFAULT_DATABASE_URL = "postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae"

def _to_async_url(url: str) -> str:
    if url.startswith('postgresql+asyncpg://'):
        return url
    if url.startswith('postgresql://'):
        return url.replace('postgresql://', 'postgresql+asyncpg://', 1)
    return url

DATABASE_URL = _to_async_url(os.getenv('DATABASE_URL', DEFAULT_DATABASE_URL))

engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv('ECHO_SQL', 'false').lower() == 'true',
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5,
    max_overflow=10,
)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
