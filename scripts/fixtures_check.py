"""Checks any fixture list against a season's setup. Used by scripts/fixtures.py.

This must stay independent of the solver: it never uses the solver's code or its scores, so
that a mistake there can't hide here. Keep it plain rather than fast.
"""

from collections import Counter, defaultdict, namedtuple
from datetime import timedelta
from itertools import combinations

from tied_players import split_team

Problem = namedtuple("Problem", "must label text")

# What the scorecard counts, best first. Each is one thing that clubs notice.
REQUESTS = "Club requests not met"
SCORECARD = (
    REQUESTS,
    "Three or more away matches in a row",
    "Three or more home matches in a row",
    "Weeks that make it 4 or more running",
    "Gaps under 5 days",
    "Gaps of 5 or 6 days",
    "Gaps over 5 weeks, not counting Christmas",
    "Return match within 6 weeks",
    "Neighbouring teams of a club on the same night",
    "Uneven by more than 2 around Christmas",
    "Matches in the weeks to keep free",
)


def day_text(day):
    return f"{day:%a %-d %b %Y}"


def week(day):
    return (day.toordinal() - 1) // 7  # Monday to Sunday


def missing_or_extra(setup, matches):
    """Every pair has to meet the right number of times, with fair hosting."""
    played = Counter((m.home, m.away) for m in matches)
    expected = set()
    for division, meetings, a, b in setup.pairings():
        expected |= {(a, b), (b, a)}
        ab, ba = played[a, b], played[b, a]
        if ab + ba != meetings:
            yield f"{a} and {b} meet {ab + ba} times, not {meetings}"
        elif meetings == 2 and ab != 1:
            yield f"{a if ab else b} hosts both matches against {b if ab else a}"
    for home, away in played:
        if (home, away) not in expected:
            yield f"{home} v {away}: they don't share a division"
    for m in matches:
        if (m.home, m.away) in expected and m.division != setup.division_of(m.home):
            yield f"{m.home} v {m.away} is listed under {m.division}"
    for _, teams in setup.divisions.values():
        for t in teams:
            home, away = sum(m.home == t for m in matches), sum(m.away == t for m in matches)
            if abs(home - away) > 1:
                yield f"{t} has {home} home and {away} away matches"


def breaks(rule, home, away):
    """Breaches of one rule. home and away map (club, day) to the teams playing."""
    c = rule.club
    nights = sorted({d for club, d in [*home, *away] if club == c})
    if rule.pairs:
        out = {(t, d): side for side, teams in (("home", home), ("away", away)) for d in nights for t in teams[c, d]}
        for a, b in rule.pairs:
            for d in nights:
                if (a, d) not in out:
                    continue
                if rule.kind == "apart":
                    near = {"night": (0,), "next night": (-1, 0, 1), "week": range(-6, 7)}[rule.within]
                    days = [d + timedelta(days=i) for i in near]
                    if rule.within == "week":
                        days = [x for x in days if week(x) == week(d)]
                    clash = [x for x in days if (b, x) in out]
                elif rule.kind == "not home and away":
                    clash = [d] if (b, d) in out and out[a, d] != out[b, d] else []
                else:  # home together only
                    clash = [d] if out[a, d] == "home" == out.get((b, d)) else []
                for x in clash:
                    yield (a, d), (b, x), f"{a} on {day_text(d)} and {b} on {day_text(x)}"
        return
    for d in nights:
        hosts, n = home[c, d], len(home[c, d]) + len(away[c, d])
        if rule.kind == "home only when" and hosts and not home[rule.other, d] and d not in (rule.days or ()):
            yield None, None, f"{' and '.join(hosts)} at home on {day_text(d)} without {rule.other}"
        if rule.kind == "home limit" and (not rule.days or d in rule.days) and len(hosts) > rule.max:
            yield None, None, f"{len(hosts)} {c} teams at home on {day_text(d)}, not {rule.max}"
        if rule.kind == "most out" and n > rule.max:
            yield None, None, f"{n} {c} teams out on {day_text(d)}, not {rule.max}"


