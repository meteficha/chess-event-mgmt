"""Makes weekly reports from small TSV files. All names are made up."""

import contextlib
import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import lms
import weekly_report


class WeeklyReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.fixtures, self.games = [], []

    def match(self, fid, day, home, away, score="2-2", status="LV", note="", first="0.5-0.5"):
        self.fixtures.append(["Division 2", fid, 1, day, "19:30", home, score, away, "", status, note])
        for n in range(1, 5) if score else ():
            names = f"{home} P{n} <x>", f"{away} P{n}"
            if n == 1 and first == "0-1 def":
                names = "Default", names[1]
            codes = ["" if name == "Default" else name for name in names]
            result = first if n == 1 else "0.5-0.5"
            self.games.append(["Division 2", fid, day, home, away, n, "B", names[0], codes[0], 1500, "", result,
                               names[1], codes[1], 1500, ""])  # fmt: skip

    def report(self, today):
        for name, header, rows in (
            ("fixtures.tsv", lms.FIXTURE_COLUMNS, self.fixtures),
            ("games.tsv", lms.GAME_COLUMNS, self.games),
        ):
            with (self.dir / name).open("w", newline="") as f:
                csv.writer(f, delimiter="\t").writerows([header, *rows])
        recipients = self.dir / "recipients.txt"
        recipients.write_text("ann@example.org\nbo@example.org\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            weekly_report.build(self.dir, today=date.fromisoformat(today), recipients=recipients)
        result = json.loads(out.getvalue())
        return result, Path(result["body"]).read_text()

    def test_week_is_the_latest_one_that_is_over(self):
        # Mondays: 2 and 9 September, then a gap, then 23 September.
        fixtures = [{"date": d} for d in ("2030-09-03", "2030-09-09", "2030-09-25")]
        for today, week in (("2030-09-06", 1), ("2030-09-12", 1), ("2030-09-13", 2), ("2030-09-16", 2),
                            ("2030-09-26", 2), ("2030-09-27", 3), ("2030-09-30", 3), ("2030-12-31", 3)):  # fmt: skip
            self.assertEqual(weekly_report.report_week(fixtures, date.fromisoformat(today))[0], week, today)
        with self.assertRaisesRegex(ValueError, "no week"):
            weekly_report.report_week(fixtures, date(2030, 9, 5))

    def test_subject(self):
        self.assertEqual(weekly_report.subject(7, 0), "Notts League Report: week 7")
        self.assertEqual(weekly_report.subject(7, 1), "(1 action needed) Notts League Report: week 7")
        self.assertEqual(weekly_report.subject(7, 3), "(3 actions needed) Notts League Report: week 7")

    def test_recipients_must_be_addresses(self):
        path = self.dir / "recipients.txt"
        for content in ("", "ann@example.org\nBo\n"):
            path.write_text(content)
            with self.assertRaisesRegex(ValueError, "one email address per line"):
                weekly_report.read_recipients(path)

    def test_nothing_to_do(self):
        self.match("11", "2030-09-03", "Castle 1", "Abbey 1")
        # Information only: postponed less than 14 days ago, and a future match.
        self.match("12", "2030-09-04", "Castle 2", "Abbey 2", "", "OU", "Postponed")
        self.match("13", "2030-09-10", "Castle 1", "Elm & Oak 1", "", "OU")
        result, body = self.report("2030-09-09")
        self.assertEqual(result["subject"], "Notts League Report: week 1")
        self.assertEqual(result["to"], ["ann@example.org", "bo@example.org"])
        self.assertIn("No actions needed", body)
        self.assertIn("written and sent by an AI agent", body.splitlines()[-1])
        self.assertIn("still within the 14 days: 1", body)
        self.assertIn("&lt;x&gt;", body)
        self.assertEqual([a["filename"] for a in result["attachments"]], ["tied-players.html"])
        tables = (Path(result["body"]).parent / "tied-players.html").read_text()
        for club in ("Abbey", "Castle", "Elm &amp; Oak"):
            self.assertIn(f"<h1>{club}: players tied to teams (rule C4)</h1>", tables)
        self.assertEqual(tables.count("<table>"), 3)

    def test_actions_and_evidence(self):
        self.match("21", "2030-09-03", "Castle 1", "Abbey 1", "1.5-2.5", first="0-1 def")  # Penalty
        self.match("22", "2030-09-03", "Castle 2", "Abbey 2", "", "OU")  # Missing
        self.match("23", "2030-09-03", "Castle 3", "Abbey 3", status="OU")  # To lock
        self.match("24", "2030-09-02", "Castle 4", "Abbey 4", "", "OU", "Postponed")  # Needs a date
        self.match("25", "2030-09-16", "Castle 5", "Abbey 5", "", "OU")  # Still within 3 days
        result, body = self.report("2030-09-18")
        self.assertEqual(result["subject"], "(4 actions needed) Notts League Report: week 1")
        for text in ("Penalties to apply (Records Secretary): 1", "Results missing (captains): 1",
                     "Results to lock (Records Secretary): 1", "need a date (League Secretary): 1",
                     "Results still within the 3 days: 1", "lms/fixture/21"):  # fmt: skip
            self.assertIn(text, body)
        first = result["attachments"][0]
        self.assertEqual(first["filename"], "evidence.html")
        _, digest, path = first["content"].split(":", 2)
        evidence = Path(path).read_bytes()
        self.assertEqual(digest, hashlib.sha256(evidence).hexdigest())
        self.assertIn(b"Castle 1 1.5-2.5 Abbey 1", evidence)
        self.assertNotIn(b"Castle 3", evidence)

    def test_new_lines_and_the_weeks_matches(self):
        self.match("31", "2030-09-03", "Castle 1", "Abbey 1", "", "OU")  # Missing
        self.match("33", "2030-09-10", "Castle 3", "Abbey 3")  # Next week
        _, first = self.report("2030-09-09")
        self.assertNotIn("NEW", first)
        self.assertIn("Matches this week: 1", first)

        self.match("32", "2030-09-04", "Castle 2", "Abbey 2", "", "OU", "Postponed")
        _, second = self.report("2030-09-10")
        lines = second.splitlines()
        self.assertIn("weren't in the report of 9 September", lines[0])
        missing = next(line for line in lines if "Castle 1 v Abbey 1: 7 days ago" in line)
        self.assertNotIn("NEW", missing)  # Only its count of days changed.
        postponed = next(line for line in lines if "Castle 2 v Abbey 2: Postponed" in line)
        self.assertTrue(postponed.startswith("<li><strong>NEW</strong> "))

        matches = lines[lines.index("<h2>Matches this week: 2</h2>") + 2:][:2]
        self.assertEqual(matches, [
            '<li>Tue 3 Sep, Division 2: <a href="https://lms.englishchess.org.uk/lms/fixture/31">'
            "Castle 1 v Abbey 1</a> (no result yet)</li>",
            '<li>Wed 4 Sep, Division 2: <a href="https://lms.englishchess.org.uk/lms/fixture/32">'
            "Castle 2 v Abbey 2</a> (postponed)</li>",
        ])  # fmt: skip


if __name__ == "__main__":
    unittest.main()
