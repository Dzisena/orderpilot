from aiogram import Router

from app.bot.handlers.admin import router as admin_router
from app.bot.handlers.customer_orders import router as customer_orders_router
from app.bot.handlers.order import router as order_router
from app.bot.handlers.start import router as start_router


def get_handlers_router() -> Router:
    router = Router(name="handlers")
    router.include_router(start_router)
    router.include_router(admin_router)
    router.include_router(customer_orders_router)
    router.include_router(order_router)
    return router
