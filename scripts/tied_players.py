#!/usr/bin/env python3
"""Show which of a club's players may play for which teams under NCA league rule C4.

Usage: scripts/tied_players.py SEASON_DIR CLUB

SEASON_DIR is a folder written by scripts/lms.py; run that first for current data.
CLUB is a club name without a team number, or any unambiguous part of one.
Writes tied-players-<club>.html (to look at) and .txt (the same table, tab-separated,
with X for barred) into SEASON_DIR.

The table has one row per player listed this season, grouped by the team they have
played for most (ties go to the higher team), then by rating. Each team has three
columns: the weeks of the player's first three matches for it on board 1 or 2, played
or won by default. Boards lost by default don't count.

A player is tied to team T once they have three such matches in total for team T and
the teams above it, and is then barred from every team below T. A lower team number
means a higher team. Other eligibility rules (C1-C3, C5-C7) are not checked.

Weeks run Monday to Sunday. Week 1 has the season's first match, and weeks without any
league match, such as Christmas, are not numbered. Events not named "Division ...", such
as a cup, are ignored.
"""

import csv
import re
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

LIMIT = 3

STYLE = """
body { font: 14px system-ui, sans-serif; margin: 1.5rem; color: #111; background: #fff; }
table { border-collapse: collapse; }
th, td { border: 1px solid #bbb; padding: 3px 7px; }
td.n { text-align: center; min-width: 1.2em; }
td.first, th.team { border-left: 2px solid #555; }
td.barred { background: #999; }
tr.group th { text-align: left; background: #e4ecf7; }
thead th { background: #fff; position: sticky; top: 0; }
p { max-width: 50rem; }
* { print-color-adjust: exact; -webkit-print-color-adjust: exact; }
"""


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_league(season_dir):
    """Return the league's fixtures and games, and the names of other events, which are left out."""
    fixtures, games = read(Path(season_dir) / "fixtures.tsv"), read(Path(season_dir) / "games.tsv")
    others = sorted({f["event"] for f in fixtures if not f["event"].startswith("Division ")})
    return [f for f in fixtures if f["event"] not in others], [g for g in games if g["event"] not in others], others


def split_team(team):
    """'Castle 2' -> ('Castle', 2)"""
    match = re.fullmatch(r"(.+?) (\d+)", team)
    return (match[1], int(match[2])) if match else (team, 1)


def monday(iso):
    day = date.fromisoformat(iso)
    return day - timedelta(days=day.weekday())


def pick_club(fixtures, wanted):
    clubs = {split_team(f[side])[0] for f in fixtures for side in ("home", "away")}
    found = [c for c in clubs if c.lower() == wanted.lower()] or [
        c for c in clubs if wanted.lower() in c.lower()
    ]
    if len(found) != 1:
        raise ValueError(f"{len(found)} clubs match {wanted!r}; choose from: {', '.join(sorted(found or clubs))}")
    return found[0]


def collect(games, club, weeks):
    """Return the club's players, each with the weeks they count towards rule C4 by team."""
    players = {}
    for g in sorted(games, key=lambda g: g["date"]):
        for side, lost_by_default in (("home", ("0-1 def", "0-0 def")), ("away", ("1-0 def", "0-0 def"))):
            name, code = g[f"{side}_player"], g[f"{side}_code"]
            team_club, team = split_team(g[side])
            if team_club != club or (name == "Default" and not code):
                continue
            p = players.setdefault(code or name, {"key": code or name, "listed": Counter(), "top": {}})
            p["name"] = name
            p["rating"] = g[f"{side}_rating"] or p.get("rating", "")
            p["listed"][team] += 1
            if int(g["board"]) <= 2 and g["result"] not in lost_by_default:
                p["top"].setdefault(team, []).append(weeks[monday(g["date"])])
    for p in players.values():
        p["main"] = min(p["listed"], key=lambda t: (-p["listed"][t], t))
        p["tied"] = tied_to(p["top"])
    return sorted(players.values(), key=lambda p: (p["main"], -int(p["rating"] or 0), p["name"]))


def club_fixtures(fixtures, club):
    return [f for f in fixtures if club in (split_team(f["home"])[0], split_team(f["away"])[0])]


