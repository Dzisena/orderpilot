from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderStatus


class OrderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_order(
        self,
        customer_name: str,
        phone: str,
        description: str,
        telegram_user_id: int | None = None,
    ) -> Order:
        order = Order(
            customer_name=customer_name,
            phone=phone,
            description=description,
            telegram_user_id=telegram_user_id,
        )
        self._session.add(order)
        await self._session.flush()
        await self._session.refresh(order)
        return order

    async def get_by_id(self, order_id: int) -> Order | None:
        return await self._session.get(Order, order_id)

    async def list_orders(self) -> list[Order]:
        result = await self._session.execute(
            select(Order).order_by(Order.id)
        )
        return list(result.scalars().all())

    async def get_recent_orders(self, limit: int = 10) -> list[Order]:
        result = await self._session.execute(
            select(Order)
            .order_by(Order.created_at.desc(), Order.id.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_orders_by_telegram_user_id(
        self,
        telegram_user_id: int,
        limit: int = 10,
    ) -> list[Order]:
        result = await self._session.execute(
            select(Order)
            .where(Order.telegram_user_id == telegram_user_id)
            .order_by(Order.created_at.desc(), Order.id.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id_and_telegram_user_id(
        self,
        order_id: int,
        telegram_user_id: int,
    ) -> Order | None:
        result = await self._session.execute(
            select(Order).where(
                Order.id == order_id,
                Order.telegram_user_id == telegram_user_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_status(self, status: OrderStatus) -> list[Order]:
        result = await self._session.execute(
            select(Order)
            .where(Order.status == status)
            .order_by(Order.id)
        )
        return list(result.scalars().all())

    async def update_status(
        self,
        order_id: int,
        status: OrderStatus,
    ) -> Order | None:
        order = await self.get_by_id(order_id)

        if order is None:
            return None

        order.status = status
        await self._session.flush()
        await self._session.refresh(order)
        return order
