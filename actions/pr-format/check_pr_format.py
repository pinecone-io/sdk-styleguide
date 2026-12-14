#!/usr/bin/env python3
"""Check a pull request's title and description against the house PR format.

The title must be a Conventional Commits title: ``type(scope)!: description``.
The description must have six level-2 sections, in this order, each non-empty:
``## Problem``, ``## Solution``, ``## User impact`` (holding a fenced code
block), ``## Concepts used``, ``## Notes for reviewers`` and
``## Testing / Evidence``. Other sections may follow. A heading at another
level, such as ``# Problem``, does not count.

With a server-internals pattern, a description that matches it fails too.
Pull requests opened by dependency bots are skipped. Drafts are checked.

PR template files can be checked against the same section rules, so a
template the check would reject fails before anyone fills it in.

Problems print as ``::error::`` lines, which GitHub Actions shows as
annotations. Line numbers count from the top of the description or template.

    check_pr_format.py --event "$GITHUB_EVENT_PATH" --templates "$TEMPLATES"
    check_pr_format.py --title "fix: keep the namespace" pr-body.md
    check_pr_format.py pr-body.md          # description only
    check_pr_format.py --templates .github/pull_request_template.md

Exits 1 when it finds a problem and 2 on a usage error. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TYPES = (
    "feat",
    "fix",
    "docs",
    "refactor",
    "test",
    "chore",
    "ci",
    "build",
    "perf",
    "style",
    "revert",
)
EXEMPT_AUTHORS = ("dependabot[bot]", "renovate[bot]", "github-actions[bot]")
SECTION_PURPOSES = {
    "Problem": "who is affected and what goes wrong today",
    "Solution": "what this change does about it",
    "User impact": "what changes for users, shown in a fenced code block",
    "Concepts used": "the concepts a reviewer new to this area needs to follow the change",
    "Notes for reviewers": "what to pay attention to",
    "Testing / Evidence": "tests added or changed, plus any one-off verification and its result",
}
SECTIONS = tuple(SECTION_PURPOSES)
FORMAT_POINTER = (
    "Expected format: title 'type(scope)!: description'; description with "
    + ", ".join(f"'## {s}'" for s in SECTIONS)
    + " in that order, each non-empty ('## User impact' holds a fenced code block),"
    " then any other sections."
)
SERVER_REF_ADVICE = (
    "describe server behavior as the SDK observes it (status, error message, response), "
    "without citing server source."
)

_TITLE_RE = re.compile(r"^(?P<type>[A-Za-z]+)(?:\((?P<scope>[^()]*)\))?(?P<bang>!)?:(?P<space> ?)(?P<desc>.*)$")
_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t#]*$")
_FENCE_RE = re.compile(r"^ {0,3}(?P<fence>`{3,}(?=[^`]*$)|~{3,})(?P<rest>.*)$")


class Section:
    def __init__(self, name: str, line: int) -> None:
        self.name = name
        self.line = line
        self.text: list[str] = []
        self.has_code = False


def check_title(title: str) -> list[str]:
    title = title.strip()
    match = _TITLE_RE.match(title)
    if match is None:
        return [
            f"Title {title!r} is not 'type(optional-scope)!: description'. "
            f"Start it with a type such as 'fix' or 'docs', a colon and a space."
        ]
    errors = []
    pr_type = match.group("type")
    if pr_type.lower() not in TYPES:
        errors.append(f"Title type {pr_type!r} is not one of: {', '.join(TYPES)}.")
    elif pr_type != pr_type.lower():
        errors.append(f"Title type {pr_type!r} must be lower case: {pr_type.lower()!r}.")
    if match.group("scope") is not None and not match.group("scope").strip():
        errors.append("Title scope is empty. Drop the parentheses or name a scope.")
    if not match.group("desc").strip():
        errors.append("Title has nothing after ': '. Say what the change does.")
    elif not match.group("space"):
        errors.append("Title needs a space after the colon.")
    return errors


def split_sections(body: str) -> tuple[list[Section], list[tuple[int, int, str]]]:
    """Return the level-2 sections outside code fences, and other-level headings.

    Each other-level heading is (line, level, text). Lines count from 1.
    """
    sections: list[Section] = []
    others: list[tuple[int, int, str]] = []
    fence = ""
    for number, line in enumerate(body.split("\n"), start=1):
        match = _FENCE_RE.match(line)
        if fence:
            if (
                match
                and match.group("fence")[0] == fence[0]
                and len(match.group("fence")) >= len(fence)
                and not match.group("rest").strip()
            ):
                fence = ""
            continue
        if match:
            fence = match.group("fence")
            if sections:
                sections[-1].has_code = True
            continue
        heading = _HEADING_RE.match(line)
        if heading and len(heading.group(1)) == 2:
            sections.append(Section(heading.group(2).strip(), number))
            continue
        if heading:
            others.append((number, len(heading.group(1)), heading.group(2).strip()))
        if sections:
            sections[-1].text.append(line)
    return sections, others


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def check_body(body: str) -> list[str]:
    sections, others = split_sections(normalize(body))
    found: dict[str, Section] = {}
    errors: list[str] = []
    for section in sections:
        key = section.name.lower()
        if key in found and key in (s.lower() for s in SECTIONS):
            errors.append(
                f"Line {section.line}: second '## {section.name}' heading; "
                f"the first is on line {found[key].line}. Merge them into one section."
            )
        found.setdefault(key, section)

    for name in SECTIONS:
        if name.lower() in found:
            continue
        wrong_level = [o for o in others if o[2].lower() == name.lower()]
        if wrong_level:
            line, level, text = wrong_level[0]
            errors.append(
                f"Line {line}: '{'#' * level} {text}' is a level-{level} heading. "
                f"Make it '## {name}'."
            )
        else:
            errors.append(f"Missing '## {name}' heading: {SECTION_PURPOSES[name]}.")

    present = [found[s.lower()] for s in SECTIONS if s.lower() in found]
    by_position = sorted(present, key=lambda s: s.line)
    if by_position != present:
        order = ", ".join(f"'## {s.name}' (line {s.line})" for s in by_position)
        errors.append(
            f"Sections are out of order: found {order}. "
            f"Put them in this order: {', '.join(SECTIONS)}."
        )

    for name in SECTIONS:
        section = found.get(name.lower())
        if section and not "".join(section.text).strip() and not section.has_code:
            errors.append(
                f"Line {section.line}: '## {section.name}' is empty. Add {SECTION_PURPOSES[name]}."
            )
    impact = found.get("user impact")
    if impact is not None and not impact.has_code:
        errors.append(
            f"Line {impact.line}: '## User impact' has no fenced code block. "
            "Show what a user sees before and after, between ``` lines."
        )
    return errors


def check_server_refs(body: str, pattern: re.Pattern[str] | None) -> list[str]:
    if pattern is None:
        return []
    refs = list(dict.fromkeys(m.group(0) for m in pattern.finditer(body) if m.group(0)))
    if not refs:
        return []
    cited = ", ".join(repr(r) for r in refs)
    return [f"Text references server internals ({cited}); {SERVER_REF_ADVICE}"]


def escape_data(text: str) -> str:
    """Escape a workflow-command message, so untrusted text can't start a new command."""
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def escape_property(text: str) -> str:
    return escape_data(text).replace(":", "%3A").replace(",", "%2C")


