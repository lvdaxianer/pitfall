# Long Transaction

## Symptom

A database transaction stays open while the application performs remote API calls, object-storage operations, file processing, user-driven waits, large loops, or slow computation. Connections and locks remain occupied, other requests queue behind them, and timeout/deadlock or connection-pool exhaustion risk grows with work duration.

## Root cause

The transaction boundary was placed around an entire business workflow instead of the smallest database state transition that must be atomic. The implementation assumes that maximum consistency requires every step to run in one ACID transaction.

## Wrong pattern

```text
begin transaction
  load rows
  call remote service
  read/write files
  process a large collection
  update several states
commit
```

`readOnly` does not make a slow transaction harmless. A transaction that performs only reads can still occupy a connection and hold an isolation snapshot for too long.

## Correct solution

Keep the transaction short and explicit:

1. Read the minimum state needed for the decision.
2. Perform remote I/O, file work, and expensive computation outside the transaction.
3. Open a short transaction only to apply the validated state transition or persist an event/outbox record.
4. Make the follow-up operation idempotent and retryable.
5. Store status, version, timestamp, or a request key so eventual progress is observable.

Use asynchronous jobs, an outbox, a durable workflow state machine, optimistic version checks, or compensation when the workflow spans multiple systems. Prefer a bounded consistency window over holding a database transaction across unreliable work.

## When consistency may be relaxed

It is acceptable to trade some freshness or cross-system immediacy when the business operation explicitly allows eventual consistency: dashboard counts, search indexes, notifications, projections, caches, derived summaries, and background synchronization are common examples.

Do not relax invariants merely for speed. Balances, permissions, uniqueness, ownership, security decisions, irreversible state transitions, and user-visible commitments require a clear atomic boundary or an explicitly designed workflow/compensation protocol.

## Verification

- Transaction timing excludes remote calls, file operations, and long loops.
- Connection/lock occupancy remains bounded under slow downstream services.
- Failure after the short commit can be retried without duplicate effects.
- Version, status, idempotency key, or outbox state makes eventual progress observable.
- Tests cover timeout, retry, duplicate delivery, concurrent update, and partial failure.
- The documented consistency window and non-relaxable invariants are explicit.

## Example

When synchronizing a project or workspace with an external service, commit a `SYNC_PENDING` state and an idempotent job record in a short transaction. Perform the remote synchronization after commit, then update `SYNC_SUCCEEDED` or `SYNC_FAILED` in another short transaction. Do not keep the original database transaction open while waiting for the remote service.

## Related pitfalls

- `shared-ui-state.md`
- `detail-read-for-statistics.md`
