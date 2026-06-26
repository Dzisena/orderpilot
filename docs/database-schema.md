# Database Schema

The application uses SQLite with SQLAlchemy 2.0 async.

## `orders`

| Field | Type | Description |
| --- | --- | --- |
| `id` | Integer | Primary key |
| `customer_name` | String | Customer name |
| `phone` | String | Customer phone number |
| `description` | Text | Order description |
| `telegram_user_id` | BigInteger, nullable | Telegram user ID for customer history and notifications |
| `status` | String enum | Current order status |
| `created_at` | DateTime | UTC creation timestamp |
| `updated_at` | DateTime | UTC update timestamp |

## Status Values

| Enum | Stored value | Meaning |
| --- | --- | --- |
| `NEW` | `new` | Order is waiting for admin review |
| `IN_PROGRESS` | `in_progress` | Order is being processed |
| `COMPLETED` | `completed` | Order is complete |

## Notes

SQLite keeps the project simple to run locally and in Docker. The Docker setup
stores `orders.db` in a persistent volume.

SQLAlchemy `create_all()` creates missing tables but does not modify existing
tables. If a local development database has an old schema, recreate the SQLite
file or add a migration tool before preserving production data.
