# `SDKSource`

Rules that keep docstrings and doc comments short. Use it after `SDKProse`, with [`vale/source.ini`](../../vale/source.ini), on Python, JavaScript and TypeScript source files.

Vale reads only the comments in those files, so code and string literals are never linted. Every rule here applies to block comments: Python docstrings that span lines, and `/** ... */` comments in JavaScript and TypeScript. Vale reads a one-line docstring as a line comment, so it gets `SDKProse` only, as `#` and `//` comments do.

A doc comment earns each line by telling the reader something the signature, the type annotations or `--help` doesn't. These rules flag the lines that fail that test in a way a pattern can find.

| Rule | Level | Flags |
| --- | --- | --- |
| `DocLength` | warning | A doc comment over 80 words. Keep the summary and what the caller can't see; move background to a guide or README. |
| `DocSummary` | warning | A first paragraph of more than one sentence, in a doc comment that has a second paragraph. |
| `DocRestates` | warning | A parameter described only by its own name (`name: The name.`, `@param ids - The ids.`), and `Returns: None` or `@returns {void} nothing`. |
| `DocUsage` | warning | A `Usage:` or `Options:` section, or a command line with flags such as `check.py --title "fix: x"`. The argument parser's `--help` prints those. |

`DocSummary` leaves a doc comment of one paragraph alone. When other rules in the config read paragraphs, Vale also hands each paragraph of a comment to these rules on its own, and a lone paragraph can't be told apart from a later one.

`vale/source.ini` lists the `Grammars` Vale needs to find comments. `vale sync` downloads them from the Vale release you run. Without them, Vale falls back to reading delimiters and misreads one-line docstrings.

## Turning a rule off

Vale's `<!-- vale ... -->` comments work only in markup, not in source files. Turn a rule off for a path in your copy of `source.ini` instead:

```ini
[src/generated/*.py]
SDKSource.DocLength = NO
```

What a pattern can't check stays with the writer and the reviewer: whether the summary says what the thing does, and whether an example earns its place.
