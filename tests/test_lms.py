"""Runs the whole download against a fake LMS. All names are made up."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import lms


def player(name, code, rating):
    return {"lms_id": 1, "name": name, "rating_code": code, "rating": rating, "secondary_rating": rating and rating + 5}


def fixture(fid, home, away, **changes):
    return {
        "fixture_id": fid, "round": 1, "date": "2030-01-07", "time": "19:30",
        "home_team": home, "away_team": away,
        "home_club_code": "1AAA", "away_club_code": "1BBB", "home_score": 0.0,
        "away_score": 0.0, "winner": "unknown", "board_count": 2, "games": [],
    } | changes  # fmt: skip


GAMES = [
    {"board": 1, "home_colour": "B", "result": "draw",
     "home_player": player("Rook, Ann", "111111A", 1800), "away_player": player("Pawn, Bo", "222222B", 1750)},
    {"board": 2, "home_colour": "W", "result": "home_default_win",
     "home_player": player("King, Cy", "333333C", None), "away_player": player("Default", None, None)},
]  # fmt: skip

RESPONSES = {
    "v2/org/680/seasons": {"seasons": [
        {"id": 2, "name": "Notts League 2030/1", "status": "active"},
        {"id": 3, "name": "Minor League 2030/31", "status": "active"},
        {"id": 1, "name": "Notts League 2029/30", "status": "old"},
    ]},
    "v2/season/1/events": {"events": [{"id": 10, "name": "Division 1", "type": "team_league"}]},
    "v2/season/2/events": {"events": [{"id": 10, "name": "Division 1", "type": "team_league"}]},
    "v2/event/10/results": {"fixtures": [
        fixture(100, "Alpha 1", "Beta 1", home_score=1.5, away_score=0.5, winner="home", games=GAMES),
        fixture(101, "Beta 1", "Alpha 1"),
    ]},
    "league/event": [{"title": "x", "header": ["Home Team", "Result", "Away Team", "Date", "Time", "Status"], "data": [
        ["Alpha 1 <", "1½ -  ½", "Beta 1", "Mon 7 Jan 30", "19:30", "LV"],
        ["Beta 1", "0 - 0", "Alpha 1", "Postponed", "19:30", "OU"],
    ]}],
    "league/table": [{"title": "x", "header": ["Team", "Play", "For"], "data": [
        ["Alpha 1", 1, "1½"], ["Beta 1", 1, " ½"],
    ]}],
}  # fmt: skip


class DownloadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.paths = []

        def request(path, token=None, body=None):
            self.paths.append(path)
            return RESPONSES[path]

        for name, value in {"OUT": self.out, "request": request, "read_token": lambda token_file=None: "t"}.items():
            patch = mock.patch.object(lms, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def download(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            lms.download(*args)

    def rows(self, path):
        return [line.split("\t") for line in (self.out / path).read_text().splitlines()[1:]]

    def test_active_season(self):
        self.download()
        self.assertEqual(self.rows("notts-league-2030-1/fixtures.tsv"), [
            ["Division 1", "100", "1", "2030-01-07", "19:30", "Alpha 1", "1.5-0.5", "Beta 1", "home", "LV", ""],
            ["Division 1", "101", "1", "2030-01-07", "19:30", "Beta 1", "", "Alpha 1", "", "OU", "Postponed"],
        ])  # fmt: skip
        self.assertEqual([r[5:] for r in self.rows("notts-league-2030-1/games.tsv")], [
            ["1", "B", "Rook, Ann", "111111A", "1800", "1805", "0.5-0.5", "Pawn, Bo", "222222B", "1750", "1755"],
            ["2", "W", "King, Cy", "333333C", "", "", "1-0 def", "Default", "", "", ""],
        ])  # fmt: skip
        self.assertEqual(self.rows("notts-league-2030-1/tables.tsv"), [
            ["Division 1", "1", "Alpha 1", "1", "1.5"],
            ["Division 1", "2", "Beta 1", "1", "0.5"],
        ])  # fmt: skip

    def test_old_season_never_uses_v1(self):
        # v1 finds events by name in active seasons, so it would return the wrong year.
        self.download("2029/30")
        self.assertFalse([p for p in self.paths if p.startswith("league/")])
        self.assertFalse((self.out / "notts-league-2029-30/tables.tsv").exists())

    def test_keeps_tables_that_cannot_be_downloaded_again(self):
        tables = self.out / "notts-league-2029-30/tables.tsv"
        tables.parent.mkdir()
        tables.write_text("final tables")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            lms.download("2029/30")
        self.assertEqual(tables.read_text(), "final tables")
        self.assertIn("tables.tsv: not updated", out.getvalue())

    def test_other_data_folder(self):
        other = self.out / "main-checkout-data" / "nca" / "lms"
        with contextlib.redirect_stdout(io.StringIO()):
            lms.download("2029/30", other)
        self.assertTrue((other / "notts-league-2029-30/fixtures.tsv").exists())
        self.assertFalse((self.out / "notts-league-2029-30").exists())

    def test_ambiguous_season_is_an_error(self):
        with self.assertRaisesRegex(lms.LmsError, "2 seasons match"):
            self.download("Notts")



class ReadTokenTest(unittest.TestCase):
    def test_reads_the_given_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            token_file = Path(tmp) / "lms-token"
            with self.assertRaisesRegex(lms.LmsError, "no LMS API key in .*lms-token"):
                lms.read_token(token_file)
            token_file.write_text("lmsk_example\n")
            self.assertEqual(lms.read_token(token_file), "lmsk_example")


if __name__ == "__main__":
    unittest.main()
