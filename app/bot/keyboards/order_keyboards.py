from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

CONFIRM_ORDER_CALLBACK = "order:confirm"
CANCEL_ORDER_CALLBACK = "order:cancel"


def get_order_confirmation_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Confirm Order",
                    callback_data=CONFIRM_ORDER_CALLBACK,
                ),
                InlineKeyboardButton(
                    text="❌ Cancel",
                    callback_data=CANCEL_ORDER_CALLBACK,
                ),
            ]
        ]
    )
