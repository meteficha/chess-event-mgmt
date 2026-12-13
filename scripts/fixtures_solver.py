"""Searches for a good fixture list. Used only by `scripts/fixtures.py solve`.

The method is simulated annealing: start from random dates, try small changes, and accept
worse ones less and less often as the time runs out. So there is no right moment to stop it:
it always uses the time it is given, and more time gives a better list. One search runs per
CPU core, each with its own random numbers, and the best result wins.

A broken "must" costs far more than anything else, but nothing here guarantees that all are
met: scripts/fixtures_check.py decides that, and shares no code with this file's scoring.
"""

import math
import os
import random
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date

from fixtures_setup import Match
from tied_players import split_team

MUST = 1000
CHANGE = 300  # Cost of moving a match that should keep its date: more than any preference
WEIGHTS = (60, 50, 40, 25, 15, 10, 6)  # By place in the order of preferences
HOT, WARM, COLD = 200, 60, 0.8  # Temperatures: start, start when keeping dates, end


class Search:
    def __init__(self, setup, keep=None, only=None, seed=0):
        self.setup, self.random = setup, random.Random(seed)
        self.origin = setup.start.toordinal() - setup.start.weekday()  # Day 0 is a Monday
        size = setup.end.toordinal() - self.origin + 8
        self.weight = dict(zip(setup.preferences, WEIGHTS))
        self.teams = [t for _, teams in setup.divisions.values() for t in teams]
        index = {t: i for i, t in enumerate(self.teams)}
        self.club_of = [split_team(t)[0] for t in self.teams]
        self.opens = [0] * size  # Days open for matches up to each day, to measure gaps
        for d in range(1, size):
            closed = date.fromordinal(self.origin + d) in setup.closed
            self.opens[d] = self.opens[d - 1] + (not closed)
        self.christmas = setup.christmas.toordinal() - self.origin

        self.mates = [set() for _ in self.teams]
        self.size = [0] * len(self.teams)
        self.single = [False] * len(self.teams)
        for meetings, teams in setup.divisions.values():
            for t in teams:
                i = index[t]
                self.size[i] = (len(teams) - 1) * meetings
                self.single[i] = meetings == 1
                self.mates[i] = {index[u] for u in teams if u != t and split_team(u)[0] == self.club_of[i]}

        self.home = {c: [[] for _ in range(size)] for c in setup.clubs}
        self.away = {c: [[] for _ in range(size)] for c in setup.clubs}
        self.build_pairs(index)
        self.build_nights()
        self.build_matches(index, keep, only)

    def build_pairs(self, index):
        """near[t]: (other team, kind, weight) for teams of a club that shouldn't clash."""
        total = defaultdict(float)
        for c in self.setup.clubs:
            own = self.setup.club_teams(c)
            for a, b in zip(own, own[1:]):
                if split_team(b)[1] == split_team(a)[1] + 1:
                    total[index[a], index[b], "night"] += 0.5 * self.weight["neighbours"]
        for r in self.setup.rules:
            for a, b in r.pairs:
                total[index[a], index[b], r.within or r.kind] += MUST if r.must else self.weight["requests"]
        self.near = [[] for _ in self.teams]
        for (a, b, kind), weight in total.items():
            self.near[a].append((b, kind, weight))
            self.near[b].append((a, kind, weight))

    def build_nights(self):
        """Costs of one night for a club or venue, as functions of the day, listed by club."""
        self.night_costs = {c: [] for c in self.setup.clubs}
        home, away = self.home, self.away

        def limit(clubs, most, weight, days=None, with_away=False):
            lists = [home[c] for c in clubs] + ([away[c] for c in clubs] if with_away else [])

            def cost(d):
                if days and d not in days:
                    return 0
                n = sum(len(x[d]) for x in lists) - most
                return n * weight if n > 0 else 0

            for c in clubs:
                self.night_costs[c].append(cost)

        def only_when(club, other, weight, days):
            def cost(d):
                return len(home[club][d]) * weight if home[club][d] and not home[other][d] and d not in days else 0

            self.night_costs[club].append(cost)
            self.night_costs[other].append(cost)

        for c in self.setup.clubs.values():
            limit([c.name], c.max_home, MUST)
        for venue, most in self.setup.venues.items():
            limit([c.name for c in self.setup.clubs.values() if c.venue == venue], most, MUST)
        for r in self.setup.rules:
            weight = MUST if r.must else self.weight["requests"]
            days = {d.toordinal() - self.origin for d in r.days or ()}
            if r.kind == "home limit":
                limit([r.club], r.max, weight, days)
            elif r.kind == "most out":
                limit([r.club], r.max, weight, with_away=True)
            elif r.kind == "home only when":
                only_when(r.club, r.other, weight, days)

    def options(self, home, away, kept):
        """Possible days for a match, with the costs that depend on nothing else."""
        costs = {}
        clubs = ((home, self.setup.club(home), True), (away, self.setup.club(away), False))
        for day in self.setup.allowed_dates(home, away):
            cost = 2.6 * self.weight["free weeks"] if day >= self.setup.keep_free_from else 0
            for team, club, at_home in clubs:
                soft = [a for a in club.avoid if not a.must and a.applies(split_team(team)[1], at_home, day)]
                cost += len(soft) * self.weight["requests"]
            if kept and kept != (home, day):
                cost += CHANGE + abs((day - kept[1]).days) / 7
            costs[day.toordinal() - self.origin] = cost
        return costs

    def build_matches(self, index, keep, only):
        """A match is [home, away, day]. costs[i][home] maps its possible days to fixed costs."""
        fixed = {r.match[:2] for r in self.setup.rules if r.match}
        old = defaultdict(list)
        for m in keep or ():
            old[frozenset((m.home, m.away))].append((m.home, m.date))
        self.matches, self.costs, self.movable, self.kept, self.other_leg = [], [], [], {}, {}
        for division, meetings, a, b in self.setup.pairings():
            legs = [(a, b), (b, a)] if meetings == 2 else [(a, b)]
            before = old[frozenset((a, b))]
            for leg, (home, away) in enumerate(legs):
                i = len(self.matches)
                kept = next((k for k in before if meetings == 1 or k[0] == home), None)
                ways = [(home, away)] if meetings == 2 else [(a, b), (b, a)]
                ways = [w for w in ways if w in fixed] or ways
                costs = {index[h]: self.options(h, v, kept) for h, v in ways}
                costs = {h: c for h, c in costs.items() if c}
                if only and division not in only:
                    if not kept:
                        raise ValueError(f"{home} v {away} isn't in the draft to keep, and {division} is frozen")
                    h, v = (kept[0], away if kept[0] == home else home)
                    day = kept[1].toordinal() - self.origin
                    if not 0 <= day < len(self.opens):
                        raise ValueError(f"{h} v {v}: {kept[1]} is outside the season")
                    costs = {index[h]: {day: 0}}
                elif not costs:
                    raise ValueError(f"{home} v {away} has no possible date")
                else:
                    self.movable.append(i)
                if kept and index[kept[0]] in costs:
                    h, day = index[kept[0]], kept[1].toordinal() - self.origin
                    day = min(costs[h], key=lambda d: abs(d - day))
                    self.kept[i] = (h, day)
                else:
                    h = self.random.choice(list(costs))
                    day = self.random.choice(list(costs[h]))
                self.matches.append([h, index[a] + index[b] - h, day])
                self.costs.append(costs)
                if leg:
                    self.other_leg |= {i: i - 1, i - 1: i}
        self.days = [{h: sorted(c) for h, c in costs.items()} for costs in self.costs]
        self.pair = {}
        for i, (h, a, _) in enumerate(self.matches):
            if self.single[h]:
                self.pair[h, a] = self.pair[a, h] = i
        self.played = [[] for _ in self.teams]
        for m in self.matches:
            self.put(m)

    def put(self, m):
        h, a, d = m
        self.played[h].append((d, 1, a))
        self.played[a].append((d, 0, h))
        self.home[self.club_of[h]][d].append(h)
        self.away[self.club_of[a]][d].append(a)

    def take(self, m):
        h, a, d = m
        self.played[h].remove((d, 1, a))
        self.played[a].remove((d, 0, h))
        self.home[self.club_of[h]][d].remove(h)
        self.away[self.club_of[a]][d].remove(a)

    def team_cost(self, t):
        """Cost of one team's sequence: rule B4, rest between matches, runs and spread."""
        matches = sorted(self.played[t])
        weight, opens = self.weight, self.opens
        spacing = weight["spacing"]
        cost = 0
        if self.mates[t]:
            first = {o for _, _, o in matches[: len(self.mates[t])]}
            cost += MUST * len(self.mates[t] - first)
        ideal = opens[-1] / len(matches)
        run = weeks = 0
        before, side, hosted, early = None, None, 0, 0
        last_met = {}
        for d, at_home, opponent in matches:
            hosted += at_home
            early += d < self.christmas
            if at_home == side:
                run += 1
                if run == 2:
                    cost += 2
                else:
                    cost += weight["home runs" if at_home else "away runs"] * (1.5 if run == 3 else 4)
            else:
                run, side = 1, at_home
            if before is None:
                weeks = 1
            else:
                gap = d - before
                if gap < 7:
                    cost += MUST if gap < 2 else spacing * (0.6 if gap < 5 else 0.15)
                step = d // 7 - before // 7
                if step:
                    weeks = weeks + 1 if step == 1 else 1
                    if weeks >= 4:
                        cost += spacing
                gap = opens[d] - opens[before]
                if gap > 28:
                    cost += spacing * 0.05 * (gap - 28)
                cost += spacing * 0.0003 * (gap - ideal) ** 2
            if opponent in last_met and d - last_met[opponent] < 42:
                cost += 0.2 * spacing
            last_met[opponent] = d
            before = d
        uneven = abs(len(matches) - 2 * early)
        if uneven > 2:
            cost += weight["christmas"] * (uneven - 2)
        if self.single[t] and abs(2 * hosted - len(matches)) > 1:
            cost += MUST * (abs(2 * hosted - len(matches)) - 1) / 4
        return cost

    def clashes(self, m):
        """Cost of one match against those of other teams of the same clubs."""
        h, a, d = m
        cost = 0
        for t, at_home, opponent in ((h, True, a), (a, False, h)):
            if not self.near[t]:
                continue
            club = self.club_of[t]
            home, away = self.home[club], self.away[club]
            for u, kind, weight in self.near[t]:
                if kind == "week":
                    monday = d - d % 7
                    days = [x for x in range(monday, monday + 7) if x != d or u != opponent]
                elif u == opponent:
                    days = (d - 1, d + 1) if kind == "next night" else ()
                else:
                    days = (d - 1, d, d + 1) if kind == "next night" else (d,)
                for x in days:
                    if x < 0:
                        continue
                    if kind == "not home and away":
                        cost += weight * (u in (away if at_home else home)[x])
                    elif kind == "home together only":
                        cost += weight * (at_home and u in home[x])
                    else:
                        cost += weight * (u in home[x] or u in away[x])
        return cost

    def total(self):
        cost = sum(map(self.team_cost, range(len(self.teams))))
        cost += sum(self.costs[i][h][d] for i, (h, _, d) in enumerate(self.matches))
        for f in {f for costs in self.night_costs.values() for f in costs}:
            cost += sum(map(f, range(len(self.opens))))
        return cost + sum(map(self.clashes, self.matches)) / 2  # Each clash is seen from both sides

    def propose(self):
        """A small random change: {match number: (home, day)}."""
        rnd = self.random
        i = rnd.choice(self.movable)
        h, a, day = self.matches[i]
        if i in self.kept and self.kept[i] != (h, day) and rnd.random() < 0.4:
            return {i: self.kept[i]}
        if i in self.other_leg and rnd.random() < 0.25:  # Swap the two legs
            j = self.other_leg[i]
            other = self.matches[j]
            return {i: (h, self.nearest(i, h, other[2])), j: (other[0], self.nearest(j, other[0], day))}
        if self.single[h] and rnd.random() < 0.3:  # Swap hosts
            changes = {i: a}
            if rnd.random() < 0.5:  # Three teams in a ring, so that all host as often as before
                ring = [
                    c for c, at_home, o in ((x[2], x[1], x[2]) for x in self.played[a])
                    if at_home and o != h and self.matches[self.pair[h, o]][0] == o
                ]  # fmt: skip
                if ring:
                    c = rnd.choice(ring)
                    changes |= {self.pair[a, c]: c, self.pair[c, h]: h}
            if any(host not in self.days[j] for j, host in changes.items()):
                return None
            return {j: (host, self.nearest(j, host, self.matches[j][2])) for j, host in changes.items()}
        days = self.days[i][h]
        if rnd.random() < 0.6:
            return {i: (h, rnd.choice(days))}
        return {i: (h, days[max(0, min(len(days) - 1, days.index(day) + rnd.choice((-2, -1, 1, 2))))])}

    def nearest(self, i, host, day):
        if self.random.random() < 0.3:
            return self.random.choice(self.days[i][host])
        return min(self.days[i][host], key=lambda d: abs(d - day))

    def run(self, seconds):
        if not self.movable:
            return self.total(), self.result()
        team_costs = [self.team_cost(t) for t in range(len(self.teams))]
        cost = self.total()
        best, best_matches = cost, [m[:] for m in self.matches]
        hot = WARM if self.kept else HOT
        started, tries, heat = time.monotonic(), 0, hot
        while True:
            if tries % 200 == 0:
                done = (time.monotonic() - started) / seconds
                if done >= 1:
                    break
                heat = hot * (COLD / hot) ** done
                if tries % 20000 == 0:
                    cost = self.total()  # Clear rounding errors
            tries += 1
            changes = self.propose()
            if not changes:
                continue
            changes = {i: new for i, new in changes.items() if new != (self.matches[i][0], self.matches[i][2])}
            if not changes:
                continue
            old = {i: self.matches[i][:] for i in changes}
            new = {i: [h, old[i][0] + old[i][1] - h, d] for i, (h, d) in changes.items()}
            both = [*old.values(), *new.values()]
            nights = {(f, m[2]) for m in both for t in m[:2] for f in self.night_costs[self.club_of[t]]}
            change = sum(self.costs[i][m[0]][m[2]] for i, m in new.items())
            change -= sum(self.costs[i][m[0]][m[2]] for i, m in old.items())
            change -= sum(f(d) for f, d in nights)
            for m in old.values():
                self.take(m)
                change -= self.clashes(m)
            for m in new.values():
                change += self.clashes(m)
                self.put(m)
            change += sum(f(d) for f, d in nights)
            after = {t: self.team_cost(t) for t in {t for m in old.values() for t in m[:2]}}
            change += sum(after.values()) - sum(team_costs[t] for t in after)
            if change <= 0 or self.random.random() < math.exp(-change / heat):
                cost += change
                for i, m in new.items():
                    self.matches[i] = m
                for t, c in after.items():
                    team_costs[t] = c
                if cost < best - 1e-6:
                    best, best_matches = cost, [m[:] for m in self.matches]
            else:
                for m in new.values():
                    self.take(m)
                for m in old.values():
                    self.put(m)
        self.matches = best_matches
        return best, self.result()

    def result(self):
        found = []
        for h, a, d in self.matches:
            home, away = self.teams[h], self.teams[a]
            found.append(Match(self.setup.division_of(home), home, away, date.fromordinal(self.origin + d)))
        return found


def search(job):
    setup, keep, only, seed, seconds = job
    return Search(setup, keep, only, seed).run(seconds)


def solve(setup, minutes, keep=None, only=None, searches=None):
    """The best list found by several searches at once."""
    n = searches or os.cpu_count() or 1
    jobs = [(setup, keep, only, seed, minutes * 60) for seed in range(n)]
    if n == 1:
        return search(jobs[0])[1]
    with ProcessPoolExecutor(n) as pool:
        return min(pool.map(search, jobs), key=lambda r: r[0])[1]
