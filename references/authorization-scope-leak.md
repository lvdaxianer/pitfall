# Authorization or Tenant Scope Leak

## Symptom

A caller can read or change another tenant's, owner's, project's, or organization's resource by guessing an ID, passing a mixed ID list, invoking a batch route, or reaching an internal/admin path. The endpoint may work correctly for normal data while leaking only under cross-scope inputs.

## Root cause

Authorization is checked only in the controller, only for the first resource, or only before a batch query. The repository query then trusts IDs without carrying tenant, owner, organization, or permission scope into the data boundary.

## Wrong pattern

```text
authorize(currentUser, firstId)
rows = repository.findAllById(requestedIds)
return rows
```

An ID set is not an authorization boundary.

## Correct solution

Establish the caller and scope at the entrypoint, propagate it through services and asynchronous work, and enforce it in every read/write query. Batch methods must receive the scope as an explicit parameter. For batch updates, authorize every affected resource and reject or report unauthorized items according to a documented contract. Include tenant identity in cache keys, messages, logs, and metrics where shared infrastructure could mix data.

## When consistency may be relaxed

Freshness can be relaxed for projections or caches, but authorization cannot be eventually checked after data has already been returned or changed. Security and ownership boundaries must fail closed.

## Verification

- A valid ID from another tenant/owner returns not-found or a stable authorization error.
- Mixed-scope batch IDs cannot return or mutate out-of-scope items.
- Admin and ordinary-user paths have explicit, separate authorization tests.
- Async jobs and cache/message paths preserve the original scope.

## Example

A batch query for current-page related records must filter by both `platformId` and the collected IDs. Querying only `WHERE id IN (...)` can expose an unrelated platform's record.

## Related pitfalls

- `missing-batch-assembly.md`
- `idempotency-and-retries.md`
