#!/usr/bin/env python3
"""Tests for check_pr_format.py. Run: python3 -I actions/pr-format/test_check_pr_format.py"""

import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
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

## Concepts used

A namespace partitions the records in an index.

## Notes for reviewers

Read `index.py` first.

## Testing / Evidence

Added `test_query_namespace`.

## Follow-ups

None.
"""

TEMPLATE = """## Problem

<!-- What is wrong or missing today. -->

## Solution

<!-- What this change does. -->

## User impact

```python

```

## Concepts used

<!-- What a reviewer needs to know. -->

## Notes for reviewers

<!-- What to look at. -->

## Testing / Evidence

<!-- What you ran. -->
"""

SERVER = re.compile(r"(?<![\w.-])svc-[a-z0-9]+(?:-[a-z0-9]+)*(?:/[\w./:-]*)?", re.IGNORECASE)


class TitleTest(unittest.TestCase):
    def test_accepts_conventional_titles(self):
        for title in ("fix: keep the namespace", "feat(query)!: drop top_k", "ci(pr): lint titles"):
            self.assertEqual(cpf.check_title(title), [], title)

    def test_accepts_every_shared_type(self):
        for pr_type in cpf.TYPES:
            self.assertEqual(cpf.check_title(f"{pr_type}: x"), [], pr_type)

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

    def test_requires_all_six_sections(self):
        errors = cpf.check_body("## Problem\n\nBroken.\n")
        self.assertEqual(
            [e.split(":")[0] for e in errors],
            [f"Missing '## {name}' heading" for name in cpf.SECTIONS[1:]],
        )

    def test_rejects_the_old_three_section_format(self):
        body = GOOD.split("## Concepts used")[0]
        self.assertIn("Missing '## Concepts used' heading", cpf.check_body(body)[0])

    def test_rejects_level_one_headings(self):
        body = GOOD.replace("## ", "# ")
        errors = cpf.check_body(body)
        self.assertEqual(len(errors), len(cpf.SECTIONS))
        self.assertIn("Line 1: '# Problem' is a level-1 heading. Make it '## Problem'.", errors)
        self.assertIn(
            "Line 23: '# Testing / Evidence' is a level-1 heading. Make it '## Testing / Evidence'.",
            errors,
        )

    def test_reports_wrong_heading_level_with_line(self):
        body = GOOD.replace("## Solution", "### Solution")
        self.assertIn("Line 5: '### Solution' is a level-3 heading. Make it '## Solution'.", cpf.check_body(body))

    def test_reports_order_with_lines(self):
        body = GOOD.replace("## Concepts used", "## X").replace("## Notes for reviewers", "## Concepts used")
        body = body.replace("## X", "## Notes for reviewers")
        [error] = cpf.check_body(body)
        self.assertIn("found '## Problem' (line 1), '## Solution' (line 5), '## User impact' (line 9), "
                      "'## Notes for reviewers' (line 15), '## Concepts used' (line 19)", error)

    def test_reports_empty_section_with_line(self):
        body = GOOD.replace("Added `test_query_namespace`.\n", "")
        self.assertEqual(cpf.check_body(body)[0].split(".")[0], "Line 23: '## Testing / Evidence' is empty")

    def test_requires_code_block_under_user_impact(self):
        body = GOOD.replace("```python\n", "").replace("```\n", "")
        self.assertEqual(
            cpf.check_body(body)[0].split(".")[0], "Line 9: '## User impact' has no fenced code block"
        )

    def test_code_block_in_another_section_does_not_count(self):
        body = GOOD.replace("```python\nindex.query(namespace=\"docs\")\n```", "None.")
        body = body.replace("Read `index.py` first.", "```\nx\n```")
        self.assertIn("no fenced code block", cpf.check_body(body)[0])

    def test_headings_inside_fences_are_ignored(self):
        body = GOOD.replace('index.query(namespace="docs")', "## Problem\n## Solution")
        self.assertEqual(cpf.check_body(body), [])

    def test_reports_duplicate_section(self):
        body = GOOD + "\n## Problem\n\nAgain.\n"
        self.assertIn("second '## Problem' heading; the first is on line 1", cpf.check_body(body)[0])

    def test_accepts_a_template_with_comment_placeholders(self):
        self.assertEqual(cpf.check_body(TEMPLATE), [])


class ServerRefsTest(unittest.TestCase):
    def test_off_without_a_pattern(self):
        self.assertEqual(cpf.check_server_refs("see svc-query/src/lib.rs", None), [])

    def test_cites_each_match_once(self):
        [error] = cpf.check_server_refs("svc-query/src/a.rs and SVC-Query/src/a.rs, svc-query/src/a.rs", SERVER)
        self.assertIn("references server internals ('svc-query/src/a.rs', 'SVC-Query/src/a.rs')", error)

    def test_passes_clean_text(self):
        self.assertEqual(cpf.check_server_refs(GOOD, SERVER), [])


class AnnotationTest(unittest.TestCase):
    def test_untrusted_text_cannot_start_a_new_command(self):
        line = cpf.annotate("Title 'x'\n::warning::injected 100%")
        self.assertEqual(line, "::error::Title 'x'%0A::warning::injected 100%25")
        self.assertEqual(len(line.splitlines()), 1)

    def test_file_property_is_escaped(self):
        self.assertEqual(cpf.annotate("m", "a,b:c.md"), "::error file=a%2Cb%3Ac.md::m")


class MainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = cpf.main(argv)
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue() + err.getvalue()

    def event(self, pull_request):
        path = self.dir / "event.json"
        payload = {"pull_request": pull_request} if pull_request is not None else {"ref": "refs/heads/main"}
        path.write_text(json.dumps(payload))
        return str(path)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text)
        return str(path)

    def test_reads_title_and_body_from_an_event_payload(self):
        event = self.event({"title": "Fix it", "body": None, "user": {"login": "someone"}, "draft": True})
        code, out = self.run_main(["--event", event])
        self.assertEqual(code, 1)
        self.assertIn("::error::Title 'Fix it'", out)
        self.assertIn("::error::Missing '## Problem'", out)
        self.assertIn("::error::Expected format", out)

    def test_passes_a_good_event(self):
        event = self.event({"title": "fix: x", "body": GOOD, "user": {"login": "someone"}})
        self.assertEqual(self.run_main(["--event", event]), (0, "PR title and description match the expected format.\n"))

    def test_skips_exempt_bots(self):
        for bot in cpf.EXEMPT_AUTHORS:
            event = self.event({"title": "Bump x", "body": "", "user": {"login": bot}})
            code, out = self.run_main(["--event", event])
            self.assertEqual(code, 0, bot)
            self.assertIn(f"author {bot} is exempt", out)

    def test_skips_a_non_pull_request_event(self):
        code, out = self.run_main(["--event", self.event(None)])
        self.assertEqual(code, 0)
        self.assertIn("not a pull request", out)

    def test_applies_the_server_internals_pattern(self):
        event = self.event({"title": "fix: x", "body": GOOD + "\nSee svc-query/src/a.rs here.\n", "user": {"login": "a"}})
        code, out = self.run_main(["--event", event, "--server-internals", SERVER.pattern])
        self.assertEqual(code, 1)
        self.assertIn("references server internals ('svc-query/src/a.rs')", out)
        self.assertEqual(self.run_main(["--event", event, "--server-internals", ""])[0], 0)

    def test_rejects_an_invalid_pattern(self):
        code, out = self.run_main(["--templates", "x.md", "--server-internals", "("])
        self.assertEqual(code, 2)
        self.assertIn("not a valid regex", out)

    def test_checks_templates_with_file_annotations(self):
        good = self.write("good.md", TEMPLATE)
        bad = self.write("bad.md", TEMPLATE.replace("## ", "# "))
        code, out = self.run_main(["--templates", f"\n  {good}\n{bad}\n"])
        self.assertEqual(code, 1)
        self.assertIn(f"PR template {good} matches the expected format.", out)
        self.assertIn(f"::error file={bad}::PR template {bad}: Line 1: '# Problem' is a level-1 heading.", out)
        self.assertNotIn(f"file={good}", out)

    def test_reports_a_missing_template(self):
        code, out = self.run_main(["--templates", str(self.dir / "nope.md")])
        self.assertEqual(code, 1)
        self.assertIn("not found. Check out the repository before this step.", out)

    def test_checks_templates_when_the_pr_is_skipped(self):
        event = self.event({"title": "Bump x", "body": "", "user": {"login": "dependabot[bot]"}})
        bad = self.write("bad.md", "## Problem\n")
        self.assertEqual(self.run_main(["--event", event, "--templates", bad])[0], 1)

    def test_passes_a_good_file(self):
        body = self.write("body.md", GOOD)
        self.assertEqual(self.run_main(["--title", "fix: x", body])[0], 0)
        code, out = self.run_main([body])
        self.assertEqual(code, 0)
        self.assertIn("description matches", out)

    def test_needs_something_to_check(self):
        self.assertEqual(self.run_main([])[0], 2)


if __name__ == "__main__":
    unittest.main()
