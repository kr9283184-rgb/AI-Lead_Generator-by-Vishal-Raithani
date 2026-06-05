from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy import create_engine
from .config import get_settings
from functools import lru_cache

settings = get_settings()

engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Synchronous engine for Celery workers (separate process, different event loop)
@lru_cache()
def get_sync_engine():
    return create_engine(settings.database_url_sync, echo=settings.debug)


def get_sync_db():
    engine = get_sync_engine()
    session = Session(engine)
    try:
        return session
    finally:
        session.close()
