# Unstable Public Error Contract

## Symptom

Clients parse exception text, framework messages, database details, or raw upstream responses. A library upgrade changes the message, users see internal details, or the frontend cannot reliably decide whether to retry, re-authenticate, fix input, or report failure.

## Root cause

Known failures are not mapped at a single public boundary. Internal exception details leak into the response, while validation, authorization, conflict, rate-limit, upstream, and unexpected failures are not distinguished by stable codes.

## Wrong pattern

```text
catch exception:
    return { message: exception.message }
```

This exposes implementation details and makes the API contract depend on exception wording.

## Correct solution

Define a stable error envelope with a machine-readable code, safe user-facing message, HTTP status, and request/trace ID. Keep structured details limited to explicitly safe fields. Map known errors centrally; record the original exception for internal diagnostics without returning stack traces, schema details, credentials, or raw upstream payloads.

Classify errors so callers can act: validation, authentication, authorization, not-found, conflict/idempotency, rate limit, upstream timeout/failure, and unexpected internal failure should not collapse into one message.

## When consistency may be relaxed

Internal diagnostic detail may be collected asynchronously, but the caller-facing error contract must remain stable at the request boundary. Security-sensitive paths should fail closed rather than return ambiguous success.

## Verification

- Every public error has a stable code, safe message, status, and trace ID.
- Framework, database, stack, and raw upstream details are absent from the response.
- Frontend or API clients can branch on codes without parsing prose.
- Trace context is cleared between requests and does not leak across async workers.

## Example

Map an upstream timeout to `UPSTREAM_TIMEOUT` with a retryable message and trace ID. Log the original exception internally, but do not return the HTTP client exception text or upstream response body.

## Related pitfalls

- `external-call-reliability.md`
- `authorization-scope-leak.md`
