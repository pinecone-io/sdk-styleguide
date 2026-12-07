#!/usr/bin/env python3
"""Run Vale on every fixture through the ini a consuming repo would copy.

For each style, fixtures/<Style>/good*.md must raise no alert at any level, and
each fixtures/<Style>/bad*.md must raise exactly the rules its expect comment
names:

    <!-- expect: SDKProse.EmDash SDKProse.Hype -->

Every rule in styles/<Style>/ must be expected by at least one bad fixture in
fixtures/<Style>/.

Each run happens in a fresh temporary directory laid out like an adopting repo
(.vale/<surface>.ini and .vale/styles/), so this also proves the ini files work
as shipped. Standard library only.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES = ROOT / "styles"
FIXTURES = ROOT / "fixtures"

# Style -> the ini in vale/ that a repo copies for that surface. SDKProse is the
# base of every surface, so its fixtures run with SDKProse alone.
SURFACE_INI = {
    "SDKProse": None,
    "SDKPullRequest": "pr-description.ini",
    "SDKIssue": "issue.ini",
    "SDKReleaseNotes": "release-notes.ini",
    "SDKDocs": "docs.ini",
}
BASE_ONLY_INI = "StylesPath = styles\nMinAlertLevel = suggestion\n\n[*.md]\nBasedOnStyles = SDKProse\n"
EXPECT = re.compile(r"<!--\s*expect:\s*(.*?)\s*-->", re.S)


def consumer(tmp: Path, style: str) -> Path:
    """Lay out a clean consumer repo in tmp and return its config path."""
    vale_dir = tmp / ".vale"
    vale_dir.mkdir()
    shutil.copytree(STYLES, vale_dir / "styles")
    ini = SURFACE_INI[style]
    if ini is None:
        config = vale_dir / "base.ini"
        config.write_text(BASE_ONLY_INI)
    else:
        config = vale_dir / ini
        shutil.copy(ROOT / "vale" / ini, config)
    return config


def fired(config: Path, fixture: Path) -> list[str]:
    proc = subprocess.run(
        ["vale", "--config", str(config), "--output=JSON", str(fixture)],
        capture_output=True,
        text=True,
    )
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"vale exited {proc.returncode}: {proc.stderr.strip() or proc.stdout.strip()}")
    try:
        result = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"vale printed something other than JSON: {proc.stdout[:400]}") from exc
    return [f"{a['Line']}:{a['Check']}" for alerts in result.values() for a in alerts]


def main() -> int:
    failures: list[str] = []
    checked = 0
    for style_dir in sorted(p for p in STYLES.iterdir() if p.is_dir()):
        style = style_dir.name
        if style not in SURFACE_INI:
            failures.append(f"{style}: no surface ini mapped in scripts/check_fixtures.py")
            continue
        rules = {f"{style}.{p.stem}" for p in style_dir.glob("*.yml")}
        fixture_dir = FIXTURES / style
        goods = sorted(fixture_dir.glob("good*.md"))
        bads = sorted(fixture_dir.glob("bad*.md"))
        if not goods or not bads:
            failures.append(f"{style}: needs at least one good*.md and one bad*.md in fixtures/{style}/")
        covered: set[str] = set()
        with tempfile.TemporaryDirectory() as tmp:
            config = consumer(Path(tmp), style)
            for fixture in goods + bads:
                checked += 1
                name = fixture.relative_to(ROOT)
                try:
                    alerts = fired(config, fixture)
                except RuntimeError as exc:
                    failures.append(f"{name}: {exc}")
                    continue
                got = {a.split(":", 1)[1] for a in alerts}
                if fixture in goods:
                    if alerts:
                        failures.append(f"{name}: expected no alerts, got {', '.join(sorted(alerts))}")
                    continue
                m = EXPECT.search(fixture.read_text())
                if not m:
                    failures.append(f"{name}: missing <!-- expect: ... --> comment")
                    continue
                want = set(m.group(1).split())
                covered |= want
                if got != want:
                    detail = []
                    if want - got:
                        detail.append(f"did not fire: {' '.join(sorted(want - got))}")
                    if got - want:
                        detail.append(f"fired unexpectedly: {' '.join(sorted(got - want))}")
                    failures.append(f"{name}: {'; '.join(detail)}")
        uncovered = rules - covered
        if uncovered:
            failures.append(f"{style}: rules no bad fixture expects: {' '.join(sorted(uncovered))}")
        print(f"{style}: {len(rules)} rules, {len(goods)} good and {len(bads)} bad fixtures")
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"{checked} fixtures checked, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
