<!-- expect: SDKReleaseNotes.ParagraphLength SDKReleaseNotes.ParagraphSentences SDKReleaseNotes.LongParagraph SDKReleaseNotes.ParagraphWords SDKReleaseNotes.SentenceWords SDKReleaseNotes.BulletLength SDKReleaseNotes.BulletWords SDKReleaseNotes.HeadingLength SDKReleaseNotes.HeadingWords SDKReleaseNotes.CellWords SDKReleaseNotes.CellSentences SDKProse.SentenceLength -->
## Fixes

The client checks the namespace. It checks the top k. It checks the filter. It checks the vector. It checks the sparse values. It checks the metadata. It checks the timeout. It sends the request.

The async client retried a request after the caller had cancelled it, and each retry held a pooled connection until it finished. A cancelled task now stops its retries and releases the connection it held. Before this fix, a long run of cancelled queries in a busy service could hold every connection in the pool at once. New queries then waited for a free connection, and they timed out after the default wait.

The sync client and the async client both build each request from the arguments the caller passes, and both hand that request to a transport layer that owns the connection pool. The transport serializes the body, adds the auth and version headers, and sends the bytes to the index host over a pooled connection. The host replies with a body and a status code, and the transport hands both back to the client. The client then checks the status, maps any error to an exception class, and parses the body into a typed response object for the caller. Both clients share this path, so a fix to the transport or the parser reaches sync and async callers in the same release.

The client builds a request from the arguments and then hands it to the transport which serializes it and sends it to the index host and waits for the reply and then parses the reply into a response object that the caller gets back from the method after the client checks the status and the headers and the body for errors.

## A long heading that names every part of the change

## A much longer heading that names every single part of the change in this release

- The query path checks the namespace in the sync client, the async client, the gRPC client, and the REST client. It raises one error type for every client, with a message that names the argument.
- The query path checks the namespace in the sync client, the async client, the gRPC client, the REST client, the admin client, the inference client, and the bulk import helper that ship in this release of the package. The same check runs in the backup client, the restore client, the collection client, the namespace client, the document client, and the assistant client. Each of those clients builds the request through one shared helper module that checks the namespace, builds the request, and raises one error type for every client in the package.

| Call | Change |
| --- | --- |
| `query` | Checks the namespace. Checks the top k. Raises early. |
| `upsert` | Passes the namespace from the client to the index, then to the request builder, then to the transport layer. The transport hands it to the retry wrapper, then to the pool, then to the socket, and on to the server. Each hop keeps it. |
