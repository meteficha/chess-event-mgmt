"""Checks results from small TSV files. All names are made up."""

import contextlib
import csv
import io
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import lms
import results_check


class ResultsCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.fixtures, self.games = [], []

    def match(self, day, home, away, score, *boards, status="LV", note="", event="Division 2"):
        """Each board is (home player, rating, result, away player, rating), from board 1 down."""
        fid = len(self.fixtures)
        self.fixtures.append([event, fid, 1, day, "19:30", home, score, away, "", status, note])
        for n, (player, rating, result, opponent, rating2) in enumerate(boards, 1):
            code, code2 = (name if name != "Default" else "" for name in (player, opponent))
            self.games.append([event, fid, day, home, away, n, "B", player, code, rating, "", result,
                               opponent, code2, rating2, ""])  # fmt: skip

    def check(self, today="2031-04-30", **options):
        """Run the check and return {section title: [lines]}."""
        for name, header, rows in (
            ("fixtures.tsv", lms.FIXTURE_COLUMNS, self.fixtures),
            ("games.tsv", lms.GAME_COLUMNS, self.games),
        ):
            with (self.dir / name).open("w", newline="") as f:
                csv.writer(f, delimiter="\t").writerows([header, *rows])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            results_check.build(self.dir, today=date.fromisoformat(today), **options)
        sections = {}
        for block in out.getvalue().split("\n\n")[1:]:
            title, *lines = block.strip().splitlines()
            sections[title.split(" (")[0].split(":")[0]] = lines
        return sections

    def board_order_match(self, score, offender_result="1-0"):
        """C is 151 points above B, and every other game is drawn."""
        draw = "0.5-0.5"
        self.match("2030-10-01", "Castle 1", "Abbey 1", score,
                   ("A", 1700, draw, "W", 1700), ("B", 1500, draw, "X", 1600),
                   ("C", 1651, offender_result, "Y", 1550), ("D", 1400, draw, "Z", 1500))  # fmt: skip

    def test_penalty_to_apply_or_already_applied(self):
        self.board_order_match("2.5-1.5")
        self.board_order_match("1-3")
        found = self.check()
        self.assertEqual(len(found["PENALTIES TO APPLY"]), 1)
        self.assertIn("change 2.5-1.5 to 1-3. Castle 1: C (1651) on board 3", found["PENALTIES TO APPLY"][0])
        self.assertIn("2.5-1.5 became 1-3", found["PENALTIES APPLIED"][0])

    def test_offender_who_lost_costs_half_a_point(self):
        self.board_order_match("1.5-2.5", "0-1")
        self.assertIn("change 1.5-2.5 to 1-3", self.check()["PENALTIES TO APPLY"][0])

    def test_150_points_is_allowed(self):
        self.board_order_match("2.5-1.5")
        self.games[2][9] = 1650
        self.assertEqual(self.check()["PENALTIES TO APPLY"], [])

    def test_board_won_by_default_is_left_to_a_person(self):
        self.board_order_match("2.5-1.5", "1-0 def")
        self.games[2][12:15] = ["Default", "", ""]
        self.games[3][12:15] = ["Default", "", ""]
        self.games[3][11] = "1-0 def"
        self.fixtures[0][6] = "3-1"
        found = self.check()
        self.assertEqual(found["PENALTIES TO APPLY"], [])
        self.assertIn("allowed if the opponents defaulted", found["CHECK BY HAND"][0])

    def defaults(self, score, *results):
        boards = [("Default" if "0-1 def" in r else f"H{n}", 1500, r, f"A{n}", 1500) for n, r in enumerate(results)]
        self.match("2030-10-01", "Castle 1", "Abbey 1", score, *boards)

    def test_only_defaults_above_a_filled_board_count(self):
        self.defaults("2-2", "1-0", "1-0", "0-1 def", "0-1 def")
        self.assertEqual(self.check()["PENALTIES TO APPLY"], [])
        self.defaults("3-1", "1-0", "0-1 def", "1-0", "1-0")
        self.assertIn("change 3-1 to 2.5-1.5. Castle 1 defaulted board 2", self.check()["PENALTIES TO APPLY"][0])

    def test_score_stays_above_zero(self):
        self.defaults("0-4", "0-1", "0-1 def", "0-1", "0-1")
        self.assertIn("no change to the score", self.check()["PENALTIES APPLIED"][0])

    def test_match_default(self):
        self.defaults("1-3", "1-0", "0-1 def", "0-1 def", "0-1 def")
        found = self.check()
        self.assertIn("Castle 1 named 1 of 4 players", found["CHECK BY HAND"][0])
        self.assertEqual(found["PENALTIES TO APPLY"], [])

    def test_named_players_who_lost_by_default_were_fielded(self):
        boards = [(f"H{n}", 1500, "0-1 def", f"A{n}", 1500) for n in range(3)]
        self.match("2030-10-01", "Castle 1", "Abbey 1", "0-4", *boards, ("Default", "", "0-1 def", "A3", 1500))
        found = self.check()
        self.assertFalse([line for line in found["CHECK BY HAND"] if "B8" in line])
        self.assertEqual(found["PENALTIES TO APPLY"], [])

    def test_unexplained_score(self):
        self.defaults("2-2", "1-0", "1-0", "1-0", "0-1")
        self.assertIn("shows 2-2, the boards give 3-1 and no breach", self.check()["CHECK BY HAND"][0])

    def test_tied_player_counts_earlier_matches_only(self):
        others = [(f"P{n}", 1500, "0-1", f"Q{n}", 1500) for n in range(3)]
        for day in ("2030-10-01", "2030-10-08", "2030-10-15"):
            self.match(day, "Castle 1", "Abbey 1", "1-3", ("Rook", 1500, "1-0", "Z", 1500), *others)
        self.match("2030-10-10", "Castle 2", "Abbey 2", "1-3", ("Rook", 1500, "1-0", "Y", 1500),
                   *[(f"S{n}", 1500, "0-1", f"T{n}", 1500) for n in range(3)])  # fmt: skip
        self.assertEqual(self.check()["PENALTIES TO APPLY"], [])
        self.match("2030-10-22", "Castle 2", "Abbey 2", "1-3", ("Rook", 1500, "1-0", "Y", 1500),
                   *[(f"S{n}", 1500, "0-1", f"T{n}", 1500) for n in range(3)])  # fmt: skip
        due = self.check()["PENALTIES TO APPLY"]
        self.assertEqual(len(due), 1)
        self.assertIn("2030-10-22 Division 2: Castle 2 v Abbey 2: change 1-3 to 0-4. Castle 2: Rook", due[0])
        self.assertIn("tied to team 1 (C4: team 1 on 2030-10-01, team 1 on 2030-10-08, team 1 on 2030-10-15)", due[0])

    def test_players(self):
        draws = [(f"P{n}", 1500, "0.5-0.5", f"Q{n}", 1500) for n in range(3)]
        self.match("2030-10-01", "Castle 1", "Abbey 1", "2-2", ("Rook", 1500, "0.5-0.5", "Q", 1500), *draws)
        self.match("2030-10-01", "Dale 1", "Elm 1", "2-2", ("Rook", 1600, "0.5-0.5", "R", ""),
                   *[(f"S{n}", 1500, "0.5-0.5", f"T{n}", 1500) for n in range(3)])  # fmt: skip
        found = self.check("2030-10-08")
        by_hand = "\n".join(found["CHECK BY HAND"])
        for text in ("Rook played twice in one evening", "Rook has played for Castle and Dale",
                     "from 1500 to 1600", "R (Elm 1) has no rating"):  # fmt: skip
            self.assertIn(text, by_hand)
        self.assertEqual(len(found["NEW TO THEIR CLUB"]), 16)
        self.assertEqual(self.check("2030-10-08", previous=self.dir)["NEW TO THEIR CLUB"], [])
        self.assertEqual(self.check("2030-11-08")["NEW TO THEIR CLUB"], [])

    def test_late_unlocked_and_postponed(self):
        games = [(f"P{n}", 1500, "0.5-0.5", f"Q{n}", 1500) for n in range(4)]
        self.match("2030-10-01", "Castle 1", "Abbey 1", "", status="OU")
        self.match("2030-10-05", "Castle 2", "Abbey 2", "", status="OU")
        self.match("2030-10-30", "Castle 3", "Abbey 3", "", status="OU")
        self.match("2030-09-01", "Castle 4", "Abbey 4", "", status="OU", note="Postponed")
        self.match("2030-10-01", "Castle 5", "Abbey 5", "2-2", *games, status="OU")
        self.match("2030-10-01", "Cup", "Other", "", event="Summer Cup")
        found = self.check("2030-10-07")
        self.assertEqual(len(found["RESULTS MISSING"]), 2)
        self.assertIn("6 days ago", found["RESULTS MISSING"][0])
        self.assertIn("still within 3 days", found["RESULTS MISSING"][1])
        self.assertIn("not verified", found["READY TO LOCK"][0])
        self.assertIn("36 days after", found["POSTPONED WITHOUT A NEW DATE"][0])


if __name__ == "__main__":
    unittest.main()
