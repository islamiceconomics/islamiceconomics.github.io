#!/usr/bin/env python3
"""Write the lists of films and lectures from one file, Website/data/videos.json.

  python3 scripts/build_videos.py               write the lists into the pages
  python3 scripts/build_videos.py --check       say what would change, change nothing
  python3 scripts/build_videos.py --now 2027-01-03T09:05:00-05:00
                                                as if it were that moment (for a test)
  python3 scripts/build_videos.py --publish     for the deployment: whatever is not public yet is also
                                                taken out of the copy that goes online

The lists stand between marks such as <!-- videos-long:start --> and <!-- videos-long:end --> on
videos.html, course.html and index.html and on the same three pages in ur/. Everything outside the
marks stays as it is. A film or lecture appears only when its "public_from" has passed.
Nothing is fetched. The fields are explained in Website/data/videos.README.md.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

try:
    from zoneinfo import ZoneInfo
    NEW_YORK = ZoneInfo("America/New_York")
except Exception:  # no time zone data on this machine
    NEW_YORK = timezone(timedelta(hours=-5))

SITE = "https://islamiceconomics.github.io/"
HOME_CARDS = 3
ID = "[A-Za-z0-9_-]{11}"

WORDS = {
    "en": {"title": "title", "text": "text", "other": "title_ur", "other_marks": 'lang="ur" dir="rtl"', "up": "",
           "min": "min", "lecture": "Lecture", "chapter": "Chapter", "part": "Part",
           "full_text": "Text and sources", "summary": "Summary and sources", "all_pages": "All pages with a summary, in one list",
           "count": "{} lectures so far", "start": "Start here", "comma": ", ", "out": "Watch on YouTube",
           "course": "Foundations of Islamic Economics", "other_course": "اسلامی معاشیات کی بنیادیں",
           "about": "A lecture course in Urdu with English subtitles, from the first questions of economics to money, banks and government policy, "
                    "and what Islamic guidance says about each of them."},
    "ur": {"title": "title_ur", "text": "text_ur", "other": "title", "other_marks": 'lang="en" dir="ltr"', "up": "../",
           "min": "منٹ", "lecture": "لیکچر", "chapter": "چیپٹر", "part": "حصہ",
           "full_text": "متن اور ماخذ", "summary": "خلاصہ اور ماخذ", "all_pages": "خلاصے والے سب صفحے ایک جگہ",
           "count": "اب تک {} لیکچرز", "start": "یہاں سے شروع کریں", "comma": "، ", "out": "یوٹیوب پر دیکھیں",
           "course": "اسلامی معاشیات کی بنیادیں", "other_course": "Foundations of Islamic Economics",
           "about": "اردو میں لیکچرز کا کورس، انگریزی سب ٹائٹلز کے ساتھ: معاشیات کے پہلے سوالوں سے پیسے، بینکوں اور حکومت کی پالیسی تک، "
                    "اور یہ کہ اسلام کی رہنمائی اِن کے بارے میں کیا کہتی ہے۔"},
}


# ------------------------------------------------------------------ reading and checking the data
def moment(value: str) -> datetime:
    """'2026-12-31T21:00:00-05:00', or a day alone, which begins at midnight in New York."""
    t = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=NEW_YORK)


def seconds(length: str) -> int:
    m, s = length.split(":")
    return int(m) * 60 + int(s)


def minutes(video: dict) -> int:
    return max(1, round(seconds(video["length"]) / 60))


def film_pages(site: Path) -> dict[str, str]:
    """Pages in ur/films/ by the film they show, so that a new page is linked by itself."""
    found = {}
    for path in sorted((site / "ur/films").glob("*.html")):
        shown = set(re.findall(rf'\bdata-film="({ID})"', path.read_text(encoding="utf-8")))
        if len(shown) == 1:
            found[shown.pop()] = f"ur/films/{path.name}"
    return found


def chapters(course: dict) -> dict[int, dict]:
    return {c["number"]: c for a in course["areas"] for p in a["parts"] for c in p["chapters"]}


def faults(data: dict, course: dict, exists: Callable[[str], bool], now: datetime) -> list[str]:
    """Everything that is wrong with the data, also for lectures that are not public yet."""
    wrong, seen, numbers, names = [], set(), set(), chapters(course)
    subjects = {g["id"] for g in data["groups"]}
    for place, v in enumerate(data["videos"], 1):
        name = str(v.get("id") or f"entry {place}")

        def say(text):
            wrong.append(f"{name}: {text}")
        if not re.fullmatch(ID, name):
            say("the id must be the eleven characters at the end of the YouTube address")
        if name in seen:
            say("stands twice in the file")
        seen.add(name)
        for key in ("title", "title_ur"):
            if not str(v.get(key) or "").strip():
                say(f"{key} is missing")
        if v.get("kind") not in ("film", "lecture", "short"):
            say('kind must be "film", "lecture" or "short"')
        elif v.get("group") not in {"film": {"long"}, "lecture": {"lectures"}, "short": subjects}[v["kind"]]:
            say(f'the group "{v.get("group")}" does not belong to the kind "{v["kind"]}"')
        if not re.fullmatch(r"\d{1,3}:[0-5]\d", str(v.get("length"))):
            say('length must look like "15:01"')
        try:
            day_alone = re.fullmatch(r"\d{4}-\d\d-\d\d", str(v.get("public_from")))
            if moment(v.get("public_from")) > now and (day_alone or datetime.fromisoformat(v["public_from"].replace("Z", "+00:00")).tzinfo is None):
                say('public_from lies ahead and needs the hour and the time zone, like "2027-01-03T09:00:00-05:00"')
        except (ValueError, TypeError):
            say('public_from must look like "2027-01-03T09:00:00-05:00" or "2026-12-14"')
        if v.get("page") and not exists(v["page"]):
            say(f"the page {v['page']} does not exist")
        if not exists(f"images/videos/{name}.jpg"):
            say(f"the picture images/videos/{name}.jpg is missing")
        if v.get("kind") == "lecture":
            n = v.get("lecture")
            if type(n) is not int or n in numbers:
                say("lecture must be the number of the lecture, each number once")
            numbers.add(n)
            for lang, w in WORDS.items():
                if not str(v.get(w["title"]) or "").startswith(f"{w['lecture']} {n}: "):
                    say(f'{w["title"]} must begin with "{w["lecture"]} {n}: "')
                if not str(v.get(w["text"]) or "").strip():
                    say(f"{w['text']} is missing: one or two sentences for the course page")
            if v.get("chapter") is not None and v["chapter"] not in names:
                say(f"chapter {v['chapter']} is not in data/course.json")
    known = {v.get("id"): v for v in data["videos"]}
    for name in data["home"]:
        if name not in known:
            wrong.append(f'home: {name} is not in the list "videos"')
        elif known[name].get("kind") == "short":
            wrong.append(f"home: {name} is a short film; its upright picture does not fit there")
    return wrong


# ------------------------------------------------------------------ the pieces of the pages
def esc(text: str) -> str:
    return html.escape(str(text), quote=False)


def attr(text: str) -> str:
    return html.escape(str(text), quote=True)


def youtube(v: dict) -> str:
    return f"https://www.youtube.com/{'shorts/' if v['kind'] == 'short' else 'watch?v='}{v['id']}"


def way(page: str, w: dict) -> str:
    """The address of a page as a link on videos.html or, one folder further down, on ur/videos.html."""
    return page.removeprefix("ur/") if w["up"] and page.startswith("ur/films/") else w["up"] + page


def card(v: dict, w: dict, home: bool = False) -> str:
    """A film as it stands on the Videos page and on the home page."""
    tall = v["kind"] == "short"
    size, extra = ('height="640"', 'width="360"') if tall else ('height="360"', 'width="640"')
    big = v.get("home_" + w["title"], v[w["title"]]) if home else v[w["title"]]
    small = v.get("home_" + w["other"], v[w["other"]]) if home else v[w["other"]]
    second = "" if home and w["up"] else f'<span class="video-title-small" {w["other_marks"]}>{esc(small)}</span>'
    link = ""
    if v.get("page") and not home:
        label = w["summary"] if v["page"].startswith("ur/films/") else w["full_text"]
        link = f' · <a class="video-page" href="{attr(way(v["page"], w))}">{label}</a>'
    return (f'<div class="video-card{" video-card-tall" if tall else ""}"><a class="video-link" href="{youtube(v)}">'
            f'<img alt="" {size} loading="lazy" src="{w["up"]}images/videos/{v["id"]}.jpg" {extra}/>'
            f'<span class="video-title">{esc(big)}</span>{second}</a>'
            f'<span class="video-meta">{minutes(v)} {w["min"]}{link}</span></div>')


def grid(videos: list[dict], w: dict, home: bool = False) -> str:
    tall = " video-grid-tall" if videos and videos[0]["kind"] == "short" else ""
    return "\n".join([f'<div class="video-grid{tall}">', *(card(v, w, home) for v in videos), "</div>"])


def page_list(videos: list[dict], w: dict, exists: Callable[[str], bool]) -> str:
    """The list under "Text and sources": first the pages with a summary, then those with the full text, each by date."""
    with_page = sorted((v for v in videos if v.get("page")), key=lambda v: moment(v["public_from"]))
    rows = [(v["page"], v[w["title"]]) for v in sorted(with_page, key=lambda v: not v["page"].startswith("ur/films/"))]
    if exists("ur/films/index.html"):
        rows.insert(0, ("ur/films/index.html", w["all_pages"]))
    return "\n".join(['<ul class="video-pages">', *(f'<li><a href="{attr(way(p, w))}">{esc(t)}</a></li>' for p, t in rows), "</ul>"])


def bare(v: dict, w: dict) -> str:
    """The title without "Lecture 8: ", where the number stands above it."""
    return v[w["title"]].split(": ", 1)[1]


def lecture(v: dict, w: dict, exists: Callable[[str], bool], first: bool = False) -> str:
    """A lecture on the course page. The picture is a link to YouTube; js/course.js plays the film in its place."""
    small, large = f"images/videos/{v['id']}.jpg", f"images/videos/{v['id']}-large.jpg"
    title = bare(v, w)
    wide = ""
    if first and exists(large):
        wide = f' sizes="(min-width: 1000px) 46rem, 94vw" srcset="{w["up"]}{small} 640w, {w["up"]}{large} 1280w"'
    loading = 'fetchpriority="high"' if first else 'loading="lazy"'
    length = f'<span class="course-length"><span class="sr-only">{w["comma"]}</span>{minutes(v)} {w["min"]}</span>'
    tag, level = ("article", "h2") if first else ("li", "h4")
    return "\n".join([
        f'<{tag} class="course-lecture{" course-first" if first else ""}" id="lecture-{v["lecture"]}">',
        f'<a aria-hidden="true" class="course-play" data-film="{v["id"]}" href="{youtube(v)}" tabindex="-1">'
        f'<img alt="" height="360" {loading} src="{w["up"]}{small}"{wide} width="640"/><span class="course-button"></span></a>',
        '<div class="course-words">',
        f'<p class="tj-kicker">{w["start"] + " · " if first else ""}{w["lecture"]} {v["lecture"]}{length}</p>',
        f'<{level}><a class="course-title" href="{youtube(v)}">{esc(title)}</a></{level}>',
        f'<p class="course-line">{esc(v[w["text"]])}</p>',
        f'<p class="course-out"><a href="{youtube(v)}">{w["out"]}</a></p>',
        "</div>", f"</{tag}>"])


def lecture_list(lectures: list[dict], w: dict, names: dict[int, dict], exists: Callable[[str], bool]) -> str:
    out = []
    for n in sorted({v["chapter"] for v in lectures if v["chapter"] is not None}):
        out += [f'<section aria-labelledby="chapter-{n}-name" class="course-chapter" id="chapter-{n}">',
                f'<header><p class="tj-kicker">{w["chapter"]} {n}</p><h3 id="chapter-{n}-name">{esc(names[n][w["title"]])}</h3></header>',
                "<ol>", *(lecture(v, w, exists) for v in lectures if v["chapter"] == n), "</ol>", "</section>"]
    return "\n".join(out)


def outline(course: dict, w: dict, begun: set[int]) -> str:
    """The plan: four areas, 14 parts, 48 chapters. A chapter that has begun is a link to its lectures."""
    out = []
    for a in course["areas"]:
        out += ['<section class="course-area">', f"<h3>{esc(a[w['title']])}</h3>", '<div class="course-parts">']
        for p in a["parts"]:
            rows = [f'<li><a href="#chapter-{c["number"]}">{esc(c[w["title"]])}</a></li>' if c["number"] in begun else f"<li>{esc(c[w['title']])}</li>"
                    for c in p["chapters"]]
            out += ['<div class="course-part">', f'<p class="tj-kicker">{w["part"]} {p["number"]}</p>', f"<h4>{esc(p[w['title']])}</h4>",
                    f'<ol start="{p["chapters"][0]["number"]}">', *rows, "</ol>", "</div>"]
        out += ["</div>", "</section>"]
    return "\n".join(out)


def for_search_engines(lectures: list[dict], w: dict, address: str) -> str:
    def duration(v):
        m, s = divmod(seconds(v["length"]), 60)
        return f"PT{m}M" + (f"{s}S" if s else "")
    course = {
        "@context": "https://schema.org", "@type": "Course", "name": w["course"], "alternateName": w["other_course"],
        "description": w["about"], "url": SITE + address, "inLanguage": "ur", "isAccessibleForFree": True,
        "provider": {"@type": "Organization", "name": "Islamic Economics", "url": SITE},
        "hasPart": [{"@type": "VideoObject", "name": v[w["title"]], "description": v[w["text"]], "inLanguage": "ur",
                     "thumbnailUrl": f"{SITE}images/videos/{v['id']}.jpg", "uploadDate": v["public_from"], "duration": duration(v),
                     "url": f"{SITE}{address}#lecture-{v['lecture']}", "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['id']}"}
                    for v in lectures]}
    text = json.dumps(course, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def blocks(data: dict, course: dict, exists: Callable[[str], bool], now: datetime) -> dict[str, dict[str, str]]:
    """For every page the name of each mark and what stands between its start and its end."""
    public = [v for v in data["videos"] if moment(v["public_from"]) <= now]
    by_kind = {k: [v for v in public if v["kind"] == k] for k in ("film", "lecture", "short")}
    lectures = sorted(by_kind["lecture"], key=lambda v: v["lecture"])
    order = {name: i for i, name in enumerate(data["home"])}
    home = sorted((v for v in public if v["id"] in order), key=lambda v: order[v["id"]])[:HOME_CARDS]
    pages = {}
    for lang, w in WORDS.items():
        folder = "ur/" if lang == "ur" else ""
        shorts = []
        for g in data["groups"]:
            here = [v for v in by_kind["short"] if v["group"] == g["id"]]
            if here:
                shorts += [f'<h3 class="video-subject">{esc(g[w["title"]])}</h3>', grid(here, w)]
        pages[f"{folder}videos.html"] = {
            "videos-long": grid(by_kind["film"], w),
            "videos-lectures": grid(lectures, w),
            "videos-short": "\n".join(shorts),
            "videos-pages": page_list(public, w, exists)}
        pages[f"{folder}index.html"] = {"videos-home": grid(home, w, home=True)}
        pages[f"{folder}course.html"] = {
            "course-data": for_search_engines(lectures, w, f"{folder}course.html"),
            "course-count": f"<p>{w['count'].format(len(lectures))}</p>",
            "course-first": "\n".join(lecture(v, w, exists, first=True) for v in lectures if v["chapter"] is None),
            "course-lectures": lecture_list(lectures, w, chapters(course), exists),
            "course-plan": outline(course, w, {v["chapter"] for v in lectures})}
    return pages


def fill(page: str, name: str, new: str) -> str:
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if page.count(start) != 1 or page.count(end) != 1 or page.index(start) > page.index(end):
        raise ValueError(f"the marks {start} and {end} must stand on the page once each, in this order")
    return page[:page.index(start) + len(start)] + "\n" + new + "\n" + page[page.index(end):]


# ------------------------------------------------------------------ the run
def write(path: Path, text: str) -> None:
    """All or nothing: the new file takes the place of the old one in a single step."""
    draft = path.with_name(path.name + ".tmp")
    draft.write_text(text, encoding="utf-8")
    os.replace(draft, path)


def only_public(site: Path, data: dict, now: datetime) -> list[str]:
    """In the copy that goes online: no entry and no picture of a film before its time."""
    later = [v["id"] for v in data["videos"] if moment(v["public_from"]) > now]
    kept = dict(data, home=[i for i in data["home"] if i not in later], videos=[v for v in data["videos"] if v["id"] not in later])
    write(site / "data/videos.json", json.dumps(kept, ensure_ascii=False, indent=2) + "\n")
    for name in later:
        for picture in (site / "images/videos").glob(f"{name}*.jpg"):
            picture.unlink()
    return later


def main(arguments: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--site", type=Path, help="another copy of the folder Website")
    p.add_argument("--now", default="", help="as if it were this moment")
    p.add_argument("--check", action="store_true")
    p.add_argument("--publish", action="store_true")
    a = p.parse_args(arguments)
    site = a.site or Path(__file__).resolve().parent.parent / "Website"
    now = moment(a.now) if a.now else datetime.now(timezone.utc)

    def exists(name: str) -> bool:
        return (site / name).is_file()

    in_github = os.environ.get("GITHUB_ACTIONS") == "true"
    if a.publish and not a.site and not in_github:
        print("--publish takes scheduled lectures out of the files. On your own machine name a copy: --site FOLDER/Website", file=sys.stderr)
        return 2

    def complain(texts):
        for text in texts:
            print(f"{'::error::' if in_github else 'FAULT  '}{text}", file=sys.stdout if in_github else sys.stderr)

    try:
        data = json.loads((site / "data/videos.json").read_text(encoding="utf-8"))
        course = json.loads((site / "data/course.json").read_text(encoding="utf-8"))
        wrong = faults(data, course, exists, now)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        wrong = [f"data/videos.json or data/course.json cannot be read: {type(error).__name__}: {error}"]
    if wrong:
        complain(wrong)
        if a.publish and not a.check:  # rather no list online than one that names a lecture before its time
            (site / "data/videos.json").unlink(missing_ok=True)
        print("The pages stay as they are.")
        return 1

    pages_of_films = film_pages(site)
    for v in data["videos"]:
        v["page"] = v.get("page") or pages_of_films.get(v["id"])
    new, broken = {}, []
    for name, parts in blocks(data, course, exists, now).items():
        try:
            text = old = (site / name).read_text(encoding="utf-8")
            for mark, content in parts.items():
                text = fill(text, mark, content)
            if text != old:
                new[name] = text
        except (OSError, ValueError) as error:
            broken.append(f"{name}: {error}")
    complain(broken)
    if broken and not a.publish:
        print("Nothing was written.")
        return 1

    waiting = sorted((v for v in data["videos"] if moment(v["public_from"]) > now), key=lambda v: moment(v["public_from"]))
    print(f"{now.astimezone(NEW_YORK):%d %B %Y, %H:%M} in New York: {len(data['videos']) - len(waiting)} films and lectures are public.")
    for v in waiting:
        name = "" if in_github else f": {v['title']}"  # the log of a run on GitHub is public
        print(f"  waiting until {moment(v['public_from']).astimezone(NEW_YORK):%d %B %Y, %H:%M}{name}")
    if a.publish and not a.check:
        out = only_public(site, data, now)
        print(f"  taken out of the copy that goes online: {len(out)}")
    for name, text in new.items():
        if not a.check:
            write(site / name, text)
        print(f"  {name}: {'would change' if a.check else 'written'}")
    if not new:
        print("  all pages are up to date")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
