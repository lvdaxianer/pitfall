# Full Read Followed by In-Memory Pagination

## Symptom

The application queries all matching rows, creates all response objects, and only then applies `slice`, `subList`, offset arithmetic, or an equivalent in-memory page operation. Memory, database transfer, mapping time, and response latency grow with the total dataset rather than the requested page.

## Root cause

Pagination was treated as a presentation concern instead of a database query boundary. The database never receives the page size or offset, so it cannot limit work early.

## Wrong pattern

```text
allRows = repository.findAllMatching(scope)
allCards = allRows.map(toCard)
pageItems = allCards.slice((page - 1) * size, page * size)
```

## Correct solution

Pass a validated `page` and `pageSize` into a database-level pageable query with a deterministic sort. Map only the returned page and use the database count for pagination metadata.

```text
pageRequest = PageRequest(page - 1, boundedSize, orderByStableUniqueKeyDesc)
page = repository.findPage(scope, pageRequest)
return PageResponse(map(page.items), page.number, page.size, page.total)
```

Keep the total count and page items from the same scope and filter. Clamp or reject invalid values at the boundary rather than allowing negative offsets or unbounded sizes.

## When to split versus batch

Database pagination applies to the primary list. After retrieving the current page, batch any required small relations using only the current page's IDs. Do not fetch all relation rows merely because the primary query is paged.

## Verification

- A large fixture returns only the requested page rows from the repository method.
- Page 1, a middle page, and an out-of-range page have correct items and metadata.
- Stable ordering is explicit and includes a unique tie-breaker.
- Empty results report an empty item list and consistent total/page metadata.
- Repository calls do not use an unbounded list method in the list path.

## Example

Recent projects and recent activities on a dashboard are separate pages. Each query uses its own pageable request and total count; neither loads every project or audit record before displaying three cards.

## Related pitfalls

- `n-plus-one.md`
- `weak-boundary-verification.md`
