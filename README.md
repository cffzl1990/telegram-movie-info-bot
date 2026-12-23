# Telegram Movie Info Search Bot（极速影视搜索）

A small, dependency-free Telegram bot for film communities. Members type a
title and get its release date, category, a short note, and legitimate
watching channels. It also supports inline search, a next-7-days list, a
full catalogue list, and a maintainer queue for titles that are not yet in
the index.

一个零依赖的 Telegram 影视信息搜索机器人：群友发片名，机器人回复上映／上线日期、类型、一句介绍和正版观看渠道；支持内联搜索、未来 7 天片单、全部片单，以及“未收录片名”待补清单。

> This project shares film **information only**. It does not provide, index,
> or link to pirated downloads.
>
> 本项目只提供影视**信息**，不提供、不索引盗版下载链接。

Live community（示例社区）：<https://t.me/jisu_yingshi>

## Features

- Title and alias search with exact-match-first ranking
- Inline mode: type `@YourBot title` in any chat and share an info card
- `/本周` — titles released in the next 7 days
- `/新片` — full catalogue sorted by release date
- `/help` — usage instructions
- Welcome message for new group members
- Unmatched titles are logged to `missing.json` for maintainers
  (query and date only — no usernames or user IDs)
- Python standard library only; no packages to install

## Quick start

Requirements: Python 3.10+ and a Telegram bot token from
[@BotFather](https://t.me/BotFather).

```bash
git clone <your-fork-or-this-repository>
cd telegram-movie-info-bot
cp movies.example.json movies.json
cp .env.example .env   # then fill in your own values; never commit .env
export TELEGRAM_BOT_TOKEN="123456:replace-with-your-token"
python3 bot.py
```

Then add the bot to your group. If members' plain-text title messages are
not reaching the bot, disable Group Privacy for the bot in BotFather
(`/setprivacy` → Disable) or make the bot a group admin, according to your
community's policy.

For inline mode, enable it in BotFather with `/setinline` and set a
placeholder such as “输入片名查上映信息”.

## Configuration

All configuration comes from environment variables. Secrets must stay out
of source control.

| Variable | Required | Purpose |
| --- | --- | --- |
| `TELEGRAM_BOT_TOKEN` | Yes | Bot token from BotFather. Never commit it. |
| `MOVIES_FILE` | No | Path to the catalogue JSON. Defaults to `movies.json`. |
| `COMMUNITY_NAME` | No | Display name used in greetings and cards. |
| `COMMUNITY_LINK` | No | Public community link appended to info cards. |
| `BOT_USERNAME` | No | Bot username without `@`, shown in help text. |

## Catalogue format

`movies.json` contains one object with a `movies` array:

```json
{
  "movies": [
    {
      "title": "示例电影",
      "aliases": ["Example Movie"],
      "date": "2026-12-25",
      "type": "院线",
      "platform": "院线热映",
      "note": "一句不剧透的介绍。"
    }
  ]
}
```

Keep entries factual and sourced: release date, category, legitimate
platform, and a short original note. Do not paste copyrighted synopses or
pirated-resource links into the catalogue.

## Privacy and safety

- The token is read from the environment and is never written to disk by
  this program.
- `missing.json` stores only the unmatched query and the date.
- `.env`, `missing.json`, logs, and local catalogue files are git-ignored.
- If a token is ever exposed, revoke it immediately in BotFather and issue
  a new one; deleting the commit is not enough.

See [SECURITY.md](SECURITY.md) for reporting and token-handling guidance.

## Development

```bash
python3 -m unittest discover -s tests -v
```

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Good
first contributions include catalogue-format validation, additional
languages for bot replies, and tests for search ranking.

## Roadmap

- Catalogue validation command for maintainers
- Optional rating/source fields with clear attribution
- Configurable reply language
- Deployment examples (systemd / Docker) without embedded secrets

## Maintainer

Maintained by [@cffzl1990](https://github.com/cffzl1990), who also operates
the live “极速影视搜索” community linked above.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
