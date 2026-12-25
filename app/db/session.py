from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.settings import get_settings


@lru_cache
def get_engine() -> AsyncEngine:
    # one engine - connection pool, for the whole app
    return create_async_engine(get_settings().database_url, pool_pre_ping=True)

@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    # a factory: call it to get a new session
    return async_sessionmaker(get_engine(), expire_on_commit=False)

async def get_session() -> AsyncIterator[AsyncSession]:
    async with get_session_factory()() as session:
        yield session
