---
name: verify
description: Prove a change to the shared Vale styles works, with the same checks CI runs, cheapest first - the pinned Vale version, every rule's good and bad fixtures, each ready-to-copy ini from a clean consumer layout, the release zip and a sync from it, and a scan for content that must not be public. Use before claiming a rule, fixture, ini, script or doc change works, passes, or is ready for review or a PR; before committing or pushing; and when asked to lint, run the fixtures, or run the checks.
---

# Verify a change

Run from the repo root. `scripts/verify.sh` runs every step below in order and prints a summary; CI runs the same script, so a pass here is a pass there. Run single steps while you iterate, and the whole script before you report.

Report what ran and what passed. If a step was skipped, say which and why.

## Ground rules

- A new or changed rule needs a bad fixture that proves it fires and a good fixture that proves it stays quiet, in the same change.
- Never weaken a fixture, an `expect` comment or a rule's scope just to make a check pass. If a rule fires where it shouldn't, fix the rule and add the case to a `good*.md` fixture.
- Fixtures and docs are public. Write generic examples; never paste text from a private PR, issue or release.

## 1. Vale version

```bash
vale --version
```

Pass: it prints the `VALE_VERSION` in `.github/workflows/check.yml` (currently 3.30.0). `verify.sh` skips steps 2 to 4 on a mismatch, because rule behavior differs between versions.

## 2. Fixtures

```bash
python3 -I scripts/check_fixtures.py
```

Runs each `fixtures/<Style>/*.md` through that surface's `vale/*.ini`, copied into a fresh temporary repo layout (`SDKProse` alone for its own fixtures). A subfolder such as `fixtures/SDKDocs/doc-comments/` runs through the ini of the same name. A YAML file that doesn't parse makes Vale exit 2, which fails here.

Pass: the last line is `N fixtures checked, 0 failures`. Each `good*.md` raises no alert at any level. Each `bad*.md` raises exactly the rules in its `<!-- expect: ... -->` comment, and every rule in every style is expected by some bad fixture.

## 3. Package and adoption

```bash
python3 -I scripts/check_package.py            # the release adds --tag vX.Y.Z
```

Builds `SDKStyleguide.zip` with `scripts/package.sh`, as the release workflow does. Then, for each `vale/*.ini`, it creates a clean consumer repo with a local style of its own, runs `vale sync` against the zip on localhost, and lints that surface's fixtures.

Pass: one `synced the five shared styles, kept LocalRules, fixtures behave` line per ini, and no `FAIL`.

## 4. This repo's docs

`verify.sh` lints `README.md`, `WRITING.md` and each `styles/*/README.md` with `vale/docs.ini` at warning level. Pass: no output from Vale.

## 5. Public content

```bash
PUBLIC_SCAN_DENYLIST=/path/outside/the/repo/denylist.txt scripts/check_public.sh
```

Scans every tracked and untracked file for links to `*-internal` repos, PR and issue links, links into private workspaces and password vaults, and committers' names. The deny list holds names the repo can't publish, such as private repo names, internal tools and people, one regex per line. In CI it comes from the `PUBLIC_SCAN_DENYLIST` secret.

Pass: every line starts `ok:`. Without a deny list, that check prints `skipped:`; say so in your report.

## All of it

```bash
scripts/verify.sh
```

Pass: the summary lists `ok` for every step and the exit code is 0.
