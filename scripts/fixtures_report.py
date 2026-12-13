"""Writes a draft as a page for the clubs, spreadsheet files and LMS files. Used by scripts/fixtures.py.

The page holds no names or contact details of people, so it can be sent to every club.
"""

import csv
from collections import defaultdict, namedtuple
from datetime import date, timedelta
from html import escape

from tied_players import split_team

Change = namedtuple("Change", "kind division home away text")

STYLE = """
body { font: 14px system-ui, sans-serif; margin: 1.5rem; color: #111; background: #fff; }
table { border-collapse: collapse; margin: .5rem 0 1.5rem; }
th, td { border: 1px solid #bbb; padding: 3px 7px; text-align: left; vertical-align: top; }
thead th { background: #e4ecf7; }
td.h { background: #dff0df; }
td.self { background: #999; }
td.c { text-align: center; white-space: nowrap; }
td.d { white-space: nowrap; }
h2 { margin-top: 2.5rem; }
nav a { margin-right: 1rem; }
p { max-width: 50rem; }
.wide { overflow-x: auto; }
* { print-color-adjust: exact; -webkit-print-color-adjust: exact; }
@media print {
  body { font-size: 10px; margin: 0; }
  nav { display: none; }
  h2 { break-before: page; margin-top: 0; }
  h2.first { break-before: avoid; }
  h3 { break-after: avoid; }
  tr, table.short { break-inside: avoid; }
  .wide { overflow-x: visible; }
  @page { size: A4 landscape; margin: 1cm; }
}
"""


def changes(old, new):
    """What differs between two drafts, ignoring the order."""

    def index(matches):
        return {(m.division, m.home, m.away): m for m in matches}

    before, after, found = index(old), index(new), []
    for key, m in after.items():
        division, home, away = key
        swapped = (division, away, home)
        if key in before:
            if before[key].date != m.date:
                found.append(Change("Moved", *key, f"{before[key].date:%a %-d %b %Y} to {m.date:%a %-d %b %Y}"))
        elif swapped in before and swapped not in after:
            text = f"was {away} v {home} on {before[swapped].date:%a %-d %b %Y}, now {m.date:%a %-d %b %Y}"
            found.append(Change("Home and away swapped", *key, text))
        else:
            found.append(Change("New", *key, f"{m.date:%a %-d %b %Y}"))
    for key, m in before.items():
        if key not in after and (key[0], key[2], key[1]) not in after:
            found.append(Change("Removed", *key, f"was {m.date:%a %-d %b %Y}"))
    return sorted(found, key=lambda c: (c.division, c.home, c.away))


def table(header, rows, wide=False):
    """rows hold text, or (text, CSS class) pairs."""
    rows = list(rows)
    html = [f"<table{' class=short' * (len(rows) <= 20)}><thead><tr>", *(f"<th>{escape(h)}</th>" for h in header), "</tr></thead><tbody>"]
    for row in rows:
        html.append("<tr>")
        for cell in row:
            text, css = cell if isinstance(cell, tuple) else (cell, "")
            html.append(f'<td class="{css}">{escape(str(text))}</td>' if css else f"<td>{escape(str(text))}</td>")
        html.append("</tr>")
    html.append("</tbody></table>")
    return f'<div class="wide">{"".join(html)}</div>' if wide else "".join(html)


def short(day):
    return f"{day:%a %-d %b}"


def week_numbers(matches):
    """Monday -> week number. Week 1 has the first match; weeks without any are not numbered."""
    mondays = sorted({m.date - timedelta(days=m.date.weekday()) for m in matches})
    return {monday: i for i, monday in enumerate(mondays, 1)}


