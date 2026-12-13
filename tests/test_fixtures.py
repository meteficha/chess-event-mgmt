"""Builds and checks small fixture lists. All clubs are made up."""

import contextlib
import io
import itertools
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import fixtures
import fixtures_check
import fixtures_report
import fixtures_setup
import fixtures_solver
from fixtures_setup import Match

BASE = """
season = "2027-28"
start = 2027-09-13
end = 2028-05-15
keep_free_from = 2028-05-01
no_matches = [
  { from = 2027-12-20, to = 2028-01-03, why = "Christmas" },
  { dates = [2028-04-14, 2028-04-17, 2028-05-01], why = "bank holiday" },
]
[divisions."Division 1"]
meetings = 2
teams = ["Castle 1", "Castle 2", "Abbey 1", "Riverside 1"]
[divisions."Division 2"]
meetings = 1
teams = ["Castle 3", "Abbey 2", "Riverside 2", "Priory 1", "Priory 2"]
[clubs.Castle]
night = "Tuesday"
venue = "Old Library"
max_home = 2
[clubs.Abbey]
night = "Monday"
venue = "Abbey Hall"
max_home = 1
[clubs.Riverside]
night = "Tuesday"
venue = "Old Library"
max_home = 1
[clubs.Priory]
night = "Wednesday"
venue = "Priory Inn"
max_home = 2
[venues."Old Library"]
max_matches = 2
"""


def solve(setup, keep=None, only=None):
    """Run one search for a fixed number of steps, so that the result doesn't depend on the computer's speed."""
    with mock.patch.object(fixtures_solver, "time") as clock:
        clock.monotonic.side_effect = itertools.count()  # One "second" each time it's read: every 200 steps
        return fixtures_solver.solve(setup, 200 / 60, keep, only, searches=1)


def rule(kind, must=True, **keys):
    lines = [f"{k} = {v}" for k, v in keys.items()]
    return "\n[[rules]]\n" + "\n".join([f'kind = "{kind}"', f"must = {str(must).lower()}", 'why = "test"', *lines])


class FixturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        cls.setup_ = cls.load(BASE)
        cls.good = solve(cls.setup_)

    @classmethod
    def load(cls, text):
        path = cls.folder / "setup.toml"
        path.write_text(text)
        return fixtures_setup.load(path)

    def musts(self, matches, setup=None):
        return [p.text for p in fixtures_check.find_problems(setup or self.setup_, matches) if p.must]

    def move(self, home, away, day):
        return [m._replace(date=day) if (m.home, m.away) == (home, away) else m for m in self.good]

    def day_of(self, home, away):
        return next(m.date for m in self.good if (m.home, m.away) == (home, away))

    def assert_broken(self, matches, text, setup=None):
        self.assertIn(text, "\n".join(self.musts(matches, setup)))

    def test_solver_meets_every_must(self):
        self.assertEqual(self.musts(self.good), [])
        self.assertEqual(len(self.good), 12 + 10)

    def test_wrong_number_of_meetings(self):
        self.assert_broken(self.good[1:], "meet 1 times, not 2")
        swapped = [m._replace(home=m.away, away=m.home) if m[1:3] == ("Castle 1", "Abbey 1") else m for m in self.good]
        self.assert_broken(swapped, "Abbey 1 hosts both matches against Castle 1")
        stranger = Match("Division 1", "Castle 1", "Priory 1", date(2027, 10, 5))
        self.assert_broken([*self.good, stranger], "don't share a division")

    def test_unfair_hosting(self):
        matches = [m._replace(home="Abbey 2", away=m.home) if m.away == "Abbey 2" else m for m in self.good]
        self.assert_broken(matches, "Abbey 2 has 4 home and 0 away matches")

    def test_wrong_dates(self):
        for day, reason in (
            (date(2027, 10, 6), "home night is Tuesday"),
            (date(2027, 12, 21), "Christmas"),
            (date(2028, 5, 16), "outside the season"),
            (date(2028, 2, 1), "after 31 January (B4)"),
        ):
            self.assert_broken(self.move("Castle 1", "Castle 2", day), reason)

    def test_club_dates(self):
        extra = """home_from = 2027-10-05
away_from = 2027-09-27
avoid = [{ dates = [2027-11-16], teams = [2], side = "home", why = "entry form" }]
"""
        setup = self.load(BASE.replace("[clubs.Abbey]", extra + "[clubs.Abbey]"))
        problems = setup.date_problems
        self.assertEqual(problems("Castle 2", "Abbey 1", date(2027, 11, 16)), ["Castle 2 to avoid (entry form)"])
        self.assertEqual(problems("Castle 1", "Abbey 1", date(2027, 11, 16)), [])
        self.assertEqual(problems("Riverside 1", "Castle 2", date(2027, 11, 16)), [])
        self.assertEqual(problems("Castle 1", "Abbey 1", date(2027, 9, 28)), ["Castle home matches start 2027-10-05"])
        self.assertEqual(problems("Abbey 1", "Castle 1", date(2027, 9, 20)), ["Castle away matches start 2027-09-27"])

    def test_twice_or_on_consecutive_nights(self):
        day = self.day_of("Castle 1", "Abbey 1")
        self.assert_broken(self.move("Castle 1", "Riverside 1", day), "Castle 1 plays twice on")
        self.assert_broken(self.move("Abbey 1", "Riverside 1", day - timedelta(days=1)), "on consecutive nights")

    def test_same_club_meets_first(self):
        # Dates outside the season, so that no other match can be earlier or later.
        early = self.move("Castle 1", "Abbey 1", date(2027, 9, 7))
        self.assert_broken(early, "Castle 1 doesn't play Castle 2 first")
        later = [m for m in self.good if m[1:3] != ("Priory 1", "Priory 2") and m[1:3] != ("Priory 2", "Priory 1")]
        late = Match("Division 2", "Priory 1", "Priory 2", date(2028, 5, 17))
        self.assert_broken([*later, late], "Priory 1 doesn't play Priory 2 first")

    def test_club_and_venue_limits(self):
        day = self.day_of("Riverside 1", "Abbey 1")
        self.assert_broken(self.move("Riverside 1", "Castle 2", day), "2 Riverside teams at home")
        matches = self.good
        for home, away in (("Castle 1", "Riverside 1"), ("Castle 2", "Abbey 1"), ("Riverside 1", "Castle 1")):
            matches = [m._replace(date=day) if m[1:3] == (home, away) else m for m in matches]
        self.assert_broken(matches, "matches at Old Library")

    def test_rules(self):
        """Each kind: the rule, a match between the teams it concerns, and a breach."""
        day = date(2027, 11, 9)

        def two(a_home, a_away, b_home, b_away, b_day=day):
            return [Match("", a_home, a_away, day), Match("", b_home, b_away, b_day)]

        castle = {"club": '"Castle"'}
        cases = [
            ("apart", {**castle, "teams": "[1, 2]", "within": '"night"'},
             two("Castle 1", "Abbey 1", "Riverside 1", "Castle 2"), "Castle 1 on Tue 9 Nov 2027 and Castle 2"),
            ("apart", {**castle, "teams": '"neighbours"', "within": '"next night"'},
             two("Castle 1", "Abbey 1", "Abbey 1", "Castle 2", day - timedelta(days=1)), "Castle 2 on Mon 8 Nov 2027"),
            ("apart", {**castle, "teams": "[1, 2]", "within": '"week"'},
             two("Castle 1", "Abbey 1", "Abbey 1", "Castle 2", day + timedelta(days=5)), "Castle 2 on Sun 14 Nov 2027"),
            ("not home and away", {**castle, "teams": '"all"'},
             two("Castle 1", "Abbey 1", "Priory 1", "Castle 3"), "Castle 1 on Tue 9 Nov 2027 and Castle 3"),
            ("home together only", {**castle, "teams": "[1, 3]"},
             two("Castle 1", "Abbey 1", "Castle 2", "Riverside 1"), "Castle 1 on Tue 9 Nov 2027 and Castle 2"),
            ("home only when", {"club": '"Riverside"', "other": '"Castle"'},
             [Match("", "Riverside 1", "Abbey 1", day)], "Riverside 1 at home on Tue 9 Nov 2027 without Castle"),
            ("home limit", {**castle, "max": 1, "dates": "[2027-11-09]"},
             two("Castle 1", "Abbey 1", "Castle 2", "Riverside 1"), "2 Castle teams at home on Tue 9 Nov 2027, not 1"),
            ("most out", {**castle, "max": 2},
             [*two("Castle 1", "Abbey 1", "Priory 1", "Castle 3"), Match("", "Castle 2", "Riverside 1", day)],
             "3 Castle teams out on Tue 9 Nov 2027, not 2"),
        ]  # fmt: skip
        for kind, keys, matches, text in cases:
            with self.subTest(kind=kind, **keys):
                setup = self.load(BASE + rule(kind, **keys))
                self.assert_broken(matches, text, setup)
                found = fixtures_check.find_problems(self.load(BASE + rule(kind, False, **keys)), matches)
                self.assertTrue(any(text in p.text and p.label == fixtures_check.REQUESTS for p in found))
                # The solver has to agree that the rule matters, and satisfy it.
                self.assertEqual(self.musts(solve(setup), setup), [])
        together = [Match("", "Castle 1", "Castle 2", day)]
        setup = self.load(BASE + rule("apart", club='"Castle"', teams="[1, 2]", within='"week"'))
        self.assertNotIn("Castle 1 on", "\n".join(self.musts(together, setup)))

    def test_fixed_date(self):
        fixed = rule("fixed date", home='"Priory 1"', away='"Castle 3"', date="2027-11-10")
        setup = self.load(BASE + fixed)
        matches = solve(setup)
        self.assertEqual(self.musts(matches, setup), [])
        self.assertIn(Match("Division 2", "Priory 1", "Castle 3", date(2027, 11, 10)), matches)
        moved = [m._replace(date=date(2027, 11, 17)) if m[1:3] == ("Priory 1", "Castle 3") else m for m in matches]
        self.assert_broken(moved, "fixed for 2027-11-10", setup)

    def test_scorecard(self):
        days = [date(2027, 10, 5) + timedelta(days=7 * i) for i in range(4)]
        sequence = [(d, False, f"T{i}") for i, d in enumerate(days)] + [(date(2027, 12, 14), True, "T0")]
        labels = [p.label for p in fixtures_check.team_problems(self.setup_, "Riverside 1", sequence)]
        self.assertEqual(
            labels,
            [
                "Three or more away matches in a row",
                "Weeks that make it 4 or more running",
                "Gaps over 5 weeks, not counting Christmas",
                "Uneven by more than 2 around Christmas",
            ],
        )

    def test_keep_changes_nothing_without_a_reason(self):
        self.assertEqual(fixtures_report.changes(self.good, solve(self.setup_, self.good)), [])

    def test_keep_changes_little_and_only_where_allowed(self):
        day = self.day_of("Castle 1", "Abbey 1")
        avoid = f'avoid = [{{ dates = [{day}], why = "hall closed" }}]\n[clubs.Abbey]'
        setup = self.load(BASE.replace("[clubs.Abbey]", avoid))
        again = solve(setup, self.good, ["Division 1"])
        self.assertEqual([t for t in self.musts(again, setup) if "Castle 3" not in t], [])
        changes = fixtures_report.changes(self.good, again)
        self.assertLessEqual(len(changes), 4)
        self.assertEqual({c.division for c in changes}, {"Division 1"})

    def test_setup_mistakes(self):
        for old, new, error in (
            ("max_home = 1", "max_hom = 1", "missing max_home"),
            ('"Priory 2"]', '"Priory 2", "Castle 1"]', "Castle 1 is in Division 1 and Division 2"),
            ('"Priory 2"]', '"Prioy 2"]', "no club for team"),
        ):
            with self.assertRaisesRegex(ValueError, error):
                self.load(BASE.replace(old, new))
        with self.assertRaisesRegex(ValueError, "unknown kind"):
            self.load(BASE + rule("aparrt"))

    def test_impossible_shared_venue(self):
        # With fewer Castle teams, Riverside has more home matches than Castle has home nights.
        text = BASE + rule("home only when", club='"Riverside"', other='"Castle"')
        self.assertEqual(fixtures_setup.impossible(self.load(text)), [])
        more = '\n[divisions."Division 3"]\nmeetings = 2\nteams = ["Riverside 3", "Priory 3", "Abbey 3"]'
        text = text.replace('"Priory 2"]', f'"Priory 2"]{more}')
        text = text.replace('"Castle 2", ', "").replace('"Castle 3", ', '"Castle 2", ')
        self.assertIn("room for only", "\n".join(fixtures_setup.impossible(self.load(text))))

    def test_suspicious(self):
        extra = """home_from = 2026-09-14
avoid = [{ dates = [2027-12-04], why = "party" }, { dates = [2026-11-03], why = "fair" }]
[clubs.Abbey]"""
        text = "\n".join(fixtures_setup.suspicious(self.load(BASE.replace("[clubs.Abbey]", extra))))
        self.assertIn("earliest home date 2026-09-14 is far from the season's start", text)
        self.assertIn("Mon 14 Sep 2026 is not a Tuesday", text)
        self.assertIn("Sat 4 Dec 2027 (party) is on a day with no matches", text)
        self.assertIn("outside the season (fair)", text)
        self.assertEqual(fixtures_setup.suspicious(self.setup_), [])
        self.assertIn(date(2028, 4, 14), fixtures_setup.bank_holidays(2027))

    def test_commands(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (folder / "setup.toml").write_text(BASE)
        setup = str(folder / "setup.toml")
        fixtures.write_matches(folder / "draft-1.csv", self.good)
        self.assertEqual(sorted(fixtures.read_matches(folder / "draft-1.csv")), sorted(self.good))
        self.assertEqual(fixtures.next_draft(folder).name, "draft-2.csv")
        home, away = "Priory 1", next(m.away for m in self.good if m.home == "Priory 1")
        moved = self.move(home, away, self.day_of(home, away) + timedelta(days=7))
        fixtures.write_matches(folder / "draft-2.csv", moved)

        def call(**args):
            out = io.StringIO()
            defaults = {"setup": setup, "lms": None, "draft": str(folder / "draft-2.csv"), "full": False}
            with contextlib.redirect_stdout(out):
                fixtures.run(type("Args", (), defaults | args))
            return out.getvalue()

        self.assertIn("IMPOSSIBLE: nothing found", call(command="setup"))
        self.assertIn("SCORECARD", call(command="check", compare=str(folder / "draft-1.csv")))
        self.assertIn("Other dates, best first", call(command="move", home=home, away=away))
        call(command="report", previous=str(folder / "draft-1.csv"))
        page = (folder / "draft-2" / "fixtures.html").read_text()
        self.assertIn("Moved", page)
        self.assertEqual(page.count("<h3>Castle 1 (Division 1)</h3>"), 1)
        lms = (folder / "draft-2" / "lms" / "Division 2.csv").read_text().splitlines()
        self.assertEqual(lms[0], "Event Name,Home Team,Away Team,Date")
        self.assertEqual(len(lms), 11)


if __name__ == "__main__":
    unittest.main()
