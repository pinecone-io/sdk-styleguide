<!-- expect: SDKIssue.UnglossedReference -->
# `upsert` drops the namespace on retry

The first attempt sends the namespace and the retry omits it. The same loop exists in the async client (#480).
