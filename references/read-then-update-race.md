# Read-Then-Update Race

## Symptom

Concurrent requests both pass a read check and then create duplicates, overwrite each other's changes, exceed a quota, or perform an invalid state transition. The problem appears only under load or carefully timed retries.

## Root cause

The implementation assumes a read followed by a write is atomic even though another request can change the same resource between them. No unique constraint, version check, conditional update, lock, or serialized worker protects the invariant.

## Wrong pattern

```text
current = read(resource)
if current.status == READY:
    write(resource, PROCESSING)
```

Two callers can observe `READY` before either write commits.

## Correct solution

Choose an explicit concurrency strategy: database uniqueness, optimistic version/compare-and-swap, conditional update, pessimistic lock for a short critical section, or serialized work per key. Model valid state transitions and reject stale versions or invalid jumps. Keep the protected transaction small; do not hold a lock while waiting for remote work.

## When consistency may be relaxed

Derived counts and projections can converge later, but ownership, uniqueness, quota, approval, publication, deletion, balance, and other business invariants need an atomic or conflict-detecting write path.

## Verification

- Concurrent tests prove at most one successful invariant-changing operation.
- Stale versions receive a stable conflict response instead of silently overwriting.
- Unique and conditional constraints are tested at the database boundary.
- Lock duration excludes remote calls and expensive computation.

## Example

Two requests attempting to publish the same version use an optimistic version or conditional state update. Only one transition succeeds; the other receives a conflict and can refresh or retry according to the contract.

## Related pitfalls

- `idempotency-and-retries.md`
- `long-transaction.md`
