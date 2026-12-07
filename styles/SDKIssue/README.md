# `SDKIssue`

Rules for GitHub issues. Someone with all the context writes an issue, and someone with none reads it later. So it has to stand on its own: a claim for a title, evidence a reader can replay, and no narration from the session that wrote it. Use it with [`vale/issue.ini`](../../vale/issue.ini), after `SDKProse`.

GitHub keeps the title apart from the body, so lint a draft whose first line is the title as a level-1 heading:

```bash
{ printf '# %s\n\n' "$TITLE"; cat body.md; } > issue.md
vale --config .vale/issue.ini issue.md
```

## The title

| Rule | Level | Flags |
| --- | --- | --- |
| `TitleLength` | warning | A title over 72 characters, where issue lists cut it off |
| `TitleTopic` | warning | A title that names a topic instead of a claim: `Investigate ...`, `Consider ...`, `Issue with ...` |

## The body

| Rule | Level | Flags |
| --- | --- | --- |
| `NotApplicable` | error | A section whose whole content is `N/A` or `None`. Drop the section. |
| `TranscriptVoice` | warning | Narration from the session that wrote it: `sub-agent`, `orchestrator`, `the same run`, `wave 2`, `parked for`, `the user asked` |
| `RelativeTime` | warning | `yesterday`, `this morning`, `last week`. Give the date. |
| `UnglossedReference` | warning | A bare `#123`, including one in parentheses such as `(#123)`. Add what it is about: `#123 (PATCH semantics are unsettled)`. |
| `UnbackedClaim` | warning | `fully verified`, `confirmed working`, `works as expected` with no command or output beside it |
| `ProseBudget` | warning | More than 350 words of paragraphs and bullets. Code, tables and headings don't count. |

## Length

Same limits as pull request descriptions.

| Rule | Level | Flags |
| --- | --- | --- |
| `ParagraphSentences` | error | A paragraph of more than 4 sentences |
| `ParagraphWords` | error | A paragraph of more than 100 words |
| `SentenceWords` | error | A sentence of more than 50 words |
| `BulletWords` | error | A bullet of more than 100 words |
| `HeadingWords` | error | A section heading (level 2 and below) of more than 8 words |
| `CellWords` | error | A table cell of more than 40 words |
| `CellSentences` | error | A table cell of more than 2 sentences |

`issue.ini` turns off `SDKProse.Speculation`, because an issue may report an inference as long as it says so. `SDKProse.LocalPath` catches paths on the author's machine.

What Vale can't check, such as one closable problem per issue, evidence labeled by strength, and a repro that runs, is in [`WRITING.md`](../../WRITING.md).
