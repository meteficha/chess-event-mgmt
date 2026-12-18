#!/usr/bin/env python3
"""Download a season from the ECF LMS into data/nca/lms/<season>/ as TSV files.

Usage: scripts/lms.py [SEASON] [--data DIR] [--secrets DIR]

SEASON is a season ID or part of a season name; it must match exactly one
season. Default: the active "Notts League" season. Nothing is written unless
every request succeeds. The files' modification time is the download time.

--data and --secrets name the data/ and secrets/ folders to use instead of the
ones beside this script: from a git worktree, give the main checkout's. The key
is read from secrets/lms-token, and files are written to data/nca/lms/<season>/.

  fixtures.tsv  One row per match. score is empty until there is a result. It
                includes penalties, so it can differ from the sum of the games.
                status: L/O = locked/open, then V/U = verified/unverified.
                note: set when date is not a firm date, e.g. Postponed (date is
                then the old one) or Not Set.
  games.tsv     One row per board. colour is the home player's. "def" = default.
                rating is the one saved with the match result; rating2 comes from
                the event's second rating list (in brackets on LMS match cards).
  tables.tsv    League tables, as calculated by the LMS.

tables.tsv, status and note come from the older v1 API, which can only see active
seasons, so they are missing for other
seasons: there, an unplayed match's date may not be a real one.
"""

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKEN_FILE = ROOT / "secrets" / "lms-token"
OUT = ROOT / "data" / "nca" / "lms"
BASE = "https://lms.englishchess.org.uk/lms/lmsrest"
ORG = 680
DEFAULT_SEASON = "Notts League"

FIXTURE_COLUMNS = "event fixture round date time home score away winner status note".split()
GAME_COLUMNS = (
    "event fixture date home away board colour "
    "home_player home_code home_rating home_rating2 result "
    "away_player away_code away_rating away_rating2"
).split()
RESULTS = {
    "home_win": "1-0",
    "away_win": "0-1",
    "draw": "0.5-0.5",
    "home_default_win": "1-0 def",
    "away_default_win": "0-1 def",
    "double_default": "0-0 def",
    None: "?",
}


class LmsError(Exception):
    pass


def request(path, token=None, body=None):
    """GET from v2 (with a token) or POST to v1 (with a body)."""
    time.sleep(0.5)  # Be gentle with a volunteer-run service.
    req = urllib.request.Request(f"{BASE}/{path}", headers={"User-Agent": "lms-fetch/1.0"})
    if token:
        # "Unredirected", so the token can never follow a redirect elsewhere.
        req.add_unredirected_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        hint = " (check the LMS key in secrets/lms-token)" if e.code == 401 else ""
        raise LmsError(f"{path}: HTTP {e.code}{hint}") from e
    except (OSError, ValueError) as e:
        raise LmsError(f"{path}: {e}") from e


def v1(kind, event_name):
    block = request(f"league/{kind}", body={"org": ORG, "name": event_name})[0]
    if "data" not in block:
        raise LmsError(f"v1 {kind} {event_name!r}: {block.get('title')}")
    return block


def read_token(token_file=None):
    token_file = token_file or TOKEN_FILE
    token = token_file.read_text().strip() if token_file.exists() else ""
    if not token:
        raise LmsError(f"no LMS API key in {token_file}; see README.md")
    return token


def pick_season(seasons, wanted=None):
    if wanted is None:
        found = [s for s in seasons if s["status"] == "active" and DEFAULT_SEASON in s["name"]]
    else:
        found = [s for s in seasons if str(s["id"]) == wanted] or [
            s for s in seasons if wanted.lower() in s["name"].lower()
        ]
    if len(found) != 1:
        listing = "\n".join(f"  {s['id']}\t{s['status']}\t{s['name']}" for s in found or seasons)
        raise LmsError(f"{len(found)} seasons match {wanted or DEFAULT_SEASON!r}; choose from:\n{listing}")
    return found[0]


def number(value):
    """Format a score: 2.0 -> 2, 2.5 -> 2.5, ' ½' -> 0.5, '15½' -> 15.5."""
    text = str(value).strip()
    if text.endswith("½"):
        return f"{text[:-1] or 0}.5"
    return text.removesuffix(".0")


