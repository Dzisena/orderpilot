# Architecture

Telegram OrderFlow Bot uses a small layered architecture that keeps Telegram
interaction, business rules, and persistence separate.

```mermaid
flowchart LR
    Customer["Telegram user"] --> Bot["Telegram bot"]
    Admin["Telegram admin"] --> Bot

    Bot --> Handlers["Handlers"]
    Handlers --> Services["Services"]
    Services --> Repositories["Repositories"]
    Repositories --> Database["SQLite database"]

    Handlers --> FSM["FSM states"]
    Handlers --> Keyboards["Keyboards"]
    Handlers --> Formatting["Formatting utilities"]
    Middlewares["Middlewares"] --> Handlers
```

## Request Flow

1. A customer or admin sends a Telegram message or presses a button.
2. aiogram routes the update to the matching handler.
3. Middleware provides an async SQLAlchemy session.
4. The handler calls a service.
5. The service validates input and applies order status rules.
6. The repository reads from or writes to SQLite.
7. The bot sends a formatted Telegram response.

## Layer Responsibilities

- `app/bot/handlers/` contains Telegram message and callback handlers.
- `app/services/` contains validation and order workflow rules.
- `app/repositories/` contains database queries.
- `app/models/` contains SQLAlchemy models.
- `app/utils/` contains shared formatting helpers.

The goal is straightforward code that is easy to test, read, and extend.
