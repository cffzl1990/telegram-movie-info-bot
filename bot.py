#!/usr/bin/env python3
"""Telegram movie-information search bot.

A small, dependency-free Telegram bot for communities that share legal
film information: release dates, genres, ratings notes, and where a title
can be watched through legitimate channels. It does not provide or index
pirated downloads.

Configuration is read from environment variables only. In particular, the
bot token must never be committed to source control:

    TELEGRAM_BOT_TOKEN   required, from @BotFather
    MOVIES_FILE          optional, defaults to movies.json beside this file
    COMMUNITY_NAME       optional display name used in greetings
    COMMUNITY_LINK       optional public community link shown in cards
    BOT_USERNAME         optional, without "@", used in the help text

Run:
    cp movies.example.json movies.json
    TELEGRAM_BOT_TOKEN="..." python3 bot.py
"""

from __future__ import annotations

import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}" if TOKEN else ""
DATA_FILE = Path(os.environ.get("MOVIES_FILE", BASE_DIR / "movies.json"))
MISSING_FILE = BASE_DIR / "missing.json"
COMMUNITY_NAME = os.environ.get("COMMUNITY_NAME", "影视信息搜索")
COMMUNITY_LINK = os.environ.get("COMMUNITY_LINK", "").strip()
BOT_USERNAME = os.environ.get("BOT_USERNAME", "").strip().lstrip("@")


def footer() -> str:
    if not COMMUNITY_LINK:
        return ""
    return (
        "\n\n🔍 更多新片上映信息、评分和正版观看渠道，"
        f"来「{COMMUNITY_NAME}」群里查：{COMMUNITY_LINK}"
    )


def load_movies(path: Path = DATA_FILE) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    movies = data["movies"] if isinstance(data, dict) else data
    return [m for m in movies if isinstance(m, dict) and m.get("title")]


def api_call(method: str, params: dict | None = None) -> dict:
    url = f"{API}/{method}"
    data = urllib.parse.urlencode(params or {}).encode()
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.load(resp)


def send_message(chat_id: int, text: str) -> None:
    try:
        api_call("sendMessage", {"chat_id": chat_id, "text": text})
    except Exception as exc:  # keep the long-poll loop alive
        print("sendMessage failed:", exc)


def format_movie(movie: dict) -> str:
    return (
        f"🎬 {movie['title']}\n"
        f"📅 上映／上线：{movie.get('date', '待公布')}\n"
        f"📌 类型：{movie.get('type', '影视')}｜{movie.get('platform', '待公布')}\n"
        f"💬 {movie.get('note', '')}"
    )


