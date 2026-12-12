#!/usr/bin/env python3
"""Suggest a board order for a team's next match in the NCA League.

Usage: scripts/board_order.py SEASON_DIR TEAM [--date YYYY-MM-DD] PLAYER...

SEASON_DIR is a folder written by scripts/lms.py; run that first for current data.
TEAM is a club name (or an unambiguous part of one) and team number, e.g. "Castle 2".
PLAYER is an available player: enough of the name to be unique in the club, with words in
any order. Add a rating for someone who hasn't played for the club this season, or to
replace the one on the LMS: "Ann Rook=1500".
--date picks another match than the team's next one that has a firm date.

Who plays: the highest-rated available players. Those tied to a higher team (rule C4) are
left out. If there are too few, the bottom boards stay empty (rule D3a).

Board order: nobody may be rated more than 150 points above anyone on a higher board
(rules C6, C7). Of the orders that allows, the preferred one evens out the players' colours
best, and then keeps closest to rating order. The away team has White on odd boards (rule
B11), so someone who had many odd boards at home is due odd boards away. Colours are
counted over this season's games for all of the club's teams, without defaults.

Up to three alternatives follow. All obey the same rules.
"""

import argparse
import sys
from collections import Counter
from datetime import date
from itertools import permutations
from pathlib import Path

from tied_players import (
    club_fixtures,
    collect,
    is_barred,
    missing_results,
    monday,
    pick_club,
    read,
    split_team,
    tied_to,
)

MAX_GAP = 150
ALTERNATIVES = 3


def board_count(event):
    return 5 if event == "Division 1" else 4  # Rule B10


def is_white(board, at_home):
    return (board % 2 == 1) != at_home  # Rule B11


def next_match(fixtures, team, today, wanted=None):
    """The team's next match with a firm date and no result, or the one on the wanted date."""
    found = [
        f
        for f in sorted(fixtures, key=lambda f: f["date"])
        if team in (f["home"], f["away"])
        and (f["date"] == wanted if wanted else not f["score"] and not f["note"] and f["date"] >= today.isoformat())
    ]
    if not found:
        raise ValueError(f"no match found for {team} {'on ' + wanted if wanted else 'from today'}")
    return found[0]


def count_boards(games, club):
    """Map each player's key to a count of (at home, odd board) over games really played."""
    counts = {}
    for g in games:
        if "def" in g["result"]:
            continue
        for side in ("home", "away"):
            if split_team(g[side])[0] == club:
                key = g[f"{side}_code"] or g[f"{side}_player"]
                counts.setdefault(key, Counter())[side == "home", int(g["board"]) % 2 == 1] += 1
    return counts


def find_players(requests, players, games, club):
    """Match the available players with the club's players this season."""
    chosen, problems = [], []
    for request in requests:
        name, _, rating = (part.strip() for part in request.partition("="))
        words = name.lower().replace(",", " ").split()
        if not words or (rating and not rating.isdigit()):
            problems.append(f"{request!r}: expected a name, or NAME=RATING")
            continue

        def matches(full_name):
            return all(w in full_name.lower() for w in words)

        found = [p for p in players if matches(p["name"])]
        if len(found) > 1:
            problems.append(f"{name!r} matches several players: " + "; ".join(p["name"] for p in found))
            continue
        if found:
            player = dict(found[0])
        else:
            elsewhere = {
                f"{g[f'{s}_player']} ({split_team(g[s])[0]})"
                for g in games
                for s in ("home", "away")
                if split_team(g[s])[0] != club and matches(g[f"{s}_player"])
            }
            if elsewhere and not rating:
                problems.append(f"{name!r} is not in {club}'s results, but see rule C3: {'; '.join(sorted(elsewhere))}")
                continue
            player = {"key": name, "name": name, "rating": "", "listed": Counter(), "top": {}, "tied": None, "new": True}
        player["rating"] = rating or player["rating"]
        if not player["rating"]:
            problems.append(f"{name!r} has no rating in {club}'s results this season: check the name, or use NAME=RATING")
        elif player["key"] in [p["key"] for p in chosen]:
            problems.append(f"{player['name']} is listed twice")
        else:
            chosen.append(player | {"rating": int(player["rating"])})
    if problems:
        known = "; ".join(p["name"] for p in players)
        raise ValueError("\n  ".join(["check these players:", *problems, f"{club}'s players this season: {known}"]))
    return chosen


def is_legal(order):
    """Rules C6 and C7: compare every player with everyone on a higher board."""
    return all(
        lower["rating"] - higher["rating"] <= MAX_GAP for i, higher in enumerate(order) for lower in order[i + 1 :]
    )


def legal_orders(lineup, at_home):
    """All legal orders, best first."""

    def cost(order):
        # Giving White to someone who has had more Whites than Blacks makes it worse.
        colours = sum(p["extra_whites"] * (1 if is_white(b, at_home) else -1) for b, p in enumerate(order, 1))
        out_of_order = sum(max(0, q["rating"] - p["rating"]) for i, p in enumerate(order) for q in order[i + 1 :])
        return colours, out_of_order

    return sorted(filter(is_legal, permutations(lineup)), key=cost)


