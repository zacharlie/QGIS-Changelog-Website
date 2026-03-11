"""Pure unit tests for the parse_developed_by function.

No database or Django stack required — run with:
    python -m unittest changes.tests.test_github_pull_request_developed_by_parser
"""

import unittest

from changes.utils.github_pull_request import parse_developed_by


class TestParseDevelopedBy(unittest.TestCase):
    def test_link_on_own_line(self):
        body = "This is a new feature\nDeveloped by [myself.inc](https://myself.me)"
        content, name, url = parse_developed_by(body)
        self.assertEqual("This is a new feature", content)
        self.assertEqual("myself.inc", name)
        self.assertEqual("https://myself.me", url)

    def test_markdown_bullet(self):
        body = (
            "This is a new feature\n"
            "* Developed by [myself.inc](https://myself.me)\n"
            "* Another item"
        )
        content, name, url = parse_developed_by(body)
        self.assertEqual("This is a new feature\n* Another item", content)
        self.assertEqual("myself.inc", name)
        self.assertEqual("https://myself.me", url)

    def test_no_match_without_link(self):
        """'Developed by' without a markdown link must not be extracted."""
        body = "This was developed by adding new rendering\nand optimizing the pipeline"
        content, name, url = parse_developed_by(body)
        self.assertEqual(body, content)
        self.assertEqual("", name)
        self.assertEqual("", url)

    def test_no_match_mid_sentence(self):
        """'developed by' in the middle of a sentence must not be extracted."""
        body = (
            "The feature was developed by the core team\nand will improve performance"
        )
        content, name, url = parse_developed_by(body)
        self.assertEqual(body, content)
        self.assertEqual("", name)
        self.assertEqual("", url)

    def test_no_developed_by(self):
        body = "This is a new feature\nIt will rock !"
        content, name, url = parse_developed_by(body)
        self.assertEqual(body, content)
        self.assertEqual("", name)
        self.assertEqual("", url)

    def test_this_is_developed_by_with_separator(self):
        body = (
            "This is a new feature.\n"
            "This is developed by : [MÉTRôpole dé @LYÖN](https://myself.me)"
        )
        content, name, url = parse_developed_by(body)
        self.assertEqual("This is a new feature.", content)
        self.assertEqual("MÉTRôpole dé @LYÖN", name)
        self.assertEqual("https://myself.me", url)

    def test_mixed_case_and_whitespace(self):
        body = (
            "This is a new feature\n   DEVELOPED BY  [myself.inc](https://myself.me)  "
        )
        content, name, url = parse_developed_by(body)
        self.assertEqual("This is a new feature", content)
        self.assertEqual("myself.inc", name)
        self.assertEqual("https://myself.me", url)

    def test_empty_link_text(self):
        """A link with no name text should still extract the URL."""
        body = "Feature here\nDeveloped by [](https://myself.me)"
        content, name, url = parse_developed_by(body)
        self.assertEqual("Feature here", content)
        self.assertEqual("", name)
        self.assertEqual("https://myself.me", url)

    def test_developer_label(self):
        """'Developer: [name](url)' label form should be extracted."""
        body = "This is a new feature\nDeveloper: [myself.inc](https://myself.me)"
        content, name, url = parse_developed_by(body)
        self.assertEqual("This is a new feature", content)
        self.assertEqual("myself.inc", name)
        self.assertEqual("https://myself.me", url)

    def test_developer_label_no_match_without_link(self):
        """'Developer:' without a markdown link must not be extracted."""
        body = "This is a new feature\nDeveloper: myself.inc"
        content, name, url = parse_developed_by(body)
        self.assertEqual(body, content)
        self.assertEqual("", name)
        self.assertEqual("", url)


if __name__ == "__main__":
    unittest.main()
