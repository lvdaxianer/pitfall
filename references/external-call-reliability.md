# Unbounded or Unclassified External Calls

## Symptom

A remote call hangs while holding request resources, retries immediately and creates a retry storm, or marks local state successful before the external system confirms success. One dependency failure cascades into unrelated features.

## Root cause

The integration has no explicit timeout, error classification, bounded retry policy, idempotency strategy, or degradation/reconciliation path. All failures are treated as transient or all are treated as permanent.

## Wrong pattern

```text
while not successful:
    callRemote()
markLocalStateSuccessful()
```

## Correct solution

Set connect, read, and total operation timeouts. Classify timeout, rate limit, authentication failure, business rejection, malformed response, and unknown failure separately. Use bounded retries with exponential backoff and jitter only for retryable failures. Add a circuit breaker, bulkhead, queue, or load-shedding boundary where appropriate. Keep local state as pending/failed until success is known, or define reconciliation and compensation explicitly. Validate external response schemas and make the operation idempotent.

## When consistency may be relaxed

Analytics, recommendations, notifications, and derived projections may degrade or catch up later. Authentication, payment, authorization, ownership, and irreversible changes should fail closed or use a durable recovery workflow.

## Verification

- Slow and unavailable dependencies release resources within a bounded time.
- Retries stop at a bounded count and use backoff with jitter.
- Non-retryable failures are not retried blindly.
- Duplicate retries cannot duplicate the external or local effect.
- Dependency failure follows a documented degrade, queue, fail-open, or fail-closed policy.

## Example

Submit an external synchronization request with a timeout and idempotency key. Persist `SYNC_PENDING`, enqueue a retryable job after commit, and reconcile uncertain outcomes instead of holding the original database transaction open.

## Related pitfalls

- `long-transaction.md`
- `idempotency-and-retries.md`
- `unstable-error-contract.md`