def missing_results(fixtures, today):
    """Past matches that should have a result by now, as a warning, or None."""
    missing = [
        f"{f['home']} v {f['away']} ({f['date']})"
        for f in fixtures
        if not f["score"] and not f["note"] and f["date"] < today.isoformat()
    ]
    return f"WARNING: no result yet, so not counted: {'; '.join(missing)}." if missing else None


def tied_to(top):
    """The team a player is tied to, or None. top maps team number to counted weeks."""
    total = 0
    for team in sorted(top):
        total += len(top[team])
        if total >= LIMIT:
            return team
    return None


def is_barred(player, team):
    return player["tied"] is not None and team > player["tied"]


def cells(player, team):
    shown = player["top"].get(team, [])[:LIMIT]
    return shown + [""] * (LIMIT - len(shown))


def as_text(title, notes, teams, players):
    lines = [title, *notes, ""]
    lines.append("\t".join(["Group", "Player", "Rating", "Tied to", *(f"Team {t}" for t in teams)]))
    for p in players:
        row = [str(p["main"]), p["name"], p["rating"], str(p["tied"] or "")]
        for t in teams:
            played = ",".join(str(w) for w in cells(p, t) if w != "")
            row.append(" ".join(filter(None, ["X" if is_barred(p, t) else "", played])))
        lines.append("\t".join(row))
    return "\n".join(lines) + "\n"


def as_html(title, notes, club, teams, players):
    head = "".join(f'<th class="team" colspan="{LIMIT}">{escape(club)} {t}</th>' for t in teams)
    body, group = [], None
    for p in players:
        if p["main"] != group:
            group = p["main"]
            body.append(
                f'<tr class="group"><th colspan="{2 + LIMIT * len(teams)}">Mostly {escape(club)} {group}</th></tr>'
            )
        row = f'<td>{escape(p["name"])}</td><td class="n">{escape(p["rating"])}</td>'
        for t in teams:
            for i, week in enumerate(cells(p, t)):
                css = "n" + (" first" if i == 0 else "") + (" barred" if is_barred(p, t) else "")
                row += f'<td class="{css}">{week}</td>'
        body.append(f"<tr>{row}</tr>")
    return (
        f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>{escape(title)}</title>'
        f"<style>{STYLE}</style></head><body>\n<h1>{escape(title)}</h1>\n"
        "<p>Numbers are the weeks when the player played on board 1 or 2 (or won there by default). "
        "Grey teams are barred: the player is tied to a higher team under rule C4.</p>\n"
        f"<table><thead><tr><th>Player</th><th>Rating</th>{head}</tr></thead>\n<tbody>\n"
        + "\n".join(body)
        + "\n</tbody></table>\n"
        + "\n".join(f"<p>{escape(n)}</p>" for n in notes)
        + "\n</body></html>\n"
    )


def build(season_dir, wanted, today=None):
    season_dir = Path(season_dir)
    fixtures, games, _ = read_league(season_dir)
    club = pick_club(fixtures, wanted)
    weeks = {m: n for n, m in enumerate(sorted({monday(f["date"]) for f in fixtures}), 1)}
    ours = club_fixtures(fixtures, club)
    teams = sorted({n for f in ours for c, n in (split_team(f["home"]), split_team(f["away"])) if c == club})
    players = collect(games, club, weeks)

    downloaded = datetime.fromtimestamp((season_dir / "games.tsv").stat().st_mtime)
    missing = missing_results(ours, today or date.today())
    used = sorted({monday(g["date"]) for g in games})
    notes = [
        f"Results downloaded {downloaded:%Y-%m-%d %H:%M}. Only rule C4 is checked.",
        "Weeks start on: " + ", ".join(f"{weeks[m]} = {m.day} {m:%b}" for m in used) + ".",
    ]
    if missing:
        notes.append(missing)

    title = f"{club}: players tied to teams (rule C4)"
    stem = "tied-players-" + re.sub(r"[^a-z0-9]+", "-", club.lower()).strip("-")
    for suffix, content in (
        (".html", as_html(title, notes, club, teams, players)),
        (".txt", as_text(title, notes, teams, players)),
    ):
        (season_dir / (stem + suffix)).write_text(content)
        print(season_dir / (stem + suffix))
    print(f"{len(players)} players, {sum(p['tied'] is not None for p in players)} tied, {len(teams)} teams")
    print("\n".join(notes))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        build(*sys.argv[1:])
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
