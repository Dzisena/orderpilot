from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from app.models.order import Order, OrderStatus

VIEW_ORDERS_TEXT = "📂 View Orders"
MAIN_MENU_TEXT = "🏠 Main Menu"


class OrderDetailsCallback(CallbackData, prefix="admin_order"):
    order_id: int


class OrderStatusCallback(CallbackData, prefix="admin_status"):
    order_id: int
    status: str


class AdminActionCallback(CallbackData, prefix="admin_action"):
    action: str


def get_admin_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=VIEW_ORDERS_TEXT)],
            [KeyboardButton(text=MAIN_MENU_TEXT)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Choose an admin action",
    )


def get_orders_keyboard(orders: list[Order]) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"📄 Order Details #{order.id}",
                callback_data=OrderDetailsCallback(
                    order_id=order.id
                ).pack(),
            )
        ]
        for order in orders
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_order_details_keyboard(order: Order) -> InlineKeyboardMarkup:
    buttons: list[list[InlineKeyboardButton]] = []

    if order.status == OrderStatus.NEW:
        buttons.append(
            [
                _status_button(
                    order.id,
                    OrderStatus.IN_PROGRESS,
                    "🔵 Mark In Progress",
                )
            ]
        )

    if order.status in {
        OrderStatus.NEW,
        OrderStatus.IN_PROGRESS,
    }:
        buttons.append(
            [
                _status_button(
                    order.id,
                    OrderStatus.COMPLETED,
                    "🟢 Mark Completed",
                )
            ]
        )

    buttons.append(
        [
            InlineKeyboardButton(
                text="⬅ Back",
                callback_data=AdminActionCallback(
                    action="orders"
                ).pack(),
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def _status_button(
    order_id: int,
    status: OrderStatus,
    text: str,
) -> InlineKeyboardButton:
    return InlineKeyboardButton(
        text=text,
        callback_data=OrderStatusCallback(
            order_id=order_id,
            status=status.value,
        ).pack(),
    )
