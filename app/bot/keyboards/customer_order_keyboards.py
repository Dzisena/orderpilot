from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.models.order import Order


class CustomerOrderDetailsCallback(CallbackData, prefix="customer_order"):
    order_id: int


class CustomerOrderActionCallback(CallbackData, prefix="customer_action"):
    action: str


def get_customer_orders_keyboard(
    orders: list[Order],
) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"📄 Order Details #{order.id}",
                callback_data=CustomerOrderDetailsCallback(
                    order_id=order.id
                ).pack(),
            )
        ]
        for order in orders
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_customer_order_details_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅ Back",
                    callback_data=CustomerOrderActionCallback(
                        action="orders"
                    ).pack(),
                )
            ]
        ]
    )
