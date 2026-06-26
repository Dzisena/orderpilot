import asyncio
import logging

from app.bot.dispatcher import create_dispatcher
from app.bot.factory import create_bot
from app.config.logging import setup_logging
from app.config.settings import get_settings
from app.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)

logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("event=application_starting")
    logger.info(
        "event=admin_ids_loaded count=%s",
        len(settings.admin_ids),
    )

    bot = create_bot(settings)
    engine = create_database_engine(settings.database_url)
    session_factory = create_session_factory(engine)
    dispatcher = create_dispatcher(
        session_factory,
        settings.admin_ids,
    )

    try:
        await init_db(engine)
        bot_info = await bot.get_me()
        logger.info(
            "event=bot_identity_loaded username=%s bot_id=%s",
            f"@{bot_info.username}" if bot_info.username else "unavailable",
            bot_info.id,
        )
        logger.info("event=application_started")
        await dispatcher.start_polling(bot)
    finally:
        logger.info("event=application_shutdown_started")
        results = await asyncio.gather(
            bot.session.close(),
            engine.dispose(),
            return_exceptions=True,
        )

        for resource, result in zip(
            ("bot_session", "database_engine"),
            results,
            strict=True,
        ):
            if isinstance(result, BaseException):
                logger.error(
                    "event=resource_shutdown_failed resource=%s",
                    resource,
                    exc_info=(
                        type(result),
                        result,
                        result.__traceback__,
                    ),
                )

        logger.info("event=application_stopped")


if __name__ == "__main__":
    asyncio.run(main())
