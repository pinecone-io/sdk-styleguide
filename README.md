# SDK style guide

Shared [Vale](https://vale.sh) styles for Pinecone SDK repositories: pull request descriptions, GitHub issues, release notes, docs and READMEs, and docstrings in source code.

A repository pulls these styles as a Vale package and adds its own rules, such as language or docs-tool specifics, as a local style listed after the shared ones.

## Styles

| Style | Covers | Rules |
| --- | --- | --- |
| [`SDKProse`](styles/SDKProse/README.md) | Every surface. Sentence and paragraph length, heading form, and mechanical writing tells such as filler, hype, chatbot phrases, curly quotes and em dashes. | 29 |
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
- `scripts/test_check_pr_format.py`: tests for the PR format check below.
- `scripts/test_check_public.sh`: tests the public-content scan itself in throwaway repos.
- `scripts/check_public.sh`: scans the tree for content that must not be public. Names this repo can't list go in a file outside it, passed as `PUBLIC_SCAN_DENYLIST`; an invalid pattern there fails the scan.

A new or changed rule needs a bad fixture that proves it fires and a good fixture that proves it stays quiet, in the same change.

## Pull requests

Every pull request here is held to the format and styles this repo ships. Two checks run on each push and each edit of the title or description:

- **PR title and description** (`scripts/check_pr_format.py`): a [Conventional Commits](https://www.conventionalcommits.org) title, and `## Problem`, `## Solution` and `## User impact` headings in that order, with a fenced code block under User impact. Other sections can follow.
- **PR description prose (Vale)** (`actions/prose-lint`): `SDKProse` and `SDKPullRequest` through `vale/pr-description.ini`, using the styles in your branch. A PR that changes a rule is judged by the rule it proposes.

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
