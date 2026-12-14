// expect: SDKSource.DocLength
/**
 * Lists the indexes in the project.
 *
 * The client sends one request and returns every index the server lists.
 * Each entry has the name, dimension, metric, host, tags and status.
 *
 * Each entry is a plain object you can read but not change. To change an
 * index, call `configureIndex` with its name and the settings you want.
 *
 * To delete one, call `deleteIndex` with its name. To read one index without
 * listing the others, call `describeIndex` with its name.
 *
 * The result of `describeIndex` has the same shape as each entry here, so
 * code that reads one can read the other without changes.
 *
 * @returns The indexes, in the order the server lists them.
 */
export async function listIndexes(): Promise<string[]> {
  return [];
}
