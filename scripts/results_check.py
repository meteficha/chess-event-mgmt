#!/usr/bin/env python3
"""Check NCA League results for the Records Secretary: what is late, and which penalties are due.

Usage: scripts/results_check.py SEASON_DIR [--days N] [--previous SEASON_DIR]

SEASON_DIR is a folder written by scripts/lms.py; run that first for current data.
--days      how far back to list new players and rating changes (default 14). Breaches are
            always checked for the whole season.
--previous  last season's folder, so that returning players aren't listed as new.

For each match the script works out the score under rule D3a and compares it with the LMS:
  PENALTIES TO APPLY   the LMS still shows the score from the boards
  PENALTIES APPLIED    the LMS score already includes the penalty, or it changes nothing
  CHECK BY HAND        the data can't settle it, or the score doesn't fit the rules
It can't know about penalties the LMC has cancelled: those appear as still to apply.

Checked: B8 and D2a (half the boards filled), B13 (results within 3 days), B15b (postponed
over 14 days ago), C2, C3, C4, C5 (missing rating), C6 and C7 (150 points), D3a (a default
above the bottom board that the team filled; empty bottom boards bring no penalty).
Several breaches in a match each cost half a point; the rules don't say whether they should.
Not checked: team lists (B11, B14), consent (C8), and where a player lives (C5c).
"""

import argparse
import sys
from collections import defaultdict, namedtuple
from datetime import date, datetime, timedelta
from pathlib import Path

from board_order import MAX_GAP, board_count
from tied_players import read, split_team, tied_to

RESULT_DAYS = 3  # Rule B13
REARRANGE_DAYS = 14  # Rule B15b
# action: someone needs to do something now. fixture: its ID on the LMS, or "".
Finding = namedtuple("Finding", "section text action fixture")
POINTS = {"1": 1, "0": 0, "0.5": 0.5}


def boards_of(games, side):
    """One team's boards in a match. A filled board is one played or won by default."""
    result = []
    for g in sorted(games, key=lambda g: int(g["board"])):
        score, _, default = g["result"].partition(" ")
        points = [POINTS.get(p) for p in score.split("-")]
        mine = points[0 if side == "home" else 1] if len(points) == 2 else None
        name, code = g[f"{side}_player"], g[f"{side}_code"]
        absent = not name or (name == "Default" and not code)
        result.append({
            "board": int(g["board"]), "name": None if absent else name, "key": code or name, "code": code,
            "rating": int(g[f"{side}_rating"]) if g[f"{side}_rating"].isdigit() else None,
            "points": mine, "filled": not absent and not (default and mine == 0),
            "won_by_default": bool(default) and mine == 1,
        })  # fmt: skip
    return result


def too_high(boards):
    """Pairs (higher board, lower board) that break the 150-point rule (C6, C7)."""
    rated = [b for b in boards if b["name"] and b["rating"]]
    return [(a, b) for i, a in enumerate(rated) for b in rated[i + 1 :] if b["rating"] - a["rating"] > MAX_GAP]


def count_top_boards(games):
    """Map (club, player) to [(date, team)] for rule C4: boards 1 and 2, played or won by default."""
    top = defaultdict(list)
    for g in games:
        for side in ("home", "away"):
            club, team = split_team(g[side])
            b = boards_of([g], side)[0]
            if b["board"] <= 2 and b["filled"]:
                top[club, b["key"]].append((g["date"], team))
    return top


