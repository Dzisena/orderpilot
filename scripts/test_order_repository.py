import asyncio
from pathlib import Path

from sqlalchemy import text

from app.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)
from app.models.order import OrderStatus
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService

DATABASE_PATH = Path("repository_test.db")
DATABASE_URL = f"sqlite+aiosqlite:///{DATABASE_PATH.as_posix()}"


async def main() -> None:
    DATABASE_PATH.unlink(missing_ok=True)
    engine = create_database_engine(DATABASE_URL)
    session_factory = create_session_factory(engine)

    try:
        await init_db(engine)

        async with session_factory() as session:
            async with session.begin():
                service = OrderService(OrderRepository(session))

                try:
                    await service.create_order("", "", "")
                except ValueError as error:
                    print("Validation:", error)

                order = await service.create_order(
                    customer_name="Jane Customer",
                    phone="+1 555 0100",
                    description="Prepare a sample customer order",
                    telegram_user_id=123456789,
                )
                print("Created:", order)
                order_id = order.id

        async with session_factory() as session:
            async with session.begin():
                service = OrderService(OrderRepository(session))

                loaded_order = await service.get_order(order_id)
                print("Loaded:", loaded_order)

                orders = await service.get_all_orders()
                print("All orders:", orders)

                assert loaded_order is not None
                customer_orders = await service.get_customer_orders(
                    123456789
                )
                assert [item.id for item in customer_orders] == [order_id]
                assert await service.get_customer_order(
                    order_id,
                    999999999,
                ) is None
                previous_updated_at = loaded_order.updated_at
                await asyncio.sleep(0.01)

                updated_order = await service.change_order_status(
                    order_id,
                    OrderStatus.IN_PROGRESS,
                )
                print("Updated:", updated_order)
                assert updated_order is not None
                assert updated_order.updated_at > previous_updated_at
                print("Timestamp updated:", updated_order.updated_at)

        async with session_factory() as session:
            async with session.begin():
                service = OrderService(OrderRepository(session))

                in_progress = await service.get_orders_by_status(
                    OrderStatus.IN_PROGRESS
                )
                print("In-progress orders:", in_progress)

                stored_status = await session.scalar(
                    text(
                        "SELECT status FROM orders WHERE id = :order_id"
                    ),
                    {"order_id": order_id},
                )
                print("Stored status value:", stored_status)

                assert stored_status == OrderStatus.IN_PROGRESS.value
    finally:
        await engine.dispose()
        DATABASE_PATH.unlink(missing_ok=True)


if __name__ == "__main__":
    asyncio.run(main())