def annotate(message: str, file: str | None = None) -> str:
    where = f" file={escape_property(file)}" if file else ""
    return f"::error{where}::{escape_data(message)}"


def compile_pattern(text: str | None) -> re.Pattern[str] | None:
    if not text or not text.strip():
        return None
    try:
        return re.compile(text.strip(), re.IGNORECASE)
    except re.error as exc:
        raise ValueError(f"the server-internals pattern is not a valid regex: {exc}") from exc


def template_paths(text: str | None) -> list[str]:
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def check_templates(paths: list[str], pattern: re.Pattern[str] | None) -> list[str]:
    """Return annotation lines for every problem in the given template files."""
    lines = []
    for path in paths:
        file = Path(path)
        if not file.is_file():
            lines.append(
                annotate(f"PR template {path!r} not found. Check out the repository before this step.")
            )
            continue
        text = file.read_text(encoding="utf-8")
        errors = check_body(text) + check_server_refs(text, pattern)
        lines += [annotate(f"PR template {path}: {error}", path) for error in errors]
        if not errors:
            print(f"PR template {path} matches the expected format.")
    return lines


def load_pr(args: argparse.Namespace) -> tuple[str | None, str | None, str]:
    """Return (title, body, skip reason). A body of None means there is no PR to check."""
    if args.event:
        event = json.loads(Path(args.event).read_text(encoding="utf-8"))
        pr = event.get("pull_request")
        if not isinstance(pr, dict):
            return None, None, "the event is not a pull request"
        author = (pr.get("user") or {}).get("login") or ""
        if author in EXEMPT_AUTHORS:
            return None, None, f"author {author} is exempt"
        return pr.get("title") or "", pr.get("body") or "", ""
    if args.body is not None:
        return args.title, Path(args.body).read_text(encoding="utf-8"), ""
    return None, None, ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("body", nargs="?", help="file holding the PR description")
    parser.add_argument("--title", help="the PR title; without it the title is not checked")
    parser.add_argument("--event", help="a GitHub pull_request event payload to read both from")
    parser.add_argument("--templates", help="PR template files to check, one path per line")
    parser.add_argument(
        "--server-internals",
        help="regex, matched case-insensitively, for server-source references the text must not hold",
    )
    args = parser.parse_args(argv)
    if args.event and args.body is not None:
        parser.error("give a description file or --event, not both")
    try:
        pattern = compile_pattern(args.server_internals)
    except ValueError as exc:
        parser.error(str(exc))
    templates = template_paths(args.templates)
    title, body, skipped = load_pr(args)
    if body is None and not skipped and not templates:
        parser.error("give a description file, --event with a pull_request payload, or --templates")

    lines: list[str] = []
    if skipped:
        print(f"Skipping the PR title and description: {skipped}.")
    elif body is not None:
        errors = check_body(body) + check_server_refs(normalize(body), pattern)
        if title is not None:
            errors = check_title(title) + errors
        if errors:
            lines += [annotate(error) for error in errors]
        else:
            checked = "title and description match" if title is not None else "description matches"
            print(f"PR {checked} the expected format.")
    lines += check_templates(templates, pattern)

    if not lines:
        return 0
    for line in lines:
        print(line)
    print(annotate(FORMAT_POINTER))
    return 1


if __name__ == "__main__":
    sys.exit(main())
