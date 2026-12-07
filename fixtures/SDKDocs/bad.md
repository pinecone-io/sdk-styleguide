<!-- expect: SDKDocs.ServerLimits SDKDocs.StatusNumber SDKDocs.Backend SDKDocs.TimeBound SDKDocs.ApiVersionDate SDKDocs.DevHistory SDKDocs.ThisMethod -->
# Query an index

A request can hold up to 2 MB of vectors.

An invalid filter returns a 400.

The gateway rejects filters with unknown operators.

Sparse queries are not yet supported in the async client.

This client targets the 2025-10 API.

The `timeout` argument was re-added as a keyword argument.

This method returns the closest records.
