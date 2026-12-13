"""Loads and validates a season's setup.toml, and reads it back. Used by scripts/fixtures.py.

All names below are made up. Unknown keys are errors, so that typing mistakes can't hide a
request. Every "why" says where the request came from.

  season = "2027-28"
  start = 2027-09-13                  # first and last possible match dates
  end = 2028-05-15
  keep_free_from = 2028-05-01         # avoid from here on, for postponed matches (optional)
  no_matches = [{ from = 2027-12-20, to = 2028-01-03, why = "Christmas" }]
  preferences = ["requests", "away runs"]   # highest first; default: PREFERENCES below

  [divisions."Division 1"]
  meetings = 2                        # 2 = home and away, 1 = once
  teams = ["Castle 1", "Riverside 1"]

  [clubs.Castle]
  night = "Tuesday"
  venue = "Old Library"
  max_home = 2                        # most home matches on one night
  home_from = 2027-09-21              # optional, like away_from
  avoid = [
    { dates = [2027-10-19], why = "entry form" },
    { from = 2028-02-14, to = 2028-02-18, teams = [2], side = "home", must = false, why = "email" },
  ]                                   # teams: default all; side: home, away or (default) both

  [venues."Old Library"]              # only needed for a shared venue
  max_matches = 2

  [[rules]]                           # every rule has kind, must (true or false) and why
  kind = "apart"                      # teams not on the same night (within = "night"), the same
  club = "Castle"                     # or next night ("next night"), or in the same week ("week")
  teams = [1, 2]                      # or "neighbours" (1 and 2, 2 and 3, ...) or "all"
  within = "night"
  must = false
  why = "entry form"

Other kinds, with their own keys:
  "not home and away"   club, teams: never one at home and another away on one night
  "home together only"  club, teams: only these may be at home on the same night
  "home only when"      club, other, except (dates): at home only on nights when other is too
  "home limit"          club, max, dates (default every night)
  "most out"            club, max: teams playing on one night, home or away
  "fixed date"          home, away, date: always a must
"""

import tomllib
from collections import Counter, namedtuple
from dataclasses import dataclass, field
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path

from tied_players import split_team

WEEKDAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
PREFERENCES = ("requests", "away runs", "spacing", "neighbours", "christmas", "home runs", "free weeks")
PAIR_KINDS = ("apart", "not home and away", "home together only")
RULE_KEYS = {
    "apart": {"club", "teams", "within"},
    "not home and away": {"club", "teams"},
    "home together only": {"club", "teams"},
    "home only when": {"club", "other"},
    "home limit": {"club", "max"},
    "most out": {"club", "max"},
    "fixed date": {"home", "away", "date"},
}
RULE_OPTIONS = {"home only when": {"except"}, "home limit": {"dates"}, "fixed date": {"must"}}
WITHIN = {"night": "on the same night", "next night": "on the same or next night", "week": "in the same week"}

Match = namedtuple("Match", "division home away date")


@dataclass
class Avoid:
    days: frozenset
    why: str
    teams: frozenset = None  # None = all
    side: str = None  # None = both
    must: bool = True
    single: bool = False  # Given as single dates, not as a period

    def applies(self, number, at_home, day):
        return (
            day in self.days
            and (self.teams is None or number in self.teams)
            and self.side in (None, "home" if at_home else "away")
        )


@dataclass
class Club:
    name: str
    night: int
    venue: str
    max_home: int
    home_from: date = None
    away_from: date = None
    avoid: list = field(default_factory=list)


@dataclass
class Rule:
    kind: str
    must: bool
    why: str
    club: str = None
    other: str = None
    pairs: tuple = ()  # Pairs of team names, for PAIR_KINDS
    teams: object = None
    within: str = None
    max: int = None
    days: frozenset = None
    match: tuple = None  # (home, away, date)


