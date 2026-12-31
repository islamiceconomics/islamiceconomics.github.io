# videos.json: every film, lecture and Short of the channel

All lists of videos on the site are written from this file by `scripts/build_videos.py`: the Videos page, the course page and the three cards on the home page, each in English and Urdu. Change the file and run the script. The lists themselves, between marks such as `<!-- videos-long:start -->` and `<!-- videos-long:end -->`, are not edited by hand.

## To add a video

1. Put the cover into `Website/images/videos/ID.jpg`: 640 × 360 for a film or lecture, 360 × 640 for a Short.
2. Add an entry to `videos`. The order in the file is the order on the page; lectures are sorted by their number.
3. Run `python3 scripts/build_videos.py`. If something is missing or wrong, it says what and writes nothing.

## The fields of an entry

| Field | Meaning |
|---|---|
| `id` | the eleven characters at the end of the YouTube address |
| `kind` | `film`, `lecture` or `short` |
| `group` | `long` for a film, `lectures` for a lecture, for a Short the `id` of its subject in `groups` |
| `title`, `title_ur` | the title as printed; a lecture begins with its number, "Lecture 8: " and «لیکچر 8: » |
| `length` | minutes and seconds, `"15:01"` |
| `page` | page with the text or the sources, from the root of the site, e.g. `ur/films/ottoman-debt.html`; `null` if there is none |
| `public_from` | the moment of publication with its time zone, `"2026-12-28T19:00:00-05:00"`; the day alone is enough for a video that is already public |
| `lecture`, `chapter` | lectures only: the two numbers; the chapter is `null` for Lecture 0 |
| `text`, `text_ur` | lectures only: one or two sentences for the course page |
| `home_title`, `home_title_ur` | optional: other words for the card on the home page |

`home` names the videos on the home page. The first three that are public are shown. `groups` holds the subjects of the Shorts in their order. The names of the parts and chapters of the course stand in `course.json`.

If `page` is empty and a page in `ur/films/` shows the video (`data-film="ID"`), the link to it is set by itself.

## Before its time

An entry whose `public_from` lies ahead may stand in the file. It appears on the pages with the first run of the script after that moment. The deployment runs the script with `--publish`, which also takes such an entry and its cover out of the copy that goes online. The online `data/videos.json` therefore holds public videos only. The deployment runs at every push and each day at 02:17, 14:17 and 18:17 UTC. Only the entry and the cover are held back; a page about the video is added to the site after its publication.

To see which pages will change at a later moment, without writing anything:

    python3 scripts/build_videos.py --check --now 2027-03-01T09:05:00-05:00

## For other scripts and pages

    const { videos } = await (await fetch('data/videos.json')).json();
    const out = videos.filter(v => new Date(v.public_from) <= new Date());
    const newestLecture = out.filter(v => v.kind === 'lecture').sort((a, b) => new Date(b.public_from) - new Date(a.public_from))[0];

- Address on YouTube: `https://www.youtube.com/watch?v=ID`, for a Short `https://www.youtube.com/shorts/ID`.
- Cover: `images/videos/ID.jpg`.
- A lecture on the course page: `course.html#lecture-8`, `ur/course.html#lecture-8`.
