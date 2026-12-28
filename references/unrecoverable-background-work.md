# Unrecoverable Background Work

## Symptom

A job or queue consumer loses progress on process restart, repeats work after a timeout, silently drops a failed message, or leaves operators unable to tell whether work is queued, running, failed, or complete.

## Root cause

Progress exists only in process memory. The handler has no durable status, duplicate-delivery policy, retry limit, dead-letter or failure record, or recovery command.

## Wrong pattern

```text
receive message
do a long operation
ack message
```

If the process dies halfway through, the system cannot resume or explain what happened.

## Correct solution

Persist a job ID, input identity, status, attempt count, progress marker, failure reason, and timestamps. Make consumption idempotent and acknowledge only after the durable success boundary. Use bounded retries with backoff, a dead-letter/failure record, and an operator or automated resume path. Long-running work should expose queued, processing, completed, partially failed, failed, or cancelled states.

## When consistency may be relaxed

Background projections and notifications may arrive later, but the system must preserve a durable record of pending or failed work. Core business effects need idempotent recovery rather than best-effort fire-and-forget.

## Verification

- Process restart during work leaves a recoverable status.
- Duplicate delivery does not duplicate the core effect.
- Retry limits and backoff are bounded and observable.
- Failed work reaches a dead-letter or repair path.
- Resume starts from a durable progress marker rather than repeating unsafe work blindly.

## Example

An import job records its batch range and status before processing. A crash leaves the batch `PROCESSING` with an attempt count; recovery marks it retryable or failed and resumes safely with the same idempotency key.

## Related pitfalls

- `unbounded-batch-ingestion.md`
- `idempotency-and-retries.md`
- `external-call-reliability.md`
