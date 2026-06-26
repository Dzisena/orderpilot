from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.filters.admin import is_admin_user
from app.bot.keyboards.main_menu import (
    CREATE_ORDER_TEXT,
    get_main_menu_keyboard,
)
from app.bot.keyboards.order_keyboards import (
    CANCEL_ORDER_CALLBACK,
    CONFIRM_ORDER_CALLBACK,
    get_order_confirmation_keyboard,
)
from app.bot.states.order_states import OrderStates
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService
from app.utils.order_formatting import (
    format_order_confirmation,
    format_order_created_success,
)

router = Router(name=__name__)


@router.message(F.text == CREATE_ORDER_TEXT)
async def start_order_creation(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()
    await state.set_state(OrderStates.waiting_for_name)
    await message.answer(
        "👤 <b>Customer Name</b>\n\n"
        "Please enter your name.",
        reply_markup=ReplyKeyboardRemove(),
    )


@router.message(OrderStates.waiting_for_name)
async def receive_customer_name(
    message: Message,
    state: FSMContext,
) -> None:
    customer_name = _get_message_text(message)

    if customer_name is None:
        await message.answer(
            "⚠ <b>Name cannot be empty.</b>\n\n"
            "Please enter your name."
        )
        return

    await state.update_data(customer_name=customer_name)
    await state.set_state(OrderStates.waiting_for_phone)
    await message.answer(
        "📞 <b>Phone Number</b>\n\n"
        "Please enter your phone number."
    )


@router.message(OrderStates.waiting_for_phone)
async def receive_phone(
    message: Message,
    state: FSMContext,
) -> None:
    phone = _get_message_text(message)

    if phone is None:
        await message.answer(
            "⚠ <b>Please enter a valid phone number.</b>"
        )
        return

    await state.update_data(phone=phone)
    await state.set_state(OrderStates.waiting_for_description)
    await message.answer(
        "📝 <b>Order Description</b>\n\n"
        "Please describe what you would like to order."
    )


@router.message(OrderStates.waiting_for_description)
async def receive_description(
    message: Message,
    state: FSMContext,
) -> None:
    description = _get_message_text(message)

    if description is None:
        await message.answer(
            "⚠ <b>Description cannot be empty.</b>\n\n"
            "Please describe your order."
        )
        return

    await state.update_data(description=description)
    order_data = await state.get_data()
    await state.set_state(OrderStates.waiting_for_confirmation)

    await message.answer(
        format_order_confirmation(
            customer_name=order_data["customer_name"],
            phone=order_data["phone"],
            description=description,
        ),
        reply_markup=get_order_confirmation_keyboard(),
    )


@router.callback_query(
    OrderStates.waiting_for_confirmation,
    F.data == CONFIRM_ORDER_CALLBACK,
)
async def confirm_order(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    admin_ids: frozenset[int],
) -> None:
    await callback.answer()
    order_data = await state.get_data()
    service = OrderService(OrderRepository(session))

    if callback.message is not None:
        await callback.message.edit_text("⏳ <b>Creating your order...</b>")

    try:
        async with session.begin():
            order = await service.create_order(
                customer_name=order_data.get("customer_name", ""),
                phone=order_data.get("phone", ""),
                description=order_data.get("description", ""),
                telegram_user_id=callback.from_user.id,
            )
    except ValueError:
        await state.clear()
        await callback.bot.send_message(
            callback.from_user.id,
            "⚠ <b>Order details are incomplete.</b>\n\n"
            "Please start again.",
            reply_markup=get_main_menu_keyboard(
                is_admin=is_admin_user(
                    callback.from_user.id,
                    admin_ids,
                )
            ),
        )
        return

    await state.clear()

    await callback.bot.send_message(
        callback.from_user.id,
        format_order_created_success(order),
        reply_markup=get_main_menu_keyboard(
            is_admin=is_admin_user(
                callback.from_user.id,
                admin_ids,
            )
        ),
    )


@router.callback_query(
    OrderStates.waiting_for_confirmation,
    F.data == CANCEL_ORDER_CALLBACK,
)
async def cancel_order(
    callback: CallbackQuery,
    state: FSMContext,
    admin_ids: frozenset[int],
) -> None:
    await callback.answer()
    await state.clear()

    if callback.message is not None:
        await callback.message.edit_text("❌ <b>Order Cancelled</b>")

    await callback.bot.send_message(
        callback.from_user.id,
        "❌ <b>Order Cancelled</b>\n\n"
        "No order was created.",
        reply_markup=get_main_menu_keyboard(
            is_admin=is_admin_user(
                callback.from_user.id,
                admin_ids,
            )
        ),
    )


def _get_message_text(message: Message) -> str | None:
    if message.text is None:
        return None

    value = message.text.strip()
    return value or None
