"""Build the two Markdown indexes from the curated CSVs. Python 3.9+, no dependencies."""

import argparse
import calendar
import csv
import datetime as dt
import html
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/JiwenJ/Awesome-RSI-Pretrain"
WINDOW = ("2025-12-28", "2026-12-28")
TOPICS = {
    "Frontier runs": "225A6B",
    "Research agents": "3D6FB6",
    "Benchmarks": "6750A4",
    "Data selection": "087E76",
    "Data mixtures": "287754",
    "Synthetic data": "61752F",
    "Architectures": "7E4267",
    "Optimizers": "905321",
    "Training systems": "425D81",
    "Scaling": "735C93",
    "Evaluation": "A04448",
    "Overviews": "53657C",
}
ARTIFACTS = ("code", "project", "data", "model", "demo", "guide")


def order(row):
    # A partial date sorts below all days in its month.
    return -int(row["date"].replace("-", "").ljust(8, "0")), row["title"].casefold()


def load(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if rows != sorted(rows, key=order):
        raise ValueError(f"Sort {name}.csv by descending date, then ascending full title")
    return rows


def validate(rows):
    seen = set()
    for r in rows:
        title = r["title"]
        if None in r or any(v is None or v.strip() != v or "\n" in v for v in r.values()):
            raise ValueError(f"Check columns or whitespace in {title}")
        for key in ("title", "date", "date_basis", "url", "summary", "topic"):
            if not r[key]:
                raise ValueError(f"Missing {key} in {title}")
        if r["topic"] not in TOPICS:
            raise ValueError(f"Unknown topic in {title}")
        for key in ("title", "url"):
            value = r[key].casefold().rstrip("/")
            if (key, value) in seen:
                raise ValueError(f"Duplicate {key} in {title}")
            seen.add((key, value))
        for key in ("url", "date_source", "venue_url", *ARTIFACTS):
            link = r.get(key)
            if link and (urlsplit(link).scheme != "https" or not urlsplit(link).netloc
                         or re.search(r'[\s<>|"]', link)):
                raise ValueError(f"Invalid {key} in {title}")
        date = r["date"]
        dt.date.fromisoformat(date + "-01" if len(date) == 7 else date)
        if date[:7] > WINDOW[1][:7] or (len(date) == 10 and date > WINDOW[1]):
            raise ValueError(f"Future date in {title}")
        if "track" not in r:
            if not (r["source"] and r["type"] and r["date_source"]):
                raise ValueError(f"Missing resource provenance in {title}")
            continue
        if r["track"] not in {"Core", "Related", "Survey"}:
            raise ValueError(f"Invalid track in {title}")
        if r["venue_title"] and not r["venue"]:
            raise ValueError(f"Variant title without an official venue in {title}")
        if bool(r["venue"]) != bool(r["venue_url"]):
            raise ValueError(f"Venue and official URL must appear together in {title}")
        if r["arxiv_v1"]:
            if not re.fullmatch(r"https://arxiv\.org/abs/\d{4}\.\d{5}", r["url"]):
                raise ValueError(f"Use a versionless arXiv link in {title}")
            v1 = dt.date.fromisoformat(r["arxiv_v1"])
            if dt.date.fromisoformat(r["arxiv_updated"]) < v1:
                raise ValueError(f"Invalid arXiv history in {title}")
            if r["date_basis"] == "arXiv v1":
                if date != r["arxiv_v1"]:
                    raise ValueError(f"Wrong first submission date in {title}")
            elif not (r["venue"] and r["date_basis"] == "Conference month"
                      and len(date) == 7 and r["arxiv_v1"][:7] <= date):
                raise ValueError(f"Missing conference evidence in {title}")
        elif r["date_basis"] == "Zenodo preprint":
            if not r["url"].startswith("https://doi.org/10.5281/zenodo."):
                raise ValueError(f"Missing preprint DOI in {title}")
        elif r["url"] != r["venue_url"]:
            raise ValueError(f"Use the official proceedings page in {title}")


def md(text):
    return html.escape(text, quote=False).replace("|", "&#124;")


def link(text, url):
    return f"[{md(text)}]({url})"


def label(r):
    if "track" not in r:
        return "Resource · " + r["type"]
    return r["track"] + " · " + r["topic"]


def paper_links(r):
    pieces = [link(r["title"], r["url"])]
    if r.get("venue"):
        venue = r["venue"]
        if r["url"] != r["venue_url"]:
            pieces.append(link(venue, r["venue_url"]))
        else:
            pieces.append(f"({venue})")
    if "source" in r:
        pieces.append(f"({md(r['source'])})")
    for key in ARTIFACTS:
        if r.get(key):
            caption = key.title()
            if key == "project" and r[key].endswith("-zh.pdf"):
                caption = "中文报告"
            pieces.append(link(caption, r[key]))
    if r["date_basis"] == "Zenodo preprint":
        pieces.append("(Zenodo preprint)")
    if r["date_basis"] == "Conference month":
        pieces.append(f"<sub>arXiv v1 · {r['arxiv_v1']}</sub>")
    return " ".join(pieces)


def topic_table(rows):
    lines = [
        "## Browse by topic", "",
        "<table>", "  <thead>", "    <tr>",
        '      <th align="center">Topic</th>',
        '      <th align="left">Selected papers and resources (newest first)</th>',
        "    </tr>", "  </thead>", "  <tbody>",
    ]
    for topic, color in TOPICS.items():
        selected = []
        for r in rows:
            if r["topic"] == topic and r["highlight"]:
                url = html.escape(r["url"], quote=True)
                name = html.escape(r["highlight"]).replace(" ", "&nbsp;")
                date = r["date"].replace("-", "&#8209;")
                selected.append(f'<a href="{url}">{name}</a>&nbsp;<sub>{date}</sub>')
        if selected:
            badge = f"https://img.shields.io/badge/{quote(topic)}-{color}?style=flat-square"
            lines.extend([
                "    <tr>",
                f'      <td align="center" valign="middle"><img src="{badge}" alt="{topic}" align="middle"></td>',
                f'      <td align="left" valign="middle">{" · ".join(selected)}</td>',
                "    </tr>",
            ])
    return "\n".join(lines + ["  </tbody>", "</table>"])


def month_name(key):
    year, month = key.split("-")
    return f"{calendar.month_name[int(month)]} {year}"


def build_readme(papers, resources):
    rows = sorted(papers + resources, key=order)
    venues = sum(bool(r["venue"]) for r in papers)
    counts = Counter(p["track"] for p in papers)
    code = len({r["code"] for r in rows if r["code"]})
    dates = defaultdict(list)
    for r in rows:
        dates[r["date"][:7]].append(r)
    years = sorted({k[:4] for k in dates}, reverse=True)
    latest = month_name(next(iter(dates))).lower().replace(" ", "-")
    output = [f'''<div align="center">

<img alt="Awesome RSI Pretrain. Each experiment informs the next change to a pretraining recipe." src="assets/banner.svg" width="100%">

[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)
[![GitHub](https://img.shields.io/badge/GitHub-JiwenJ%2FAwesome--RSI--Pretrain-181717.svg?style=flat-square&logo=github)]({REPO})
[![Papers](https://img.shields.io/badge/Papers-{len(papers)}-b31b1b.svg?style=flat-square&logo=arxiv&logoColor=white)](#papers-and-resources)
[![Venues](https://img.shields.io/badge/Venue%20Papers-{venues}-6f42c1.svg?style=flat-square)](docs/venues.md)
[![Resources](https://img.shields.io/badge/Resources-{len(resources)}-225A6B.svg?style=flat-square)](data/resources.csv)
[![Code Links](https://img.shields.io/badge/Code%20Links-{code}-2ea44f.svg?style=flat-square&logo=github)](#papers-and-resources)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)]({REPO}/pulls)

Papers, code and technical blogs on **recursive self-improvement (RSI)** in **language model pretraining**.

[Latest entries](#{latest}) · [By month](#contents) · [By topic](#browse-by-topic) · [By venue](docs/venues.md) · [Reading guide](#reading-guide)

</div>''', topic_table(rows)]
    contents = ["## Contents", "", "| Year | Month |", "| :---: | :--- |"]
    for year in years:
        keys = [k for k in dates if k.startswith(year)]
        months = [f"[{month_name(k)[:3]}](#{month_name(k).lower().replace(' ', '-')})" for k in keys]
        total = sum(len(dates[k]) for k in keys)
        contents.append(f"| [{year}](#{year})&nbsp;({total}) | {' · '.join(months)} |")
    output.append("\n".join(contents))
    output.append(f'''## Papers and resources

**{len(rows)} entries** · {len(papers)} papers · {len(resources)} resources · {code} code links. Reviewed **{WINDOW[0]} through {WINDOW[1]}**.

Start with [No Second Run](https://arxiv.org/abs/2611.10719) for a frontier training run, [AutoData](https://arxiv.org/abs/2609.19754) for data selection, or [Bilevel Autoresearch](https://arxiv.org/abs/2603.23420) for an agent that changes how it searches.

<details>
<summary><strong>Scope, dates and links</strong></summary>

- **Core** ({counts["Core"]}) covers agents that run pretraining experiments, systems that revise their own research process, and learners that generate a changing curriculum. Only some of these systems modify the researcher itself.
- **Related** ({counts["Related"]}) covers individual mechanisms, comparisons and evaluation methods. **Survey** ({counts["Survey"]}) covers the terminology and wider field.
- **Resource** covers articles, code releases, benchmarks and technical notes. A paper and a separate experiment write-up may each have an entry.
- Papers use arXiv v1 dates or the publication date of a standalone preprint. Earlier preprints with an in-window conference publication show the conference month and original v1 date. Conference-only papers use the proceedings month or presentation date.
- Each paper appears once. [Venue links](docs/venues.md) distinguish main tracks, Findings and workshops. Links to **Code**, **Data**, **Model** and **Project** identify different artifacts.
- Entries are newest first, then alphabetical by title. Month-only entries appear after dated entries. The [paper CSV](data/papers.csv) and [resource CSV](data/resources.csv) include the date basis for each entry.

[Inclusion and verification notes](docs/reading-guide.md#scope-and-inclusion-policy)

</details>''')
    for year in years:
        output.append(f"### {year}")
        for key, entries in dates.items():
            if not key.startswith(year):
                continue
            lines = [f"#### {month_name(key)}", "", "| Date&nbsp;of&nbsp;entry | Track | Title | Summary |", "| :---: | :--- | :--- | :--- |"]
            for r in entries:
                lines.append(f'| {r["date"]} | {label(r)} | {paper_links(r)} | {md(r["summary"])} |')
            output.append("\n".join(lines))
    output.append('''## Reading guide

[Suggested reading](docs/reading-guide.md#suggested-reading) · [Comparing experiments](docs/reading-guide.md#comparing-experiments) · [Date conventions](docs/reading-guide.md#date-conventions) · [Search notes](docs/reading-guide.md#search-notes)

## Contributing

Issues and PRs are welcome. Include the original link, a verifiable date, the change being tested, and the measurement that informs the next decision. Add author-linked code or data where available.

Edit [papers.csv](data/papers.csv) or [resources.csv](data/resources.csv), then run `python3 scripts/build.py`. See the [contribution guide](docs/reading-guide.md#contributing) for the row format and checks.''')
    return "\n\n".join(output) + "\n"


def build_venues(papers):
    groups = defaultdict(list)
    for row in papers:
        if row["venue"]:
            groups[row["venue"]].append(row)
    total = sum(map(len, groups.values()))
    lines = [
        "# Papers by venue", "", "[← Full timeline](../README.md#papers-and-resources) · [Reading guide](reading-guide.md)", "",
        f"**{total} papers** with official conference, Findings or workshop links. This index uses the title listed by the venue when it differs from arXiv. The timeline counts each paper once.", "",
    ]
    for group in sorted(groups):
        anchor = group.lower().replace(" ", "-")
        lines.append(f"- [{group}](#{anchor}) ({len(groups[group])})")
    for group in sorted(groups):
        lines.extend(["", f"## {group}", "", "| arXiv&nbsp;v1&nbsp;date | Paper | Topic | Links |", "| :---: | :--- | :--- | :--- |"])
        for r in groups[group]:
            title = md(r["venue_title"] or r["title"])
            links = [link("Venue", r["venue_url"])]
            if r["arxiv_v1"]:
                links.append(link("arXiv", r["url"]))
            if r.get("code"):
                links.append(link("Code", r["code"]))
            lines.append(f'| {r["arxiv_v1"] or "—"} | {title} | {r["topic"]} | {" · ".join(links)} |')
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if a generated file needs an update")
    args = parser.parse_args()
    papers, resources = load("papers"), load("resources")
    validate(papers + resources)
    outputs = {"README.md": build_readme(papers, resources), "docs/venues.md": build_venues(papers)}
    for file, contents in outputs.items():
        path = ROOT / file
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != contents:
                sys.exit(f"Out of date: {file}. Run python3 scripts/build.py")
        else:
            path.write_text(contents, encoding="utf-8")
    print(f"{len(papers)} papers, {len(resources)} resources, {sum(bool(p['venue']) for p in papers)} venue links")


if __name__ == "__main__":
    main()
