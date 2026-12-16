#!/usr/bin/env python3
"""Tests for lint.py; the end-to-end cases need Vale on PATH."""

import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lint  # noqa: E402

FIXTURES = HERE.parents[1] / "fixtures"
WALL = (FIXTURES / "SDKPullRequest" / "bad-walls.md").read_text()
GOOD_PR = (FIXTURES / "SDKPullRequest" / "good.md").read_text()


def run(*argv: str, github: bool = False) -> "tuple[int, str]":
    out = io.StringIO()
    env = {"GITHUB_ACTIONS": "true" if github else "false"}
    with mock.patch.dict("os.environ", env), redirect_stdout(out), redirect_stderr(io.StringIO()):
        try:
            code = lint.main(list(argv))
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 2
    return code, out.getvalue()


class Case(unittest.TestCase):
    def event(self, payload: dict) -> Path:
        path = Path(self.tmp.name) / "event.json"
        path.write_text(json.dumps(payload))
        return path

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()


class Unit(Case):

    def test_event_text(self):
        pr = self.event({"pull_request": {"body": "One.\r\nTwo."}})
        self.assertEqual(lint.event_text(pr, "pull-request"), "One.\nTwo.")
        issue = self.event({"issue": {"title": "Query drops the namespace", "body": None}})
        self.assertEqual(lint.event_text(issue, "issue"), "# Query drops the namespace\n\n")
        self.assertEqual(lint.event_text(self.event({"release": {}}), "release"), "")

    def test_escape_stops_a_new_workflow_command(self):
        self.assertEqual(lint.escape("a\n::error::x"), "a%0A::error::x")
        self.assertEqual(lint.escape("a:b,c", prop=True), "a%3Ab%2Cc")

    def test_report(self):
        alert = {"Check": "SDKProse.Hype", "Line": 3, "Span": [5, 9], "Severity": "warning", "Message": "Cut it."}
        results = {"README.md": [alert], "pr-description.md": [alert]}
        shown = {"pr-description.md": "the pull request text"}
        self.assertEqual(
            lint.report(results, shown, github=True),
            [
                "::warning file=README.md,line=3,col=5,title=SDKProse.Hype::Cut it.",
                "::warning title=SDKProse.Hype::the pull request text line 3: Cut it.",
            ],
        )
        self.assertEqual(lint.report(results, {}, github=False)[0], "README.md:3:5: warning SDKProse.Hype Cut it.")

    def test_unlinted(self):
        self.assertEqual(lint.unlinted([str(HERE / "lint.py"), str(HERE / "action.yml")], "source"), [str(HERE / "action.yml")])

    def test_glob_that_matches_nothing_fails(self):
        with self.assertRaises(SystemExit):
            lint.expand(["no-such-dir/**/*.md"])


@unittest.skipUnless(shutil.which("vale"), "needs vale")
class EndToEnd(Case):
    def pr(self, body: str) -> Path:
        return self.event({"pull_request": {"body": body}})

    def test_pr_description_fails_on_errors_only(self):
        code, out = run("--surface", "pr-description", "--event", str(self.pr(WALL)), "--event-text", "pull-request")
        self.assertEqual(code, 1, out)
        self.assertIn("the pull request text:4:1: error SDKPullRequest.ParagraphSentences", out)
        code, out = run("--surface", "pr-description", "--event", str(self.pr(WALL)), "--event-text", "pull-request", github=True)
        self.assertIn("::error title=SDKPullRequest.ParagraphSentences::the pull request text line 4:", out)
        code, out = run("--surface", "pr-description", "--event", str(self.pr(GOOD_PR)), "--event-text", "pull-request")
        self.assertEqual(code, 0, out)

    def test_workspace_file_named_like_event_text_keeps_its_alerts(self):
        cwd = os.getcwd()
        os.chdir(self.tmp.name)
        try:
            Path("pr-description.md").write_text(WALL)
            code, out = run(
                "--surface", "pr-description", "--event", str(self.pr(GOOD_PR)), "--event-text", "pull-request",
                "pr-description.md",
            )
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 1, out)
        self.assertIn("pr-description.md:4:1: error SDKPullRequest.ParagraphSentences", out)
        self.assertNotIn("the pull request text", out)

    def test_text_file_with_any_extension(self):
        body = Path(self.tmp.name) / "body.txt"
        body.write_text(WALL)
        code, out = run("--surface", "pr-description", "--event-text", "pull-request", "--text-file", str(body))
        self.assertEqual(code, 1, out)
        self.assertIn(f"{body}:4:1: error SDKPullRequest.ParagraphSentences", out)
        body.write_text(GOOD_PR)
        self.assertEqual(run("--surface", "pr-description", "--event-text", "pull-request", "--text-file", str(body))[0], 0)

    def test_fail_level_warning(self):
        doc = Path(self.tmp.name) / "guide.md"
        doc.write_text("# Set up\n\nThis is a robust client.\n")
        self.assertEqual(run("--surface", "docs", str(doc))[0], 0)
        self.assertEqual(run("--surface", "docs", "--fail-level", "warning", str(doc))[0], 1)

    def test_local_style_is_listed_last(self):
        style = Path(self.tmp.name) / "LocalRules"
        style.mkdir()
        (style / "Word.yml").write_text("extends: existence\nmessage: local\nlevel: error\ntokens:\n  - zzlocalzz\n")
        doc = Path(self.tmp.name) / "guide.md"
        doc.write_text("# Set up\n\nCall zzlocalzz first.\n")
        code, out = run("--surface", "docs", "--local-style", str(style), str(doc))
        self.assertEqual(code, 1)
        self.assertIn("LocalRules.Word", out)

    def test_source_reads_docstrings(self):
        code, out = run("--surface", "source", "--fail-level", "warning", str(FIXTURES / "SDKSource" / "bad-usage.py"))
        self.assertEqual(code, 1)
        self.assertIn("SDKSource.DocUsage", out)


if __name__ == "__main__":
    unittest.main()
