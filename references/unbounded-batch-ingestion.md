# Unbounded Batch Ingestion

## Symptom

An import or parsing loop writes one database row at a time, holds one transaction for an entire file, or accumulates all parsed records in memory. Large inputs cause slow requests, connection exhaustion, memory pressure, partial data loss, or an all-or-nothing failure that cannot resume.

## Root cause

The implementation has no bounded buffer, batch size, transaction window, backpressure, durable progress, or failed-range recovery path.

## Wrong pattern

```text
begin transaction
for record in entireFile:
    parse(record)
    insert(record)
commit
```

Parsing and persistence are coupled, and the unit of failure is larger than the system can safely retry.

## Correct solution

Separate parse/validate from persistence. Use a bounded buffer and flush on a configurable batch size or time window, whichever comes first. Give each batch a short transaction and durable status. Record the input range, failure reason, retry count, and dead-letter or repair path. Apply backpressure when the buffer is full and use an import ID, unique business key, or idempotency key to make retries safe.

Large imports should normally become recoverable background work rather than block an interactive request.

## When consistency may be relaxed

An import may be partially complete or eventually visible if the contract exposes progress and a recoverable terminal state. It must not silently lose records or leave callers unable to determine which ranges committed.

## Verification

- Buffer, batch size, request duration, and transaction duration are bounded.
- Flush occurs at both size and time-window boundaries.
- One failed batch does not discard successful batches.
- Retry and resume do not duplicate committed records.
- Progress reaches a durable completed, partially failed, failed, or cancelled state.

## Example

Import 10,000 records in batches of 200 with a bounded queue. Commit each batch, persist its range and status, and resume from the first failed range after repair.

## Related pitfalls

- `long-transaction.md`
- `idempotency-and-retries.md`
- `unrecoverable-background-work.md`
