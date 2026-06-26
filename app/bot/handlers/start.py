from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.filters.admin import is_admin_user
from app.bot.keyboards.main_menu import (
    HELP_TEXT,
    get_main_menu_keyboard,
)

router = Router(name=__name__)


@router.message(CommandStart())
async def handle_start(
    message: Message,
    state: FSMContext,
    admin_ids: frozenset[int],
) -> None:
    await state.clear()
    await message.answer(
        "👋 <b>Welcome to Telegram OrderFlow Bot</b>\n\n"
        "Create and track orders directly in Telegram.",
        reply_markup=get_main_menu_keyboard(
            is_admin=is_admin_user(message.from_user.id, admin_ids)
        ),
    )


@router.message(F.text == HELP_TEXT)
async def handle_help(
    message: Message,
    admin_ids: frozenset[int],
) -> None:
    await message.answer(
        "❓ <b>Help</b>\n\n"
        "Using the bot is simple:\n\n"
        "1. Create a new order.\n"
        "2. Confirm your information.\n"
        "3. Wait for admin processing.\n"
        "4. Receive automatic status updates.\n\n"
        "If you experience any issues, contact the business administrator.",
        reply_markup=get_main_menu_keyboard(
            is_admin=is_admin_user(message.from_user.id, admin_ids)
        ),
    )
