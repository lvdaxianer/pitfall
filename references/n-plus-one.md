# N+1 Query or Call

## Symptom

A list of `N` items causes approximately `N` additional database queries, HTTP calls, storage lookups, or other remote operations. The page looks correct with a few rows but becomes slow and expensive as the result grows.

## Root cause

The list mapper performs I/O. It receives one item, asks another system for related data, maps the result, and repeats the process. The loop hides the multiplicative cost.

## Wrong pattern

```text
rows = queryPage()
for row in rows:
    row.related = queryRelated(row.relatedId)
```

Changing the loop syntax, adding a cache without a clear consistency policy, or increasing the connection pool does not remove the query-boundary problem.

## Correct solution

Collect the related IDs from the current page, issue one scoped batch read, build an in-memory map, and map rows without I/O:

```text
rows = queryPage()
ids = distinctNonNullIds(rows)
relatedById = ids.isEmpty ? {} : batchQuery(ids, scope)
return rows.map(row => map(row, relatedById[row.relatedId]))
```

Return immediately for an empty page. Keep platform, tenant, owner, and authorization filters on the batch query; an ID set alone is not a security boundary.

## When to split versus batch

Split the endpoint when the related data is not required to render the card, has a different lifecycle, is large, or is only needed after an explicit user action. Batch when the relation is small, required for the current page, and can be represented as a bounded summary.

## Verification

- Empty page: zero relation reads.
- One row and many rows: the number of relation reads is constant, not proportional to row count.
- Cross-scope IDs: unrelated data is excluded.
- Query/request tracing: no repository, remote, or storage call occurs inside the mapper loop.

## Example

A project card may need a workspace count. Query the current page of projects, group/count workspaces by project ID once, and assemble counts in memory. Do not query workspaces separately for every project card.

## Related pitfalls

- `memory-pagination.md`
- `missing-batch-assembly.md`
- `eager-detail-loading.md`
