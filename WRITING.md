# Writing SDK prose

The Vale styles in this repo catch the tells a pattern can find. This page covers what a linter can't judge, for pull request descriptions, issues, release notes, docs and READMEs.

Writing skills and agents can point here before they draft.

## Say what the code does

- Name the mechanism or the number. `retries three times with exponential backoff` beats `handles failures gracefully`.
- Test each sentence by restating it as an instruction, a fact or a number. If you can't, cut it.
- If a sentence could appear unchanged in another project's docs, it says nothing about this one.
- Replace an adverb with the measurement. `cuts p99 latency from 120 ms to 40 ms` beats `significantly faster`.

## One idea per sentence

- If a reader has to go back to parse a sentence, split it.
- Prefer the active voice when the actor matters: `the client validates the filter`, not `the filter is validated`. Passive is fine when nobody cares who acts.
- Use a colon to introduce a list or an example, not to join two clauses. Don't trade an em dash for parentheses either. End the sentence instead.

## Pick one name and keep it

- Call a thing by one name throughout. An index is not also a database, a store and a collection three paragraphs later.
- Use the name the code uses, in backticks, the first time it matters.

## Count honestly

- List as many items as there are. Don't pad to three, and don't trim to three.
- Write "from X to Y" only when X and Y sit on a real scale, like versions or sizes. Otherwise list the items.

## Take a position

- When you recommend something, say so and say why. A neutral list of pros and cons hands the decision back to the reader.
- State limits plainly. `doesn't support sparse vectors` beats `support for sparse vectors is limited at this time`.

## Formatting

- Bold is for a lead phrase that names a bullet, ending in a period, followed by new detail. Don't bold names, acronyms or emphasis inside a sentence.
- Prefer a list or a table to a paragraph whenever both would work.
- Group a long list by what its items share, under subheadings or lead bullets. A reader can't scan a flat run of ten or more.
- Cut a heading that has nothing under it rather than writing "N/A".

## Evidence, in issues and pull requests

- Back each claim with something a reader can replay: a command and its trimmed output, or a `path:line` at a named commit.
- Label how you know: observed, read in source, stated by a spec, inferred, or assumed. Keep those apart.
- Make every reference resolve for a stranger: a commit SHA, a URL, a date, an issue number with what it is about.
- Write for the reader who wasn't there. Drop narration about who ran what, in which session, and what the tooling did along the way.