@dataclass
class Setup:
    season: str
    start: date
    end: date
    keep_free_from: date
    closed: dict  # date -> why
    preferences: tuple
    divisions: dict  # name -> (meetings, teams)
    clubs: dict
    venues: dict  # name -> max matches
    rules: list

    @property
    def christmas(self):
        return date(self.start.year, 12, 25)

    def division_of(self, team):
        return next((d for d, (_, teams) in self.divisions.items() if team in teams), None)

    def club(self, team):
        return self.clubs[split_team(team)[0]]

    def club_teams(self, club):
        """The club's teams in number order."""
        found = [t for _, teams in self.divisions.values() for t in teams if split_team(t)[0] == club]
        return sorted(found, key=lambda t: split_team(t)[1])

    def nights(self, weekday):
        first = self.start + timedelta(days=(weekday - self.start.weekday()) % 7)
        return [first + timedelta(days=i) for i in range(0, (self.end - first).days + 1, 7)]

    def date_problems(self, home, away, day):
        """Why this match can't be on this date, looking at the match alone."""
        hosts, guests = self.club(home), self.club(away)
        problems = []
        if day.weekday() != hosts.night:
            problems.append(f"{hosts.name}'s home night is {WEEKDAYS[hosts.night]}")
        if not self.start <= day <= self.end:
            problems.append("outside the season")
        if day in self.closed:
            problems.append(self.closed[day])
        if hosts is guests and day > date(self.start.year + 1, 1, 31):
            problems.append("same club after 31 January (B4)")
        for team, club, at_home in ((home, hosts, True), (away, guests, False)):
            first = club.home_from if at_home else club.away_from
            if first and day < first:
                problems.append(f"{club.name} {'home' if at_home else 'away'} matches start {first}")
            for a in club.avoid:
                if a.must and a.applies(split_team(team)[1], at_home, day):
                    problems.append(f"{team} to avoid ({a.why})")
        for rule in self.rules:
            if rule.match and rule.match[:2] == (home, away) and rule.match[2] != day:
                problems.append(f"fixed for {rule.match[2]}")
        return problems

    def allowed_dates(self, home, away):
        return [d for d in self.nights(self.club(home).night) if not self.date_problems(home, away, d)]

    def pairings(self):
        """(division, meetings, team, team) for every pair of teams that meet."""
        for name, (meetings, teams) in self.divisions.items():
            for a, b in combinations(teams, 2):
                yield name, meetings, a, b


def keys(table, where, required, optional=()):
    if not isinstance(table, dict):
        raise ValueError(f"{where}: expected a table")
    if missing := set(required) - set(table):
        raise ValueError(f"{where}: missing {', '.join(sorted(missing))}")
    if unknown := set(table) - set(required) - set(optional):
        raise ValueError(f"{where}: unknown key {', '.join(sorted(unknown))}")


def check_type(value, kind, where):
    if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
        raise ValueError(f"{where}: expected a {kind.__name__}, not {value!r}")
    return value


def read_days(table, where):
    """Days from dates = [...] or from/to (both included)."""
    if "dates" in table:
        return frozenset(check_type(d, date, where) for d in table["dates"]), True
    if "from" not in table or "to" not in table:
        raise ValueError(f"{where}: needs dates, or from and to")
    first, last = check_type(table["from"], date, where), check_type(table["to"], date, where)
    if first > last:
        raise ValueError(f"{where}: from is after to")
    return frozenset(first + timedelta(days=i) for i in range((last - first).days + 1)), False


def read_club(name, table):
    where = f"club {name}"
    keys(table, where, ("night", "venue", "max_home"), ("home_from", "away_from", "avoid"))
    if table["night"] not in WEEKDAYS:
        raise ValueError(f"{where}: unknown night {table['night']!r}")
    for key in ("home_from", "away_from"):
        if key in table:
            check_type(table[key], date, f"{where}, {key}")
    avoid = []
    for a in table.get("avoid", []):
        keys(a, f"{where}, avoid", ("why",), ("dates", "from", "to", "teams", "side", "must"))
        days, single = read_days(a, f"{where}, avoid")
        if a.get("side") not in (None, "home", "away"):
            raise ValueError(f"{where}, avoid: side must be home or away")
        teams = frozenset(a["teams"]) if "teams" in a else None
        avoid.append(Avoid(days, a["why"], teams, a.get("side"), a.get("must", True), single))
    return Club(
        name, WEEKDAYS.index(table["night"]), table["venue"], check_type(table["max_home"], int, where),
        table.get("home_from"), table.get("away_from"), avoid,
    )  # fmt: skip


