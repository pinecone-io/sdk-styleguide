#!/usr/bin/env python3
"""Run Vale on every fixture through the ini a consuming repo would copy.

For each style, every fixtures/<Style>/good* file must raise no alert at any
level, and every fixtures/<Style>/bad* file must raise exactly the rules its
expect comment names:

    <!-- expect: SDKProse.EmDash SDKProse.Hype -->
    # expect: SDKSource.DocSummary

Fixtures directly in fixtures/<Style>/ run through that style's surface ini.
Fixtures in fixtures/<Style>/<name>/ run through vale/<name>.ini, for a style
used by more than one surface. Every rule in styles/<Style>/ must be expected
by at least one bad fixture of that style.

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
    "SDKSource": "source.ini",
}
BASE_ONLY_INI = "StylesPath = styles\nMinAlertLevel = suggestion\n\n[*.md]\nBasedOnStyles = SDKProse\n"
EXPECT = re.compile(r"^\W*expect:\s*(.*?)\s*(?:-->)?$", re.M)
GRAMMARS = re.compile(r"^Grammars\s*=", re.M)


def consumer(tmp: Path, ini: "str | None") -> Path:
    """Lay out a clean consumer repo in tmp and return its config path."""
    vale_dir = tmp / ".vale"
    vale_dir.mkdir()
    shutil.copytree(STYLES, vale_dir / "styles")
    if ini is None:
        config = vale_dir / "base.ini"
        config.write_text(BASE_ONLY_INI)
    else:
        config = vale_dir / ini
        shutil.copy(ROOT / "vale" / ini, config)
        if GRAMMARS.search(config.read_text()):
            sync_grammars(config)
    return config


def sync_grammars(config: Path) -> None:
    """Download the ini's parsers with `vale sync`, leaving out its Packages line."""
    grammars_only = config.with_name("grammars.ini")
    lines = [l for l in config.read_text().splitlines() if l.startswith(("StylesPath", "Grammars"))]
    grammars_only.write_text("\n".join(lines) + "\n")
    proc = subprocess.run(["vale", "--config", str(grammars_only), "sync"], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"vale sync for grammars exited {proc.returncode}: {proc.stderr.strip()}")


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
        surfaces = [(fixture_dir, SURFACE_INI[style])]
        surfaces += [(d, f"{d.name}.ini") for d in sorted(fixture_dir.iterdir()) if d.is_dir()]
        covered: set[str] = set()
        n_good = n_bad = 0
        for surface_dir, ini in surfaces:
            if ini is not None and not (ROOT / "vale" / ini).is_file():
                failures.append(f"{surface_dir.relative_to(ROOT)}: no vale/{ini} for these fixtures")
                continue
            goods = sorted(surface_dir.glob("good*.*"))
            bads = sorted(surface_dir.glob("bad*.*"))
            n_good += len(goods)
            n_bad += len(bads)
            if not goods or not bads:
                failures.append(f"{surface_dir.relative_to(ROOT)}: needs at least one good* and one bad* fixture")
            covered |= check_surface(ini, goods, bads, failures)
        uncovered = rules - covered
        if uncovered:
            failures.append(f"{style}: rules no bad fixture expects: {' '.join(sorted(uncovered))}")
        checked += n_good + n_bad
        print(f"{style}: {len(rules)} rules, {n_good} good and {n_bad} bad fixtures")
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"{checked} fixtures checked, {len(failures)} failures")
    return 1 if failures else 0


def check_surface(ini: "str | None", goods: list, bads: list, failures: list) -> set:
    """Run one surface's fixtures through its ini; return the rules the bad ones expect."""
    covered: set = set()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            config = consumer(Path(tmp), ini)
        except RuntimeError as exc:
            failures.append(f"vale/{ini}: {exc}")
            return covered
        for fixture in goods + bads:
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
                failures.append(f"{name}: missing expect comment")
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
    return covered


if __name__ == "__main__":
    sys.exit(main())
