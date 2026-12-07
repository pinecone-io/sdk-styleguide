# `SDKPullRequest`

Limits for pull request descriptions. Reviewers skim a description, so it should be bullets and short paragraphs, not walls of text. Use it with [`vale/pr-description.ini`](../../vale/pr-description.ini), after `SDKProse`.

Vale skips code and blockquotes. Blockquotes hold quoted text and bot summaries the author didn't write.

| Rule | Level | Flags |
| --- | --- | --- |
| `ParagraphSentences` | error | A paragraph of more than 4 sentences |
| `ParagraphWords` | error | A paragraph of more than 100 words |
| `SentenceWords` | error | A sentence of more than 50 words |
| `BulletWords` | error | A bullet of more than 100 words, not counting nested bullets |
| `HeadingWords` | error | A heading of more than 8 words |
| `CellWords` | error | A table cell of more than 40 words |
| `CellSentences` | error | A table cell of more than 2 sentences |
| `CellLength` | warning | A table cell of more than 30 words |

`SDKProse` adds the earlier warnings: sentences over 35 words, paragraphs and bullets over 3 sentences, semicolon lists, heading case and heading punctuation.

The limits come from 100 consecutive merged pull requests in an SDK repository: 83 passed, and every one that failed had prose that read better as bullets, or a paragraph inside a table cell.
