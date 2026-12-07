# Query an index

`query` returns the records closest to a vector. Pass `top_k` to set how many come back.

```python
results = index.query(vector=[0.1, 0.2, 0.3], top_k=5, namespace="docs")
```

## Errors

If the request is larger than the server accepts, `query` raises `RequestTooLargeError`. Split the request and try again.

## Filters

Pass `filter` to limit the search to records whose metadata matches. See the [filtering guide](https://docs.pinecone.io/guides/search/filter-by-metadata) for the operators.