def team_problems(setup, team, matches):
    """Problems in one team's sequence of matches. matches: (day, at home, opponent), by day."""
    club = split_team(team)[0]
    _, rivals = setup.divisions[setup.division_of(team)]
    mates = {t for t in rivals if split_team(t)[0] == club and t != team}
    opening = {opponent for _, _, opponent in matches[: len(mates)]}
    if mates - opening:
        yield Problem(True, "B4", f"{team} doesn't play {' or '.join(sorted(mates - opening))} first")

    run, weeks, last_met = 1, 1, {}
    for i, (day, at_home, opponent) in enumerate(matches):
        if i:
            before, was_home, _ = matches[i - 1]
            gap = (day - before).days
            if gap == 0:
                yield Problem(True, "clash", f"{team} plays twice on {day_text(day)}")
            elif gap == 1:
                yield Problem(True, "clash", f"{team} plays on consecutive nights, {day_text(before)} and the next")
            elif gap < 7:
                label = "Gaps under 5 days" if gap < 5 else "Gaps of 5 or 6 days"
                yield Problem(False, label, f"{team}, {day_text(before)} to {day_text(day)}")
            closed = sum(before < d < day for d in setup.closed)
            if gap - closed > 35:
                text = f"{team}, {day_text(before)} to {day_text(day)}"
                yield Problem(False, "Gaps over 5 weeks, not counting Christmas", text)
            run = run + 1 if at_home == was_home else 1
            if run == 3:
                label = f"Three or more {'home' if at_home else 'away'} matches in a row"
                end = i
                while end + 1 < len(matches) and matches[end + 1][1] == at_home:
                    end += 1
                text = f"{team}, {end - i + 3} from {day_text(matches[i - 2][0])} to {day_text(matches[end][0])}"
                yield Problem(False, label, text)
            if week(day) != week(before):
                weeks = weeks + 1 if week(day) == week(before) + 1 else 1
                if weeks >= 4:
                    yield Problem(False, "Weeks that make it 4 or more running", f"{team}, {day_text(day)}")
        if at_home and opponent in last_met and (day - last_met[opponent]).days < 42:  # Count it once
            yield Problem(False, "Return match within 6 weeks", f"{team} and {opponent}, {day_text(day)}")
        last_met[opponent] = day
        if day >= setup.keep_free_from:
            yield Problem(False, "Matches in the weeks to keep free", f"{team} on {day_text(day)}")
    early = sum(day < setup.christmas for day, _, _ in matches)
    if abs(len(matches) - 2 * early) > 2:
        text = f"{team}, {early} before and {len(matches) - early} after"
        yield Problem(False, "Uneven by more than 2 around Christmas", text)


def find_problems(setup, matches):
    """Every broken "must" and everything on the scorecard."""
    found = [Problem(True, "matches", text) for text in missing_or_extra(setup, matches)]
    known = [m for m in matches if setup.division_of(m.home) and setup.division_of(m.home) == setup.division_of(m.away)]
    home, away, per_team, at_venue = defaultdict(list), defaultdict(list), defaultdict(list), Counter()
    meeting = set()
    for m in known:
        hosts, guests = setup.club(m.home), setup.club(m.away)
        for reason in setup.date_problems(m.home, m.away, m.date):
            found.append(Problem(True, "date", f"{m.home} v {m.away} on {day_text(m.date)}: {reason}"))
        for team, club, at_home in ((m.home, hosts, True), (m.away, guests, False)):
            for a in club.avoid:
                if not a.must and a.applies(split_team(team)[1], at_home, m.date):
                    found.append(Problem(False, REQUESTS, f"{team} plays on {day_text(m.date)} ({a.why})"))
        home[hosts.name, m.date].append(m.home)
        away[guests.name, m.date].append(m.away)
        per_team[m.home].append((m.date, True, m.away))
        per_team[m.away].append((m.date, False, m.home))
        at_venue[hosts.venue, m.date] += 1
        meeting |= {((m.home, m.date), (m.away, m.date)), ((m.away, m.date), (m.home, m.date))}

    for (club, day), teams in sorted(home.items()):
        if len(teams) > setup.clubs[club].max_home:
            text = f"{len(teams)} {club} teams at home on {day_text(day)}, not {setup.clubs[club].max_home}"
            found.append(Problem(True, "venue", text))
    for (venue, day), n in sorted(at_venue.items()):
        if n > setup.venues.get(venue, n):
            text = f"{n} matches at {venue} on {day_text(day)}, not {setup.venues[venue]}"
            found.append(Problem(True, "venue", text))
    for rule in setup.rules:
        for one, other, text in breaks(rule, home, away):
            if one is None or (one, other) not in meeting:
                found.append(Problem(rule.must, "rule" if rule.must else REQUESTS, f"{text} ({rule.why})"))
    for club, day in sorted({*home, *away}):
        out = sorted(split_team(t)[1] for t in home[club, day] + away[club, day])
        for a, b in combinations(out, 2):
            one, other = (f"{club} {a}", day), (f"{club} {b}", day)
            if b == a + 1 and (one, other) not in meeting:
                text = f"{club} {a} and {b} on {day_text(day)}"
                found.append(Problem(False, "Neighbouring teams of a club on the same night", text))
    for team in sorted(per_team):
        found += team_problems(setup, team, sorted(per_team[team]))
    return found


def scorecard(problems):
    """(label, count) for everything that isn't a must, in order."""
    count = Counter(p.label for p in problems if not p.must)
    return [(label, count[label]) for label in SCORECARD]
