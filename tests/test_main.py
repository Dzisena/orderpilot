from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import app.main as main_module


async def test_main_initializes_and_closes_resources(
    monkeypatch,
) -> None:
    settings = SimpleNamespace(
        log_level="INFO",
        admin_ids=frozenset({1001}),
        database_url="sqlite+aiosqlite:///:memory:",
    )
    bot = SimpleNamespace(
        get_me=AsyncMock(
            return_value=SimpleNamespace(
                username="portfolio_bot",
                id=999,
            )
        ),
        session=SimpleNamespace(close=AsyncMock()),
    )
    engine = SimpleNamespace(dispose=AsyncMock())
    dispatcher = SimpleNamespace(start_polling=AsyncMock())
    session_factory = object()

    monkeypatch.setattr(main_module, "get_settings", Mock(return_value=settings))
    monkeypatch.setattr(main_module, "setup_logging", Mock())
    monkeypatch.setattr(main_module, "create_bot", Mock(return_value=bot))
    monkeypatch.setattr(
        main_module,
        "create_database_engine",
        Mock(return_value=engine),
    )
    monkeypatch.setattr(
        main_module,
        "create_session_factory",
        Mock(return_value=session_factory),
    )
    create_dispatcher = Mock(return_value=dispatcher)
    monkeypatch.setattr(
        main_module,
        "create_dispatcher",
        create_dispatcher,
    )
    init_db = AsyncMock()
    monkeypatch.setattr(main_module, "init_db", init_db)

    await main_module.main()

    init_db.assert_awaited_once_with(engine)
    bot.get_me.assert_awaited_once()
    create_dispatcher.assert_called_once_with(
        session_factory,
        settings.admin_ids,
    )
    dispatcher.start_polling.assert_awaited_once_with(bot)
    bot.session.close.assert_awaited_once()
    engine.dispose.assert_awaited_once()