def breaches(fixture, boards, team_name, top):
    """Return (breaches, doubts). A breach is (reason, points to transfer)."""
    club, team = split_team(team_name)
    found, doubts = [], []
    bottom = max((b["board"] for b in boards if b["filled"]), default=0)
    for b in boards:
        if not b["filled"] and b["board"] < bottom:
            found.append((f"{team_name} defaulted board {b['board']}, above the bottom board (D3a)", 0.5))
    offenders = {}
    for a, b in too_high(boards):
        # C6 doesn't cover a board the opponents defaulted before the start, which the LMS can't show.
        text = f"{team_name}: {b['name']} ({b['rating']}) on board {b['board']} is over {MAX_GAP} points above {a['name']} ({a['rating']}) on board {a['board']} (C6, C7)"  # fmt: skip
        if a["won_by_default"] or b["won_by_default"]:
            doubts.append(text + "; allowed if the opponents defaulted that board before the start")
        else:
            offenders.setdefault(b["key"], (text, b["points"] + 0.5))
    for b in boards:
        earlier = defaultdict(list)
        for day, t in top[club, b["key"]]:
            if day < fixture["date"]:
                earlier[t].append(day)
        tied = tied_to(earlier)
        if b["name"] and tied is not None and team > tied:
            counted = ", ".join(f"team {t} on {d}" for t in sorted(earlier) if t <= tied for d in earlier[t])
            text = f"{team_name}: {b['name']} on board {b['board']} is tied to team {tied} (C4: {counted})"
            # A player who breaks two rules loses their game points only once.
            text = f"{offenders[b['key']][0]}; {text}" if b["key"] in offenders else text
            offenders[b["key"]] = (text, (b["points"] or 0) + 0.5)
    return found + list(offenders.values()), doubts


def fmt(home, away):
    return f"{home:g}-{away:g}"


def check_match(fixture, games, top):
    """Return (section, text) pairs for one match with a result."""
    label = f"{fixture['date']} {fixture['event']}: {fixture['home']} v {fixture['away']}"
    sides = {s: boards_of(games, s) for s in ("home", "away")}
    expected = board_count(fixture["event"])
    if len(games) != expected or any(b["points"] is None for s in sides.values() for b in s):
        return [("hand", f"{label}: {len(games)} of {expected} boards, or a board without a result")]

    out, reasons, loses = [], [], {}
    raw = {s: sum(b["points"] for b in sides[s]) for s in sides}
    for s, boards in sides.items():
        filled = sum(b["filled"] for b in boards)
        for b in boards:
            if b["name"] and not b["rating"]:
                out.append(("hand", f"{label}: {b['name']} ({fixture[s]}) has no rating (C5)"))
            if b["name"] and not b["code"]:
                out.append(("hand", f"{label}: {b['name']} ({fixture[s]}) has no ECF code, so can't be rated (B16)"))
        if filled * 2 < expected:
            out.append(("hand", f"{label}: {fixture[s]} filled {filled} of {expected} boards, so defaulted the match (B8). "  # fmt: skip
                                "Check the loss of 2 match points and £20 fine (D2a), and the written explanation"))  # fmt: skip
            continue
        found, doubts = breaches(fixture, boards, fixture[s], top)
        out += [("hand", f"{label}: {d}") for d in doubts]
        reasons += [text for text, _ in found]
        loses[s] = min(raw[s], sum(points for _, points in found))  # A score can't go below zero.

    lost, gained = loses.get("home", 0), loses.get("away", 0)
    due = fmt(raw["home"] - lost + gained, raw["away"] - gained + lost)
    before, shown = fmt(raw["home"], raw["away"]), fixture["score"]
    why = "; ".join(reasons)
    if reasons and due == shown:
        effect = "no change to the score" if due == before else f"{before} became {due}"
        out.append(("applied", f"{label}: {effect}. {why}"))
    elif reasons and before == shown:
        out.append(("apply", f"{label}: change {before} to {due}. {why}"))
    elif before != shown:
        out.append(("hand", f"{label}: the LMS shows {shown}, the boards give {before}"
                            + (f", and the rules {due}. {why}" if reasons else " and no breach was found")))  # fmt: skip
    return out


def check_players(games, since, previous):
    """Rules C2 and C3, rating changes, and players who are new to a club."""
    seen, out = defaultdict(list), []
    for g in sorted(games, key=lambda g: g["date"]):
        for side in ("home", "away"):
            b = boards_of([g], side)[0]
            if b["name"]:
                seen[b["key"]].append((g["date"], g[side], b))
    known = {
        (split_team(g[s])[0], g[f"{s}_code"] or g[f"{s}_player"]) for g in previous or [] for s in ("home", "away")
    }
    for key, listed in seen.items():
        name = listed[-1][2]["name"]
        days = [day for day, _, _ in listed]
        for day in sorted({d for d in days if days.count(d) > 1}):
            teams = " and ".join(t for d, t, _ in listed if d == day)
            out.append(("hand", f"{day}: {name} played twice in one evening, for {teams} (C2)"))
        clubs = list(dict.fromkeys(split_team(t)[0] for _, t, _ in listed))
        if len(clubs) > 1:
            out.append(("hand", f"{name} has played for {' and '.join(clubs)}: needs the LMC's permission (C3)"))
        for (_, _, a), (day, team, b) in zip(listed, listed[1:]):
            if a["rating"] != b["rating"] and day >= since:
                out.append(("hand", f"{day}: {name} ({team}) went from {a['rating']} to {b['rating']}. Was it agreed? (Appendix)"))  # fmt: skip
        for club in clubs:
            day, team, b = next(x for x in listed if split_team(x[1])[0] == club)
            if day >= since and (club, key) not in known:
                out.append(("new", f"{day}: {name}, {b['code'] or 'no code'}, {b['rating'] or 'no rating'}, {team}"))
    return out