def suggest(available, boards, at_home):
    """Return [(title, order)]: the preferred order, then up to three alternatives."""
    ranked = sorted(available, key=lambda p: -p["rating"])
    lineup, reserves = ranked[:boards], ranked[boards:]
    orders = legal_orders(lineup, at_home)
    options = [("Preferred", orders[0])]

    def add(title, order):
        shown = [[p["key"] for p in o] for _, o in options]
        if len(options) <= ALTERNATIVES and [p["key"] for p in order] not in shown:
            options.append((title, order))

    add("Alternative: strict rating order", tuple(lineup))
    if reserves:
        swapped = legal_orders([*lineup[:-1], reserves[0]], at_home)[0]
        add(f"Alternative: {reserves[0]['name']} instead of {lineup[-1]['name']}", swapped)
    for order in orders[1:]:
        add("Alternative: next best for colours", order)
    return options


def describe(order, boards, at_home, team):
    for board in range(1, boards + 1):
        white = is_white(board, at_home)
        colour = "White" if white else "Black"
        if board > len(order):
            yield f"{board}\t{colour}\t(empty: default)"
            continue
        p = order[board - 1]
        after = p["extra_whites"] + (1 if white else -1)
        line = f"{board}\t{colour}\t{p['name']}\t{p['rating']}\t{p['extra_whites']:+d} -> {after:+d}"
        if board <= 2:
            top = p["top"] | {team: [*p["top"].get(team, []), None]}
            if tied_to(top) != p["tied"]:
                line += f"\tbecomes tied to team {tied_to(top)}"
        yield line


def build(season_dir, team_name, requests, wanted=None, today=None):
    today = today or date.today()
    fixtures, games = read(Path(season_dir) / "fixtures.tsv"), read(Path(season_dir) / "games.tsv")
    club_part, _, number = team_name.strip().rpartition(" ")
    if not club_part or not number.isdigit():
        raise ValueError(f"{team_name!r}: expected a club and team number, such as 'Castle 2'")
    club, team = pick_club(fixtures, club_part), int(number)
    ours = club_fixtures(fixtures, club)
    match = next_match(ours, f"{club} {team}", today, wanted)
    at_home = match["home"] == f"{club} {team}"
    boards = board_count(match["event"])

    weeks = {m: n for n, m in enumerate(sorted({monday(f["date"]) for f in fixtures}), 1)}
    counts = count_boards(games, club)
    chosen = find_players(requests, collect(games, club, weeks), games, club)
    for p in chosen:
        p["boards"] = counts.get(p["key"], Counter())
        p["extra_whites"] = sum(
            n if odd != home else -n for (home, odd), n in p["boards"].items()
        )  # Same test as is_white()
    available = [p for p in chosen if not is_barred(p, team)]
    if not available:
        raise ValueError("none of these players may play for this team (rule C4)")

    print(f"{match['home']} v {match['away']}, {match['event']}, {match['date']} {match['time']}")
    print(f"{club} {team} is {'at home: Black' if at_home else 'away: White'} on odd boards; {boards} boards\n")
    print("Available\tRating\tHome odd\tHome even\tAway odd\tAway even\tWhites-Blacks")
    for p in sorted(chosen, key=lambda p: -p["rating"]):
        cells = [p["boards"][k] for k in ((True, True), (True, False), (False, True), (False, False))]
        print(p["name"], p["rating"], *cells, f"{p['extra_whites']:+d}", sep="\t")
    for title, order in suggest(available, boards, at_home):
        print(f"\n{title}\nBoard\tColour\tPlayer\tRating\tWhites-Blacks")
        print("\n".join(describe(order, boards, at_home, team)))

    notes = [f"{p['name']} is left out: tied to team {p['tied']} (rule C4)." for p in chosen if is_barred(p, team)]
    notes += [f"{p['name']} has not played for {club} this season: see rules C3 and C5." for p in chosen if "new" in p]
    if len(available) * 2 < boards:
        notes.append("WARNING: fewer than half the boards filled, so the match would be defaulted (rule B8).")
    if match["note"] or match["score"]:
        notes.append(f"WARNING: check this match; score: {match['score'] or 'none'}, note: {match['note'] or 'none'}.")
    same_night = [f"{f['home']} v {f['away']}" for f in ours if f["date"] == match["date"] and f is not match]
    if same_night:
        notes.append(f"Same evening, so nobody can play in both (rule C2): {'; '.join(same_night)}.")
    notes.append(missing_results(ours, today))
    print("\n" + "\n".join(filter(None, notes)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("season_dir")
    parser.add_argument("team")
    parser.add_argument("players", nargs="+")
    parser.add_argument("--date")
    args = parser.parse_args()
    try:
        build(args.season_dir, args.team, args.players, args.date)
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
