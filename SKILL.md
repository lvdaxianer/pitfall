---
name: pitfall-skill
description: Record and reuse engineering pitfalls and their verified solutions. Use this skill whenever a user asks to document a pitfall, says something is a “坑”, investigates a recurring bug or inefficient pattern, asks why an implementation is wrong, or wants to preserve a lesson learned. Route each distinct pitfall to its own reference file; do not limit the skill to a programming language, framework, database, or frontend/backend domain.
---

# Pitfall Skill

This skill is a durable notebook of engineering traps. It is not a governance framework and it is not tied to a particular language. Its job is to make a previously discovered failure mode easy to recognize and solve next time.

## Core rule

Treat every materially different pitfall as one independent reference. Do not put unrelated pitfalls into one large document. When a problem contains several independent traps, read or create several references and keep their boundaries explicit.

Never call SQL, a repository, HTTP/RPC, or object storage from inside a `for`, `foreach`, `map`, or per-item mapper callback. Collect the IDs first, perform scoped batch reads, and aggregate/assemble the result in memory. Running many single-item calls concurrently is still not batch processing.

## Routing and reference guide

Read only the references that match the current problem. Each reference below solves one distinct failure mode; group them mentally, but keep their boundaries separate.

### Data access and query shape

- **`references/n-plus-one.md`** — Eliminates per-item queries or remote calls inside list mapping. Fixes it with current-page ID collection, one scoped batch read, and in-memory map assembly.
  *Signals:* a loop or `map` performs one database/API/storage read per item; 1 row and N rows produce N+1 queries.
- **`references/memory-pagination.md`** — Pushes pagination down to the database with bounded page size and deterministic ordering instead of slicing a full result set in memory.
  *Signals:* the code loads everything and then uses `slice`, `subList`, offset arithmetic, or equivalent in memory.
- **`references/missing-batch-assembly.md`** — Fixes the server-side N+1 that remains after several resources are intentionally kept in one endpoint. Introduces a three-phase boundary: primary page query, scoped batch reads per relation, I/O-free assembly.
  *Signals:* the endpoint cannot be split, yet still queries one ID at a time inside item mapping.

### API boundaries and payload shape

- **`references/eager-detail-loading.md`** — Keeps large, optional, or sensitive fields (full text, file content, snapshots, full config) out of list/card responses and loads them on explicit open via a detail endpoint.
  *Signals:* a list/card endpoint returns full content, files, or configuration before the user opens detail.
- **`references/unnecessary-interface-merge.md`** — Splits resources that have different lifecycles, refresh cadences, permissions, or failure modes into independent endpoints instead of forcing one oversized "page" endpoint.
  *Signals:* cards, stats, selector options, detail, and history are bundled into one response and one slow/failing part blocks everything.
- **`references/detail-read-for-statistics.md`** — Replaces loading detail rows and counting/grouping in application memory with database-side `count`, `sum`, `exists`, or grouped aggregate queries under the same authorization scope.
  *Signals:* a statistics, counter, badge, or summary endpoint loads full detail entities or lists to compute small numbers.

### Transactions, concurrency, and external calls

- **`references/long-transaction.md`** — Shrinks transactions to the smallest atomic state transition, moving remote calls, file I/O, and long loops outside the transaction and using status/outbox/async jobs for follow-up work.
  *Signals:* a transaction includes slow I/O, remote calls, file work, or a long loop and holds locks/connections too long.
- **`references/idempotency-and-retries.md`** — Prevents duplicate business effects from retries, double-clicks, or webhook redelivery using idempotency keys, business request IDs, unique constraints, and result replay.
  *Signals:* a retry, webhook, or duplicate request can create the same business effect twice; frontend debounce is treated as protection.
- **`references/read-then-update-race.md`** — Protects read-then-write invariants against concurrent callers using uniqueness constraints, optimistic versions/compare-and-swap, conditional updates, or short locks.
  *Signals:* read-then-update logic has no concurrency protection and loses updates, exceeds quotas, or creates duplicates.
