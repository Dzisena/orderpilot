# OrderPilot – Telegram Order Management Bot

[![Fiverr](https://img.shields.io/badge/Hire%20Me-Fiverr-1DBF73?logo=fiverr&logoColor=white)](https://www.fiverr.com/dzisena)
[![GitHub](https://img.shields.io/badge/GitHub-Dzisena-black?logo=github)](https://github.com/Dzisena)
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![FastAPI](https://img.shields.io/badge/aiogram-3.x-blue)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red)
![Docker](https://img.shields.io/badge/Docker-ready-blue?logo=docker)
![License](https://img.shields.io/badge/License-MIT-green)

> A clean Telegram-based order management bot for small businesses.

Telegram OrderPilot Bot lets customers create orders, view their own order
history, and receive status updates directly in Telegram. Administrators can
review recent orders, open order details, and move each order through a simple
workflow from New to In Progress to Completed.

The codebase is intentionally small and readable, with async database access,
clear layering, tests, Docker packaging, and client-friendly documentation.

## Features

### Customer

- Guided order creation with Telegram FSM
- Name, phone, and description validation
- Order confirmation before saving
- Personal `My Orders` screen
- Secure customer order details by Telegram user ID
- Automatic status notifications

### Admin

- Admin-only panel controlled by `ADMIN_IDS`
- Latest orders overview
- Full order detail screen
- Status actions for active orders
- Completed-order protection
- Best-effort customer notifications after status changes

### Engineering

- Python 3.12+
- aiogram 3
- SQLAlchemy 2.0 async
- SQLite with aiosqlite
- Repository and service layers
- Environment-based configuration
- Global error-handling middleware
- Unit tests with pytest
- Docker and Docker Compose support

## Screenshots

Screenshots can be added to `docs/screenshots/` before publishing the project.

| Screen | Placeholder |
| --- | --- |
| Customer start menu | `docs/screenshots/customer-start.png` |
| Create order flow | `docs/screenshots/create-order.png` |
| Order confirmation | `docs/screenshots/order-confirmation.png` |
| My Orders | `docs/screenshots/my-orders.png` |
| Admin panel | `docs/screenshots/admin-panel.png` |
| Order details | `docs/screenshots/order-details.png` |
| Status notification | `docs/screenshots/status-notification.png` |

## Demo

A short demo GIF or video can be placed at:

```text
docs/demo/orderflow-demo.gif
```

Suggested demo flow:

1. Customer creates and confirms an order.
2. Admin opens the order from the admin panel.
3. Admin changes the status.
4. Customer receives the status notification.

## How It Works

```mermaid
flowchart LR
    Customer["Telegram customer"] --> Bot["Telegram bot"]
    Admin["Telegram admin"] --> Bot
    Bot --> Handlers["Handlers"]
    Handlers --> Services["Services"]
    Services --> Repositories["Repositories"]
    Repositories --> DB["SQLite database"]
```

- **Handlers** process Telegram messages, callbacks, and FSM state.
- **Services** validate input and enforce order status rules.
- **Repositories** keep database queries isolated.
- **Middleware** injects database sessions and handles unexpected errors.
- **Utilities** keep Telegram HTML messages consistent and safe.

More details: [docs/architecture.md](docs/architecture.md)

## Project Structure

```text
app/
|-- bot/
|   |-- filters/
|   |-- handlers/
|   |-- keyboards/
|   |-- middlewares/
|   `-- states/
|-- config/
|-- database/
|-- models/
|-- repositories/
|-- services/
|-- utils/
`-- main.py
docs/
|-- demo/
|-- screenshots/
|-- architecture.md
|-- database-schema.md
|-- deployment.md
`-- fiverr-case-study.md
scripts/
tests/
Dockerfile
docker-compose.yml
```

## Setup

### 1. Create a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

For development and tests:

```powershell
pip install -r requirements-dev.txt
```

### 3. Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Set your Telegram bot token and admin IDs:

```dotenv
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=123456789,987654321
DATABASE_URL=sqlite+aiosqlite:///orders.db
LOG_LEVEL=INFO
```

| Variable | Description |
| --- | --- |
| `BOT_TOKEN` | Telegram bot token from BotFather |
| `ADMIN_IDS` | Comma-separated Telegram user IDs with admin access |
| `DATABASE_URL` | Async SQLAlchemy database URL |
| `LOG_LEVEL` | Application logging level |

### 4. Run the bot

```powershell
python -m app.main
```

Database tables are created automatically on startup.

## Docker

Start the bot with Docker Compose:

```powershell
docker compose up --build
```

Run in the background:

```powershell
docker compose up --build -d
```

View logs:

```powershell
docker compose logs -f bot
```

Stop the container:

```powershell
docker compose down
```

The SQLite database is stored at `/data/orders.db` inside the container and is
persisted in the `telegram-orderflow-bot-data` Docker volume.

Detailed deployment notes: [docs/deployment.md](docs/deployment.md)

## Customer Flow

1. Send `/start`.
2. Choose `📦 Create Order`.
3. Enter name, phone number, and order description.
4. Confirm the order summary.
5. Use `📋 My Orders` to view recent orders.
6. Receive a Telegram notification when the status changes.

Customer order details are scoped by Telegram user ID, so users cannot open
another customer's order through callback data.

## Admin Flow

1. Add the admin Telegram user ID to `ADMIN_IDS`.
2. Send `/admin` or choose `🛠 Admin Panel`.
3. Choose `📂 View Orders`.
4. Open an order detail screen.
5. Mark the order as In Progress or Completed.

Status changes are saved before customer notification is attempted. If the
notification fails, the admin action still succeeds and the error is logged.

## Database

The bot uses SQLite by default with one `orders` table. The model stores
customer details, order description, status, timestamps, and the optional
Telegram user ID used for customer history and notifications.

Schema reference: [docs/database-schema.md](docs/database-schema.md)

## Quality Commands

Compile-check Python modules:

```powershell
python -m compileall -q app scripts tests
```

Run tests:

```powershell
python -m pytest -q
```

Run the repository smoke test:

```powershell
python -m scripts.test_order_repository
```

List stored orders:

```powershell
python -m scripts.list_orders
```

## Additional Documentation

- [Architecture](docs/architecture.md)
- [Database schema](docs/database-schema.md)
- [Deployment guide](docs/deployment.md)
- [Fiverr case study copy](docs/fiverr-case-study.md)

## Support

For custom business automation work, contact me through Fiverr or GitHub.

## License

MIT License. See [LICENSE](LICENSE).
