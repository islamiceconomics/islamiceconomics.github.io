import contextlib
import io
import json
import tempfile
import unittest
import unittest.mock
from datetime import datetime
from pathlib import Path

from scripts import build_videos as b

WEBSITE = Path(__file__).resolve().parent.parent / "Website"
FILM, SHORT, FIRST, NEXT = "filmfilm-01", "shortshort1", "lecture--00", "lecture--01"
BEFORE, HOUR = "2027-01-03T08:59:59-05:00", "2027-01-03T09:00:00-05:00"


def data():
    return {
        "home": [FILM, FIRST],
        "groups": [{"id": "prices", "title": "Prices", "title_ur": "قیمتیں"}],
        "videos": [
            {"id": FILM, "kind": "film", "group": "long", "title": "Bread & Butter", "title_ur": "روٹی", "length": "32:23",
             "page": None, "public_from": "2026-12-26"},
            {"id": FIRST, "kind": "lecture", "group": "lectures", "title": "Lecture 0: The Map", "title_ur": "لیکچر 0: نقشہ", "length": "7:44",
             "page": None, "public_from": "2026-12-28T19:00:00-05:00", "lecture": 0, "chapter": None, "text": "The plan.", "text_ur": "پورا نقشہ۔"},
            {"id": NEXT, "kind": "lecture", "group": "lectures", "title": "Lecture 1: A Surprise", "title_ur": "لیکچر 1: ایک نئی بات", "length": "15:01",
             "page": None, "public_from": HOUR, "lecture": 1, "chapter": 1, "text": "Not to be told early.", "text_ur": "پہلے سے نہیں بتانا۔"},
            {"id": SHORT, "kind": "short", "group": "prices", "title": "Petrol", "title_ur": "پٹرول", "length": "2:59",
             "page": "ur/blog/petrol.html", "public_from": "2026-12-14"},
        ]}


COURSE = {"areas": [{"title": "Basics", "title_ur": "بنیاد", "parts": [
    {"number": 1, "title": "Start", "title_ur": "شروع", "chapters": [{"number": 1, "title": "One", "title_ur": "ایک"}, {"number": 2, "title": "Two", "title_ur": "دو"}]}]}]}
MARKS = {"videos.html": ["videos-long", "videos-lectures", "videos-short", "videos-pages"], "index.html": ["videos-home"],
         "course.html": ["course-data", "course-count", "course-first", "course-lectures", "course-plan"]}


