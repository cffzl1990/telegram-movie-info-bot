# Contributing

Thanks for helping improve the Telegram Movie Info Search Bot.

## Ground rules

- Film information only: no pirated-download links, resource indexes, or
  instructions for infringing access.
- Never commit bot tokens, `.env` files, member data, invite links, or a
  production catalogue. Use `movies.example.json` for examples.
- Keep the runtime dependency-free unless a change clearly justifies a new
  dependency and the maintainer agrees first.
- Catalogue examples must be fictional or clearly sourced, with original
  short notes rather than copied synopses.

## Development

```bash
cp movies.example.json movies.json
python3 -m unittest discover -s tests -v
```

Please add or update tests for search ranking, date filtering, formatting,
or privacy-sensitive logging changes.

## Pull requests

Describe the user-visible change, how you tested it, and any configuration
or privacy impact. Small, focused pull requests are easier to review.