def read_rule(table, setup):
    kind = table.get("kind")
    if kind not in RULE_KEYS:
        raise ValueError(f"rule: unknown kind {kind!r}; choose from: {', '.join(RULE_KEYS)}")
    where = f'rule "{kind}" ({table.get("why", "no why")})'
    needed = {"kind", "why"} | RULE_KEYS[kind] | (set() if kind == "fixed date" else {"must"})
    keys(table, where, needed, RULE_OPTIONS.get(kind, ()))
    if kind == "fixed date" and not table.get("must", True):
        raise ValueError(f"{where}: is always a must")
    rule = Rule(kind, check_type(table.get("must", True), bool, where), table["why"], table.get("club"), table.get("other"))
    for name in (rule.club, rule.other):
        if name is not None and name not in setup.clubs:
            raise ValueError(f"{where}: unknown club {name!r}")
    if kind == "fixed date":
        home, away = table["home"], table["away"]
        if not setup.division_of(home) or setup.division_of(home) != setup.division_of(away) or home == away:
            raise ValueError(f"{where}: {home} and {away} don't meet")
        rule.match = (home, away, check_type(table["date"], date, where))
    if "max" in table:
        rule.max = check_type(table["max"], int, where)
    if "dates" in table or "except" in table:
        rule.days = frozenset(check_type(d, date, where) for d in table.get("dates", table.get("except")))
    if kind in PAIR_KINDS:
        own, wanted = setup.club_teams(rule.club), table["teams"]
        rule.teams = wanted
        if wanted == "neighbours" and kind != "home together only":
            rule.pairs = tuple(zip(own, own[1:]))
        elif wanted == "all" and kind != "home together only":
            rule.pairs = tuple(combinations(own, 2))
        elif isinstance(wanted, list):
            names = [f"{rule.club} {n}" for n in wanted]
            if unknown := set(names) - set(own):
                raise ValueError(f"{where}: unknown team {', '.join(sorted(unknown))}")
            rule.pairs = tuple(combinations(names, 2))
            if kind == "home together only":  # Keep the pairs that may not be at home together
                rule.pairs = tuple(p for p in combinations(own, 2) if not set(p) <= set(names))
        else:
            raise ValueError(f"{where}: teams can't be {wanted!r}")
    if kind == "apart":
        rule.within = table["within"]
        if rule.within not in WITHIN:
            raise ValueError(f"{where}: within must be one of: {', '.join(WITHIN)}")
    return rule


