from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.customer_order_keyboards import (
    CustomerOrderActionCallback,
    CustomerOrderDetailsCallback,
    get_customer_order_details_keyboard,
    get_customer_orders_keyboard,
)
from app.bot.keyboards.main_menu import MY_ORDERS_TEXT
from app.models.order import Order
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService
from app.utils.order_formatting import (
    format_customer_orders,
    format_order_details,
)

router = Router(name=__name__)


@router.message(F.text == MY_ORDERS_TEXT)
async def handle_my_orders(
    message: Message,
    session: AsyncSession,
) -> None:
    orders = await _get_customer_orders(
        session,
        message.from_user.id,
    )
    await message.answer(
        format_customer_orders(orders),
        reply_markup=(
            get_customer_orders_keyboard(orders)
            if orders
            else None
        ),
    )


@router.callback_query(CustomerOrderDetailsCallback.filter())
async def handle_customer_order_details(
    callback: CallbackQuery,
    callback_data: CustomerOrderDetailsCallback,
    session: AsyncSession,
) -> None:
    service = OrderService(OrderRepository(session))
    order = await service.get_customer_order(
        callback_data.order_id,
        callback.from_user.id,
    )

    if order is None:
        await callback.answer(
            "⚠ Order not found.",
            show_alert=True,
        )
        return

    await callback.answer()

    if callback.message is not None:
        await callback.message.edit_text(
            format_order_details(order),
            reply_markup=get_customer_order_details_keyboard(),
        )


@router.callback_query(
    CustomerOrderActionCallback.filter(F.action == "orders")
)
async def handle_back_to_customer_orders(
    callback: CallbackQuery,
    session: AsyncSession,
) -> None:
    orders = await _get_customer_orders(
        session,
        callback.from_user.id,
    )
    await callback.answer()

    if callback.message is not None:
        await callback.message.edit_text(
            format_customer_orders(orders),
            reply_markup=(
                get_customer_orders_keyboard(orders)
                if orders
                else None
            ),
        )


async def _get_customer_orders(
    session: AsyncSession,
    telegram_user_id: int,
) -> list[Order]:
    service = OrderService(OrderRepository(session))
    return await service.get_customer_orders(telegram_user_id)
