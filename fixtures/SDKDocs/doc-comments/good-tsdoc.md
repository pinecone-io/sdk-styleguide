Upserts records into a namespace.

The client splits large inputs into batches and sends them in order.

@param records - The records to write, each with an `id` and `values`.

@param namespace - The namespace to write to, such as `"articles-en"`.

@returns The number of records the server accepted.