def load(path):
    with Path(path).open("rb") as f:
        raw = tomllib.load(f)
    keys(
        raw, "setup", ("season", "start", "end", "no_matches", "divisions", "clubs"),
        ("keep_free_from", "preferences", "venues", "rules"),
    )  # fmt: skip
    start, end = check_type(raw["start"], date, "start"), check_type(raw["end"], date, "end")
    if not start < end:
        raise ValueError("start is after end")
    closed = {}
    for table in raw["no_matches"]:
        keys(table, "no_matches", ("why",), ("dates", "from", "to"))
        closed |= dict.fromkeys(read_days(table, "no_matches")[0], table["why"])
    preferences = tuple(raw.get("preferences", PREFERENCES))
    if sorted(preferences) != sorted(PREFERENCES):
        raise ValueError(f"preferences must be these, in your order: {', '.join(PREFERENCES)}")

    divisions, seen = {}, {}
    clubs = {name: read_club(name, table) for name, table in raw["clubs"].items()}
    for name, table in raw["divisions"].items():
        keys(table, name, ("meetings", "teams"))
        if table["meetings"] not in (1, 2):
            raise ValueError(f"{name}: meetings must be 1 or 2")
        for team in table["teams"]:
            if team in seen:
                raise ValueError(f"{team} is in {seen[team]} and {name}")
            if split_team(team)[0] not in clubs:
                raise ValueError(f"{name}: no club for team {team!r}")
            seen[team] = name
        divisions[name] = (table["meetings"], tuple(table["teams"]))
    venues = {}
    for name, table in raw.get("venues", {}).items():
        keys(table, f"venue {name}", ("max_matches",))
        if name not in {c.venue for c in clubs.values()}:
            raise ValueError(f"venue {name}: no club plays there")
        venues[name] = check_type(table["max_matches"], int, f"venue {name}")
    setup = Setup(
        raw["season"], start, end, raw.get("keep_free_from", end + timedelta(days=1)), closed,
        preferences, divisions, clubs, venues, [],
    )  # fmt: skip
    for club in clubs.values():
        numbers = {split_team(t)[1] for t in setup.club_teams(club.name)}
        for a in club.avoid:
            if a.teams and not a.teams <= numbers:
                raise ValueError(f"club {club.name}, avoid ({a.why}): unknown team number")
    setup.rules = [read_rule(table, setup) for table in raw.get("rules", [])]
    return setup


