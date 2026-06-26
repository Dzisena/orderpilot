from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

CREATE_ORDER_TEXT = "📦 Create Order"
MY_ORDERS_TEXT = "📋 My Orders"
HELP_TEXT = "❓ Help"
ADMIN_PANEL_TEXT = "🛠 Admin Panel"


def get_main_menu_keyboard(
    *,
    is_admin: bool = False,
) -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text=CREATE_ORDER_TEXT)],
        [KeyboardButton(text=MY_ORDERS_TEXT)],
        [KeyboardButton(text=HELP_TEXT)],
    ]

    if is_admin:
        keyboard.append([KeyboardButton(text=ADMIN_PANEL_TEXT)])

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Choose an action",
    )
