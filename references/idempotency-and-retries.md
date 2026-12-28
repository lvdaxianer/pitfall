# Missing Idempotency on Retriable Actions

## Symptom

A client timeout, user double-click, webhook redelivery, queue retry, or network retry creates duplicate business effects: duplicate orders, jobs, messages, imports, payments, publications, or state transitions.

## Root cause

The system assumes the caller will send a request once. Frontend debounce, disabled buttons, and an in-memory “already running” flag are treated as backend guarantees, but they disappear during retries, failover, process restarts, or concurrent callers.

## Wrong pattern

```text
receive request
insert business row
return response
```

There is no idempotency key, unique business request ID, deduplication record, or safe replay behavior.

## Correct solution

Define duplicate behavior for every retriable data-changing action. Accept an idempotency key or business request ID, scope it to the correct tenant and operation, persist it with the result, and return the original result on a repeated request. Use unique constraints or conditional state transitions where they protect the invariant. Make webhook and job consumers deduplicate before applying effects.

Idempotency storage needs an explicit retention period, uniqueness scope, conflict behavior, and response replay policy. A retry must not silently create a second core effect.

## When consistency may be relaxed

Non-critical notifications or derived projections may be de-duplicated asynchronously, but the core operation still needs a stable identity or a safe repeated state transition. Do not use eventual consistency as an excuse to duplicate money, permissions, ownership, or irreversible actions.

## Verification

- The same key sent twice returns the same effect/result.
- Concurrent duplicate requests create at most one core effect.
- A failed request can be retried without creating a duplicate.
- Different tenants or operations cannot reuse one another's idempotency records.
- Webhook and queue redelivery tests cover duplicate and out-of-order delivery.

## Example

A “start synchronization” endpoint stores a request ID and `SYNC_PENDING` record in a short transaction. Repeating the request returns the existing synchronization task instead of creating another task.

## Related pitfalls

- `long-transaction.md`
- `external-call-reliability.md`
- `unrecoverable-background-work.md`