def bank_holidays(year):
    """England's bank holidays from September to mid-May, for the season starting in year."""
    y = year + 1
    a, b, c = y % 19, y // 100, y % 100  # Gregorian Easter (Meeus)
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = h + k - 7 * ((a + 11 * h + 22 * k) // 451) + 114
    easter = date(y, m // 31, m % 31 + 1)
    may = date(y, 5, 1)
    return {
        date(year, 12, 25): "Christmas Day", date(year, 12, 26): "Boxing Day", date(y, 1, 1): "New Year's Day",
        easter - timedelta(days=2): "Good Friday", easter + timedelta(days=1): "Easter Monday",
        may + timedelta(days=-may.weekday() % 7): "early May bank holiday",
    }  # fmt: skip


def suspicious(setup, known_teams=None):
    """Things that are allowed, but are often mistakes in an entry form or in reading one."""
    found = []
    home_nights = {c.night for c in setup.clubs.values()}
    if setup.start < date(setup.start.year, 9, 1) or setup.end > date(setup.start.year + 1, 5, 15):
        found.append("the season goes beyond 1 September to 15 May (rule B1)")
    for day, name in bank_holidays(setup.start.year).items():
        if day not in setup.closed and day.weekday() in home_nights and setup.start <= day <= setup.end:
            found.append(f"{name}, {day:%a %-d %b %Y}, is open for matches")
    for c in setup.clubs.values():
        for label, first in (("home", c.home_from), ("away", c.away_from)):
            if first and not timedelta(days=-60) <= first - setup.start <= timedelta(days=60):
                found.append(f"{c.name}: earliest {label} date {first} is far from the season's start; wrong year?")
        if c.home_from and c.home_from.weekday() != c.night:
            found.append(f"{c.name}: earliest home date {c.home_from:%a %-d %b %Y} is not a {WEEKDAYS[c.night]}")
        for a in c.avoid:
            if any(not setup.start <= d <= setup.end for d in a.days) and (
                a.single or not any(setup.start <= d <= setup.end for d in a.days)
            ):
                found.append(f"{c.name}: date to avoid outside the season ({a.why}); wrong year?")
            for d in sorted(a.days) if a.single else ():
                if d.weekday() not in home_nights:
                    found.append(f"{c.name}: {d:%a %-d %b %Y} ({a.why}) is on a day with no matches anyway")
                elif d.weekday() != c.night and a.side == "home":
                    found.append(f"{c.name}: {d:%a %-d %b %Y} ({a.why}) is not their home night")
        teams = setup.club_teams(c.name)
        if not teams:
            found.append(f"{c.name} has no teams")
        numbers = [split_team(t)[1] for t in teams]
        if numbers != list(range(1, len(numbers) + 1)):
            found.append(f"{c.name}'s teams are numbered {', '.join(map(str, numbers))}")
        order = list(setup.divisions)
        for a, b in zip(teams, teams[1:]):
            if order.index(setup.division_of(a)) > order.index(setup.division_of(b)):
                found.append(f"{b} is in a higher division than {a}")
    for (venue, night), n in Counter((c.venue, c.night) for c in setup.clubs.values()).items():
        if n > 1 and venue not in setup.venues:
            found.append(f"{n} clubs share {venue} on {WEEKDAYS[night]}s, but it has no combined limit")
    if known_teams:
        if new := [t for _, teams in setup.divisions.values() for t in teams if t not in known_teams]:
            found.append(f"not in the LMS file, so new teams or different names: {', '.join(new)}")
    return found


def home_range(setup, club):
    """Fewest and most home matches a club can have over the season, counting all its teams."""
    low = high = 0
    for meetings, teams in setup.divisions.values():
        own = sum(split_team(t)[0] == club for t in teams)
        inside = own * (own - 1) // 2  # Between two of its own teams, so at home whoever hosts
        each = len(teams) - 1
        low += own * each if meetings == 2 else max(own * (each // 2), inside)
        high += own * each if meetings == 2 else own * ((each + 1) // 2)
    return low, high


def home_slots(setup):
    """Per club: (fewest home matches, room for them, nights with any room)."""
    result = {}
    for c in setup.clubs.values():
        nights = [
            d for d in setup.nights(c.night)
            if d not in setup.closed and not (c.home_from and d < c.home_from)
            and not any(a.must and a.teams is None and a.side in (None, "home") and d in a.days for a in c.avoid)
        ]  # fmt: skip
        limits = [r for r in setup.rules if r.kind == "home limit" and r.must and r.club == c.name]
        room = sum(min([c.max_home] + [r.max for r in limits if not r.days or d in r.days]) for d in nights)
        result[c.name] = (home_range(setup, c.name)[0], room, len(nights))
    return result


def impossible(setup):
    """Requests that can't all be met, found by counting alone. An empty list is no guarantee."""
    found = []
    slots = home_slots(setup)
    for name, (matches, room, _) in slots.items():
        if matches > room:
            found.append(f"{name} has {matches} home matches but room for only {room}")
    for venue, most in setup.venues.items():
        users = [c for c in setup.clubs.values() if c.venue == venue]
        for night in {c.night for c in users}:
            here = [c for c in users if c.night == night]
            matches, nights = sum(slots[c.name][0] for c in here), max(slots[c.name][2] for c in here)
            if matches > nights * most:
                found.append(f"{venue} has {matches} matches but room for only {nights * most}")
    for r in setup.rules:
        if r.kind != "home only when" or not r.must:
            continue
        guest, host = setup.clubs[r.club], setup.clubs[r.other]
        low, most_nights = slots[r.club][0], min(home_range(setup, r.other)[1], slots[r.other][2])
        each = guest.max_home
        if guest.venue == host.venue and host.venue in setup.venues:
            each = min(each, setup.venues[host.venue] - 1)
        room = most_nights * each + len(r.days or ()) * guest.max_home
        if low > room:
            found.append(
                f"{r.club} has {low} home matches, only on nights when {r.other} is at home ({r.why}), "
                f"but there is room for only {room}: {r.other} is at home on at most {most_nights} nights, "
                f"with room for {each} {r.club} match{'es' * (each != 1)} on each"
            )
    for division, meetings, a, b in setup.pairings():
        ways = [setup.allowed_dates(a, b), setup.allowed_dates(b, a)]
        counts = [len(w) for w in ways]
        if (meetings == 2 and 0 in counts) or counts == [0, 0]:
            home, away = (a, b) if not counts[0] else (b, a)
            found.append(f"{home} v {away} ({division}) has no possible date")
    return found


def read_back(setup, known_teams=None):
    """The setup in plain words, for the user and the clubs to confirm."""

    def count(things, noun):
        return f"{len(things)} {noun}{'s' * (len(things) != 1)}"

    def days_text(days):
        days, parts = sorted(days), []
        while days:
            n = 1
            while n < len(days) and (days[n] - days[n - 1]).days == 1:
                n += 1
            first, last = days[0], days[n - 1]
            parts.append(f"{first:%a %-d %b %Y}" if n == 1 else f"{first:%-d %b %Y} to {last:%-d %b %Y}")
            days = days[n:]
        return ", ".join(parts)

    def rule_text(r):
        teams = f"teams {' and '.join(map(str, r.teams))}" if isinstance(r.teams, list) else {
            "neighbours": "neighbouring teams", "all": "all teams",
        }.get(r.teams)  # fmt: skip
        if r.kind == "apart":
            return f"{teams} not {WITHIN[r.within]}"
        if r.kind == "not home and away":
            return f"{teams} not at home and away on the same night"
        if r.kind == "home together only":
            return f"only {teams} may be at home on the same night"
        if r.kind == "home only when":
            return f"at home only when {r.other} is" + (f", except {days_text(r.days)}" if r.days else "")
        if r.kind == "home limit":
            return f"at most {r.max} at home " + (f"on {days_text(r.days)}" if r.days else "each night")
        return f"at most {r.max} teams out each night"

    lines = [f"Season {setup.season}: {setup.start:%a %-d %b %Y} to {setup.end:%a %-d %b %Y}"]
    if setup.keep_free_from <= setup.end:
        lines[0] += f", if possible finished before {setup.keep_free_from:%-d %b %Y}"
    for why in dict.fromkeys(setup.closed.values()):
        lines.append(f"No matches: {days_text(d for d, w in setup.closed.items() if w == why)} ({why})")
    lines.append(f"Preferences, highest first: {', '.join(setup.preferences)}")
    total = 0
    lines.append("\nDIVISIONS")
    for name, (meetings, teams) in setup.divisions.items():
        n = len(teams) * (len(teams) - 1) // 2 * meetings
        total += n
        how = "home and away" if meetings == 2 else "once"
        lines.append(f"- {name}: {len(teams)} teams playing {how}, {n} matches: {', '.join(teams)}")
    lines.append(f"Total: {total} matches")
    lines.append("\nCLUBS")
    slots = home_slots(setup)
    for c in sorted(setup.clubs.values(), key=lambda c: c.name):
        lines.append(
            f"- {c.name}: {count(setup.club_teams(c.name), 'team')}, {WEEKDAYS[c.night]}s at {c.venue}, "
            f"at most {c.max_home} at home each night ({slots[c.name][0]} home matches, room for {slots[c.name][1]})"
        )
        for label, first in (("home", c.home_from), ("away", c.away_from)):
            if first:
                lines.append(f"    {label} matches from {first:%a %-d %b %Y}")
        for a in c.avoid:
            who = f"team{'s' * (len(a.teams) > 1)} {', '.join(map(str, sorted(a.teams)))}" if a.teams else "all teams"
            side = f"{a.side} matches" if a.side else "home and away"
            must = "" if a.must else "if possible, "
            lines.append(f"    avoid {days_text(a.days)}: {must}{who}, {side} ({a.why})")
        for r in setup.rules:
            if r.club == c.name:
                lines.append(f"    {'must' if r.must else 'if possible'}: {rule_text(r)} ({r.why})")
    for venue, most in setup.venues.items():
        users = [c.name for c in setup.clubs.values() if c.venue == venue]
        lines.append(f"- {venue} ({', '.join(users)}): at most {most} matches each night in total")
    if fixed := [r for r in setup.rules if r.match]:
        lines.append("\nFIXED DATES")
        lines += [f"- {r.match[0]} v {r.match[1]}: {r.match[2]:%a %-d %b %Y} ({r.why})" for r in fixed]
    for title, found in (("IMPOSSIBLE", impossible(setup)), ("PLEASE CHECK", suspicious(setup, known_teams))):
        lines.append(f"\n{title}: {len(found) or 'nothing found'}")
        lines += [f"- {text}" for text in found]
    return "\n".join(lines)
