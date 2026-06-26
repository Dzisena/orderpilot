import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import OrderStatus
from app.services.order_service import OrderService


@pytest.mark.parametrize(
    ("customer_name", "phone", "description", "field_name"),
    [
        ("", "+1 555 0100", "Sample order", "customer_name"),
        ("Jane", "   ", "Sample order", "phone"),
        ("Jane", "+1 555 0100", "", "description"),
    ],
)
async def test_create_order_rejects_empty_fields(
    session: AsyncSession,
    order_service: OrderService,
    customer_name: str,
    phone: str,
    description: str,
    field_name: str,
) -> None:
    with pytest.raises(ValueError, match=f"{field_name} cannot be empty"):
        async with session.begin():
            await order_service.create_order(
                customer_name=customer_name,
                phone=phone,
                description=description,
            )


async def test_create_order(
    session: AsyncSession,
    order_service: OrderService,
) -> None:
    async with session.begin():
        order = await order_service.create_order(
            customer_name="  Jane Customer  ",
            phone="  +1 555 0100  ",
            description="  Prepare two gift boxes  ",
            telegram_user_id=1001,
        )

    assert order.id is not None
    assert order.customer_name == "Jane Customer"
    assert order.phone == "+1 555 0100"
    assert order.description == "Prepare two gift boxes"
    assert order.telegram_user_id == 1001
    assert order.status == OrderStatus.NEW


async def test_valid_status_transitions(
    session: AsyncSession,
    order_service: OrderService,
) -> None:
    async with session.begin():
        order = await order_service.create_order(
            customer_name="Jane",
            phone="+1 555 0100",
            description="Sample order",
        )
        await order_service.change_order_status(
            order.id,
            OrderStatus.IN_PROGRESS,
        )
        completed = await order_service.change_order_status(
            order.id,
            OrderStatus.COMPLETED,
        )

    assert completed is not None
    assert completed.status == OrderStatus.COMPLETED


async def test_completed_order_cannot_be_changed(
    session: AsyncSession,
    order_service: OrderService,
) -> None:
    async with session.begin():
        order = await order_service.create_order(
            customer_name="Jane",
            phone="+1 555 0100",
            description="Sample order",
        )
        await order_service.change_order_status(
            order.id,
            OrderStatus.COMPLETED,
        )

        with pytest.raises(ValueError, match="not allowed"):
            await order_service.change_order_status(
                order.id,
                OrderStatus.IN_PROGRESS,
            )


async def test_customer_order_isolation(
    session: AsyncSession,
    order_service: OrderService,
) -> None:
    async with session.begin():
        first_order = await order_service.create_order(
            customer_name="First Customer",
            phone="+1 555 0101",
            description="First private order",
            telegram_user_id=1001,
        )
        second_order = await order_service.create_order(
            customer_name="Second Customer",
            phone="+1 555 0102",
            description="Second private order",
            telegram_user_id=1002,
        )

        first_customer_orders = await order_service.get_customer_orders(1001)
        inaccessible_order = await order_service.get_customer_order(
            second_order.id,
            1001,
        )

    assert [order.id for order in first_customer_orders] == [first_order.id]
    assert inaccessible_order is None


async def test_recent_orders_returns_latest_ten(
    session: AsyncSession,
    order_service: OrderService,
) -> None:
    async with session.begin():
        for index in range(12):
            await order_service.create_order(
                customer_name=f"Customer {index}",
                phone=f"+1 555 {index:04d}",
                description=f"Order {index}",
            )

        recent_orders = await order_service.get_recent_orders()

    assert len(recent_orders) == 10
    assert [order.id for order in recent_orders] == list(
        range(12, 2, -1)
    )
