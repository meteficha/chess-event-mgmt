#!/usr/bin/env python3
"""Make the weekly league report: an email body and its attachments.

Usage: scripts/weekly_report.py SEASON_DIR [--previous SEASON_DIR]

SEASON_DIR is a folder written by scripts/lms.py; run that first for current data.
--previous is last season's folder, so that returning players aren't listed as new.

The recipients are in data/nca/report-recipients.txt, one email address per line.

Writes these to SEASON_DIR/reports/week-NN-<today>/, replacing an earlier report made today:
  body.html              the email
  evidence.html          match cards behind the findings, if a match has any
  tied-players.html      the rule C4 table of every club. One file, because create_draft takes
                         at most 10 attachments
Then prints JSON with the recipients, the subject, the body's path and the attachments in the form that
the Gmail create_draft tool takes. Sends nothing.

The report is for the latest week whose matches are over, numbered as in the
tied-player tables. Matches are played from Monday to Thursday, so that is this week from
Friday onwards. The findings come from results_check.py and cover the whole
season; new players and rating changes cover the last 7 days. An action is one finding that
someone must deal with now: a penalty to apply, a point to check by hand, a result over 3
days late or ready to lock, or a match postponed over 14 days ago without a new date.
"""

import argparse
import contextlib
import hashlib
import io
import json
import shutil
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

import results_check
import tied_players
from tied_players import monday, read, split_team

DAYS = 7
RECIPIENTS = Path(__file__).resolve().parent.parent / "data" / "nca" / "report-recipients.txt"
MATCH_URL = "https://lms.englishchess.org.uk/lms/fixture/"
ACTIONS = (
    ("apply", "Penalties to apply (Records Secretary)", "Unless the LMC has cancelled them."),
    ("hand", "Points to check by hand (Records Secretary)", ""),
    ("late", "Results missing (captains)", "Over 3 days late (rule B13)."),
    ("unlocked", "Results to lock (Records Secretary)", "The 3 days have passed."),
    ("postponed", "Postponed matches that need a date (League Secretary)", "The 14 days have passed (rule B15b)."),
)
INFORMATION = (
    ("late", "Results still within the 3 days", ""),
    ("postponed", "Postponed, still within the 14 days", ""),
    ("new", f"New players in the last {DAYS} days", "Check the rule C5 details; from 1 January, also C5c."),
    ("applied", "Penalties already applied this season", ""),
)
STYLE = """
body { font: 14px system-ui, sans-serif; margin: 1.5rem; color: #111; background: #fff; }
table { border-collapse: collapse; margin-bottom: 1.5rem; }
th, td { border: 1px solid #bbb; padding: 3px 7px; text-align: left; }
"""


def report_week(fixtures, today):
    """Return (number, Monday) of the latest week whose Monday-to-Thursday matches are over."""
    weeks = sorted({monday(f["date"]) for f in fixtures})
    over = [(n, m) for n, m in enumerate(weeks, 1) if m + timedelta(days=4) <= today]
    if not over:
        raise ValueError("no week of this season is over yet")
    return over[-1]


def subject(week, actions):
    needed = f"({actions} action{'' if actions == 1 else 's'} needed) " if actions else ""
    return f"{needed}Notts League Report: week {week}"


def sections(found, wanted, action):
    parts = []
    for section, title, hint in wanted:
        items = [f for f in found if f.section == section and (f.action == action)]
        if items:
            lines = "".join(
                f"<li>{escape(f.text)}"
                + (f' (<a href="{MATCH_URL}{escape(f.fixture)}">match</a>)' if f.fixture else "")
                + "</li>\n"
                for f in items
            )
            parts.append(f"<h3>{escape(title)}: {len(items)}</h3>\n{f'<p>{escape(hint)}</p>' if hint else ''}<ul>\n{lines}</ul>\n")
    return "".join(parts)


def body_html(found, week, start, downloaded, matches, others, clubs, has_evidence):
    actions = sum(f.action for f in found)
    end = start + timedelta(days=6)
    attached = [f"the rule C4 table of tied players for each of the {clubs} clubs (tied-players.html)"]
    if has_evidence:
        attached.insert(0, "the match cards behind the findings (evidence.html)")
    left_out = f" Not checked: {escape(', '.join(others))}." if others else ""
    return (
        f"<p>Week {week}: {start.day} {start:%B} to {end.day} {end:%B %Y}. Results downloaded from the LMS on "
        f"{downloaded.day} {downloaded:%B at %H:%M}; {matches} matches checked, covering the whole season.{left_out}</p>\n"
        f"<h2>{f'Actions needed: {actions}' if actions else 'No actions needed'}</h2>\n"
        + sections(found, ACTIONS, True)
        + "<h2>For information</h2>\n"
        + (sections(found, INFORMATION, False) or "<p>Nothing else to report.</p>\n")
        + f"<p>Attached: {escape(' and '.join(attached))}.</p>\n"
        "<p>This is an automatic check of the LMS data. It can't see team lists, players' consent, or decisions "
        "by the LMC, so please confirm a finding before acting on it.</p>\n"
        "<hr>\n<p><em>This email was written and sent by an AI agent, without a person checking it first. "
        "If something looks wrong, please reply to let us know.</em></p>\n"
    )


