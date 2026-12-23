import datetime as dt
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bot

MOVIES = [
    {
        "title": "星尘旅行",
        "aliases": ["Stardust Journey"],
        "date": "2026-12-25",
        "type": "动画",
        "platform": "院线",
        "note": "示例",
    },
    {
        "title": "星尘",
        "aliases": [],
        "date": "2026-12-24",
        "type": "院线",
        "platform": "院线",
        "note": "示例",
    },
    {
        "title": "城市夜话",
        "aliases": ["City Night Tales"],
        "date": "2027-01-10",
        "type": "剧集",
        "platform": "流媒体",
        "note": "示例",
    },
]


class SearchTests(unittest.TestCase):
    def test_exact_title_ranks_first(self):
        results = bot.search_movies(MOVIES, "星尘")
        self.assertEqual([m["title"] for m in results], ["星尘", "星尘旅行"])

    def test_alias_search_is_case_insensitive(self):
        results = bot.search_movies(MOVIES, "stardust journey")
        self.assertEqual([m["title"] for m in results], ["星尘旅行"])

    def test_empty_query_returns_nothing(self):
        self.assertEqual(bot.search_movies(MOVIES, "  "), [])

    def test_format_movie_contains_core_fields(self):
        card = bot.format_movie(MOVIES[0])
        self.assertIn("星尘旅行", card)
        self.assertIn("2026-12-25", card)
        self.assertIn("院线", card)


class UpcomingTests(unittest.TestCase):
    def test_next_seven_days_window(self):
        upcoming = bot.upcoming_movies(MOVIES, today=dt.date(2026, 12, 24), days=7)
        self.assertEqual([m["title"] for m in upcoming], ["星尘", "星尘旅行"])

    def test_invalid_dates_are_ignored(self):
        movies = MOVIES + [{"title": "坏日期", "date": "not-a-date"}]
        upcoming = bot.upcoming_movies(movies, today=dt.date(2026, 12, 24), days=7)
        self.assertNotIn("坏日期", [m["title"] for m in upcoming])


class SampleDataTests(unittest.TestCase):
    def test_example_catalogue_loads(self):
        path = Path(__file__).resolve().parents[1] / "movies.example.json"
        movies = bot.load_movies(path)
        self.assertGreaterEqual(len(movies), 3)
        for movie in movies:
            self.assertTrue(movie["title"])
            dt.date.fromisoformat(movie["date"])

    def test_example_catalogue_is_valid_json(self):
        path = Path(__file__).resolve().parents[1] / "movies.example.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("movies", data)


if __name__ == "__main__":
    unittest.main()
