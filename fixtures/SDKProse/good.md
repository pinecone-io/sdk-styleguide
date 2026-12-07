# Upsert records in batches

The client sends records to an index in batches. Pass `batch_size` to set how many records go in each request.

## Retry behavior

The client retries a failed request three times, with exponential backoff between attempts. After the last attempt it raises the error the server returned.

- Pass `max_retries=0` to turn retries off.
- **Timeouts.** The `timeout` argument covers one attempt, not the whole call.
- To retry on your own schedule, catch the exception and call `upsert` again.

| Argument | Default |
| --- | --- |
| `batch_size` | 100 |
| `max_retries` | 3 |

See the [namespaces guide](https://docs.pinecone.io/guides/index-data/indexing-overview) for how records group inside an index.