def v1_statuses(block):
    """Map (home, away) to (status, note).

    v1 marks the winner of a tied match with '<', and replaces the date with a
    note ("Postponed", "Not Set", "Week 1st Jan 2030") unless it is a firm one.
    """
    home, away, date, status = (
        block["header"].index(h) for h in ("Home Team", "Away Team", "Date", "Status")
    )
    result = {}
    for row in block["data"]:
        pair = tuple(row[i].removesuffix(" <").strip() for i in (home, away))
        # Teams can meet twice in a cup; don't guess which match is which.
        note = "" if re.match(r"[A-Z][a-z]{2} \d", row[date]) else row[date].strip()
        result[pair] = ("?", "?") if pair in result else (row[status], note)
    return result


def fixture_rows(event, fixtures, statuses):
    for f in fixtures:
        played = f["games"] or f["home_score"] or f["away_score"]
        yield [
            event, f["fixture_id"], f["round"], f["date"], f["time"], f["home_team"],
            f"{number(f['home_score'])}-{number(f['away_score'])}" if played else "",
            f["away_team"],
            "" if f["winner"] == "unknown" else f["winner"],
            *statuses.get((f["home_team"], f["away_team"]), ("", "")),
        ]  # fmt: skip


def game_rows(event, fixtures):
    for f in fixtures:
        for g in f["games"]:
            home, away = g["home_player"], g["away_player"]
            yield [
                event, f["fixture_id"], f["date"], f["home_team"], f["away_team"],
                g["board"], g["home_colour"],
                home["name"], home["rating_code"], home["rating"], home["secondary_rating"],
                RESULTS.get(g["result"], g["result"]),
                away["name"], away["rating_code"], away["rating"], away["secondary_rating"],
            ]  # fmt: skip


def table_rows(event, block):
    for position, (team, *cells) in enumerate(block["data"], 1):
        yield [event, position, team, *map(number, cells)]


def write_tsv(path, header, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}: {len(rows)} rows")


def download(wanted=None, out_dir=None, token_file=None):
    """Download a season into out_dir (default data/nca/lms), with the key in token_file."""
    token = read_token(token_file)
    season = pick_season(request(f"v2/org/{ORG}/seasons", token)["seasons"], wanted)
    active = season["status"] == "active"
    fixtures, games, tables, table_header = [], [], [], []
    for event in request(f"v2/season/{season['id']}/events", token)["events"]:
        name = event["name"]
        if event["type"].startswith("individual"):
            print(f"skipped {name}: individual events are not supported")
            continue
        data = request(f"v2/event/{event['id']}/results", token)["fixtures"]
        statuses = v1_statuses(v1("event", name)) if active else {}
        fixtures += fixture_rows(name, data, statuses)
        games += game_rows(name, data)
        if active and event["type"] == "team_league":
            block = v1("table", name)
            table_header = ["event", "pos", *block["header"]]
            tables += table_rows(name, block)

    print(f"{season['name']} ({season['status']})")
    out = (out_dir or OUT) / re.sub(r"[^a-z0-9]+", "-", season["name"].lower()).strip("-")
    out.mkdir(parents=True, exist_ok=True)
    write_tsv(out / "fixtures.tsv", FIXTURE_COLUMNS, fixtures)
    write_tsv(out / "games.tsv", GAME_COLUMNS, games)
    if tables:
        write_tsv(out / "tables.tsv", table_header, tables)
    elif (out / "tables.tsv").exists():
        # Not deleted, as it can't be downloaded again once the season is no longer active.
        print("tables.tsv: not updated, kept from an earlier download")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("season", nargs="?")
    parser.add_argument("--data", type=Path, help="the data/ folder to write to")
    parser.add_argument("--secrets", type=Path, help="the secrets/ folder holding lms-token")
    args = parser.parse_args()
    out_dir = args.data / "nca" / "lms" if args.data else None
    token_file = args.secrets / "lms-token" if args.secrets else None
    try:
        download(args.season, out_dir, token_file)
    except LmsError as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
