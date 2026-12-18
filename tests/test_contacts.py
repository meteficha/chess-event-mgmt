"""Reads a club directory laid out like the handbook's. All names and details are made up."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import contacts

HANDBOOK = """
6. Club Directory

Monday · 7:30 pm · The Red Lion
1 High Street, Riverside, RS1 1AA · www.riverside-chess.example
Secretary: Alex Example · 01234 567890 · alex@example.com
 Team            Division       Captain               Phone                Email
 Riverside 1     1              Alex Example          01234 567890         alex@example.com
 Riverside 2     3              Sam Sample            TBC                  sam@example.com

Disabled access: Full. Ground ﬂoor.



Wednesday · 7:15 pm · Castle Hall
Castle Road, Castletown, CT2 2BB
Secretary: TBC ·
 Team                  Division         Captain                Phone          Email
 Castle 1              2                Jo Placeholder                        jo@example.com
Disabled access: None: ﬁrst ﬂoor room.
"""


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.contacts, self.clubs = contacts.parse(HANDBOOK, "handbook 2030-09-01")

    def test_clubs(self):
        self.assertEqual([c["club"] for c in self.clubs], ["Riverside", "Castle"])
        castle = self.clubs[1]
        self.assertEqual((castle["night"], castle["time"], castle["venue"]), ("Wednesday", "7:15 pm", "Castle Hall"))
        self.assertEqual(castle["access"], "None: first floor room.")

    def test_secretaries_and_captains(self):
        rows = [(c["team"], c["division"], c["role"], c["name"], c["phone"], c["email"]) for c in self.contacts]
        self.assertEqual(rows, [
            ("", "", "secretary", "Alex Example", "01234 567890", "alex@example.com"),
            ("Riverside 1", "1", "captain", "Alex Example", "01234 567890", "alex@example.com"),
            ("Riverside 2", "3", "captain", "Sam Sample", "TBC", "sam@example.com"),
            ("", "", "secretary", "TBC", "", ""),
            ("Castle 1", "2", "captain", "Jo Placeholder", "", "jo@example.com"),
        ])
        self.assertEqual({c["source"] for c in self.contacts}, {"handbook 2030-09-01"})

    def test_no_directory(self):
        with self.assertRaises(SystemExit):
            contacts.parse("Nothing here", "handbook")


class ChangesTest(unittest.TestCase):
    def test_replaces_or_adds(self):
        rows, _ = contacts.parse(HANDBOOK, "handbook")
        change = dict.fromkeys(contacts.CONTACT_COLUMNS, "")
        messages = contacts.apply_changes(rows, [
            change | {"club": "Castle", "role": "secretary", "name": "Kim New", "source": "email"},
            change | {"club": "Castle", "team": "Castle 1", "role": "captain", "name": "Lee New", "source": "email"},
            change | {"club": "Castle", "team": "Castle 2", "division": "5", "role": "captain", "name": "Max New"},
        ])
        self.assertEqual(messages, ["changed Castle secretary", "changed Castle 1 captain", "added Castle 2 captain"])
        castle1 = next(r for r in rows if r["team"] == "Castle 1")
        self.assertEqual((castle1["name"], castle1["division"], castle1["email"]), ("Lee New", "2", ""))
        self.assertEqual(next(r for r in rows if r["role"] == "secretary" and r["club"] == "Castle")["name"], "Kim New")

    def test_team_differences(self):
        rows, _ = contacts.parse(HANDBOOK, "handbook")
        fixtures = [{"event": "Division 1", "home": "Riverside 1", "away": "Castle 3"},
                    {"event": "Cup", "home": "Riverside 2", "away": "Village 1"}]
        self.assertEqual(contacts.team_differences(rows, fixtures), (["Castle 3"], ["Castle 1", "Riverside 2"]))


if __name__ == "__main__":
    unittest.main()
