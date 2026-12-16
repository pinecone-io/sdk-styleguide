---
name: verify
description: Prove a change to the shared Vale styles works, with the same checks CI runs, cheapest first - the pinned Vale version, every rule's good and bad fixtures, each ready-to-copy ini from a clean consumer layout, the release zip and a sync from it, and a scan for content that must not be public; also lints a pull request description the way the PR checks do. Use before claiming a rule, fixture, ini, script or doc change works, passes, or is ready for review or a PR; before committing or pushing; and when asked to lint, run the fixtures, or run the checks; and before opening or editing a PR in this repo.
---

# Verify a change

Run from the repo root. `scripts/verify.sh` runs every step below in order and prints a summary; CI runs the same script, so a pass here is a pass there. Run single steps while you iterate, and the whole script before you report.

Report what ran and what passed. If a step was skipped, say which and why.

## Ground rules

- A new or changed rule needs a bad fixture that proves it fires and a good fixture that proves it stays quiet, in the same change.
- Never weaken a fixture, an `expect` comment or a rule's scope just to make a check pass. If a rule fires where it shouldn't, fix the rule and add the case to a `good*` fixture.
- Fixtures and docs are public. Write generic examples; never paste text from a private PR, issue or release.

## 1. Vale version

```bash
vale --version
```

Pass: it prints the `VALE_VERSION` in `.github/workflows/check.yml` (currently 3.30.0), and every workflow pins the same version and checksum. `verify.sh` skips steps 2 to 4 on a mismatch, because rule behavior differs between versions.

## 2. Fixtures

```bash
python3 -I scripts/check_fixtures.py
```

Runs each file in `fixtures/<Style>/` through that surface's `vale/*.ini`, copied into a fresh temporary repo layout (`SDKProse` alone for its own fixtures). For an ini with a `Grammars` line, such as `source.ini`, it first downloads those parsers with `vale sync`, so this step needs network access. A subfolder such as `fixtures/SDKDocs/doc-comments/` runs through the ini of the same name. A YAML file that doesn't parse makes Vale exit 2, which fails here.

Pass: the last line is `N fixtures checked, 0 failures`. Each `good*` file raises no alert at any level. Each `bad*` file raises exactly the rules in its expect comment (`<!-- expect: ... -->`, or `# expect: ...` and `// expect: ...` in source files), and every rule in every style is expected by some bad fixture.

## 3. Package and adoption

```bash
python3 -I scripts/check_package.py            # the release adds --tag vX.Y.Z
```

Builds `SDKStyleguide.zip` with `scripts/package.sh`, as the release workflow does, and a second zip laid out like GitHub's archive of a commit (`archive/<sha>.zip`, the whole tree under `sdk-styleguide-<sha>/`), which is how most consumers pin. Then, for each `vale/*.ini` and each zip, it creates a clean consumer repo with a local style of its own, runs `vale sync` against the zip on localhost, and lints that surface's fixtures.

Pass: one `synced the N shared styles, kept LocalRules, fixtures behave` line per ini and zip, where N counts the folders in `styles/`, and no `FAIL`.

## 4. This repo's docs and docstrings

`verify.sh` runs `actions/prose-lint/lint.py`, the script behind the action, on `README.md`, `WRITING.md` and each `styles/*/README.md` with `vale/docs.ini`, and on the docstrings in `scripts/` and `actions/` with `vale/source.ini`, both failing on warnings. Pass: `0 alerts` twice.

```bash
python3 -I actions/prose-lint/test_lint.py
```

Tests for that script, including end-to-end runs through Vale. Pass: the last line is `OK`.

## 5. PR format check tests

```bash
python3 -I actions/pr-format/test_check_pr_format.py
```

Unit tests for `actions/pr-format/check_pr_format.py`, the checker behind the shared PR format action. Pass: the last line is `OK`. `verify.sh` then checks `.github/pull_request_template.md` with the same checker; pass: `ok` for `PR template`.

## 6. Public content

```bash
PUBLIC_SCAN_DENYLIST=/path/outside/the/repo/denylist.txt actions/public-scan/check_public.sh
```

Scans every tracked and untracked file for links to `*-internal` repos, PR and issue links, links into private workspaces and password vaults, and committers' names. The deny list holds names the repo can't publish, such as private repo names, internal tools and people, one regex per line. In CI, `actions/public-scan` runs this scan with the `PUBLIC_SCAN_DENYLIST` repository variable, and `verify.sh --skip-public-scan` leaves it out.

Pass: every line starts `ok:`. Without a deny list, that check prints `skipped: deny-list check`; say so in your report. A deny-list pattern that isn't a valid extended regex fails the check, with grep's error.

`verify.sh` first runs `actions/public-scan/test_check_public.sh`, which runs the scan in throwaway repos and checks that it passes a clean tree, fails on an invalid pattern, skips the deny list when none is given, honors `--exclude`, and finds deny-listed text, untracked files and committer names. Pass: `all public-scan tests passed`.

## A pull request description

Before you open or edit a PR here, save the title and description and run the two checks the PR runs:

```bash
scripts/verify.sh --pr-body /tmp/pr-body.md --pr-title "ci: lint pull request descriptions"
```

This runs only those checks: the house format and Conventional Commits title (`actions/pr-format/check_pr_format.py`), then Vale with this tree's `SDKProse` and `SDKPullRequest` through `vale/pr-description.ini` (`actions/prose-lint/lint.py`). Line numbers count from the top of the description. Pass: `ok` for both. Without `--pr-title` the title is not checked; say so.

## All of it

```bash
scripts/verify.sh
```

Pass: the summary lists `ok` for every step and the exit code is 0.