def evidence_html(found, fixtures, games):
    """Match cards for every match that has a finding about its result, or None."""
    reasons, boards = defaultdict(list), defaultdict(list)
    for f in found:
        if f.fixture and f.section in ("apply", "hand", "applied"):
            reasons[f.fixture].append(f.text)
    for g in games:
        boards[g["fixture"]].append(g)
    cards = []
    for f in sorted(fixtures, key=lambda f: f["date"]):
        if f["fixture"] not in reasons:
            continue
        rows = ""
        for g in sorted(boards[f["fixture"]], key=lambda g: int(g["board"])):
            keys = ("board", "home_player", "home_rating", "result", "away_player", "away_rating")
            rows += "<tr>" + "".join(f"<td>{escape(g[k])}</td>" for k in keys) + "</tr>\n"
        title = f"{f['date']} {f['event']}: {f['home']} {f['score']} {f['away']}"
        cards.append(
            f'<h2><a href="{MATCH_URL}{escape(f["fixture"])}">{escape(title)}</a></h2>\n'
            + "".join(f"<p>{escape(r)}</p>\n" for r in reasons[f["fixture"]])
            + "<table><tr><th>Board</th><th>Home</th><th>Rating</th><th>Result</th><th>Away</th><th>Rating</th></tr>\n"
            + rows + "</table>\n"
        )  # fmt: skip
    if not cards:
        return None
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Evidence</title>'
        f"<style>{STYLE}</style></head><body>\n<h1>Match cards behind the findings</h1>\n"
        "<p>The score beside the teams is the one on the LMS, including any penalty.</p>\n"
        + "".join(cards)
        + "</body></html>\n"
    )


def tied_html(season_dir, clubs, today):
    """The tied-player tables of all clubs on one page."""
    links, parts = [], []
    for n, club in enumerate(clubs):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            tied_players.build(season_dir, club, today)
        page = Path(printed.getvalue().splitlines()[0]).read_text()
        links.append(f'<a href="#club{n}">{escape(club)}</a>')
        parts.append(f'<section id="club{n}">{page.split("<body>")[1].split("</body>")[0]}</section>\n')
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Tied players by club</title>'
        f"<style>{tied_players.STYLE}section {{ break-after: page; margin-bottom: 3rem; }}</style></head><body>\n"
        f"<p>{' | '.join(links)}</p>\n{''.join(parts)}</body></html>\n"
    )


def attachment(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"filename": path.name, "mimeType": "text/html", "content": f"sha256:{digest}:{path.resolve()}"}


def read_recipients(path):
    found = path.read_text().split()
    if not found or not all("@" in address for address in found):
        raise ValueError(f"{path} must have one email address per line")
    return found


def build(season_dir, previous=None, today=None, recipients=RECIPIENTS):
    today = today or date.today()
    to = read_recipients(Path(recipients))
    season_dir = Path(season_dir)
    fixtures, games = read(season_dir / "fixtures.tsv"), read(season_dir / "games.tsv")
    week, start = report_week(fixtures, today)
    found, matches, others = results_check.find(season_dir, DAYS, previous, today)

    out = season_dir / "reports" / f"week-{week:02}-{today}"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    files = []
    evidence = evidence_html(found, fixtures, games)
    if evidence:
        files.append(out / "evidence.html")
        files[0].write_text(evidence)
    clubs = sorted({split_team(f[s])[0] for f in fixtures if f["event"] not in others for s in ("home", "away")})
    files.append(out / "tied-players.html")
    files[-1].write_text(tied_html(season_dir, clubs, today))

    downloaded = datetime.fromtimestamp((season_dir / "games.tsv").stat().st_mtime)
    body = out / "body.html"
    body.write_text(body_html(found, week, start, downloaded, matches, others, len(clubs), bool(evidence)))
    actions = sum(f.action for f in found)
    print(json.dumps(
        {"to": to, "subject": subject(week, actions), "body": str(body.resolve()), "attachments": [attachment(f) for f in files]},
        indent=1,
    ))  # fmt: skip


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("season_dir")
    parser.add_argument("--previous", metavar="SEASON_DIR")
    args = parser.parse_args()
    try:
        build(args.season_dir, args.previous)
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
