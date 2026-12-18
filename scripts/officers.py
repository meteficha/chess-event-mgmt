#!/usr/bin/env python3
"""Download the NCA officers and committee members into a Markdown file.

Usage: scripts/officers.py [--out FILE]

Reads https://www.nottinghamshirechess.org/officers/. Its tables (Executive Committee,
League Management Committee, and so on) load separately, from the URLs given as
data_request_url in the page source. Writes one Markdown table per committee to FILE
(default data/nca/organisation/officers.md), with the website's text as it is: email
links become their address, and nothing is corrected.
"""

import argparse
import html
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "nca" / "organisation" / "officers.md"
PAGE = "https://www.nottinghamshirechess.org/officers/"
COLUMNS = ["title", "name", "tel", "mobile", "email"]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "chess-event-mgmt"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def tables(page):
    """Return [(title, data URL)] in page order."""
    titles = re.findall(r'<h3 class="table_title footable_title">(.*?)</h3>', page)
    urls = [json.loads(f'"{u}"') for u in re.findall(r'"data_request_url":"(.*?)"', page)]
    if not titles or len(titles) != len(urls):
        raise SystemExit(f"Expected one data URL per table, found {len(titles)} titles and {len(urls)} URLs")
    return [(html.unescape(t), u) for t, u in zip(titles, urls)]


def cell(value):
    """Plain text of a cell: a mailto link becomes its address."""
    value = re.sub(r'<a [^>]*href="mailto:([^"]+)"[^>]*>.*?</a>', r"\1", str(value))
    value = html.unescape(re.sub(r"<[^>]+>", "", value))
    return " ".join(value.split()).replace("|", "\\|")


def markdown(sections, day):
    lines = ["# NCA officers", "",
             f"Source: {PAGE} (tables the page loads separately), downloaded {day}.", ""]
    for title, rows in sections:
        lines += [f"## {title}", "", "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
        lines += ["| " + " | ".join(cell(r["value"].get(c, "")) for c in COLUMNS) + " |" for r in rows]
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    sections = [(title, json.loads(fetch(url))) for title, url in tables(fetch(PAGE))]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(markdown(sections, date.today().isoformat()))
    print(f"{args.out}: " + ", ".join(f"{title} ({len(rows)})" for title, rows in sections))


if __name__ == "__main__":
    main()
