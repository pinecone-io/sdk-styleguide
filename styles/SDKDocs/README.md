# `SDKDocs`

Rules for SDK guides, READMEs and doc comments. Docs say what the SDK does and what a caller can observe, not how the server behaves at the time of writing. Use it with [`vale/docs.ini`](../../vale/docs.ini), after `SDKProse`.

| Rule | Level | Flags |
| --- | --- | --- |
| `ServerLimits` | error | `2 MB`, `96 records per request`, `100 requests per second`. Name the constraint and the error; the number will change. |
| `DevHistory` | error | `re-added as`, `was reintroduced`, `was removed and now` |
| `StatusNumber` | warning | `HTTP 403`, `returns a 404`. Callers catch exception classes, not status numbers. |
| `Backend` | warning | `backend`, `gateway`, `known bug`, `feature flag`, `additionalProperties` |
| `TimeBound` | warning | `currently`, `not yet supported`, `soon`, `is now`, `no longer accepts`, `previously` |
| `ApiVersionDate` | warning | `2026-10`. Callers pick an SDK version; API dates belong in migration guides. |
| `ThisMethod` | suggestion | A doc comment that opens with `This method` or `This function` |

Migration guides describe change between versions, so turn `TimeBound` and `ApiVersionDate` off for them. `docs.ini` shows how.

How a repo pulls doc comments out of source code for Vale is language-specific, so it stays in that repo.
