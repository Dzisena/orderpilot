from aiogram.filters import Filter
from aiogram.types import CallbackQuery, Message


def is_admin_user(
    user_id: int | None,
    admin_ids: frozenset[int],
) -> bool:
    return user_id is not None and user_id in admin_ids


class IsAdmin(Filter):
    async def __call__(
        self,
        event: Message | CallbackQuery,
        admin_ids: frozenset[int],
    ) -> bool:
        user_id = (
            event.from_user.id
            if event.from_user is not None
            else None
        )
        return is_admin_user(user_id, admin_ids)
