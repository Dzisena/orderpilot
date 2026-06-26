from datetime import datetime, timezone

from app.models.order import Order, OrderStatus
from app.utils.order_formatting import (
    format_description_preview,
    format_order_confirmation,
    format_order_details,
    format_status_name,
)


def test_order_formatting_escapes_customer_input() -> None:
    confirmation = format_order_confirmation(
        customer_name="<Jane>",
        phone="+1 & 555",
        description="<b>Gift box</b>",
    )
    order = Order(
        id=1,
        customer_name="<Jane>",
        phone="+1 & 555",
        description="<b>Gift box</b>",
        status=OrderStatus.NEW,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    details = format_order_details(order)

    assert "&lt;Jane&gt;" in confirmation
    assert "&lt;b&gt;Gift box&lt;/b&gt;" in confirmation
    assert "&lt;Jane&gt;" in details
    assert "<b>Gift box</b>" not in details


def test_preview_and_status_formatting() -> None:
    preview = format_description_preview(
        "A description with extra words",
        limit=16,
    )

    assert preview.endswith("...")
    assert len(preview) <= 16
    assert format_status_name(OrderStatus.IN_PROGRESS) == "🔵 In Progress"
