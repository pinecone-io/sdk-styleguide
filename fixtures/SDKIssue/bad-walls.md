<!-- expect: SDKIssue.ParagraphSentences SDKIssue.ParagraphWords SDKIssue.SentenceWords SDKIssue.BulletWords SDKIssue.HeadingWords SDKIssue.CellWords SDKIssue.CellSentences SDKProse.SentenceLength SDKProse.ParagraphLength -->
# `query` ignores namespace when top_k is zero

The query path dropped the namespace. It did so only for a zero top k. Nobody noticed for a while. The tests did not cover it. The fix is small.

The client builds each request from the arguments the caller passes, and it hands that request to the transport layer that owns the pool. The transport serializes the request body, adds the headers, and sends the bytes to the index host over the pooled connection. The index host replies with a JSON body and an HTTP status code, and the transport hands both back to the client for parsing. The client then checks the status, maps any error to an exception class, and parses the body into the response object that the caller gets back from the method, with every field typed.

The client builds a request from the arguments and then hands it to the transport which serializes it and sends it to the index host and waits for the reply and then parses the reply into a response object that the caller gets back from the method after the client checks the status and the headers and the body for errors.

## Where the namespace is lost on the way to the server

- The client drops the namespace in the sync client, the async client, the gRPC client, the REST client, the admin client, the inference client, and the bulk import helper that ship today, in every release. The same path runs through the backup client, the restore client, the collection client, the namespace client, and the document client, so every path in the package shares the same bug today. Each of those clients builds the request through one shared helper module that checks the namespace and raises one error type with a clear message for every client in the package, sync or async.

| Case | Expected |
| --- | --- |
| Zero top k | Raises. Names the argument. Suggests a value. |
| Namespace set | The namespace goes from the client to the index, then to the request builder, then to the transport layer. The transport hands it to the retry wrapper, then to the pool, then to the socket, and on to the server. Each hop keeps it. |
