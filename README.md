# SDK style guide

Shared [Vale](https://vale.sh) styles for Pinecone SDK repositories: pull request descriptions, GitHub issues, release notes, docs and READMEs, and docstrings in source code. Also GitHub Actions that check the structure of pull request titles and descriptions and scan a repository for content that must not be public, so every SDK enforces the same rules.

A repository pulls these styles as a Vale package and adds its own rules, such as language or docs-tool specifics, as a local style listed after the shared ones.

## Styles

| Style | Covers | Rules |
| --- | --- | --- |
| [`SDKProse`](styles/SDKProse/README.md) | Every surface. Sentence, paragraph and list length, heading form, and mechanical writing tells such as filler, hype, chatbot phrases, curly quotes and em dashes. | 30 |
| [`SDKPullRequest`](styles/SDKPullRequest/README.md) | Pull request descriptions. Error-level limits on paragraphs, sentences, bullets, headings and table cells. | 8 |
| [`SDKIssue`](styles/SDKIssue/README.md) | GitHub issues. Title length and form, narration from the session that wrote it, bare references, unbacked claims, a prose budget. | 15 |
| [`SDKReleaseNotes`](styles/SDKReleaseNotes/README.md) | Release bodies. Vague changes, PR numbers, promises, process narration, and length limits. | 19 |
| [`SDKDocs`](styles/SDKDocs/README.md) | Guides, READMEs and doc comments. Server limits, status numbers, server internals, rollouts and planned fixes, time-anchored wording, and doc-comment voice. | 14 |
| [`SDKSource`](styles/SDKSource/README.md) | Docstrings and doc comments in Python, JavaScript and TypeScript source files, read in place. Length, one-sentence summaries, and lines that repeat the signature or `--help`. | 4 |

Each style's README lists its rules, levels and examples. Only `error` fails a Vale run.

[`WRITING.md`](WRITING.md) covers what a linter can't check. Writing skills and agents can point to it.

## Linting with the reusable action

[`actions/prose-lint`](actions/prose-lint/action.yml) runs Vale with these styles through the ini of one surface. Pin it by the full 40-character commit SHA, as you would any third-party action:

```yaml
steps:
  - uses: actions/checkout@<full-sha>
    with:
      persist-credentials: false
  - uses: pinecone-io/sdk-styleguide/actions/prose-lint@<full-sha>
    with:
      surface: docs
      files: |
        README.md
        docs/**/*.md
  - uses: pinecone-io/sdk-styleguide/actions/prose-lint@<full-sha>
    with:
      surface: source
      files: src/**/*.py
```

To lint a pull request description, run it on `pull_request` events of type `opened`, `edited`, `synchronize` and `reopened`, with `surface: pr-description` and `event-text: pull-request`.

| Input | Default | Meaning |
| --- | --- | --- |
| `surface` | required | `docs`, `doc-comments`, `source`, `pr-description`, `issue` or `release-notes`. The ini of that name in `vale/` sets the styles; the table below lists them. |
| `files` | none | Files, folders or glob patterns, one per line. A file that no section of the ini matches fails the step, so nothing is skipped without notice. |
| `event-text` | none | `pull-request`, `issue` or `release`: lint the description, the title and body, or the release body from the event payload. |
| `local-styles` | none | Style folders of your own, one per line, listed after the shared styles. |
| `min-alert-level` | `warning` | The lowest level reported. |
| `fail-level` | `error` | The lowest level that fails the step. |

- The styles and ini files come from the commit you pin, so the action needs no `Packages` line.
- On a Linux x64 runner it downloads the Vale version this repo pins and checks its checksum. Elsewhere, install that version first.
- Alerts show as annotations on the changed files.
- Text from an event comes from the event payload file, never from a command line.

## Adopting the styles

To run Vale yourself, locally or in another CI system:

1. Copy the ini for each surface you want to lint from [`vale/`](vale) into your repo's `.vale/` directory:

   | Surface | File | `BasedOnStyles` |
   | --- | --- | --- |
   | Pull request descriptions | `pr-description.ini` | `SDKProse, SDKPullRequest` |
   | Issues | `issue.ini` | `SDKProse, SDKIssue` |
   | Release notes | `release-notes.ini` | `SDKProse, SDKReleaseNotes` |
   | Docs and READMEs | `docs.ini` | `SDKProse, SDKDocs` |
   | Doc comments, after your tooling extracts them | `doc-comments.ini` | `SDKProse, SDKDocs` |
   | Docstrings and comments in `.py`, `.js` and `.ts` files | `source.ini` | `SDKProse, SDKSource` |

2. Point each file's `Packages` line at the archive of the commit you want, by its full SHA:

   ```ini
   Packages = https://github.com/pinecone-io/sdk-styleguide/archive/<full-sha>.zip
   ```

   Use the full 40-character SHA, not a branch name; a branch's archive changes under you. A tagged release's zip also works, if one exists for the version you want: `https://github.com/pinecone-io/sdk-styleguide/releases/download/vX.Y.Z/SDKStyleguide.zip`.

3. Download the styles into `.vale/styles/`:

   ```bash
   vale --config .vale/docs.ini sync
   ```

   Add the downloaded style folders to `.gitignore` (`.vale/styles/SDK*/`) and run `sync` in CI before linting.

4. Lint:

   ```bash
   vale --config .vale/docs.ini README.md docs
   vale --config .vale/pr-description.ini pr-body.md
   ```

`SDKProse` always comes first. It sets warnings for the whole family; the surface style after it adds that surface's errors. An ini can turn off a single rule for its surface, as `release-notes.ini` does with `SDKProse.ParagraphLength = NO`.

### Adding your repo's own rules

Put them in a style folder of your own next to the synced ones, such as `.vale/styles/PythonSDK/`, commit that folder, and list it last:

```ini
[*.md]
BasedOnStyles = SDKProse, SDKDocs, PythonSDK
```

`vale sync` leaves that folder alone. Keep rules here only when they apply to every SDK. Rules about one language, one docs tool or one repo's layout belong in that repo:

- How the repo pulls public doc comments out of source code for `doc-comments.ini`.
- Per-path exceptions, such as migration guides.
- The repo's private sibling repositories, which release notes must not link.

### Turning a rule off for a passage

```markdown
<!-- vale SDKDocs.ServerLimits = NO -->
The client splits uploads into 4 MB chunks.
<!-- vale SDKDocs.ServerLimits = YES -->
```

## Checking PR titles and descriptions

[`actions/pr-format`](actions/pr-format/action.yml) is a composite action. It fails a pull request unless both of these hold:

- The title is a [Conventional Commits](https://www.conventionalcommits.org) title, `type(scope)!: description`, with scope and `!` optional. The type is one of `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`, `build`, `perf`, `style` or `revert`, in lower case.
- The description has these six sections, in this order, each with some content:

  | Heading | Holds |
  | --- | --- |
  | `## Problem` | Who is affected and what goes wrong |
  | `## Solution` | What the change does about it |
  | `## User impact` | What changes for users, in a fenced code block |
  | `## Concepts used` | What a reviewer new to the area needs to follow the change |
  | `## Notes for reviewers` | What to pay attention to |
  | `## Testing / Evidence` | Tests added or changed, and any one-off verification |

  Other sections can follow. Headings must be level 2 (`##`). The check rejects `# Problem` and `### Problem` and names the line, because a template written with the wrong level fails every description filled in from it.

Drafts are checked too. Pull requests opened by `dependabot[bot]`, `renovate[bot]` or `github-actions[bot]` are skipped.

The action reads the title and description from the event payload file, never from a command line, since both are untrusted text. Problems show as annotations on the run.

### Using the action

Pin it by the full 40-character SHA of a commit on `main`, as with the Vale package. A branch name or tag can move under you.

```yaml
name: PR format

on:
  pull_request:
    types: [opened, edited, reopened, synchronize, ready_for_review]

permissions:
  contents: read

jobs:
  check:
    name: PR title and description
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@<full-sha>
        with:
          persist-credentials: false
      - uses: pinecone-io/sdk-styleguide/actions/pr-format@<full-sha>
        with:
          templates: |
            .github/pull_request_template.md
          server-internals-pattern: <your repo's pattern>
```

The `edited` type reruns the check when someone edits the title or description. The runner needs `python3`, version 3.9 or later; GitHub-hosted runners have it.

Both inputs are optional:

- `templates`: PR template files to check against the same section rules, one path per line. A template the check would reject then fails CI before anyone fills it in.
  - A template section can hold only an HTML comment, and its `User impact` code block can be empty.
  - Check out the repository before this step, as above.
- `server-internals-pattern`: a Python regular expression, matched without regard to case. The description and templates fail if they contain a match.
  - Use it to keep server source paths and private repository names out of public pull requests.
  - Keep the pattern in your repository's workflow. This repository is public, so it ships none.

Run the checker on a description before you post it:

```bash
python3 -I actions/pr-format/check_pr_format.py --title "fix: keep the namespace" pr-body.md
```

## Scanning for content that must not be public

[`actions/public-scan`](actions/public-scan/action.yml) fails if any tracked or untracked file in the workspace's checkout holds:

- A repository name ending in `-internal` after an owner and a slash, as in a GitHub URL or an SSH remote. A bare `widget-internal` reads the same as a package name, such as a Rust crate's, so put your private repositories' bare names in the deny list.
- A link to a GitHub pull request or issue.
- A link into a password vault, a private wiki, a Slack workspace or a Google document.
- The full name of anyone in the checkout's commit history, except automation: names ending in `[bot]` or the word `CI`, authors whose address starts `noreply@` or `no-reply@`, and the names you pass as `allow-names`.
- A match for a pattern in your deny list.

[`check_public.sh`](actions/public-scan/check_public.sh) holds the built-in patterns. The action runs that script from the commit you pin against your checkout, so every repository runs the same scan.

### Running the scan in your repository

Pin it by the full 40-character SHA of a commit on `main`, as with the other actions. Check out with `fetch-depth: 0`: the scan reads committer names from the history it finds, and a shallow clone holds only the last commit.

```yaml
name: Public content

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  scan:
    name: Public content
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@<full-sha>
        with:
          fetch-depth: 0
          persist-credentials: false
      - uses: pinecone-io/sdk-styleguide/actions/public-scan@<full-sha>
        with:
          denylist: ${{ vars.PUBLIC_SCAN_DENYLIST }}
          exclude-paths: |
            .github/workflows/pr-format.yml
```

| Input | Default | Meaning |
| --- | --- | --- |
| `denylist` | none | Names your repository can't list in its own files, one extended regular expression per line, matched without regard to case. Pass it from a repository or organization variable. |
| `exclude-paths` | none | Files the scan skips, one git pathspec per line, relative to the workspace. |
| `allow-names` | none | Author names the committer-name check skips, one exact name per line, such as a release account. |

- Blank lines and lines that start with `#` in the deny list are ignored.
- Without a deny list, the log says `skipped: deny-list check`. A pattern that isn't a valid extended regular expression fails the step, since the check then proves nothing.
- The deny list keeps these names out of merged files, not out of CI logs. Each hit shows its file, line and text, and maintainers can read the variable.
- A secret also works, for a repository that wants the patterns hidden.
- The action writes the deny list to a file under `RUNNER_TEMP` for the script and deletes it when the step ends.
- Exclude a file only when it must hold a match, such as a workflow that passes a pattern of private names to another check. In a pathspec `*` also matches `/`, so `docs/*.md` covers `docs/api/index.md`.
- Files that `.gitignore` covers are skipped. Other untracked files, such as output from an earlier step, are scanned.
- The runner needs `bash`, `git` and `grep`. GitHub-hosted runners have them.

Run the same scan on a checkout before you push:

```bash
PUBLIC_SCAN_DENYLIST=~/denylist.txt actions/public-scan/check_public.sh --exclude 'docs/*.md' path/to/repo
```

## Developing

You need Vale at the version CI pins (see `VALE_VERSION` in [`.github/workflows/check.yml`](.github/workflows/check.yml)), Python 3.9 or later, and `zip`.

```bash
scripts/verify.sh
```

That runs everything CI runs:

- `scripts/check_fixtures.py`: every `fixtures/<Style>/good*` file raises no alert at any level, and every `bad*` file raises exactly the rules in its expect comment: `<!-- expect: ... -->` in Markdown, `# expect: ...` or `// expect: ...` in source files. Every rule must appear in at least one bad fixture. Each fixture runs through the real `vale/*.ini` from a clean consumer layout, with the parsers its `Grammars` line names; a subfolder such as `fixtures/SDKDocs/doc-comments/` runs through the ini of the same name.
- `scripts/check_package.py`: builds the release zip with `scripts/package.sh` and a zip laid out like GitHub's archive of a commit, serves both locally, and checks that each ini syncs from each and lints correctly.
- Own docs and docstrings: `actions/prose-lint` on this repo's READMEs, `WRITING.md` and the docstrings in `scripts/` and `actions/`, failing on warnings.
- `actions/prose-lint/test_lint.py`: tests for the action's script.
- `actions/pr-format/test_check_pr_format.py`: tests for the PR format check, then a check of this repo's own PR template.
- `actions/public-scan/test_check_public.sh`: tests the public-content scan in throwaway repos.
- `actions/public-scan/check_public.sh`: scans this repo for content that must not be public. Names this repo can't list go in a file outside it, passed as `PUBLIC_SCAN_DENYLIST`. CI runs this step through `actions/public-scan` instead, with `scripts/verify.sh --skip-public-scan`.

A new or changed rule needs a bad fixture that proves it fires and a good fixture that proves it stays quiet, in the same change.

## Pull requests

Every pull request here is held to the format and styles this repo ships. Two checks run on each push and each edit of the title or description:

- **PR title and description** (`actions/pr-format`, from your branch): the six-section format in [Checking PR titles and descriptions](#checking-pr-titles-and-descriptions). [`.github/pull_request_template.md`](.github/pull_request_template.md) has the headings ready to fill in.
- **PR description prose (Vale)** (`actions/prose-lint`, from your branch): `SDKProse` and `SDKPullRequest` through `vale/pr-description.ini`. A PR that changes a rule is judged by the rule it proposes.

Line numbers in both count from the top of the description. To check a description before you open the PR, save it to a file and run:

```bash
scripts/verify.sh --pr-body pr-body.md --pr-title "docs: explain the heading rules"
```

## Versioning

Releases follow semantic versioning. A version tag (`v1.2.3`) runs [`release.yml`](.github/workflows/release.yml), which verifies the styles, builds `SDKStyleguide.zip` and attaches it to the GitHub release. Update the `Packages` lines in `vale/*.ini` to the new tag before tagging; the release fails otherwise.

- **Major.** A change that can fail a consumer's CI on text that passed before: a new `error` rule, a tightened error limit, or a renamed or removed rule.
- **Minor.** A new `warning` or `suggestion` rule, a new surface, or a looser limit.
- **Patch.** Fixes to false positives, messages and docs.

## License

Apache License 2.0. See [LICENSE](LICENSE).
