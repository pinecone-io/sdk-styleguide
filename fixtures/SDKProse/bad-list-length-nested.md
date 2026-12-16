<!-- expect: SDKProse.ListLength -->
# Index methods

The rule counts a nested list on its own, so one lead bullet over ten items still warns:

1. Control plane methods:
   - `create_index`
   - `describe_index`
   - `list_indexes`
   - `configure_index`
   - `delete_index`
   - `create_collection`
   - `describe_collection`
   - `list_collections`
   - `delete_collection`
   - `create_backup`
2. Data plane methods live on the index.
