<!-- expect: SDKPullRequest.BulletWords SDKPullRequest.HeadingWords SDKPullRequest.CellWords SDKPullRequest.CellSentences SDKPullRequest.CellLength -->
## What this change does to the client and its query path

- Adds a namespace check to the query path in the sync client, the async client, the gRPC client, the REST client, the admin client, the inference client, and the bulk import helper that ship today. Adds the same check to the backup client, the restore client, the collection client, the namespace client, and the document client, so that every path in the package agrees on one rule. Adds tests for each of those clients, plus a shared helper module that builds the request, checks the namespace, and raises one error type with a clear message for every client in the package.

| File | Change |
| --- | --- |
| `index.py` | Adds the check. Updates the docs. Adds tests. |
| `client.py` | Passes the namespace from the client to the index, then to the request builder, then to the transport layer. The transport hands it to the retry wrapper, then to the pool, then to the socket, and on to the server. Each hop keeps it. |
| `query.py` | Passes the namespace from the query to the request builder and then to the transport and the retry wrapper and the pool and the socket. |
