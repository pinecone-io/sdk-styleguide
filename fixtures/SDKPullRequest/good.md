## Problem

`query` ignored the `namespace` argument when `top_k` was zero, so it searched the default namespace.

## Solution

- Pass `namespace` through on every code path in `query`.
- Raise `ValueError` for `top_k=0`, which the server rejects anyway.

## User impact

```python
index.query(vector=v, top_k=0, namespace="docs")
# before: searched the default namespace
# after:  raises ValueError: top_k must be at least 1
```

## Notes for reviewers

| File | Change |
| --- | --- |
| `index.py` | Passes `namespace` through |
| `test_query.py` | Adds the zero case |

> Summary written by a review bot. Its length is not the author's. It can run on for many sentences. Vale skips it. It does not count here. Nothing in this quote is linted at all.
