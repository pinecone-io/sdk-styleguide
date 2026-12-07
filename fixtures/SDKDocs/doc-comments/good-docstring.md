Create a serverless index and wait until it is ready.

The call blocks until the index can serve queries. Pass `timeout` to stop waiting sooner.

Args:

- `name`: The index name, such as `"product-catalog"`.
- `dimension`: The length of each vector, such as `1536`.

Returns: the new index, with its host and status.

Raises: `ForbiddenError` if the project has reached its index quota.
