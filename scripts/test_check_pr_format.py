#!/usr/bin/env python3
"""Tests for check_pr_format.py. Run: python3 -I scripts/test_check_pr_format.py"""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pr_format as cpf  # noqa: E402

GOOD = """## Problem

`query` drops the namespace.

## Solution

- Pass it through.

## User impact

```python
index.query(namespace="docs")
```

## Notes for reviewers

Read `index.py` first.
"""


class TitleTest(unittest.TestCase):
    def test_accepts_conventional_titles(self):
        for title in ("fix: keep the namespace", "feat(query)!: drop top_k", "ci(pr): lint titles"):
            self.assertEqual(cpf.check_title(title), [], title)

    def test_rejects_missing_type(self):
        [error] = cpf.check_title("Keep the namespace")
        self.assertIn("is not 'type(optional-scope)!: description'", error)

    def test_rejects_unknown_and_upper_case_types(self):
        self.assertIn("is not one of", cpf.check_title("feature: x")[0])
        self.assertIn("must be lower case: 'fix'", cpf.check_title("Fix: x")[0])

    def test_rejects_empty_scope_and_description(self):
        self.assertIn("scope is empty", cpf.check_title("fix(): x")[0])
        self.assertIn("nothing after", cpf.check_title("fix: ")[0])
        self.assertIn("space after the colon", cpf.check_title("fix:x")[0])


class BodyTest(unittest.TestCase):
    def test_accepts_the_house_format(self):
        self.assertEqual(cpf.check_body(GOOD), [])

    def test_accepts_crlf(self):
        self.assertEqual(cpf.check_body(GOOD.replace("\n", "\r\n")), [])

    def test_reports_missing_sections(self):
        errors = cpf.check_body("## Problem\n\nBroken.\n")
        self.assertIn("Missing '## Solution' heading", errors[0])
        self.assertIn("Missing '## User impact' heading", errors[1])

    def test_reports_wrong_heading_level_with_line(self):
        body = GOOD.replace("## Solution", "### Solution")
        self.assertIn("Line 5: '### Solution' is a level-3 heading. Make it '## Solution'.", cpf.check_body(body))

    def test_reports_order_with_lines(self):
        body = "## Solution\n\nx\n\n## Problem\n\ny\n\n## User impact\n\n```\nz\n```\n"
        [error] = cpf.check_body(body)
        self.assertIn("found '## Solution' (line 1), '## Problem' (line 5)", error)
        self.assertNotIn("out of order", " ".join(cpf.check_body(GOOD)))

    def test_reports_empty_section_with_line(self):
        body = GOOD.replace("- Pass it through.\n", "")
        self.assertIn("Line 5: '## Solution' is empty.", cpf.check_body(body)[0])

    def test_requires_code_block_under_user_impact(self):
        body = GOOD.replace("```python\n", "").replace("```\n", "")
        self.assertEqual(
            cpf.check_body(body)[0].split(".")[0], "Line 9: '## User impact' has no fenced code block"
        )

    def test_code_block_in_another_section_does_not_count(self):
        body = "## Problem\n\n```\nx\n```\n\n## Solution\n\ny\n\n## User impact\n\nNone.\n"
        self.assertIn("no fenced code block", cpf.check_body(body)[0])

    def test_headings_inside_fences_are_ignored(self):
        body = GOOD.replace('index.query(namespace="docs")', "## Problem\n## Solution")
        self.assertEqual(cpf.check_body(body), [])

    def test_reports_duplicate_section(self):
        body = GOOD + "\n## Problem\n\nAgain.\n"
        self.assertIn("second '## Problem' heading; the first is on line 1", cpf.check_body(body)[0])


class MainTest(unittest.TestCase):
    def run_main(self, argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cpf.main(argv)
        return code, out.getvalue()

    def test_reads_title_and_body_from_an_event_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event.json"
            event.write_text(json.dumps({"pull_request": {"title": "Fix it", "body": None}}))
            code, out = self.run_main(["--event", str(event)])
        self.assertEqual(code, 1)
        self.assertIn("::error::Title 'Fix it'", out)
        self.assertIn("::error::Missing '## Problem'", out)
        self.assertIn("::error::Expected format", out)

    def test_passes_a_good_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            body = Path(tmp) / "body.md"
            body.write_text(GOOD)
            self.assertEqual(self.run_main(["--title", "fix: x", str(body)])[0], 0)
            code, out = self.run_main([str(body)])
        self.assertEqual(code, 0)
        self.assertIn("description matches", out)


if __name__ == "__main__":
    unittest.main()
