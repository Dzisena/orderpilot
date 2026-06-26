# Deployment Guide

This guide covers local and Docker-based setup for Telegram OrderFlow Bot.

## Local Setup

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

Set the required values:

```dotenv
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=123456789
DATABASE_URL=sqlite+aiosqlite:///orders.db
LOG_LEVEL=INFO
```

Start the bot:

```powershell
python -m app.main
```

## Docker Setup

Copy `.env.example` to `.env` and set `BOT_TOKEN`.

Build and start:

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

Stop:

```powershell
docker compose down
```

## Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `BOT_TOKEN` | Yes | Telegram bot token from BotFather |
| `ADMIN_IDS` | No | Comma-separated Telegram user IDs with admin access |
| `DATABASE_URL` | No | SQLAlchemy async database URL |
| `LOG_LEVEL` | No | Logging level such as `INFO` or `DEBUG` |

## SQLite Persistence

Local runs store `orders.db` in the project directory when using the default
database URL.

Docker runs store the database at `/data/orders.db` inside the container. The
`/data` directory is backed by the `telegram-orderflow-bot-data` Docker volume,
so order data survives rebuilds and normal restarts.

To remove Docker-stored data:

```powershell
docker compose down -v
```

## Troubleshooting

### Bot does not start

- Check that `BOT_TOKEN` is set correctly.
- Make sure dependencies are installed.
- For Docker, inspect logs with `docker compose logs -f bot`.

### Admin panel is not visible

- Add your Telegram user ID to `ADMIN_IDS`.
- Use comma-separated IDs, for example `ADMIN_IDS=123456789,987654321`.
- Restart the bot after changing `.env`.

### Orders are not saved

- Check `DATABASE_URL`.
- Make sure the bot can write to the database location.
- In Docker, confirm the named volume exists.

### Local database schema is outdated

This project does not include migrations. If your local SQLite file was created
with an older schema and contains no data you need to keep, recreate it:

```powershell
Remove-Item .\orders.db -ErrorAction SilentlyContinue
```
