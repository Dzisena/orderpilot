import argparse
import asyncio

from app.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService

DEFAULT_DATABASE_URL = "sqlite+aiosqlite:///./orders.db"


async def list_orders(database_url: str) -> None:
    engine = create_database_engine(database_url)
    session_factory = create_session_factory(engine)

    try:
        await init_db(engine)

        async with session_factory() as session:
            service = OrderService(OrderRepository(session))
            orders = await service.get_all_orders()

            if not orders:
                print("No orders found.")
                return

            for order in orders:
                print(
                    f"#{order.id} | {order.customer_name} | "
                    f"{order.phone} | user={order.telegram_user_id} | "
                    f"{order.status.value} | "
                    f"{order.description}"
                )
    finally:
        await engine.dispose()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="List orders stored in the SQLite database."
    )
    parser.add_argument(
        "--database-url",
        default=DEFAULT_DATABASE_URL,
        help="SQLAlchemy database URL.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    asyncio.run(list_orders(arguments.database_url))
