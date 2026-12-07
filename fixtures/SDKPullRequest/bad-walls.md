<!-- expect: SDKPullRequest.ParagraphSentences SDKPullRequest.ParagraphWords SDKPullRequest.SentenceWords SDKProse.SentenceLength SDKProse.ParagraphLength -->
## Problem

The query path dropped the namespace. It did so only for a zero top k. Nobody noticed for a while. The tests did not cover it. The fix is small.

The client builds each request from the arguments the caller passes, and it hands that request to the transport layer that owns the pool. The transport serializes the request body, adds the headers, and sends the bytes to the index host over the pooled connection. The index host replies with a JSON body and an HTTP status code, and the transport hands both back to the client for parsing. The client then checks the status, maps any error to an exception class, and parses the body into the response object that the caller gets back from the method, with every field typed.

The client builds a request from the arguments and then hands it to the transport which serializes it and sends it to the index host and waits for the reply and then parses the reply into a response object that the caller gets back from the method after the client checks the status and the headers and the body for errors.
