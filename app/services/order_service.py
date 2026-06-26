import logging

from app.models.order import Order, OrderStatus
from app.repositories.order_repository import OrderRepository

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    async def create_order(
        self,
        customer_name: str,
        phone: str,
        description: str,
        telegram_user_id: int | None = None,
    ) -> Order:
        order = await self._repository.create_order(
            customer_name=self._require_value(
                customer_name,
                "customer_name",
            ),
            phone=self._require_value(phone, "phone"),
            description=self._require_value(
                description,
                "description",
            ),
            telegram_user_id=telegram_user_id,
        )
        logger.info("Created order %s", order.id)
        return order

    async def get_order(self, order_id: int) -> Order | None:
        return await self._repository.get_by_id(order_id)

    async def get_all_orders(self) -> list[Order]:
        return await self._repository.list_orders()

    async def get_recent_orders(self, limit: int = 10) -> list[Order]:
        self._validate_limit(limit)

        return await self._repository.get_recent_orders(limit)

    async def get_customer_orders(
        self,
        telegram_user_id: int,
        limit: int = 10,
    ) -> list[Order]:
        self._validate_limit(limit)
        return await self._repository.list_orders_by_telegram_user_id(
            telegram_user_id,
            limit,
        )

    async def get_customer_order(
        self,
        order_id: int,
        telegram_user_id: int,
    ) -> Order | None:
        return await self._repository.get_by_id_and_telegram_user_id(
            order_id,
            telegram_user_id,
        )

    async def get_orders_by_status(
        self,
        status: OrderStatus,
    ) -> list[Order]:
        return await self._repository.list_by_status(status)

    async def change_order_status(
        self,
        order_id: int,
        status: OrderStatus,
    ) -> Order | None:
        current_order = await self._repository.get_by_id(order_id)

        if current_order is None:
            return None

        if current_order.status == status:
            raise ValueError("The order already has the selected status.")

        allowed_transitions = {
            OrderStatus.NEW: {
                OrderStatus.IN_PROGRESS,
                OrderStatus.COMPLETED,
            },
            OrderStatus.IN_PROGRESS: {OrderStatus.COMPLETED},
            OrderStatus.COMPLETED: set(),
        }

        if status not in allowed_transitions[current_order.status]:
            raise ValueError(
                "This status change is not allowed for the order."
            )

        order = await self._repository.update_status(order_id, status)

        if order is not None:
            logger.info(
                "Changed order %s status to %s",
                order.id,
                status.value,
            )

        return order

    @staticmethod
    def _require_value(value: str, field_name: str) -> str:
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError(f"{field_name} cannot be empty")

        return cleaned_value

    @staticmethod
    def _validate_limit(limit: int) -> None:
        if limit < 1:
            raise ValueError("limit must be greater than zero")
