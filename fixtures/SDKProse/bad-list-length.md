<!-- expect: SDKProse.ListLength -->
# What changes in this version

A flat list of ten changes, with no grouping:

- `describe_index` returns `None` for `host` until the index is ready.
- `list_indexes` returns a list instead of an iterator.
- `upsert` takes `batch_size` as a keyword argument only.
- `query` no longer accepts `top_k` above 10,000.
- `fetch` raises `NotFoundError` for an unknown namespace.
- `delete` with no arguments raises `ValueError`.
- `ApiError.reason` holds the server's reason.
- The default timeout is 30 seconds.
- The client retries a 503 three times.
- Logging goes through the `pinecone` logger.
