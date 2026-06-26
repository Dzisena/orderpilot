import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, Update

logger = logging.getLogger(__name__)

FALLBACK_MESSAGE = (
    "⚠ Something went wrong. Please try again shortly."
)


class ErrorHandlerMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[
            [TelegramObject, dict[str, Any]],
            Awaitable[Any],
        ],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        try:
            return await handler(event, data)
        except Exception:
            update_id = event.update_id if isinstance(event, Update) else None
            user = data.get("event_from_user")
            user_id = getattr(user, "id", None)

            logger.exception(
                "Unhandled Telegram update error: update_id=%s user_id=%s",
                update_id,
                user_id,
            )
            await self._send_fallback(event)
            return None

    async def _send_fallback(self, event: TelegramObject) -> None:
        try:
            callback = self._get_callback(event)

            if callback is not None:
                await callback.answer(
                    FALLBACK_MESSAGE,
                    show_alert=True,
                )
                return

            message = self._get_message(event)

            if message is not None:
                await message.answer(FALLBACK_MESSAGE)
        except Exception:
            logger.exception("Failed to send the fallback error message")

    @staticmethod
    def _get_callback(
        event: TelegramObject,
    ) -> CallbackQuery | None:
        if isinstance(event, CallbackQuery):
            return event

        if isinstance(event, Update):
            return event.callback_query

        return None

    @staticmethod
    def _get_message(event: TelegramObject) -> Message | None:
        if isinstance(event, Message):
            return event

        if isinstance(event, Update):
            return event.message

        return None
