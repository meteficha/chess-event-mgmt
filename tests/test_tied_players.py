"""Builds the rule C4 table from small TSV files. All names are made up."""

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
import tied_players


class TiedToTest(unittest.TestCase):
    def test_counts_the_team_and_those_above(self):
        self.assertIsNone(tied_players.tied_to({}))
        self.assertIsNone(tied_players.tied_to({1: [1, 2]}))
        self.assertEqual(tied_players.tied_to({1: [1, 2, 3]}), 1)
        self.assertEqual(tied_players.tied_to({3: [5], 1: [1, 2]}), 3)
        self.assertEqual(tied_players.tied_to({1: [1], 2: [2, 3], 3: [4]}), 2)


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.fixtures, self.games = [], []

    def match(self, day, home, away, *boards, score="1-0", note="", event="Division 1"):
        """Each board is (number, home player, rating, result, away player)."""
        fid = len(self.fixtures)
        self.fixtures.append([event, fid, 1, day, "19:30", home, score, away, "", "", note])
        for board, player, rating, result, opponent in boards:
            code, other = (name if name != "Default" else "" for name in (player, opponent))
            self.games.append([event, fid, day, home, away, board, "B",
                               player, code, rating, "", result, opponent, other, "", ""])  # fmt: skip

    def build(self, club="castle"):
        for name, header, rows in (
            ("fixtures.tsv", lms.FIXTURE_COLUMNS, self.fixtures),
            ("games.tsv", lms.GAME_COLUMNS, self.games),
        ):
            with (self.dir / name).open("w", newline="") as f:
                csv.writer(f, delimiter="\t").writerows([header, *rows])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            tied_players.build(self.dir, club, date(2030, 12, 31))
        text = (self.dir / "tied-players-castle.txt").read_text()
        table = text.split("\n\n")[1].splitlines()[1:]
        return out.getvalue(), [line.split("\t") for line in table]

    def test_table(self):
        self.match("2030-09-02", "Castle 1", "Abbey 1",
                   (1, "Rook & Co", "1800", "1-0", "X"), (2, "Pawn", "1500", "0-1 def", "Y"), (3, "King", "1600", "1-0", "Z"))  # fmt: skip
        self.match("2030-09-10", "Castle 1", "Abbey 1",
                   (1, "Rook & Co", "1800", "1-0 def", "Default"), (2, "Default", "", "0-1 def", "Y"))  # fmt: skip
        # No matches in the week of 16 September, so the next week is number 3.
        self.match("2030-09-25", "Castle 1", "Abbey 1", (2, "Rook & Co", "1810", "0-1", "X"), (3, "King", "1600", "1-0", "Z"))
        self.match("2030-09-26", "Castle 2", "Abbey 2", (1, "Pawn", "1500", "0.5-0.5", "X"), (2, "Queen", "1900", "1-0", "Y"))
        self.match("2030-10-01", "Castle 2", "Abbey 2", (3, "Pawn", "1500", "1-0", "X"))
        out, rows = self.build()
        self.assertEqual(rows, [
            ["1", "Rook & Co", "1810", "1", "1,2,3", "X"],
            ["1", "King", "1600", "", "", ""],
            ["2", "Queen", "1900", "", "", "3"],
            ["2", "Pawn", "1500", "", "", "3"],
        ])  # fmt: skip
        self.assertNotIn("WARNING", out)
        html = (self.dir / "tied-players-castle.html").read_text()
        self.assertEqual(html.count("barred\""), 3)
        self.assertIn("Rook &amp; Co", html)

    def test_ignores_other_events(self):
        self.match("2030-08-26", "Castle 1", "Abbey 1", (1, "Rook", "1800", "1-0", "X"), event="Cup")
        self.match("2030-09-02", "Castle 1", "Abbey 1", (1, "Rook", "1800", "1-0", "X"))
        self.match("2030-09-09", "Castle 1", "Abbey 1", (1, "Rook", "1800", "1-0", "X"))
        self.match("2030-09-10", "Castle 2", "Abbey 2", (3, "Rook", "1800", "1-0", "X"))
        _, rows = self.build()
        self.assertEqual(rows, [["1", "Rook", "1800", "", "1,2", ""]])

    def test_warns_about_missing_results_only(self):
        self.match("2030-09-02", "Castle 1", "Abbey 1", score="")
        self.match("2030-09-03", "Castle 2", "Abbey 2", score="", note="Postponed")
        self.match("2031-01-06", "Castle 1", "Abbey 3", score="")
        out, _ = self.build()
        self.assertIn("WARNING: no result yet, so not counted: Castle 1 v Abbey 1 (2030-09-02).", out)

    def test_unknown_club_lists_choices(self):
        self.match("2030-09-02", "Castle 1", "Abbey 1")
        with self.assertRaisesRegex(ValueError, "Abbey, Castle"):
            self.build("Riverside")


if __name__ == "__main__":
    unittest.main()
