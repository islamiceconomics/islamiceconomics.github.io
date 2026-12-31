#!/usr/bin/env python3
"""Write "New this week" on the two home pages (index.html and ur/index.html).

It shows the latest film, the newest issue of Al-Tijarah with its lead headline, and the latest lecture.
Sources: Website/data/videos.json (the films), Website/blog.html (the newest issue) and
Website/data/home-news.json (the Urdu headline of an issue, by its date). Nothing is fetched.

  python3 scripts/build_home_news.py                                  write both pages
  python3 scripts/build_home_news.py --check                          say what would be written, change nothing
  python3 scripts/build_home_news.py --now 2027-01-01T03:00:00+00:00  as if it were that moment (for a test)
  python3 scripts/build_home_news.py --site FOLDER                    another copy of the site

A film or lecture with a later "public_from" is left out until its time has come, and one without a
picture (Website/images/videos/ID.jpg) until the picture is there.
If something else is missing, the pages stay as they are and the script ends with an error.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    HOME = ZoneInfo("America/New_York")
except Exception:  # no time zone data on this machine
    HOME = timezone(timedelta(hours=-5))

START, END = "<!-- new-this-week:start -->", "<!-- new-this-week:end -->"
LONG_FILM_STAYS = timedelta(days=3)   # a long film keeps its place for so long, also when a short film follows it
NEW_FOR = timedelta(days=7)           # "New this week" stands above the three only while all of them are this new
MONTHS = {
    "en": "January February March April May June July August September October November December".split(),
    "ur": "جنوری فروری مارچ اپریل مئی جون جولائی اگست ستمبر اکتوبر نومبر دسمبر".split(),
}
WORDS = {
    "en": {"new": "New this week", "latest": "Latest", "film": "Film", "short": "Short film", "lecture": "Lecture",
           "length": "{} min, in Urdu", "paper": "Al-Tijarah", "paper_note": "Weekly news", "day": "{} {}"},
    "ur": {"new": "اِس ہفتے نیا کیا ہے", "latest": "تازہ ترین", "film": "فلم", "short": "مختصر ویڈیو", "lecture": "لیکچر",
           "length": "{} منٹ", "paper": "التجارۃ", "paper_note": "ہفتہ وار اخبار، انگریزی میں", "day": "{} {}"},
}


class Missing(Exception):
    """Something the band needs is not there."""


def moment(value: str) -> datetime:
    """'2026-12-31T21:00:00-05:00', '…Z', or a plain date (then midnight in New York)."""
    t = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=HOME)


def minutes(video: dict) -> int | None:
    for key in ("minutes", "length", "duration"):
        value = video.get(key)
        if isinstance(value, (int, float)) and value:
            return round(value / 60) if value > 240 else round(value)
        if isinstance(value, str) and (m := re.match(r"\s*(\d+)(?::(\d\d))?", value)):
            return max(1, int(m[1]) + (int(m[2] or 0) >= 30))
    return None


def sort_of(video: dict) -> str:
    kind = str(video.get("kind") or video.get("type") or "").lower()
    return "lecture" if "lect" in kind else "short" if "short" in kind else "film"


def read_videos(site: Path, now: datetime) -> list[dict]:
    path = site / "data/videos.json"
    if not path.exists():
        raise Missing(f"{path} is missing")
    data = json.loads(path.read_text(encoding="utf-8"))
    found = []
    for v in data if isinstance(data, list) else data.get("videos", []):
        if not v.get("id") or not v.get("public_from"):
            continue
        v = dict(v, sort=sort_of(v), public=moment(v["public_from"]), picture=v.get("picture") or f"images/videos/{v['id']}.jpg")
        if v["public"] > now:
            continue
        if (site / v["picture"]).is_file():
            found.append(v)
        else:
            print(f"New this week: {v['picture']} is missing, so {v['id']} is left out.", file=sys.stderr)
    return sorted(found, key=lambda v: v["public"], reverse=True)


def choose(videos: list[dict], now: datetime) -> tuple[dict, dict]:
    films = [v for v in videos if v["sort"] != "lecture"]
    lectures = [v for v in videos if v["sort"] == "lecture"]
    if not films or not lectures:
        raise Missing("data/videos.json has no public film or no public lecture")
    film = next((v for v in films if v["sort"] == "film" and now - v["public"] < LONG_FILM_STAYS), films[0])
    return film, lectures[0]


def read_issue(site: Path) -> dict:
    page = (site / "blog.html").read_text(encoding="utf-8")
    day = re.search(r'class="tj-issue"[^>]*\bdata-date="(\d{4}-\d\d-\d\d)"', page)
    lead = re.search(r'<article class="tj-lead".*?</article>', page, re.S)
    if not day or not lead:
        raise Missing("blog.html has no issue with a lead story")
    headline = re.search(r"<h2[^>]*>(.*?)</h2>", lead[0], re.S)
    picture = re.search(r'<img[^>]*\bsrc="([^"]+)"', lead[0])
    if not headline or not picture:
        raise Missing("the lead story in blog.html has no headline or no picture")
    translations = site / "data/home-news.json"
    urdu = json.loads(translations.read_text(encoding="utf-8")).get("al_tijarah_ur", {}) if translations.exists() else {}
    title = html.unescape(re.sub(r"<[^>]+>", "", headline[1])).strip()
    return {"date": date.fromisoformat(day[1]), "title": " ".join(title.split()), "title_ur": urdu.get(day[1], ""), "picture": picture[1]}


def day(d: date, lang: str) -> str:
    return WORDS[lang]["day"].format(d.day, MONTHS[lang][d.month - 1])


def address(site: Path, video: dict, lang: str) -> str:
    """The film's own page on this website or the lecture's place on the course page, otherwise YouTube."""
    page = video.get("page") or ""
    if isinstance(page, dict):
        page = page.get(lang) or page.get("ur") or page.get("en") or ""
    plain = page.split("#")[0].split("?")[0].lstrip("/")
    if plain and (site / plain).is_file():
        return os.path.relpath(page.lstrip("/"), "ur" if lang == "ur" else ".")
    course, place = site / ("ur/course.html" if lang == "ur" else "course.html"), f"lecture-{video.get('lecture')}"
    if video["sort"] == "lecture" and course.is_file() and f'id="{place}"' in course.read_text(encoding="utf-8"):
        return f"course.html#{place}"
    return f"https://www.youtube.com/{'shorts/' if video['sort'] == 'short' else 'watch?v='}{video['id']}"


def item(href: str, picture: str, tall: bool, kicker: str, title: str, meta: str, link_lang: str = "", title_lang: str = "") -> str:
    e = html.escape
    marks = f' hreflang="{link_lang}"' if link_lang else ""
    tongue = f' lang="{title_lang}" dir="ltr"' if title_lang else ""
    return (f'<li><a class="home-news-item" href="{e(href)}"{marks}>'
            f'<img alt="" class="home-news-picture{" home-news-tall" if tall else ""}" decoding="async" height="360" src="{e(picture)}" width="640"/>'
            f'<div><span class="home-news-kicker">{e(kicker)}</span>'
            f'<h3 class="home-news-title"{tongue}>{e(title)}</h3>'
            f'<span class="home-news-meta">{e(meta)}</span></div></a></li>')


def video_item(site: Path, video: dict, lang: str) -> str:
    w, up = WORDS[lang], "../" if lang == "ur" else ""
    title = video.get("title_ur") if lang == "ur" else video.get("title") or video.get("title_en")
    if not title:
        raise Missing(f"{video['id']} has no title ({lang})")
    kicker = w[video["sort"]]
    if m := re.match(r"(?:Lecture|لیکچر)\s*(\d+)\s*[:：]\s*(.+)", title):
        kicker, title = f"{w['lecture']} {m[1]}", m[2]
    elif video["sort"] == "lecture" and isinstance(video.get("lecture"), int):
        kicker = f"{w['lecture']} {video['lecture']}"
    length = minutes(video)
    meta = " · ".join(x for x in (w["length"].format(length) if length else "", day(video["public"].astimezone(HOME).date(), lang)) if x)
    href = address(site, video, lang)
    return item(href, up + video["picture"], video["sort"] == "short", kicker, title, meta, "ur" if lang == "en" and href.startswith("ur/") else "")


def band(site: Path, lang: str, film: dict, issue: dict, lecture: dict, now: datetime) -> str:
    w, up = WORDS[lang], "../" if lang == "ur" else ""
    today = now.astimezone(HOME)
    fresh = all(now - v["public"] < NEW_FOR for v in (film, lecture)) and today.date() - issue["date"] < NEW_FOR
    urdu = lang == "ur" and issue["title_ur"]
    rows = [
        video_item(site, film, lang),
        item(up + "blog.html", up + issue["picture"], False, w["paper"], urdu or issue["title"],
             f"{w['paper_note']} · {day(issue['date'], lang)}", "en" if lang == "ur" else "", "en" if lang == "ur" and not urdu else ""),
        video_item(site, lecture, lang),
    ]
    return "\n".join([
        '<section aria-labelledby="home-news-heading" class="home-news">', '<div class="container">',
        f'<h2 class="home-news-heading" id="home-news-heading">{w["new" if fresh else "latest"]}</h2>',
        '<ul class="home-news-list">', *rows, "</ul>", "</div>", "</section>"])


def fill(page: str, new: str, name: str) -> str:
    if page.count(START) != 1 or page.count(END) != 1 or page.index(START) > page.index(END):
        raise Missing(f"{name} does not have the two marks {START} and {END}")
    return page[:page.index(START) + len(START)] + "\n" + new + "\n" + page[page.index(END):]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--site", type=Path, default=Path(__file__).resolve().parent.parent / "Website")
    p.add_argument("--now", default="")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    now = moment(a.now) if a.now else datetime.now(timezone.utc)
    try:
        film, lecture = choose(read_videos(a.site, now), now)
        issue = read_issue(a.site)
        pages = {}
        for name, lang in (("index.html", "en"), ("ur/index.html", "ur")):
            old = (a.site / name).read_text(encoding="utf-8")
            pages[name] = (old, fill(old, band(a.site, lang, film, issue, lecture, now), name))
    except (Missing, OSError, ValueError) as error:
        print(f"New this week: {error}. The home pages stay as they are.", file=sys.stderr)
        return 1
    print(f"New this week, {now.astimezone(HOME):%d %B %Y %H:%M} New York: {film['id']} · Al-Tijarah {issue['date']} · {lecture['id']}")
    for name, (old, new) in pages.items():
        if old == new:
            print(f"  {name}: already so")
        elif a.check:
            print(f"  {name}: would change")
        else:
            (a.site / name).write_text(new, encoding="utf-8")
            print(f"  {name}: written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