def log_missing(query: str) -> None:
    """Record an unmatched title for maintainers.

    Only the query and date are stored. Usernames and user IDs are
    deliberately not recorded.
    """
    missing: list[dict] = []
    if MISSING_FILE.exists():
        try:
            missing = json.loads(MISSING_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            missing = []
    missing.append({"query": query, "date": dt.date.today().isoformat()})
    MISSING_FILE.write_text(
        json.dumps(missing, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _match_score(movie: dict, query: str) -> int:
    """Higher is better; 0 means no match."""
    names = [movie["title"].lower()] + [
        str(alias).lower() for alias in movie.get("aliases", [])
    ]
    if query in names:
        return 100
    if any(name.startswith(query) for name in names if name):
        return 80
    if any(query in name for name in names if name):
        return 60
    if any(name and name in query for name in names):
        return 40
    return 0


def search_movies(movies: list[dict], query: str) -> list[dict]:
    q = query.strip().lower()
    if not q:
        return []
    scored = [(score, movie) for movie in movies if (score := _match_score(movie, q))]
    scored.sort(key=lambda item: (-item[0], item[1].get("date", ""), item[1]["title"]))
    return [movie for _, movie in scored]


def upcoming_movies(
    movies: list[dict], today: dt.date | None = None, days: int = 7
) -> list[dict]:
    """Titles released from today through the next ``days - 1`` days."""
    start = today or dt.date.today()
    end = start + dt.timedelta(days=days - 1)
    result = []
    for movie in movies:
        try:
            released = dt.date.fromisoformat(str(movie.get("date", "")))
        except ValueError:
            continue
        if start <= released <= end:
            result.append(movie)
    return sorted(result, key=lambda m: (m["date"], m["title"]))


def sorted_movies(movies: list[dict]) -> list[dict]:
    return sorted(movies, key=lambda m: (m.get("date", "9999-12-31"), m["title"]))


def help_text() -> str:
    inline_hint = (
        f"\n在任何聊天框输入 @{BOT_USERNAME} 加片名，也能查并分享信息卡。"
        if BOT_USERNAME
        else ""
    )
    return (
        f"欢迎使用{COMMUNITY_NAME}！\n"
        "直接发片名就能查上映日期、类型和正版观看渠道。\n\n"
        "指令：\n"
        "/本周 — 未来 7 天上映／上线片单\n"
        "/新片 — 全部片单（按日期排序）\n"
        "/help — 使用说明"
        f"{inline_hint}\n\n"
        "本机器人只提供影视信息，不提供盗版下载链接。"
    )


def handle_message(msg: dict) -> None:
    chat_id = msg["chat"]["id"]

    new_members = msg.get("new_chat_members") or []
    names = "、".join(
        member.get("first_name", "新朋友")
        for member in new_members
        if not member.get("is_bot")
    )
    if names:
        send_message(
            chat_id,
            f"👋 欢迎 {names} 加入{COMMUNITY_NAME}！\n"
            "直接发片名就能查上映日期、评分和正版观看渠道。\n"
            "置顶有群规，祝追剧愉快 🎬",
        )
        return

    text = (msg.get("text") or "").strip()
    if not text:
        return

    # Telegram appends @BotUsername to commands in groups.
    command = text.split("@", 1)[0] if text.startswith("/") else text
    movies = load_movies()

    if command in ("/start", "/help"):
        send_message(chat_id, help_text())
        return

    if command == "/本周":
        upcoming = upcoming_movies(movies)
        if not upcoming:
            send_message(chat_id, "未来 7 天暂时没有已收录的上映／上线片单。")
            return
        lines = ["📅 未来 7 天上映／上线："]
        lines += [
            f"· {m['date']}《{m['title']}》— {m.get('platform', '待公布')}"
            for m in upcoming
        ]
        send_message(chat_id, "\n".join(lines) + footer())
        return

    if command == "/新片":
        lines = ["🎬 片单（按上映／上线日期排序）："]
        lines += [
            f"· {m.get('date', '待公布')}《{m['title']}》— {m.get('platform', '待公布')}"
            for m in sorted_movies(movies)
        ]
        lines.append("\n直接发片名可以查详细信息。")
        send_message(chat_id, "\n".join(lines) + footer())
        return

    if text.startswith("/"):
        return

    results = search_movies(movies, text)
    if results:
        send_message(
            chat_id,
            "\n\n".join(format_movie(movie) for movie in results[:3]) + footer(),
        )
    else:
        log_missing(text)
        send_message(
            chat_id,
            f"还没收录「{text}」，已经记下来了，维护者会补上。\n"
            "也可以发 /新片 看看已收录的片单。",
        )


def handle_inline_query(inline_query: dict) -> None:
    query = (inline_query.get("query") or "").strip()
    movies = load_movies()
    results = search_movies(movies, query) if query else sorted_movies(movies)
    articles = []
    for index, movie in enumerate(results[:10]):
        description = (
            f"{movie.get('date', '待公布')}｜{movie.get('platform', '待公布')}"
            f"｜{movie.get('note', '')}"
        )[:120]
        articles.append(
            {
                "type": "article",
                "id": str(index),
                "title": f"🎬 {movie['title']}",
                "description": description,
                "input_message_content": {
                    "message_text": format_movie(movie) + footer()
                },
            }
        )
    params: dict = {
        "inline_query_id": inline_query["id"],
        "results": json.dumps(articles, ensure_ascii=False),
        "cache_time": 60,
        "is_personal": "true",
    }
    if COMMUNITY_LINK:
        params["button"] = json.dumps(
            {"text": f"加入{COMMUNITY_NAME}群", "start_parameter": "join"},
            ensure_ascii=False,
        )
    try:
        api_call("answerInlineQuery", params)
    except Exception as exc:
        print("answerInlineQuery failed:", exc)


def main() -> None:
    if not TOKEN:
        print("Please set TELEGRAM_BOT_TOKEN first.")
        raise SystemExit(1)
    if not DATA_FILE.exists():
        print(f"Data file not found: {DATA_FILE}")
        print("Copy movies.example.json to movies.json, then edit it.")
        raise SystemExit(1)

    print(f"{COMMUNITY_NAME} bot started; waiting for messages…")
    offset = 0
    while True:
        try:
            response = api_call(
                "getUpdates",
                {
                    "offset": offset,
                    "timeout": 30,
                    "allowed_updates": json.dumps(["message", "inline_query"]),
                },
            )
            for update in response.get("result", []):
                offset = update["update_id"] + 1
                if update.get("message"):
                    handle_message(update["message"])
                if update.get("inline_query"):
                    handle_inline_query(update["inline_query"])
        except Exception as exc:  # network hiccups should not kill the bot
            print("Polling error; retrying in 5 seconds:", exc)
            time.sleep(5)


if __name__ == "__main__":
    main()
