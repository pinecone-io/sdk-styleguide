# Run the examples

Start with `examples/quickstart.py`, which creates an index and queries it.

If the request fails, the client raises an exception; the [error-handling guide](https://docs.pinecone.io/troubleshooting/error-handling) lists them.

Set `grpc_scheme` when traffic goes through a plaintext gateway or your own proxy.
