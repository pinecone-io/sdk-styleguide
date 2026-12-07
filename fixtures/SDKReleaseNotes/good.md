This release adds sparse vector support to `query` and fixes a retry bug in the async client.

## Upgrading

```bash
pip install --upgrade "pinecone==10.4.0"
```

## What's new

- **Sparse queries.** `query` accepts `sparse_vector` alongside `vector`. See the [sparse search guide](https://docs.pinecone.io/guides/search/sparse-search).
- **Typed responses.** `describe_index` returns a typed object, so editors complete its fields.

## Fixes

The async client retried a request after the caller had cancelled it. A cancelled task now stops its retries. The client also closes the connection it held for that request. Before this fix, a long run of cancelled queries could hold every connection in the pool. New queries then waited for a free connection until they timed out.

| Call | Change |
| --- | --- |
| `query` | Accepts `sparse_vector` |
| `describe_index` | Returns a typed object |

## What's Changed

* Add sparse query support by @octocat in https://github.com/example/sdk/commit/1a2b3c4

## New Contributors

* @octocat made their first contribution
