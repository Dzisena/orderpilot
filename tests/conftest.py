from collections.abc import AsyncIterator

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService


@pytest_asyncio.fixture
async def session(tmp_path) -> AsyncIterator[AsyncSession]:
    database_path = tmp_path / "test.db"
    database_url = (
        f"sqlite+aiosqlite:///{database_path.as_posix()}"
    )
    engine = create_database_engine(database_url)
    session_factory = create_session_factory(engine)
    await init_db(engine)

    try:
        async with session_factory() as database_session:
            yield database_session
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def order_service(
    session: AsyncSession,
) -> OrderService:
    return OrderService(OrderRepository(session))
