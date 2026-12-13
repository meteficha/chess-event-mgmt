#!/usr/bin/env python3
"""Build and check a season's fixture list for the NCA League.

Usage: scripts/fixtures.py COMMAND SETUP ...

  setup  SETUP [--lms FIXTURES_TSV]     read the setup back, with requests that can't all be
                                        met and likely mistakes. Run it after every edit.
  solve  SETUP [--minutes N] [--keep DRAFT] [--only DIVISION]
                                        write the next draft-N.csv beside SETUP, and check it
  check  SETUP DRAFT [--compare DRAFT] [--full]
                                        broken "musts", then a scorecard of the preferences
  move   SETUP DRAFT HOME AWAY          the dates a match could move to, best first
  report SETUP DRAFT [--previous DRAFT] a page for the clubs, spreadsheets and LMS files, in a
                                        folder named after the draft

SETUP is a setup.toml; scripts/fixtures_setup.py explains it. DRAFT is a CSV file with the
four columns that the LMS imports (Event Name, Home Team, Away Team, Date), or a fixtures.tsv
from scripts/lms.py. It may come from anywhere, including a hand-edited spreadsheet.

solve always uses all of its time (default 5 minutes) and every CPU core. With --keep, matches
keep the date and host they have in DRAFT unless a "must" forces a change; use it for every
draft after the first one sent to clubs. --only (repeatable) freezes all other divisions.

check, and not the solver, decides whether a list is good. It exits with 1 if a must is broken.
"""

import argparse
import csv
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import fixtures_check as checks
import fixtures_report
from fixtures_setup import Match, impossible, load, read_back
from tied_players import read

COLUMNS = ("Event Name", "Home Team", "Away Team", "Date")
SHOWN = 8


def read_matches(path, setup=None):
    """Matches from a draft CSV or an LMS fixtures.tsv. With a setup, other events are left out."""
    path = Path(path)
    if path.suffix == ".tsv":
        rows = [(r["event"], r["home"], r["away"], r["date"]) for r in read(path)]
    else:
        with path.open(newline="", encoding="utf-8-sig") as f:
            table = list(csv.reader(f))
        if not table or tuple(table[0]) != COLUMNS:
            raise ValueError(f"{path}: the first line must be {','.join(COLUMNS)}")
        rows = [r for r in table[1:] if any(r)]
    matches = []
    for r in rows:
        if setup and path.suffix == ".tsv" and r[0] not in setup.divisions:
            continue
        try:
            division, home, away, day = (x.strip() for x in r)
            matches.append(Match(division, home, away, date.fromisoformat(day)))
        except ValueError as e:
            raise ValueError(f"{path}: {','.join(r)}: {e}") from e
    return matches


def write_matches(path, matches):
    with Path(path).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(sorted(matches, key=lambda m: (m.division, m.date, m.home)))


def next_draft(folder):
    numbers = [int(m[1]) for p in folder.glob("draft-*.csv") if (m := re.fullmatch(r"draft-(\d+)\.csv", p.name))]
    return folder / f"draft-{max(numbers, default=0) + 1}.csv"


def show_check(setup, matches, other=None, full=False):
    """Print the broken musts and the scorecard. Returns the number of broken musts."""
    problems = checks.find_problems(setup, matches)
    musts = [p.text for p in problems if p.must]
    shown = musts if full else musts[:30]
    print(f"{len(matches)} matches. Musts broken: {len(musts) or 'none'}")
    print("".join(f"- {text}\n" for text in shown), end="")
    if len(musts) > len(shown):
        print(f"- and {len(musts) - len(shown)} more (--full shows all)")
    compared = None
    if other is not None:
        their = checks.find_problems(setup, other)
        compared = dict(checks.scorecard(their))
        print(f"The other list breaks {sum(p.must for p in their)} musts; its figures are in brackets.")
    print("\nSCORECARD (lower is better)")
    for label, n in checks.scorecard(problems):
        print(f"- {label}: {n}" + (f" ({compared[label]})" if compared else ""))
        texts = [p.text for p in problems if not p.must and p.label == label]
        if full or (n and n <= SHOWN):
            print("".join(f"    {text}\n" for text in texts), end="")
    return len(musts)


