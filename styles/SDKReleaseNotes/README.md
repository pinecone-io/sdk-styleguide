# `SDKReleaseNotes`

Rules for the body of an SDK release. A reader decides from the notes whether an upgrade will break them and whether it's worth doing, so the notes have to be easy to skim, honest about breaking changes, and linked out for detail. Use it with [`vale/release-notes.ini`](../../vale/release-notes.ini), after `SDKProse`.

`release-notes.ini` turns off `SDKProse.ParagraphLength`: a release-notes paragraph may explain one connected change in up to 5 sentences, and this style sets its own paragraph limits.

## Language

| Rule | Level | Flags |
| --- | --- | --- |
| `VagueChange` | error | `various fixes`, `bug fixes and improvements`, `security enhancements` |
| `PRNumbers` | error | `#123`, and `pull/123` or `issues/123` links. Link the commit, the docs or the migration guide. |
| `DevHistory` | error | `re-added as`, `was reintroduced`: the branch's history, not the change since the last release |
| `ServerLimits` | error | `2 MB`, `100 requests per second`: a server limit that will change |
| `Backend` | warning | `backend`, `gateway`, `feature flag` |
| `TimingClaims` | warning | `patched within four days`, `same-day fix`, which read as a service commitment |
| `ProcessNarration` | warning | `we found`, `during release review`, `bug bash`: how the team found the change, not what it is |
| `Promises` | warning | `coming soon`, `will be supported`, `in the future` |

Release notes describe change, so the time-anchored wording that `SDKDocs` flags (`now raises`, `no longer accepts`) belongs here, as do API version dates and HTTP status numbers.

## Length

| Rule | Level | Flags |
| --- | --- | --- |
| `ParagraphLength` | warning | A paragraph of more than 5 sentences |
| `ParagraphSentences` | error | A paragraph of more than 7 sentences |
| `LongParagraph` | warning | A paragraph of more than 90 words |
| `ParagraphWords` | error | A paragraph of more than 120 words |
| `SentenceWords` | error | A sentence of more than 50 words |
| `BulletLength` | warning | A bullet of more than 50 words |
| `BulletWords` | error | A bullet of more than 90 words |
| `HeadingLength` | warning | A heading of more than 8 words |
| `HeadingWords` | error | A heading of more than 10 words |
| `CellWords` | error | A table cell of more than 40 words |
| `CellSentences` | error | A table cell of more than 2 sentences |

The limits come from 20 published SDK release bodies across three languages and against synthetic commit-title dumps. The length ceilings allow one connected explanation per paragraph; they stop paragraphs that are lists in disguise.

Checks Vale can't express, such as total length, bullet count, commit-title dumps, and a missing breaking-changes section or migration-guide link, belong in a separate structure checker.
