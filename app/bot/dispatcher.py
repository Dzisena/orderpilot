from aiogram import Dispatcher
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.bot.handlers import get_handlers_router
from app.bot.middlewares.database import DatabaseSessionMiddleware
from app.bot.middlewares.error_handler import ErrorHandlerMiddleware


def create_dispatcher(
    session_factory: async_sessionmaker[AsyncSession],
    admin_ids: frozenset[int],
) -> Dispatcher:
    dispatcher = Dispatcher(admin_ids=admin_ids)
    dispatcher.update.outer_middleware(ErrorHandlerMiddleware())
    dispatcher.update.outer_middleware(
        DatabaseSessionMiddleware(session_factory)
    )
    dispatcher.include_router(get_handlers_router())
    return dispatcher