- **`references/external-call-reliability.md`** — Makes remote integrations bounded and predictable with connect/read/total timeouts, error classification, bounded backoff-with-jitter retries, circuit breaking, and explicit degradation or reconciliation.
  *Signals:* a remote call has no bounded timeout, classified retry, or degradation path, or marks local state successful before confirmation.

### Security, configuration, and error contracts

- **`references/authorization-scope-leak.md`** — Enforces tenant, owner, or project scope at every data read/write query (including batch `IN` queries, caches, and async jobs) rather than trusting an ID list.
  *Signals:* an ID query or batch operation does not enforce tenant, owner, or authorization scope at the data boundary.
- **`references/unstable-error-contract.md`** — Replaces raw exception text with a stable error envelope containing a machine-readable code, safe message, HTTP status, and trace ID, mapped centrally by error category.
  *Signals:* callers depend on raw exception text or internal details because public errors are not stable.
- **`references/environment-config-contamination.md`** — Isolates dev/test/prod endpoints and credentials, removes unsafe production fallbacks like localhost or dev passwords, fails fast on missing required config, and injects secrets externally.
  *Signals:* development/test/production endpoints or secrets can be mixed by configuration fallback.

### Ingestion and background work

- **`references/unbounded-batch-ingestion.md`** — Replaces row-by-row inserts or whole-file single transactions with bounded buffers, size/time-window batch flushes, short per-batch transactions, backpressure, and per-batch progress records.
  *Signals:* a file/import loop writes rows one at a time, holds one transaction for the whole file, or accumulates an unbounded batch.
- **`references/unrecoverable-background-work.md`** — Persists job status, input identity, attempt count, progress markers, and failure reasons with durable acknowledgment, bounded retries, dead-letter handling, and safe resume.
  *Signals:* a background job or queue consumer relies on process memory and has no durable progress or recovery record.

If no reference matches, create a new one rather than hiding the new pitfall in an existing reference. Use a short kebab-case English filename so references remain portable across systems; the body may be written in the user's language.

## How to use a reference

When diagnosing or changing code:

1. Identify the observed symptom and map it to one or more references.
2. Read the complete matching reference(s) before proposing a fix.
3. Confirm the reference's preconditions; do not apply a solution mechanically when the data lifecycle is different.
4. State the root cause, the smallest safe solution, and what must remain independent.
5. Verify the solution using the reference's checks. Prefer evidence from query logs, request traces, tests, measurements, or rendered behavior over assumptions.
6. If the incident reveals a new variant, append it to the matching reference only when the root cause and solution are the same. Otherwise create a new reference.

When creating or updating references, keep `README.md` (English) and `README.zh-CN.md` (Chinese) reference lists in sync with this routing guide.

## Reference format

Every reference should use this structure:

```markdown
# [Pitfall title]

## Symptom
## Root cause
## Wrong pattern
## Correct solution
## When to split versus batch
## Verification
## Example
## Related pitfalls
```

The section `When to split versus batch` may be renamed to match the reference's boundary topic (for example, `When consistency may be relaxed`), as long as it explicitly states the boundary or trade-off that prevents overgeneralization.

Keep examples language-neutral where possible. If a concrete language is needed, label it as an example rather than turning the reference into a language-specific rule.

## Recording a new pitfall

When the user asks to record a new pitfall, do not merely summarize the conversation. Capture a reusable rule:

- What a maintainer would observe.
- Why the tempting implementation fails.
- What solution was actually validated.
- What trade-off or boundary prevents overgeneralization.
- How a future change can prove it did not regress.

Do not record guesses as solutions. Mark unverified ideas as hypotheses until a test, measurement, or direct inspection supports them.

## Expected response when applying the skill

Use a compact structure:

```text
Matched pitfall: [reference]
Observed risk: [specific failure mode]
Recommended solution: [specific action and boundary]
Verification: [test/measurement/check]
```

For a new record, report the created reference path and the evidence used to validate it.
