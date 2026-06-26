from datetime import datetime, timezone
from types import SimpleNamespace
from typing import ClassVar
from unittest.mock import AsyncMock

from aiogram.types import Chat, Message, Update

from app.bot.middlewares.error_handler import (
    FALLBACK_MESSAGE,
    ErrorHandlerMiddleware,
)


class RecordingMessage(Message):
    answers: ClassVar[list[str]] = []

    async def answer(self, text: str, **kwargs: object) -> None:
        self.answers.append(text)


async def test_error_middleware_catches_unexpected_exception() -> None:
    middleware = ErrorHandlerMiddleware()
    middleware._send_fallback = AsyncMock()  # type: ignore[method-assign]
    event = Update(update_id=42)

    async def failing_handler(
        event: Update,
        data: dict[str, object],
    ) -> None:
        raise RuntimeError("internal details")

    result = await middleware(
        failing_handler,
        event,
        {"event_from_user": SimpleNamespace(id=1001)},
    )

    assert result is None
    middleware._send_fallback.assert_awaited_once_with(event)


async def test_error_middleware_sends_safe_message() -> None:
    RecordingMessage.answers.clear()
    middleware = ErrorHandlerMiddleware()
    message = RecordingMessage(
        message_id=1,
        date=datetime.now(timezone.utc),
        chat=Chat(id=1001, type="private"),
        text="Trigger error",
    )

    await middleware._send_fallback(message)

    assert RecordingMessage.answers == [FALLBACK_MESSAGE]
