<!-- expect: SDKIssue.ProseBudget -->
# Batch upserts drop records past the first failed batch

## Case 1

Batch 1 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 1 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 2

Batch 2 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 2 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 3

Batch 3 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 3 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 4

Batch 4 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 4 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 5

Batch 5 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 5 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 6

Batch 6 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 6 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 7

Batch 7 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 7 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.

## Case 8

Batch 8 sends twenty records to the index. The client stops after the first failed request and returns. The records in later batches never reach the server.

- The response for batch 8 reports the count of records the server accepted.
- The caller sees no error for the batches the client skipped.
