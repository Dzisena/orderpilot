from datetime import datetime, timezone
from html import escape

from app.models.order import Order, OrderStatus


STATUS_DISPLAY_NAMES = {
    OrderStatus.NEW: "🟡 New",
    OrderStatus.IN_PROGRESS: "🔵 In Progress",
    OrderStatus.COMPLETED: "🟢 Completed",
}


def format_order_confirmation(
    customer_name: str,
    phone: str,
    description: str,
) -> str:
    return (
        "📋 <b>Confirm your order</b>\n\n"
        f"👤 {escape(customer_name)}\n\n"
        f"📞 {escape(phone)}\n\n"
        f"📝 {escape(description)}\n\n"
        "Press <b>Confirm Order</b> to submit."
    )


def format_order_details(order: Order) -> str:
    return "\n".join(
        [
            f"📦 <b>Order #{order.id}</b>",
            "",
            "👤 <b>Customer</b>",
            escape(order.customer_name),
            "",
            "📞 <b>Phone</b>",
            escape(order.phone),
            "",
            "📝 <b>Description</b>",
            escape(order.description),
            "",
            "📊 <b>Status</b>",
            format_status_name(order.status),
            "",
            "🕒 <b>Created</b>",
            format_datetime(order.created_at),
            "",
            "🔄 <b>Updated</b>",
            format_datetime(order.updated_at),
        ]
    )


def format_customer_orders(orders: list[Order]) -> str:
    if not orders:
        return (
            "📭 <b>You don't have any orders yet.</b>\n\n"
            'Tap "📦 Create Order" to place your first order.'
        )

    previews = [format_customer_order_preview(order) for order in orders]
    return "\n\n".join(
        [
            "📋 <b>My Orders</b>",
            "Here are your latest orders.",
            *previews,
        ]
    )


def format_admin_orders(orders: list[Order]) -> str:
    if not orders:
        return (
            "📭 <b>No Orders Yet</b>\n\n"
            "There are currently no orders available."
        )

    previews = [format_admin_order_preview(order) for order in orders]
    return "\n\n".join(
        [
            "📂 <b>Latest Orders</b>",
            "Showing the 10 most recent orders.",
            *previews,
        ]
    )


def format_customer_order_preview(order: Order) -> str:
    return "\n".join(
        [
            f"📦 <b>Order #{order.id}</b>",
            f"📝 {format_description_preview(order.description)}",
            f"📊 {format_status_name(order.status)}",
            f"🕒 {format_datetime(order.created_at)}",
        ]
    )


def format_admin_order_preview(order: Order) -> str:
    return "\n".join(
        [
            f"📦 <b>Order #{order.id}</b>",
            f"👤 {escape(order.customer_name)}",
            f"📞 {escape(order.phone)}",
            f"📝 {format_description_preview(order.description)}",
            f"📊 {format_status_name(order.status)}",
            f"🕒 {format_datetime(order.created_at)}",
        ]
    )


def format_order_created_success(order: Order) -> str:
    return "\n".join(
        [
            "✅ <b>Order Created Successfully</b>",
            "",
            "Your order has been received.",
            "",
            "📦 <b>Order ID</b>",
            f"#{order.id}",
            "",
            "We will notify you when the status changes.",
        ]
    )


def format_status_notification(order: Order) -> str:
    if order.status == OrderStatus.COMPLETED:
        title = "🎉 <b>Your Order is Ready</b>"
        closing = "Thank you for choosing our service."
    else:
        title = "📢 <b>Order Update</b>"
        closing = "Thank you for your patience."

    return "\n".join(
        [
            title,
            "",
            f"📦 Order #{order.id}",
            "",
            "Status:",
            format_status_name(order.status),
            "",
            closing,
        ]
    )


def format_description_preview(
    description: str,
    limit: int = 60,
) -> str:
    normalized = " ".join(description.split())

    if len(normalized) <= limit:
        return escape(normalized)

    return f"{escape(normalized[: limit - 3].rstrip())}..."


def format_status_name(status: OrderStatus) -> str:
    return STATUS_DISPLAY_NAMES[status]


def format_datetime(value: datetime) -> str:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)

    return value.strftime("%Y-%m-%d %H:%M UTC")
