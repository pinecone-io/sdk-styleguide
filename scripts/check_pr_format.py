#!/usr/bin/env python3
"""Check a pull request's title and description against the house PR format.

The title must be a Conventional Commits title: ``type(scope)!: description``.
The description must have ``## Problem``, ``## Solution`` and ``## User impact``
sections, in that order, each non-empty, with a fenced code block under User
impact. Any other sections, such as notes for reviewers, may follow.

Problems print as ``::error::`` lines, which GitHub Actions shows as
annotations. Line numbers count from the top of the description.

    check_pr_format.py --event "$GITHUB_EVENT_PATH"
    check_pr_format.py --title "fix: keep the namespace" pr-body.md
    check_pr_format.py pr-body.md          # description only

Exits 1 when it finds a problem. Standard library only.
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
SECTION_PURPOSES = {
    "Problem": "who is affected and what goes wrong today",
    "Solution": "what this change does about it",
    "User impact": "what changes for users, shown in a fenced code block",
}
SECTIONS = tuple(SECTION_PURPOSES)
FORMAT_POINTER = (
    "Expected format: title 'type(scope)!: description'; description with "
    + ", ".join(f"'## {s}'" for s in SECTIONS)
    + " in that order ('## User impact' holds a fenced code block), then any other sections."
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


def check_body(body: str) -> list[str]:
    body = body.replace("\r\n", "\n").replace("\r", "\n")
    sections, others = split_sections(body)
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


def load(args: argparse.Namespace) -> tuple[str | None, str]:
    if args.event:
        event = json.loads(Path(args.event).read_text(encoding="utf-8"))
        pr = event["pull_request"]
        return pr.get("title") or "", pr.get("body") or ""
    if args.body is None:
        raise SystemExit("give a description file, or --event with a pull_request event payload")
    return args.title, Path(args.body).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("body", nargs="?", help="file holding the PR description")
    parser.add_argument("--title", help="the PR title; without it the title is not checked")
    parser.add_argument("--event", help="a GitHub pull_request event payload to read both from")
    args = parser.parse_args(argv)
    title, body = load(args)

    errors = check_body(body)
    if title is not None:
        errors = check_title(title) + errors
    if not errors:
        checked = "title and description match" if title is not None else "description matches"
        print(f"PR {checked} the expected format.")
        return 0
    for error in errors:
        print(f"::error::{error}")
    print(f"::error::{FORMAT_POINTER}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