def page(setup, matches, name, old):
    matches = sorted(matches, key=lambda m: (m.date, m.division, m.home))
    weeks = week_numbers(matches)
    parts, links = [], []

    def section(title):
        anchor = title.split()[-1].lower()
        links.append(f'<a href="#{anchor}">{escape(title)}</a>')
        parts.append(f'<h2 id="{anchor}"{"" if len(links) > 1 else " class=first"}>{escape(title)}</h2>')

    if old is not None:
        section("Changes")
        found = changes(old, matches)
        rows = [(c.division, c.home, c.away, c.kind, c.text) for c in found]
        parts.append(table(("Division", "Home", "Away", "Change", "Dates"), rows) if rows else "<p>None.</p>")

    section("By division")
    parts.append("<p>Home teams are on the left, away teams along the top.</p>")
    for division, (_, teams) in setup.divisions.items():
        at = {(m.home, m.away): short(m.date) for m in matches if m.division == division}
        rows = [[(h, "d"), *(("", "self") if a == h else (at.get((h, a), ""), "c") for a in teams)] for h in teams]
        parts.append(f"<h3>{escape(division)}</h3>" + table(["", *teams], rows, wide=True))

    section("By team")
    parts.append("<p>Home matches are green.</p>")
    for teams in [setup.club_teams(c) for c in sorted(setup.clubs)]:
        for t in teams:
            own = [m for m in matches if t in (m.home, m.away)]
            rows = []
            for m in own:
                at_home = m.home == t
                css = "h" if at_home else ""
                rows.append([
                    (weeks[m.date - timedelta(days=m.date.weekday())], css), (f"{m.date:%a %-d %b %Y}", css),
                    ("Home" if at_home else "Away", css), (m.away if at_home else m.home, css),
                    (setup.club(m.home).venue, css),
                ])  # fmt: skip
            sequence = "".join("H" if m.home == t else "A" for m in own)
            parts.append(f"<h3>{escape(t)} ({escape(setup.division_of(t))})</h3><p>Order: {sequence}</p>")
            parts.append(table(("Week", "Date", "", "Opponent", "Venue"), rows))

    def by_day(own, columns, cell):
        days = defaultdict(list)
        for m in own:
            days[m.date].append(m)
        return [[(f"{d:%a %-d %b %Y}", "d"), *(cell(ms, c) for c in columns)] for d, ms in sorted(days.items())]

    section("By club")
    for club in sorted(setup.clubs):
        teams = setup.club_teams(club)

        def cell(ms, team):
            for m in ms:
                if m.home == team:
                    return (f"{m.away} (H)", "h")
                if m.away == team:
                    return f"{m.home} (A)"
            return ""

        own = [m for m in matches if club in (split_team(m.home)[0], split_team(m.away)[0])]
        parts.append(f"<h3>{escape(club)}</h3>" + table(["Date", *teams], by_day(own, teams, cell), wide=True))

    section("By venue")
    for venue in sorted({c.venue for c in setup.clubs.values()}):
        own = [m for m in matches if setup.club(m.home).venue == venue]
        rows = by_day(own, [None], lambda ms, _: "; ".join(f"{m.home} v {m.away}" for m in ms))
        rows = [[day, len(text.split("; ")), text] for day, text in rows]
        parts.append(f"<h3>{escape(venue)}</h3>" + table(("Date", "Matches", ""), rows))

    section("By date")
    columns = list(setup.divisions)
    rows = by_day(matches, columns, lambda ms, d: "; ".join(f"{m.home} v {m.away}" for m in ms if m.division == d))
    days = sorted({m.date for m in matches})
    rows = [[weeks[d - timedelta(days=d.weekday())], *row] for d, row in zip(days, rows)]
    parts.append(table(["Week", "Date", *columns], rows))

    title = f"NCA League fixtures {setup.season}: {name.replace('-', ' ')}"
    return (
        f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{escape(title)}</title>'
        f'<meta name="viewport" content="width=device-width, initial-scale=1"><style>{STYLE}</style>'
        f"<h1>{escape(title)}</h1><p>{len(matches)} matches. Made on {date.today():%-d %B %Y}.</p>"
        f"<nav>{''.join(links)}</nav>{''.join(parts)}</html>\n"
    )


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as f:  # The mark helps Excel with accents
        csv.writer(f).writerows([header, *rows])


def write(folder, setup, matches, previous=None):
    """Write everything into folder and return the paths."""
    matches = sorted(matches, key=lambda m: (m.date, m.division, m.home))
    weeks = week_numbers(matches)
    lms = folder / "lms"
    lms.mkdir(parents=True, exist_ok=True)
    paths = [folder / "fixtures.html", folder / "fixtures-by-date.csv", folder / "fixtures-by-team.csv"]
    paths[0].write_text(page(setup, matches, folder.name, previous), encoding="utf-8")

    def when(m):
        return weeks[m.date - timedelta(days=m.date.weekday())], m.date, f"{m.date:%A}"

    rows = [(*when(m), m.division, m.home, m.away, setup.club(m.home).venue) for m in matches]
    write_csv(paths[1], ("Week", "Date", "Day", "Division", "Home", "Away", "Venue"), rows)
    rows = []
    for t in (t for c in sorted(setup.clubs) for t in setup.club_teams(c)):
        for m in matches:
            if t in (m.home, m.away):
                side, opponent = ("Home", m.away) if m.home == t else ("Away", m.home)
                club = split_team(t)[0]
                rows.append((club, t, *when(m), side, opponent, setup.club(m.home).venue, m.division))
    header = ("Club", "Team", "Week", "Date", "Day", "Home or away", "Opponent", "Venue", "Division")
    write_csv(paths[2], header, rows)
    for division in setup.divisions:
        path = lms / f"{division}.csv"
        with path.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(("Event Name", "Home Team", "Away Team", "Date"))
            writer.writerows(m for m in matches if m.division == division)
        paths.append(path)
    if previous is not None:
        path = folder / "changes.csv"
        write_csv(path, ("Change", "Division", "Home", "Away", "Dates"), changes(previous, matches))
        paths.append(path)
    return paths
