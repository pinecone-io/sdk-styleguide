<!-- expect: SDKProse.SentenceLength SDKProse.ParagraphLength SDKProse.BulletSentences SDKProse.InlineList -->
# Long passages

The client reads the API key from the environment, builds a session with the configured proxy and timeout, opens a connection pool sized to the thread count, and then sends each request through that pool until the batch finishes or an attempt fails for good.

The client sends one request. It waits for the reply. It checks the status. It returns the records.

- First sentence here. Second sentence here. Third sentence here. Fourth sentence here.

The call accepts three shapes: a list of tuples; a list of dicts; a list of record objects; or a pandas frame.
