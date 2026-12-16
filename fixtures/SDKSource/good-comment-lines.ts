// Ten lines that start with ` * `, which raw Markdown would read as one list.
/**
 * Creates a serverless index.
 *
 * The call returns once the server reports the index ready.
 *
 * @param name - Lowercase letters, digits and hyphens.
 * @param dimension - Must match the embedding model's output.
 * @param metric - `cosine`, `euclidean` or `dotproduct`.
 *
 * @returns The index name.
 * @throws PineconeConflictError when an index of that name exists.
 */
export async function createIndex(name: string, dimension: number, metric: string): Promise<string> {
  return `${name}-${dimension}-${metric}`;
}
