"""Turns officer tables like the NCA website's into Markdown. All names are made up."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import officers

PAGE = r"""
<h3 class="table_title footable_title">Executive Committee</h3>
<script>var x = {"data_request_url":"https:\/\/example.org\/ajax?table_id=1&nonce=a"};</script>
<h3 class="table_title footable_title">League &amp; Cups</h3>
<script>var y = {"data_request_url":"https:\/\/example.org\/ajax?table_id=2&nonce=a"};</script>
<h3 class="widget-title">Latest News</h3>
"""


class OfficersTest(unittest.TestCase):
    def test_tables(self):
        self.assertEqual(officers.tables(PAGE), [
            ("Executive Committee", "https://example.org/ajax?table_id=1&nonce=a"),
            ("League & Cups", "https://example.org/ajax?table_id=2&nonce=a"),
        ])

    def test_titles_and_urls_must_pair_up(self):
        with self.assertRaises(SystemExit):
            officers.tables(PAGE.replace('"data_request_url"', '"other"', 1))

    def test_markdown(self):
        rows = [{"value": {"title": "Secretary", "name": "Alex Example", "tel": "", "mobile": "general email",
                           "email": '<a href="mailto:secretary@example.org" target="_blank">send email</a>'}},
                {"value": {"title": "Member", "name": "Sam <b>Sample</b> | Jr", "tel": "", "mobile": "", "email": ""}}]
        text = officers.markdown([("Executive Committee", rows)], "2030-01-02")
        self.assertIn("downloaded 2030-01-02.", text)
        self.assertIn("| Secretary | Alex Example |  | general email | secretary@example.org |", text)
        self.assertIn("| Member | Sam Sample \\| Jr |  |  |  |", text)


if __name__ == "__main__":
    unittest.main()