def check_fixtures(fixtures, today):
    out = []

    def add(section, text, action):
        out.append(Finding(section, text, action, f["fixture"]))

    for f in sorted(fixtures, key=lambda f: f["date"]):
        label = f"{f['date']} {f['event']}: {f['home']} v {f['away']}"
        age = (today - date.fromisoformat(f["date"])).days
        if f["note"] and not f["score"]:
            late = f", {age} days after the original date (B15b)" if age > REARRANGE_DAYS else ""
            add("postponed", f"{label}: {f['note']}, no new date{late}", bool(late))
        elif not f["score"] and age > 0:
            overdue = age > RESULT_DAYS
            add("late", f"{label}: {f'{age} days ago' if overdue else 'still within 3 days'}", overdue)
        elif f["score"] and f["status"].startswith("O") and age > RESULT_DAYS:
            add("unlocked", f"{label}{'' if f['status'].endswith('V') else ': not verified by the opponents'}", True)
    return out


SECTIONS = (
    ("apply", "PENALTIES TO APPLY (unless the LMC cancelled them)"),
    ("hand", "CHECK BY HAND"),
    ("late", "RESULTS MISSING"),
    ("unlocked", "READY TO LOCK (result over 3 days old)"),
    ("postponed", "POSTPONED WITHOUT A NEW DATE (for the League Secretary)"),
    ("new", "NEW TO THEIR CLUB (check the rule C5 details; since 1 January, also C5c)"),
    ("applied", "PENALTIES APPLIED"),
)


def find(season_dir, days=14, previous=None, today=None):
    """Return (findings, number of matches checked, events left out)."""
    today = today or date.today()
    season_dir = Path(season_dir)
    fixtures, games = read(season_dir / "fixtures.tsv"), read(season_dir / "games.tsv")
    others = sorted({f["event"] for f in fixtures if not f["event"].startswith("Division ")})
    fixtures = [f for f in fixtures if f["event"] not in others]
    games = [g for g in games if g["event"] not in others]

    by_match, top = defaultdict(list), count_top_boards(games)
    for g in games:
        by_match[g["fixture"]].append(g)
    found = check_fixtures(fixtures, today)
    played = [f for f in sorted(fixtures, key=lambda f: f["date"]) if f["score"]]
    for f in played:
        for section, text in check_match(f, by_match[f["fixture"]], top):
            found.append(Finding(section, text, section in ("apply", "hand"), f["fixture"]))
    since = (today - timedelta(days=days)).isoformat()
    for section, text in check_players(games, since, read(Path(previous) / "games.tsv") if previous else None):
        found.append(Finding(section, text, section == "hand", ""))
    return found, len(played), others


def build(season_dir, days=14, previous=None, today=None):
    found, matches, others = find(season_dir, days, previous, today)
    downloaded = datetime.fromtimestamp((Path(season_dir) / "games.tsv").stat().st_mtime)
    print(f"Results downloaded {downloaded:%Y-%m-%d %H:%M}. {matches} matches checked.")
    if others:
        print(f"Not checked, as they have their own rules: {', '.join(others)}")
    for section, title in SECTIONS:
        lines = [f.text for f in found if f.section == section]
        print(f"\n{title}: {len(lines) or 'none'}")
        print("".join(f"- {line}\n" for line in lines), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("season_dir")
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--previous", metavar="SEASON_DIR")
    args = parser.parse_args()
    try:
        build(args.season_dir, args.days, args.previous)
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
