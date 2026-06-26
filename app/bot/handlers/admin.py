import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.filters.admin import IsAdmin
from app.bot.keyboards.admin_keyboards import (
    MAIN_MENU_TEXT,
    VIEW_ORDERS_TEXT,
    AdminActionCallback,
    OrderDetailsCallback,
    OrderStatusCallback,
    get_admin_menu_keyboard,
    get_order_details_keyboard,
    get_orders_keyboard,
)
from app.bot.keyboards.main_menu import (
    ADMIN_PANEL_TEXT,
    get_main_menu_keyboard,
)
from app.models.order import Order, OrderStatus
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService
from app.utils.order_formatting import (
    format_admin_orders,
    format_order_details,
    format_status_name,
    format_status_notification,
)

router = Router(name=__name__)
logger = logging.getLogger(__name__)


@router.message(Command("admin"), IsAdmin())
async def handle_admin_command(
    message: Message,
    state: FSMContext,
) -> None:
    await _show_admin_panel(message, state)


@router.message(Command("admin"))
async def deny_admin_command(message: Message) -> None:
    await message.answer(
        "🔒 <b>Access Denied</b>\n\n"
        "This section is available to administrators only."
    )


@router.message(F.text == ADMIN_PANEL_TEXT, IsAdmin())
async def handle_admin_panel_button(
    message: Message,
    state: FSMContext,
) -> None:
    await _show_admin_panel(message, state)


@router.message(F.text == ADMIN_PANEL_TEXT)
async def deny_admin_panel_button(message: Message) -> None:
    await message.answer(
        "🔒 <b>Access Denied</b>\n\n"
        "This section is available to administrators only."
    )


@router.message(F.text == VIEW_ORDERS_TEXT, IsAdmin())
async def handle_view_orders(
    message: Message,
    session: AsyncSession,
) -> None:
    service = OrderService(OrderRepository(session))
    orders = await service.get_recent_orders()
    await message.answer(
        format_admin_orders(orders),
        reply_markup=get_orders_keyboard(orders) if orders else None,
    )


@router.message(F.text == VIEW_ORDERS_TEXT)
async def deny_view_orders(message: Message) -> None:
    await message.answer(
        "🔒 <b>Access Denied</b>\n\n"
        "This section is available to administrators only."
    )


@router.message(F.text == MAIN_MENU_TEXT, IsAdmin())
async def handle_main_menu(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()
    await message.answer(
        "🏠 <b>Main Menu</b>\n\n"
        "Choose an action below.",
        reply_markup=get_main_menu_keyboard(is_admin=True),
    )


@router.callback_query(OrderDetailsCallback.filter(), IsAdmin())
async def handle_order_details(
    callback: CallbackQuery,
    callback_data: OrderDetailsCallback,
    session: AsyncSession,
) -> None:
    service = OrderService(OrderRepository(session))
    order = await service.get_order(callback_data.order_id)

    if order is None:
        await callback.answer("⚠ Order not found.", show_alert=True)
        return

    await callback.answer()

    if callback.message is not None:
        await callback.message.edit_text(
            format_order_details(order),
            reply_markup=get_order_details_keyboard(order),
        )


@router.callback_query(OrderStatusCallback.filter(), IsAdmin())
async def handle_status_change(
    callback: CallbackQuery,
    callback_data: OrderStatusCallback,
    session: AsyncSession,
) -> None:
    try:
        status = OrderStatus(callback_data.status)
    except ValueError:
        await callback.answer(
            "⚠ Unsupported order status.",
            show_alert=True,
        )
        return

    service = OrderService(OrderRepository(session))

    try:
        async with session.begin():
            order = await service.change_order_status(
                callback_data.order_id,
                status,
            )
    except ValueError as error:
        await callback.answer(f"⚠ {error}", show_alert=True)
        return

    if order is None:
        await callback.answer("⚠ Order not found.", show_alert=True)
        return

    if callback.message is not None:
        await callback.message.edit_text(
            format_order_details(order),
            reply_markup=get_order_details_keyboard(order),
        )

    await callback.answer(
        f"✅ Order #{order.id} marked {format_status_name(order.status)}."
    )
    await _notify_customer_about_status(callback, order)


@router.callback_query(
    AdminActionCallback.filter(F.action == "orders"),
    IsAdmin(),
)
async def handle_back_to_orders(
    callback: CallbackQuery,
    session: AsyncSession,
) -> None:
    service = OrderService(OrderRepository(session))
    orders = await service.get_recent_orders()
    await callback.answer()

    if callback.message is not None:
        await callback.message.edit_text(
            format_admin_orders(orders),
            reply_markup=get_orders_keyboard(orders) if orders else None,
        )


@router.callback_query(F.data.startswith("admin_"))
async def deny_admin_callback(callback: CallbackQuery) -> None:
    await callback.answer(
        "🔒 Administrator access is required.",
        show_alert=True,
    )


async def _show_admin_panel(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()
    await message.answer(
        "🛠 <b>Admin Panel</b>\n\n"
        "Manage customer orders.\n\n"
        "Available actions:\n\n"
        "📂 View Orders",
        reply_markup=get_admin_menu_keyboard(),
    )


async def _notify_customer_about_status(
    callback: CallbackQuery,
    order: Order,
) -> None:
    if order.telegram_user_id is None:
        return

    try:
        await callback.bot.send_message(
            order.telegram_user_id,
            format_status_notification(order),
        )
    except Exception:
        logger.exception(
            "Failed to notify Telegram user %s about order %s",
            order.telegram_user_id,
            order.id,
        )
