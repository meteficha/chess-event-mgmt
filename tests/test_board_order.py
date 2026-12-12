"""Suggests board orders from small TSV files. All names are made up."""

import contextlib
import csv
import io
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import board_order
import lms


def player(name, rating, extra_whites=0):
    return {"key": name, "name": name, "rating": rating, "extra_whites": extra_whites}


def names(order):
    return "".join(p["name"] for p in order)


class SuggestTest(unittest.TestCase):
    def test_150_points_is_allowed_but_not_151(self):
        a, b, c = player("A", 1600), player("B", 1750), player("C", 1751)
        self.assertTrue(board_order.is_legal([a, b]))
        self.assertFalse(board_order.is_legal([a, c]))
        # Every higher board counts, not just the next one up.
        self.assertFalse(board_order.is_legal([a, player("D", 1700), c]))

    def test_colours_decide_the_order(self):
        # A has had too many Blacks and B too many Whites. The away team has White on board 1.
        pair = [player("A", 1600, -2), player("B", 1650, 2)]
        self.assertEqual(names(board_order.suggest(pair, 4, at_home=False)[0][1]), "AB")
        self.assertEqual(names(board_order.suggest(pair, 4, at_home=True)[0][1]), "BA")

    def test_rating_order_when_colours_are_even(self):
        squad = [player("C", 1500), player("A", 1600), player("B", 1550)]
        self.assertEqual(names(board_order.suggest(squad, 4, at_home=True)[0][1]), "ABC")

    def test_alternatives_are_legal_distinct_and_at_most_three(self):
        squad = [player(n, r, w) for n, r, w in
                 (("A", 1900, 1), ("B", 1700, -1), ("C", 1650, 2), ("D", 1600, 0), ("E", 1500, 1))]  # fmt: skip
        options = board_order.suggest(squad, 4, at_home=True)
        orders = [names(order) for _, order in options]
        self.assertEqual(len(set(orders)), 4)
        self.assertTrue(all(board_order.is_legal(order) for _, order in options))
        self.assertTrue(all(o.startswith("A") for o in orders))  # A is too strong for a lower board.
        self.assertEqual([o for o in orders if "E" in o and "D" not in o], [o for o in orders if "E" in o])
        self.assertTrue(any("E" in o for o in orders))

    def test_only_one_legal_order(self):
        self.assertEqual(len(board_order.suggest([player("A", 1900), player("B", 1500)], 4, True)), 1)


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        fixtures = [
            ["Division 2", 1, 1, "2030-09-02", "19:30", "Castle 1", "2-2", "Abbey 1", "", "", ""],
            ["Division 2", 2, 1, "2030-09-09", "19:30", "Castle 1", "2-2", "Abbey 1", "", "", ""],
            ["Division 2", 3, 1, "2030-09-16", "19:30", "Abbey 1", "2-2", "Castle 1", "", "", ""],
            ["Division 3", 4, 1, "2030-10-01", "19:30", "Castle 2", "", "Abbey 2", "", "", "Postponed"],
            ["Division 3", 5, 1, "2030-10-08", "19:30", "Abbey 2", "", "Castle 2", "", "", ""],
            ["Division 2", 6, 1, "2030-10-08", "19:30", "Castle 1", "", "Abbey 1", "", "", ""],
        ]
        games = []
        for fid, day, home, away in ((1, "2030-09-02", "Castle 1", "Abbey 1"), (2, "2030-09-09", "Castle 1", "Abbey 1")):
            games += [
                ["Division 2", fid, day, home, away, 1, "B", "Rook, Ann", "1A", 1800, "", "1-0", "Monk, Al", "9A", 1700, ""],
                ["Division 2", fid, day, home, away, 3, "B", "Pawn, Bo", "2B", 1600, "", "1-0", "Monk, Ed", "9B", 1700, ""],
                ["Division 2", fid, day, home, away, 4, "W", "Pawn, Cy", "3C", 1650, "", "1-0 def", "Default", "", "", ""],
            ]  # fmt: skip
        games.append(["Division 2", 3, "2030-09-16", "Abbey 1", "Castle 1", 2, "W",
                      "Monk, Al", "9A", 1700, "", "1-0", "Rook, Ann", "1A", 1800, ""])  # fmt: skip
        for name, header, rows in (
            ("fixtures.tsv", lms.FIXTURE_COLUMNS, fixtures),
            ("games.tsv", lms.GAME_COLUMNS, games),
        ):
            with (self.dir / name).open("w", newline="") as f:
                csv.writer(f, delimiter="\t").writerows([header, *rows])

    def build(self, team, *players):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            board_order.build(self.dir, team, players, today=date(2030, 9, 20))
        return out.getvalue()

    def test_whole_report(self):
        out = self.build("castle 2", "ann rook", "bo", "Pawn, Cy", "New Player=1620")
        self.assertIn("Abbey 2 v Castle 2, Division 3, 2030-10-08", out)  # Skips the postponed match.
        self.assertIn("Pawn, Bo\t1600\t2\t0\t0\t0\t-2", out)
        self.assertIn("Pawn, Cy\t1650\t0\t0\t0\t0\t+0", out)  # A default has no colour.
        self.assertIn("Rook, Ann is left out: tied to team 1 (rule C4).", out)
        self.assertIn("New Player has not played for Castle this season", out)
        preferred = out.split("Preferred\n")[1].split("\n\n")[0].splitlines()[1:]
        self.assertEqual([row.split("\t")[2] for row in preferred],
                         ["Pawn, Cy", "New Player", "Pawn, Bo", "(empty: default)"])  # fmt: skip
        self.assertIn("nobody can play in both (rule C2): Castle 1 v Abbey 1.", out)

    def test_says_who_would_become_tied(self):
        order = [player("A", 1600) | {"top": {1: [1], 2: [2]}, "tied": None}, player("B", 1500) | {"top": {}, "tied": None}]
        rows = list(board_order.describe(order, 4, True, 2))
        self.assertTrue(rows[0].endswith("becomes tied to team 2"))
        self.assertNotIn("tied", rows[1])

    def test_player_problems_are_reported_together(self):
        with self.assertRaises(ValueError) as e:
            self.build("Castle 2", "Pawn", "Nobody", "Al Monk", "Cy", "Cy Pawn")
        for text in ("'Pawn' matches several", "'Nobody' has no rating", "Monk, Al (Abbey)", "Pawn, Cy is listed twice"):
            self.assertIn(text, str(e.exception))


if __name__ == "__main__":
    unittest.main()
