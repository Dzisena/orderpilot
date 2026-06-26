import logging

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.database.base import Base
from app.models import Order

logger = logging.getLogger(__name__)


def create_database_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url)


def create_session_factory(
    engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


async def init_db(engine: AsyncEngine) -> None:
    logger.info("event=database_initialization_started")

    # Importing Order registers its table on the shared Base metadata.
    _ = Order

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    logger.info("event=database_initialized")
