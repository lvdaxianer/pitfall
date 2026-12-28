# Missing Batch Query and In-Memory Assembly

## Symptom

The design correctly decides to keep one endpoint, but the implementation still calls a repository, API, or storage service once per response item. The endpoint is “single” from the client's perspective while remaining N+1 on the server.

## Root cause

The team solved interface count but not data-access shape. The mapper receives an object at a time and has no explicit phase for collecting IDs, batching reads, and assembling the result.

## Wrong pattern

```text
items = queryPage()
return items.map(item => {
    related = repository.findById(item.relatedId)
    return combine(item, related)
})
```

## Correct solution

Use a three-phase boundary:

1. Read the primary page.
2. Collect distinct non-null IDs and perform one scoped batch read per relation type.
3. Convert batch results to maps and assemble response objects without I/O.

Do not replace a loop with parallel promises/tasks if each task still performs one remote read. That only changes concurrency, not the query boundary.

## When to split versus batch

Batch compact, required, same-page metadata. Split large, optional, independently authorized, or user-triggered data. A page may therefore have multiple batch reads, one per relation type, while still avoiding per-item calls.

## Verification

- Query count is constant for 1 and many rows.
- Empty pages skip all association reads.
- Duplicate IDs are deduplicated before the batch query.
- The batch query preserves tenant/platform/owner scope.
- The response order follows the primary page order, not database return order.

## Example

For scenario template cards, batch template-skill links, prompt metadata, versions, and skill metadata for the current page. Build maps by ID, then assemble cards in template order. Keep full skill files out of the list path.

## Related pitfalls

- `n-plus-one.md`
- `eager-detail-loading.md`
- `weak-boundary-verification.md`
