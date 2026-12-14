#!/usr/bin/env python3
"""Lint files or event text with this repo's styles through one surface's ini."""

from __future__ import annotations

import argparse
import fnmatch
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEVELS = ("suggestion", "warning", "error")
ANNOTATION = {"suggestion": "notice", "warning": "warning", "error": "error"}
EVENT_FILES = {"pull-request": "pr-description.md", "issue": "issue.md", "release": "release-notes.md"}


def surfaces() -> list[str]:
    return sorted(p.stem for p in (ROOT / "vale").glob("*.ini"))


def build_config(tmp: Path, surface: str, local_styles: list[Path]) -> Path:
    """Lay out .vale/ in tmp with the shared styles and any local ones, and return the ini path."""
    styles = tmp / ".vale" / "styles"
    shutil.copytree(ROOT / "styles", styles)
    names = []
    for local in local_styles:
        if not local.is_dir():
            raise SystemExit(f"local style {local} is not a directory")
        if (styles / local.name).exists():
            raise SystemExit(f"local style {local.name} has the same name as a shared style")
        shutil.copytree(local, styles / local.name)
        names.append(local.name)
    text = (ROOT / "vale" / f"{surface}.ini").read_text()
    text = re.sub(r"^Packages\s*=.*\n", "", text, flags=re.M)
    if names:
        text = re.sub(r"^(BasedOnStyles\s*=.*)$", lambda m: f"{m.group(1)}, {', '.join(names)}", text, flags=re.M)
    config = tmp / ".vale" / f"{surface}.ini"
    config.write_text(text)
    if re.search(r"^Grammars\s*=", text, re.M):
        vale(config, "sync")
    return config


def event_text(event_path: Path, kind: str) -> str:
    """Return the text a surface lints from a GitHub event payload."""
    event = json.loads(event_path.read_text())
    if kind == "pull-request":
        text = (event.get("pull_request") or {}).get("body") or ""
    elif kind == "issue":
        issue = event.get("issue") or {}
        text = f"# {issue.get('title') or ''}\n\n{issue.get('body') or ''}"
    else:
        text = (event.get("release") or {}).get("body") or ""
    return text.replace("\r", "")


def expand(patterns: list[str]) -> list[str]:
    paths = []
    for pattern in filter(None, (p.strip() for p in patterns)):
        found = sorted(glob.glob(pattern, recursive=True)) if glob.has_magic(pattern) else [pattern]
        found = [p for p in found if os.path.exists(p)]
        if not found:
            raise SystemExit(f"{pattern!r} matched no files")
        paths += found
    return paths


def unlinted(paths: list[str], surface: str) -> list[str]:
    """Return the files no section of the surface's ini matches, which Vale would skip."""
    sections = re.findall(r"^\[(.+)\]\s*$", (ROOT / "vale" / f"{surface}.ini").read_text(), re.M)
    patterns = []
    for section in sections:
        m = re.fullmatch(r"(.*)\{(.*)\}(.*)", section)
        patterns += [m.group(1) + alt + m.group(3) for alt in m.group(2).split(",")] if m else [section]
    return [
        p for p in paths
        if os.path.isfile(p) and not any(fnmatch.fnmatch(p, g) or fnmatch.fnmatch(os.path.basename(p), g) for g in patterns)
    ]


def vale(config: Path, *args: str, cwd: "str | None" = None) -> str:
    proc = subprocess.run(["vale", "--config", str(config), *args], capture_output=True, text=True, cwd=cwd)
    if proc.returncode not in (0, 1):
        raise SystemExit(f"vale exited {proc.returncode}: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc.stdout


def escape(value: str, prop: bool = False) -> str:
    """Escape text for a workflow command, so untrusted text can't start a command of its own."""
    value = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return value.replace(":", "%3A").replace(",", "%2C") if prop else value


def report(results: dict, shown: dict, github: bool) -> list[str]:
    """Format Vale's JSON alerts, one line each; shown maps a linted path to the name to print."""
    lines = []
    for path, alerts in sorted(results.items()):
        name = shown.get(path, path)
        for a in alerts:
            if github:
                props = f"title={escape(a['Check'], True)}"
                if name == path:
                    props = f"file={escape(path, True)},line={a['Line']},col={a['Span'][0]},{props}"
                    message = a["Message"]
                else:
                    message = f"{name} line {a['Line']}: {a['Message']}"
                lines.append(f"::{ANNOTATION[a['Severity']]} {props}::{escape(message)}")
            else:
                lines.append(f"{name}:{a['Line']}:{a['Span'][0]}: {a['Severity']} {a['Check']} {a['Message']}")
    return lines


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--surface", required=True, choices=surfaces())
    parser.add_argument("--event", type=Path, help="GitHub event payload to read text from")
    parser.add_argument("--text-file", type=Path, help="a file holding the text to lint, in place of --event")
    parser.add_argument("--event-text", choices=sorted(EVENT_FILES), help="which kind of text to lint")
    parser.add_argument("--local-style", type=Path, action="append", default=[], help="a style folder to list last")
    parser.add_argument("--min-alert-level", choices=LEVELS, default="warning")
    parser.add_argument("--fail-level", choices=LEVELS, default="error")
    parser.add_argument("paths", nargs="*", help="files, folders or glob patterns such as 'src/**/*.py'")
    args = parser.parse_args(argv)
    if args.event and args.text_file:
        parser.error("give --event or --text-file, not both")
    text_source = args.event or args.text_file
    if bool(text_source) != bool(args.event_text):
        parser.error("--event-text goes with --event or --text-file")
    if not args.paths and not text_source:
        parser.error("give paths to lint, or --event-text with --event or --text-file")
    if LEVELS.index(args.fail_level) < LEVELS.index(args.min_alert_level):
        parser.error("--fail-level can't be below --min-alert-level")

    github = os.environ.get("GITHUB_ACTIONS") == "true"
    paths = expand(args.paths)
    skipped = unlinted(paths, args.surface)
    if skipped:
        parser.error(f"no section of vale/{args.surface}.ini matches {', '.join(skipped)}, so Vale would skip it")
    with tempfile.TemporaryDirectory() as tmp:
        config = build_config(Path(tmp), args.surface, [p.resolve() for p in args.local_style])
        level = f"--minAlertLevel={args.min_alert_level}"
        results = json.loads(vale(config, level, "--output=JSON", *paths) or "{}") if paths else {}
        shown = {}
        if text_source:
            # An absolute path in the temporary folder, so its results can't
            # share a key with a workspace file of the same name.
            text_path = Path(tmp) / "text" / EVENT_FILES[args.event_text]
            text_path.parent.mkdir()
            if args.event:
                text_path.write_text(event_text(args.event, args.event_text))
                label = f"the {args.event_text.replace('-', ' ')} text"
            else:
                text_path.write_text(args.text_file.read_text().replace("\r", ""))
                label = str(args.text_file)
            for key, alerts in json.loads(vale(config, level, "--output=JSON", str(text_path)) or "{}").items():
                results[key] = alerts
                shown[key] = label

    for line in report(results, shown, github):
        print(line)
    alerts = [a for found in results.values() for a in found]
    failing = [a for a in alerts if LEVELS.index(a["Severity"]) >= LEVELS.index(args.fail_level)]
    print(f"{len(alerts)} alerts, {len(failing)} at {args.fail_level} or above")
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())
