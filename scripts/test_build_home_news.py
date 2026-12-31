"""Tests of "New this week" with fixed dates: python3 -m unittest scripts.test_build_home_news"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import build_home_news as news

ISSUE = """<section class="tj-issue" data-date="2026-12-30"><article class="tj-lead">
<img src="al-tijarah/pictures/lead.jpg"/><h2>Money &amp; <em>trade</em></h2></article></section>"""
HOME = f"<body>\nbefore\n{news.START}\n{news.END}\nafter\n</body>"
VIDEOS = [
    {"id": "longfilm001", "kind": "film", "title": "A Long Film", "title_ur": "لمبی فلم", "length": "19:29", "public_from": "2026-12-28T21:00:00-05:00"},
    {"id": "shortfilm01", "kind": "short", "title": "A Short", "title_ur": "مختصر", "length": "2:57", "public_from": "2026-12-30T03:00:00-05:00"},
    {"id": "lecture0008", "kind": "lecture", "lecture": 8, "title": "Eight", "title_ur": "آٹھ", "length": "15:41", "public_from": "2026-12-29"},
    {"id": "lecture0009", "kind": "lecture", "title": "Lecture 9: Nine", "title_ur": "لیکچر 9: نو", "length": "15:01", "public_from": "2026-12-31T21:00:00-05:00"},
]


class HomeNews(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)
        for name in ("data", "ur/films", "images/videos"):
            (self.site / name).mkdir(parents=True)
        (self.site / "blog.html").write_text(ISSUE, encoding="utf-8")
        for name in ("index.html", "ur/index.html"):
            (self.site / name).write_text(HOME, encoding="utf-8")
        for video in VIDEOS:
            (self.site / f"images/videos/{video['id']}.jpg").write_bytes(b"x")
        self.data(VIDEOS)

    def data(self, videos):
        (self.site / "data/videos.json").write_text(json.dumps({"videos": videos}), encoding="utf-8")

    def run_at(self, now):
        self.said = io.StringIO()
        with mock.patch("sys.argv", ["x", "--site", str(self.site), "--now", now]), contextlib.redirect_stdout(self.said), contextlib.redirect_stderr(self.said):
            code = news.main()
        return code, (self.site / "index.html").read_text(encoding="utf-8"), (self.site / "ur/index.html").read_text(encoding="utf-8")

    def test_lecture_waits_for_its_time(self):
        code, page, _ = self.run_at("2026-12-31T20:59:00-05:00")
        self.assertEqual(code, 0)
        self.assertIn("lecture0008", page)
        self.assertIn("Lecture 8", page)
        self.assertNotIn("lecture0009", page)
        _, page, urdu = self.run_at("2026-12-31T21:00:00-05:00")
        self.assertIn("lecture0009", page)
        self.assertIn('Lecture 9</span><h3 class="home-news-title">Nine</h3>', page)
        self.assertIn("لیکچر 9</span>", urdu)
        self.assertNotIn("lecture0008", page)

    def test_long_film_keeps_its_place_for_three_days(self):
        self.assertIn("longfilm001", self.run_at("2026-12-31T20:00:00-05:00")[1])
        later = self.run_at("2027-01-01T09:00:00-05:00")[1]
        self.assertNotIn("longfilm001", later)
        self.assertIn("youtube.com/shorts/shortfilm01", later)

    def test_heading_when_something_is_older_than_a_week(self):
        self.assertIn(">New this week<", self.run_at("2027-01-01T12:00:00-05:00")[1])
        _, page, urdu = self.run_at("2027-01-08T12:00:00-05:00")
        self.assertIn(">Latest<", page)
        self.assertIn(">تازہ ترین<", urdu)

    def test_own_page_when_it_exists(self):
        self.data([dict(VIDEOS[0], page="ur/films/long.html"), VIDEOS[2]])
        self.assertIn("watch?v=longfilm001", self.run_at("2026-12-29T12:00:00-05:00")[1])
        (self.site / "ur/films/long.html").write_text("x", encoding="utf-8")
        _, page, urdu = self.run_at("2026-12-29T12:00:00-05:00")
        self.assertIn('href="ur/films/long.html" hreflang="ur"', page)
        self.assertIn('href="films/long.html"', urdu)

    def test_lecture_leads_to_its_place_on_the_course_page(self):
        now = "2026-12-31T12:00:00-05:00"
        self.assertIn("watch?v=lecture0008", self.run_at(now)[1])
        for name in ("course.html", "ur/course.html"):
            (self.site / name).write_text('<li id="lecture-7"></li>', encoding="utf-8")
        self.assertIn("watch?v=lecture0008", self.run_at(now)[1])
        for name in ("course.html", "ur/course.html"):
            (self.site / name).write_text('<li id="lecture-8"></li>', encoding="utf-8")
        _, page, urdu = self.run_at(now)
        self.assertIn('href="course.html#lecture-8"', page)
        self.assertIn('href="course.html#lecture-8"', urdu)

    def test_urdu_headline_of_the_newspaper(self):
        _, page, urdu = self.run_at("2026-12-31T12:00:00-05:00")
        self.assertIn(">Money &amp; trade</h3>", page)
        self.assertIn('lang="en" dir="ltr">Money &amp; trade</h3>', urdu)
        (self.site / "data/home-news.json").write_text(json.dumps({"al_tijarah_ur": {"2026-12-30": "پیسہ اور تجارت"}}), encoding="utf-8")
        self.assertIn('home-news-title">پیسہ اور تجارت</h3>', self.run_at("2026-12-31T12:00:00-05:00")[2])

    def test_film_without_picture_is_left_out(self):
        (self.site / "images/videos/lecture0009.jpg").unlink()
        code, page, _ = self.run_at("2027-01-02T12:00:00-05:00")
        self.assertEqual(code, 0)
        self.assertIn("lecture0008", page)
        self.assertIn("lecture0009.jpg is missing", self.said.getvalue())

    def test_pages_stay_when_data_is_missing(self):
        self.run_at("2026-12-31T12:00:00-05:00")
        before = (self.site / "index.html").read_text(encoding="utf-8")
        self.assertIn("home-news", before)
        (self.site / "data/videos.json").unlink()
        code, page, _ = self.run_at("2027-01-03T12:00:00-05:00")
        self.assertEqual((code, page), (1, before))
        self.data(VIDEOS)
        (self.site / "blog.html").write_text("no issue", encoding="utf-8")
        code, page, _ = self.run_at("2027-01-03T12:00:00-05:00")
        self.assertEqual((code, page), (1, before))

    def test_rest_of_the_page_is_untouched(self):
        page = self.run_at("2026-12-31T12:00:00-05:00")[1]
        self.assertTrue(page.startswith(f"<body>\nbefore\n{news.START}"))
        self.assertTrue(page.endswith(f"{news.END}\nafter\n</body>"))
        self.assertEqual(self.run_at("2026-12-31T12:00:00-05:00")[1], page)


if __name__ == "__main__":
    unittest.main()