def show_moves(setup, matches, home, away):
    """Print the dates one match could move to, with what each would make worse or better."""
    found = [m for m in matches if (m.home, m.away) == (home, away)]
    if len(found) != 1:
        raise ValueError(f"{len(found)} matches {home} v {away} in the draft")
    match, rest = found[0], [m for m in matches if m is not found[0]]
    now = checks.find_problems(setup, matches)
    before = Counter((p.must, p.label) for p in now)
    print(f"{home} v {away} is on {checks.day_text(match.date)}. Other dates, best first:")
    choices = []
    for day in setup.allowed_dates(home, away):
        if day == match.date:
            continue
        problems = checks.find_problems(setup, [*rest, match._replace(date=day)])
        after = Counter((p.must, p.label) for p in problems)
        new = [p for p in problems if p not in now and after[p.must, p.label] > before[p.must, p.label]]
        better = [label for (must, label), n in before.items() if after[must, label] < n]
        choices.append((sum(p.must for p in new), len(new), abs((day - match.date).days), day, new, better))
    for musts, _, _, day, new, better in sorted(choices, key=lambda c: c[:3]):
        if musts:
            continue
        print(f"- {checks.day_text(day)}: {'; '.join(f'{p.label}: {p.text}' for p in new) or 'no new problems'}")
        if better:
            print(f"    improves: {', '.join(better)}")
    if ruled_out := [c for c in sorted(choices, key=lambda c: c[3]) if c[0]]:
        print('These would break a "must":')
        for _, _, _, day, new, _ in ruled_out:
            print(f"- {checks.day_text(day)}: {'; '.join(p.text for p in new if p.must)}")


def run(args):
    setup = load(args.setup)
    if args.command == "setup":
        known = None
        if args.lms:
            known = {r[side] for r in read(Path(args.lms)) for side in ("home", "away")}
        print(read_back(setup, known))
    elif args.command == "solve":
        from fixtures_solver import solve

        if found := impossible(setup):
            raise ValueError("these requests can't all be met, so nothing was solved:\n- " + "\n- ".join(found))
        for division in args.only or ():
            if division not in setup.divisions:
                raise ValueError(f"unknown division {division!r}")
        if args.only and not args.keep:
            raise ValueError("--only needs --keep")
        keep = read_matches(args.keep, setup) if args.keep else None
        matches = solve(setup, args.minutes, keep, args.only)
        path = next_draft(Path(args.setup).parent)
        write_matches(path, matches)
        print(f"Wrote {path}")
        if keep:
            changes = fixtures_report.changes(keep, matches)
            print(f"{len(changes)} changes from {args.keep}")
            print("".join(f"- {c.kind}: {c.home} v {c.away}, {c.text}\n" for c in changes[:40]), end="")
        return show_check(setup, matches, keep) > 0
    else:
        matches = read_matches(args.draft, setup)
        if args.command == "check":
            other = read_matches(args.compare, setup) if args.compare else None
            return show_check(setup, matches, other, args.full) > 0
        if args.command == "move":
            show_moves(setup, matches, args.home, args.away)
        else:
            previous = read_matches(args.previous, setup) if args.previous else None
            broken = sum(p.must for p in checks.find_problems(setup, matches))
            if broken:
                print(f'WARNING: {broken} broken "musts". Run check before sending this to anyone.')
            folder = Path(args.draft).with_suffix("")
            for path in fixtures_report.write(folder, setup, matches, previous):
                print(path)
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("setup", "solve", "check", "move", "report"):
        command = commands.add_parser(name)
        command.add_argument("setup")
        if name in ("check", "move", "report"):
            command.add_argument("draft")
        if name == "setup":
            command.add_argument("--lms", metavar="FIXTURES_TSV")
        elif name == "solve":
            command.add_argument("--minutes", type=float, default=5)
            command.add_argument("--keep", metavar="DRAFT")
            command.add_argument("--only", metavar="DIVISION", action="append")
        elif name == "check":
            command.add_argument("--compare", metavar="DRAFT")
            command.add_argument("--full", action="store_true")
        elif name == "move":
            command.add_argument("home")
            command.add_argument("away")
        else:
            command.add_argument("--previous", metavar="DRAFT")
    try:
        sys.exit(run(parser.parse_args()))
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
