# Lists a reader can scan

Nine items, the most a list can hold:

- `describe_index` returns `None` for `host` until the index is ready.
- `list_indexes` returns a list instead of an iterator.
- `upsert` takes `batch_size` as a keyword argument only.
- `query` no longer accepts `top_k` above 10,000.
- `fetch` raises `NotFoundError` for an unknown namespace.
- `delete` with no arguments raises `ValueError`.
- `ApiError.reason` holds the server's reason.
- The default timeout is 30 seconds.
- The client retries a 503 three times.

## Grouped under lead bullets

The same ten changes, grouped:

- Index methods:
  - `describe_index` returns `None` for `host` until the index is ready.
  - `list_indexes` returns a list instead of an iterator.
- Data methods:
  - `upsert` takes `batch_size` as a keyword argument only.
  - `query` no longer accepts `top_k` above 10,000.
  - `fetch` raises `NotFoundError` for an unknown namespace.
  - `delete` with no arguments raises `ValueError`.
- Errors and retries:
  - `ApiError.reason` holds the server's reason.
  - The default timeout is 30 seconds.
  - The client retries a 503 three times.
- Logging goes through the `pinecone` logger.

## A nested list followed by more items

- `create_index` takes:
  - `name`
  - `dimension`
  - `metric`
  - `spec`
  - `deletion_protection`
  - `tags`
- `describe_index` returns the index.
- `list_indexes` returns every index.
- `configure_index` changes replicas and tags.
- `delete_index` removes the index.
- `has_index` checks a name.

## Split under subheadings

### Index methods

- `create_index`
- `describe_index`
- `list_indexes`
- `configure_index`
- `delete_index`

### Collection methods

- `create_collection`
- `describe_collection`
- `list_collections`
- `delete_collection`
- `create_backup`

## Long nested lists

1. Create the index.
   - Pick a name.
   - Pick a metric.
   - Pick a cloud and region.
   - Set deletion protection.
2. Load the data.
   - Read the source file.
   - Split it into batches.
   - Upsert each batch.
   - Check the record count.
3. Query the index.
   - Embed the question.
   - Send the query.
   - Read the matches.

## Code and generated lists

A list inside a code fence is code, not prose:

```markdown
- one
- two
- three
- four
- five
- six
- seven
- eight
- nine
- ten
```

An indented code block inside an item is code:

- Run the sample, which prints:

      - index-1
      - index-2
      - index-3
      - index-4
      - index-5
      - index-6
      - index-7
      - index-8
      - index-9
      - index-10

- Delete the sample indexes.

An HTML comment or a blockquote ends a list, even with no blank line before it:

- `create_index`
- `describe_index`
- `list_indexes`
- `configure_index`
- `delete_index`
<!-- Data plane methods -->

- `upsert`
- `query`
- `fetch`
- `update`
- `delete`
> Both groups retry on a 503.

- `list`
- `list_paginated`
- `describe_index_stats`

A list with items separated by blank lines and continued across lines:

- First item.
  Continued here.

- Second item.

- Third item.

## What's Changed

* Add namespace aliases by a contributor in a linked pull request
* Fix retries on 503 by a contributor in a linked pull request
* Pin the API version by a contributor in a linked pull request
* Add a timeout to `fetch` by a contributor in a linked pull request
* Drop Python 3.8 by a contributor in a linked pull request
* Document bulk import by a contributor in a linked pull request
* Add `list_backups` by a contributor in a linked pull request
* Fix `repr` of `Document` by a contributor in a linked pull request
* Raise on an unknown `metric` by a contributor in a linked pull request
* Speed up `upsert` by a contributor in a linked pull request