class Lists(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name) / "Website"
        for name in ("data", "images/videos", "ur/blog", "ur/films"):
            (self.site / name).mkdir(parents=True)
        (self.site / "ur/blog/petrol.html").write_text("text", encoding="utf-8")
        for name in (FILM, SHORT, FIRST, NEXT):
            (self.site / f"images/videos/{name}.jpg").write_bytes(b"picture")
        for folder in ("", "ur/"):
            for page, names in MARKS.items():
                body = "\n".join(f"<!-- {n}:start -->\n<!-- {n}:end -->" for n in names)
                (self.site / folder / page).write_text(f"above\n{body}\nbelow\n", encoding="utf-8")
        (self.site / "data/course.json").write_text(json.dumps(COURSE), encoding="utf-8")
        self.save(data())

    def save(self, content):
        (self.site / "data/videos.json").write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")

    def run_it(self, *options):
        """Result of the run and everything that was printed."""
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            result = b.main(["--site", str(self.site), *options])
        return result, said.getvalue()

    def page(self, name):
        return (self.site / name).read_text(encoding="utf-8")

    def everything(self):
        return {p.relative_to(self.site).as_posix(): p.read_bytes() for p in self.site.rglob("*") if p.is_file()}

    def test_a_lecture_appears_at_its_hour_and_no_moment_earlier(self):
        self.assertEqual(self.run_it("--now", BEFORE)[0], 0)
        for name in (f + p for f in ("", "ur/") for p in MARKS):
            for word in (NEXT, "Surprise", "نئی بات", "told early"):
                self.assertNotIn(word, self.page(name), name)
        self.assertIn("<!-- course-count:start -->\n<p>1 ", self.page("course.html"))
        self.assertEqual(self.run_it("--now", HOUR)[0], 0)
        for name in ("videos.html", "ur/videos.html", "course.html", "ur/course.html"):
            self.assertIn(NEXT, self.page(name), name)
        self.assertIn("A Surprise", self.page("course.html"))
        self.assertIn("<!-- course-count:start -->\n<p>2 lectures so far</p>", self.page("course.html"))
        self.assertIn('<a href="#chapter-1">One</a>', self.page("course.html"))
        self.assertIn("<li>Two</li>", self.page("course.html"))

    def test_the_hour_counts_in_every_time_zone(self):
        self.run_it("--now", "2027-01-03T13:59:59+00:00")
        self.assertNotIn(NEXT, self.page("videos.html"))
        self.run_it("--now", "2027-01-03T19:00:00+05:00")
        self.assertIn(NEXT, self.page("videos.html"))

    def test_the_copy_that_goes_online_does_not_give_a_lecture_away(self):
        self.assertEqual(self.run_it("--publish", "--now", BEFORE)[0], 0)
        for name, content in self.everything().items():
            self.assertNotIn(NEXT, name)
            for word in (NEXT, "Surprise", "نئی بات"):
                self.assertNotIn(word.encode(), content, name)
        self.assertEqual([v["id"] for v in json.loads(self.page("data/videos.json"))["videos"]], [FILM, FIRST, SHORT])

    def test_publishing_after_the_hour_keeps_everything(self):
        self.assertEqual(self.run_it("--publish", "--now", HOUR)[0], 0)
        self.assertEqual(json.loads(self.page("data/videos.json"))["videos"], data()["videos"])
        self.assertTrue((self.site / f"images/videos/{NEXT}.jpg").is_file())

    def test_a_look_changes_nothing_and_a_second_run_neither(self):
        before = self.everything()
        self.assertIn("would change", self.run_it("--check", "--now", HOUR)[1])
        self.run_it("--check", "--publish", "--now", BEFORE)
        self.assertEqual(self.everything(), before)
        self.run_it("--now", HOUR)
        written = self.everything()
        self.assertIn("up to date", self.run_it("--now", HOUR)[1])
        self.assertEqual(self.everything(), written)

    def test_only_what_stands_between_the_marks_is_written(self):
        self.run_it("--now", HOUR)
        self.assertTrue(self.page("videos.html").startswith("above\n<!-- videos-long:start -->\n"))
        self.assertTrue(self.page("videos.html").endswith("<!-- videos-pages:end -->\nbelow\n"))

    def test_words_and_links(self):
        self.run_it("--now", HOUR)
        english, urdu = self.page("videos.html"), self.page("ur/videos.html")
        self.assertIn('<span class="video-title">Bread &amp; Butter</span><span class="video-title-small" lang="ur" dir="rtl">روٹی</span>', english)
        self.assertIn('<span class="video-title">روٹی</span><span class="video-title-small" lang="en" dir="ltr">Bread &amp; Butter</span>', urdu)
        self.assertIn('<span class="video-meta">32 min</span>', english)
        self.assertIn('3 min · <a class="video-page" href="ur/blog/petrol.html">Text and sources</a>', english)
        self.assertIn('3 منٹ · <a class="video-page" href="../ur/blog/petrol.html">متن اور ماخذ</a>', urdu)
        self.assertIn('<li><a href="ur/blog/petrol.html">Petrol</a></li>', english)
        self.assertNotIn("video-title-small", self.page("ur/index.html"))

    def test_a_page_of_a_film_is_found_by_the_film_it_shows(self):
        (self.site / "ur/films/bread.html").write_text(f'<a data-film="{FILM}">', encoding="utf-8")
        (self.site / "ur/films/index.html").write_text(f'<a data-film="{FILM}"><a data-film="{SHORT}">', encoding="utf-8")
        self.assertEqual(self.run_it("--now", HOUR)[0], 0)
        self.assertIn('32 min · <a class="video-page" href="ur/films/bread.html">Summary and sources</a>', self.page("videos.html"))
        self.assertIn('32 منٹ · <a class="video-page" href="films/bread.html">خلاصہ اور ماخذ</a>', self.page("ur/videos.html"))
        self.assertLess(self.page("videos.html").index('<li><a href="ur/films/index.html">'), self.page("videos.html").index('<li><a href="ur/films/bread.html">'))

    def test_faulty_data_are_named_and_no_page_is_touched(self):
        faulty = [
            ("eleven characters", lambda d: d["videos"][0].update(id="too-short")),
            ("stands twice", lambda d: d["videos"].append(dict(d["videos"][0]))),
            ("title_ur is missing", lambda d: d["videos"][2].update(title_ur=" ")),
            ('must begin with "Lecture 1: "', lambda d: d["videos"][2].update(title="A Surprise")),
            ("chapter 9 is not in", lambda d: d["videos"][2].update(chapter=9)),
            ("each number once", lambda d: d["videos"][2].update(lecture=0)),
            ("text_ur is missing", lambda d: d["videos"][2].pop("text_ur")),
            ("needs the hour and the time zone", lambda d: d["videos"][2].update(public_from="2027-01-03")),
            ("needs the hour and the time zone", lambda d: d["videos"][2].update(public_from="2027-01-03T09:00:00")),
            ("public_from must look like", lambda d: d["videos"][2].update(public_from="3 January")),
            ("length must look like", lambda d: d["videos"][0].update(length="32 min")),
            ("does not exist", lambda d: d["videos"][0].update(page="ur/films/none.html")),
            ("does not belong", lambda d: d["videos"][3].update(group="long")),
            ("upright picture", lambda d: d["home"].append(SHORT)),
            ("cannot be read", lambda d: d.pop("home")),
        ]
        for words, spoil in faulty:
            with self.subTest(words):
                content = data()
                spoil(content)
                self.save(content)
                before = self.everything()
                result, said = self.run_it("--now", "2026-12-30T12:00:00-05:00")
                self.assertEqual(result, 1)
                self.assertIn(words, said)
                self.assertEqual(self.everything(), before)

    def test_a_missing_picture_is_a_fault(self):
        (self.site / f"images/videos/{NEXT}.jpg").unlink()
        result, said = self.run_it("--now", BEFORE)
        self.assertEqual(result, 1)
        self.assertIn(f"the picture images/videos/{NEXT}.jpg is missing", said)

    def test_faulty_data_never_go_online(self):
        content = data()
        content["videos"][2]["title_ur"] = ""
        self.save(content)
        self.assertEqual(self.run_it("--publish", "--now", BEFORE)[0], 1)
        self.assertFalse((self.site / "data/videos.json").exists())

    def test_one_spoiled_page_does_not_hold_up_the_others_online(self):
        (self.site / "videos.html").write_text("no marks here", encoding="utf-8")
        before = self.everything()
        self.assertEqual(self.run_it("--now", BEFORE)[0], 1)
        self.assertEqual(self.everything(), before)
        self.assertEqual(self.run_it("--publish", "--now", BEFORE)[0], 1)
        self.assertEqual(self.page("videos.html"), "no marks here")
        self.assertIn(FIRST, self.page("ur/videos.html"))
        self.assertNotIn(NEXT, self.page("data/videos.json"))

    def test_publishing_by_mistake_on_the_own_machine_is_refused(self):
        with unittest.mock.patch.dict("os.environ", {"GITHUB_ACTIONS": ""}), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(b.main(["--publish"]), 2)


class ThisSite(unittest.TestCase):
    """The files of the site itself."""

    def test_the_data_are_in_order_and_every_page_has_its_marks(self):
        videos = json.loads((WEBSITE / "data/videos.json").read_text(encoding="utf-8"))
        course = json.loads((WEBSITE / "data/course.json").read_text(encoding="utf-8"))
        def exists(name):
            return (WEBSITE / name).is_file()
        now = datetime.now(b.NEW_YORK)
        self.assertEqual(b.faults(videos, course, exists, now), [])
        for page, parts in b.blocks(videos, course, exists, now).items():
            text = (WEBSITE / page).read_text(encoding="utf-8")
            for name, content in parts.items():
                text = b.fill(text, name, content)

    def test_the_chapters_are_numbered_without_a_gap(self):
        course = json.loads((WEBSITE / "data/course.json").read_text(encoding="utf-8"))
        parts = [p for a in course["areas"] for p in a["parts"]]
        self.assertEqual([p["number"] for p in parts], list(range(1, len(parts) + 1)))
        self.assertEqual(list(b.chapters(course)), list(range(1, 49)))


if __name__ == "__main__":
    unittest.main()
