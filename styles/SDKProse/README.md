# `SDKProse`

The base style for every surface: pull requests, issues, release notes, docs and READMEs. List it first in `BasedOnStyles`, before the surface style.

It holds two kinds of rule:

- Length limits that keep prose skimmable. They are warnings here; each surface style adds its own error-level ceilings.
- Mechanical writing tells: words, phrases and punctuation that make text read as padded or machine-written. The judgment-level guidance that a linter can't check is in [`WRITING.md`](../../WRITING.md).

Only `error` fails a Vale run. `warning` asks you to look again. `suggestion` shows only with `--minAlertLevel=suggestion`, and marks wording that a plainer version would beat.

## Length and structure

| Rule | Level | Flags |
| --- | --- | --- |
| `SentenceLength` | warning | A sentence over 35 words |
| `ParagraphLength` | warning | A paragraph of more than 3 sentences |
| `BulletSentences` | warning | A bullet of more than 3 sentences |
| `ListLength` | warning | A list of more than 9 items |
| `InlineList` | warning | A sentence with 2 or more semicolons, which is a list of 3 or more items written as prose |
| `HeadingCase` | warning | A heading not in sentence case, such as `Configure The Client` |
| `HeadingPunctuation` | error | A heading that ends in `.`, `:`, `;`, `!` or `,` |

`ListLength` counts the items of each list, numbered or not, on its own:

- A nested list's items don't add to its parent's count. Ten items grouped under three lead bullets pass, and so do ten items split under two subheadings.
- A nested list of more than 9 items warns by itself.
- Lists in code blocks and front matter don't count, nor do the lists under the `What's Changed` and `New Contributors` headings that GitHub writes into generated release notes.

It reads Markdown. `vale/source.ini` turns it off, because in a source file each ` * ` line of a JSDoc block would read as a list item.

`HeadingCase` allows these words outside the first position:

- Product and language names, and the `What's Changed` and `New Contributors` headings that GitHub writes into generated release notes, and the `Testing / Evidence` heading that `actions/pr-format` requires.
- Code identifiers with an internal capital, such as `GrpcIndex`, `ApiError` and `gRPC`, and version labels such as `V11`.
- The terms `OAuth`, `REST`, `HTTP`, `HTTPS`, `JSON` and `API`, and the header names `Retry-After`, `Content-Type` and `User-Agent`.

A capitalized word next to one of these still warns, so `Using The GrpcIndex` fails. A heading that starts with a code identifier passes when the identifier is in backticks. Names that only one repository uses go in that repository's Vale vocabulary.

## Mechanical tells

| Rule | Level | Flags |
| --- | --- | --- |
| `CurlyQuotes` | error | Curly quotes, which break copy and paste into code |
| `BareTodo` | error | `TODO`, `TBD`, `FIXME`, `[LINK]` left in the text |
| `LocalPath` | error | A path on one person's machine, such as `/Users/<name>/`, even inside code |
| `Exclamation` | warning | A sentence ending in `!` |
| `Emoji` | warning | An emoji in a heading or a bullet |
| `Chatbot` | warning | Chat-partner phrases: `I hope this helps`, `great question`, `feel free to`, knowledge-cutoff disclaimers |
| `Puffery` | warning | Inflated phrases: `plays a key role`, `testament to`, `paves the way for` |
| `Hype` | warning | Marketing: `excited to announce`, `powerful`, `blazing fast`, `robust` |
| `VagueAttribution` | warning | Claims with no source: `experts say`, `studies show`, `some users report` |
| `Hedging` | warning | Stacked hedges: `could potentially`, `might possibly`, `arguably` |
| `Speculation` | warning | Guesses: `probably`, `it seems`, `we think` |
| `EmDash` | suggestion | `—` |
| `DashSubstitute` | suggestion | A spaced en dash, double hyphen or hyphen standing in for an em dash. TSDoc's `@param name - description` and JSDoc's `@param {type} name - description` are allowed. |
| `InlineHeader` | suggestion | A bullet that opens with a bold label and a colon, such as `**Performance:**` |
| `Filler` | suggestion | `note that`, `simply`, `as mentioned above` |
| `PlainWords` | suggestion | `utilize` → `use`, `in order to` → `to`, `serves as` → `is` |
| `AIVocabulary` | suggestion | `delve`, `crucial`, `seamless`, `showcase`, `landscape` |
| `TrailingParticiple` | suggestion | A vague result tacked on after a comma: `, ensuring`, `, highlighting` |
| `NotJust` | suggestion | `not just X, but Y` framing |
| `GenericConclusion` | suggestion | `in conclusion`, `the future looks bright` |
| `Jargon` | suggestion | Metaphors that sound technical: `bedrock`, `north star`, `flywheel`, `paradigm` |
| `Passive` | suggestion | `is/are/was/were` plus a past participle |
| `Intensifiers` | suggestion | `very`, `really`, `significantly` |

`Jargon` leaves out words that are literal in SDK prose, such as `vector`, `surface`, `primitive`, `harness` and `modality`.

## Turning a rule off

Around a passage in Markdown:

```markdown
<!-- vale SDKProse.Hype = NO -->
The client is robust to dropped connections.
<!-- vale SDKProse.Hype = YES -->
```

For a whole surface, set `SDKProse.Hype = NO` in that surface's ini.
