# `SDKDocs`

Rules for SDK guides, READMEs and doc comments. Docs say what the SDK does and what a caller can observe, not how the server behaves at the time of writing. Use it after `SDKProse`, with [`vale/docs.ini`](../../vale/docs.ini) for guides and READMEs and [`vale/doc-comments.ini`](../../vale/doc-comments.ini) for doc comments your repo extracts from source code.

Two tests decide what belongs in a doc comment: will the sentence still be true in a year, and can the caller act on it? These rules catch the sentences that fail either test in a way a pattern can find.

## Facts that go stale

| Rule | Level | Flags |
| --- | --- | --- |
| `ServerLimits` | error | `2 MB`, `96 records per request`, `100 requests per second`, `up to 20 indexes`, `5 projects per organization`. Name the constraint and the error; the number will change. |
| `LimitCaveat` | warning | `unless the project's quota was raised`, `contact support to increase`. It invites requests for plan changes. |
| `TimeBound` | warning | `currently`, `not yet supported`, `soon`, `is now`, `now includes`, `no longer accepts`, `previously`, `used to return` |
| `InProgress` | warning | `is being rolled out`, `a fix is planned`, `pending a server fix`, `enabled for select projects` |
| `ApiVersionDate` | warning | `2026-10`. Name the SDK release instead (`in 11.0.0`, `code written for 10.x`), or drop the date when every supported release meets it. API dates belong in migration guides. |
| `DevHistory` | error | `re-added as`, `was reintroduced`, `is restored as`, `was removed and now`: the branch's history, not the change since the last release |

## Server internals

| Rule | Level | Flags |
| --- | --- | --- |
| `Backend` | warning | `backend`, `gateway`, `known bug`, `feature flag`, `POST /indexes`, `request handler`, `deserializes into`, `additionalProperties` |
| `ServerError` | warning | What the server does after a failure: `after a 503 the index may still be created`, `even if the call times out`, `if the server times out`. Say what the SDK does instead. |
| `StatusNumber` | warning | `HTTP 403`, `returns a 404`. Callers catch exception classes, not status numbers. |

## Voice

| Rule | Level | Flags |
| --- | --- | --- |
| `UnnamedActor` | suggestion | `is validated`, `are ignored`, `is retried` with no `by`. Say whether the client or the server acts. |
| `ProductTerms` | warning | `pod based` → `pod-based`, `name space` → `namespace`, `meta-data` → `metadata`, `re-rank` → `rerank` |
| `ThisMethod` | suggestion | A doc comment that opens with `This method` or `This function` |

## Doc comments only

`docs.ini` turns these off for guides and READMEs, which may name a file in the repo or explain error handling in general.

| Rule | Level | Flags |
| --- | --- | --- |
| `RepoPath` | warning | A repository path such as `src/client/indexes.py`, even inside code. It renders as dead text on the published reference. |
| `GenericError` | warning | Error entries true of every call: `if the request fails`, `on a network error`. Link the error-handling guide once instead. |

Migration guides describe change between versions, so turn `TimeBound` and `ApiVersionDate` off for them. `docs.ini` shows how.

What a pattern can't check stays with the writer and the reviewer: examples that run, sync and async variants that say the same thing, section order, and links that still resolve after a rename.
