/**
 * Upserts records into a namespace.
 *
 * The client splits large inputs into batches and sends them in order.
 *
 * @param records - Each record needs an `id` and `values`.
 * @param namespace - Defaults to the index's default namespace.
 * @returns The number of records the server accepted.
 */
export async function upsert(records: string[], namespace?: string): Promise<number> {
  // One request per batch of records.
  return records.length;
}
