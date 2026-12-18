#!/usr/bin/env python3
"""Make tables of the NCA League's club secretaries, team captains and club venues.

Usage: scripts/contacts.py HANDBOOK [--changes FILE] [--teams FIXTURES] [--out DIR]

HANDBOOK is the league handbook PDF, or its `pdftotext -layout` copy (.txt). Its club
directory is read: each club's night, start time, venue, secretary, and a row per team
with division, captain, phone and email.

FILE lists changes since the handbook, as rows with the columns of contacts.tsv. A row
replaces the one with the same club, team and role, or is added. An empty division keeps
the old one. Default: DIR/contact-changes.tsv, if it exists.

FIXTURES is a fixtures.tsv from scripts/lms.py. Teams that are in one list but not the
other are reported.

Writes into DIR (default data/nca/organisation/):
  contacts.tsv  club, team, division, role (secretary or captain), name, phone, email,
                source. A secretary has no team or division. source is "handbook DATE" or
                what the change row gave.
  clubs.tsv     club, night, time, venue, address, access.
"""

import argparse
import csv
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "nca" / "organisation"
CONTACT_COLUMNS = ["club", "team", "division", "role", "name", "phone", "email", "source"]
CLUB_COLUMNS = ["club", "night", "time", "venue", "address", "access"]
DAYS = "Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday"
BLOCK = re.compile(rf"^({DAYS}) · (\d{{1,2}}[:.]\d\d ?[ap]m) · (.+)$")


def club_of(team):
    return re.sub(r"\s+\d+$", "", team)


def split_details(parts):
    """Split "phone", "email" parts, in any order, into (phone, email)."""
    phone = email = ""
    for part in parts:
        if "@" in part:
            email = part
        elif part:
            phone = part
    return phone, email


def parse(text, source):
    """Return (contacts, clubs) from the handbook's text."""
    lines = [unicodedata.normalize("NFKC", line).rstrip() for line in text.splitlines()]
    contacts, clubs = [], []
    i = 0
    while i < len(lines):
        m = BLOCK.match(lines[i].strip())
        if not m:
            i += 1
            continue
        night, time, venue = m.groups()
        address = lines[i + 1].strip() if i + 1 < len(lines) else ""
        secretary, teams, access = None, [], ""
        i += 2
        while i < len(lines) and not BLOCK.match(lines[i].strip()):
            line = lines[i].strip()
            if line.startswith("Secretary:"):
                parts = [p.strip() for p in line.removeprefix("Secretary:").split("·")]
                secretary = (parts[0], *split_details(parts[1:]))
            elif line.startswith("Disabled access:"):
                access = line.removeprefix("Disabled access:").strip()
                break
            elif re.match(r"Team\s+Division\s+Captain", line):
                i += 1
                while i < len(lines) and lines[i].strip():
                    fields = re.split(r"\s{2,}", lines[i].strip())
                    if len(fields) < 3 or not fields[1].isdigit():
                        break
                    teams.append((fields[0], fields[1], fields[2], *split_details(fields[3:])))
                    i += 1
                continue
            i += 1
        if not teams:
            sys.exit(f"No teams found for the {night} club at {venue}")
        club = club_of(teams[0][0])
        clubs.append(dict(zip(CLUB_COLUMNS, [club, night, time, venue, address, access])))
        if secretary:
            name, phone, email = secretary
            contacts.append(dict(zip(CONTACT_COLUMNS, [club, "", "", "secretary", name, phone, email, source])))
        for team, division, name, phone, email in teams:
            contacts.append(dict(zip(CONTACT_COLUMNS, [club, team, division, "captain", name, phone, email, source])))
    if not clubs:
        sys.exit("No club directory found: expected lines like 'Monday · 7:30 pm · Venue'")
    return contacts, clubs


def apply_changes(contacts, changes):
    """Apply change rows in order; return a message for each."""
    messages = []
    for change in changes:
        key = (change["club"], change["team"], change["role"])
        old = next((c for c in contacts if (c["club"], c["team"], c["role"]) == key), None)
        label = f"{change['team'] or change['club']} {change['role']}"
        if old:
            division = change["division"] or old["division"]
            old.update(change, division=division)
            messages.append(f"changed {label}")
        else:
            contacts.append(dict(change))
            messages.append(f"added {label}")
    return messages


def sort_key(row):
    team = re.search(r"(\d+)$", row["team"])
    return (row["club"], row["role"] != "secretary", int(team.group(1)) if team else 0)


def team_differences(contacts, fixtures):
    """Return (teams in the LMS without a captain, captained teams not in the LMS)."""
    captained = {c["team"] for c in contacts if c["role"] == "captain"}
    playing = {f[side] for f in fixtures if f["event"].startswith("Division ") for side in ("home", "away")}
    return sorted(playing - captained), sorted(captained - playing)


def read_tsv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_tsv(path, columns, rows):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, columns, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def read_handbook(path):
    if path.suffix.lower() == ".pdf":
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True,
                              capture_output=True, text=True).stdout
    return path.read_text()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("handbook", type=Path)
    parser.add_argument("--changes", type=Path)
    parser.add_argument("--teams", type=Path)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()

    date = re.match(r"\d{4}-\d\d-\d\d", args.handbook.name)
    contacts, clubs = parse(read_handbook(args.handbook), f"handbook {date.group() if date else args.handbook.name}")
    changes_file = args.changes or args.out / "contact-changes.tsv"
    if changes_file.exists():
        for message in apply_changes(contacts, read_tsv(changes_file)):
            print(message)
    elif args.changes:
        sys.exit(f"{changes_file} not found")
    contacts.sort(key=sort_key)

    args.out.mkdir(parents=True, exist_ok=True)
    write_tsv(args.out / "contacts.tsv", CONTACT_COLUMNS, contacts)
    write_tsv(args.out / "clubs.tsv", CLUB_COLUMNS, clubs)
    captains = sum(c["role"] == "captain" for c in contacts)
    print(f"{args.out / 'contacts.tsv'}: {len(clubs)} clubs, {captains} teams")
    for c in contacts:
        missing = [k for k in ("name", "phone", "email") if not c[k] or c[k] == "TBC"]
        if missing:
            print(f"missing {', '.join(missing)}: {c['team'] or c['club']} {c['role']}")
    if args.teams:
        no_captain, not_playing = team_differences(contacts, read_tsv(args.teams))
        for team in no_captain:
            print(f"in the LMS but no captain: {team}")
        for team in not_playing:
            print(f"has a captain but not in the LMS: {team}")


if __name__ == "__main__":
    main()
