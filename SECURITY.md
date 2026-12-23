# Security policy

## Reporting

Please report security issues privately to the maintainer through GitHub
rather than opening a public issue with exploit details or credentials.

## Bot tokens

- Treat a Telegram bot token like a password: anyone who has it can control
  the bot.
- Pass it only through the `TELEGRAM_BOT_TOKEN` environment variable or a
  secret manager. Never commit it, paste it into issues, or put it in a
  screenshot.
- If a token is exposed, revoke it in @BotFather immediately and deploy a
  newly issued token. Removing the exposed text afterwards is not enough,
  because copies may already exist.

## Data handled by the bot

The bot reads group messages needed to answer searches. Its unmatched-title
log (`missing.json`) stores only the query text and date; it does not store
usernames or user IDs. Operators should still tell their communities what
the bot does and keep local logs access-controlled.
