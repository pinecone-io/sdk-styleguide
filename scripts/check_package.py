#!/usr/bin/env python3
"""Build the package the way the release workflow does, then adopt it.

1. Every vale/*.ini points Packages at the same release asset URL.
   With --tag vX.Y.Z, that URL must name the tag being released.
2. scripts/package.sh builds dist/SDKStyleguide.zip.
3. For each vale/*.ini, a fresh consumer repo with a local style of its own
   runs `vale sync` against the zip (served on localhost in place of the
   release URL), keeps its local style, gets all five shared styles, passes
   that surface's good fixture and fails one of its bad fixtures.

Standard library only.
"""

import argparse
import functools
import http.server
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES = sorted(p.name for p in (ROOT / "styles").iterdir() if p.is_dir())
URL = re.compile(
    r"^Packages = (https://github\.com/pinecone-io/sdk-styleguide/releases/download/(v\d+\.\d+\.\d+)/SDKStyleguide\.zip)$",
    re.M,
)
# ini -> the fixtures folder that exercises it.
SURFACE_FIXTURES = {
    "pr-description.ini": "SDKPullRequest",
    "issue.ini": "SDKIssue",
    "release-notes.ini": "SDKReleaseNotes",
    "docs.ini": "SDKDocs",
    "doc-comments.ini": "SDKDocs/doc-comments",
}


def vale(config: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["vale", "--config", str(config), *args], capture_output=True, text=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", help="release tag the ini files must point at, such as v0.1.0")
    args = parser.parse_args()
    failures: list[str] = []

    inis = sorted((ROOT / "vale").glob("*.ini"))
    versions = {}
    for ini in inis:
        m = URL.search(ini.read_text())
        if not m:
            failures.append(f"vale/{ini.name}: no Packages line with the release asset URL")
            continue
        versions[ini.name] = m.group(2)
        if ini.name not in SURFACE_FIXTURES:
            failures.append(f"vale/{ini.name}: not mapped to a style in scripts/check_package.py")
    if len(set(versions.values())) > 1:
        failures.append(f"vale/*.ini point at different versions: {versions}")
    if args.tag and any(v != args.tag for v in versions.values()):
        failures.append(f"vale/*.ini point at {sorted(set(versions.values()))}, not the tag {args.tag}")
    print(f"ini files: {len(inis)}, package version {', '.join(sorted(set(versions.values()))) or 'none'}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        serve = tmp_path / "serve"
        built = subprocess.run([str(ROOT / "scripts" / "package.sh"), str(serve)], capture_output=True, text=True)
        if built.returncode != 0:
            print(f"FAIL package.sh: {built.stderr.strip()}")
            return 1
        print(f"built {built.stdout.strip().replace(str(tmp_path), '<tmp>')}")

        handler = functools.partial(QuietHandler, directory=str(serve))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        local_url = f"http://127.0.0.1:{server.server_address[1]}/SDKStyleguide.zip"
        try:
            for ini in inis:
                fixtures_rel = SURFACE_FIXTURES.get(ini.name)
                if fixtures_rel is None:
                    continue
                repo = tmp_path / ini.stem
                local = repo / ".vale" / "styles" / "LocalRules"
                local.mkdir(parents=True)
                (local / "Placeholder.yml").write_text(
                    "extends: existence\nmessage: local\nlevel: warning\ntokens:\n  - zzlocalzz\n"
                )
                config = repo / ".vale" / ini.name
                config.write_text(URL.sub(f"Packages = {local_url}", ini.read_text()))
                synced = vale(config, "sync")
                if synced.returncode != 0:
                    failures.append(f"{ini.name}: vale sync exited {synced.returncode}: {synced.stderr.strip()}")
                    continue
                present = sorted(p.name for p in (repo / ".vale" / "styles").iterdir() if p.is_dir())
                missing = [s for s in STYLES + ["LocalRules"] if s not in present]
                if missing:
                    failures.append(f"{ini.name}: after sync, styles missing: {' '.join(missing)}")
                    continue
                fixtures = ROOT / "fixtures" / fixtures_rel
                good_file = sorted(fixtures.glob("good*.md"))[0]
                good = vale(config, "--output=line", str(good_file))
                if good.returncode != 0 or good.stdout.strip():
                    failures.append(f"{ini.name}: {good_file.name} raised alerts after sync: {good.stdout.strip()[:300]}")
                bad = sorted(fixtures.glob("bad*.md"))[0]
                result = vale(config, "--output=line", str(bad))
                if not result.stdout.strip():
                    failures.append(f"{ini.name}: {bad.name} raised no alerts after sync")
                print(f"{ini.name}: synced the five shared styles, kept LocalRules, fixtures behave")
        finally:
            server.shutdown()

    for failure in failures:
        print(f"FAIL {failure}")
    return 1 if failures else 0


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002 - signature fixed by the base class
        pass


if __name__ == "__main__":
    sys.exit(main())
