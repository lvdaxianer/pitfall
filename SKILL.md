---
name: pitfall-skill
description: Record and reuse engineering pitfalls and their verified solutions. Use this skill whenever a user asks to document a pitfall, says something is a “坑”, investigates a recurring bug or inefficient pattern, asks why an implementation is wrong, or wants to preserve a lesson learned. Route each distinct pitfall to its own reference file; do not limit the skill to a programming language, framework, database, or frontend/backend domain.
---

# Pitfall Skill

This skill is a durable notebook of engineering traps. It is not a governance framework and it is not tied to a particular language. Its job is to make a previously discovered failure mode easy to recognize and solve next time.

## Core rule

Treat every materially different pitfall as one independent reference. Do not put unrelated pitfalls into one large document. When a problem contains several independent traps, read or create several references and keep their boundaries explicit.

Never call SQL, a repository, HTTP/RPC, or object storage from inside a `for`, `foreach`, `map`, or per-item mapper callback. Collect the IDs first, perform scoped batch reads, and aggregate/assemble the result in memory. Running many single-item calls concurrently is still not batch processing.

## Routing

Read only the references that match the current problem. Use these references as the initial index:

| Signal in the problem | Reference |
| --- | --- |
| A loop performs one database/API/storage read per item | `references/n-plus-one.md` |
| The system loads everything and then uses `slice`, `subList`, or equivalent in memory | `references/memory-pagination.md` |
| A list/card endpoint returns full content, files, or configuration before the user opens detail | `references/eager-detail-loading.md` |
| Several resources are forced into one oversized endpoint even though they have different lifecycles | `references/unnecessary-interface-merge.md` |
| Resources cannot be split, but the implementation still queries one ID at a time | `references/missing-batch-assembly.md` |
| A statistics/summary endpoint loads detail rows instead of using aggregate queries | `references/detail-read-for-statistics.md` |
| A transaction includes slow I/O, remote calls, file work, or a long loop and holds locks/connections too long | `references/long-transaction.md` |
| A retry, webhook, or duplicate request can create the same business effect twice | `references/idempotency-and-retries.md` |
| An ID query or batch operation does not enforce tenant, owner, or authorization scope at the data boundary | `references/authorization-scope-leak.md` |
| Callers depend on raw exception text or internal details because public errors are not stable | `references/unstable-error-contract.md` |
| A file/import loop writes rows one at a time or accumulates an unbounded batch | `references/unbounded-batch-ingestion.md` |
| A remote call has no bounded timeout, classified retry, or degradation path | `references/external-call-reliability.md` |
| Read-then-update logic has no concurrency protection and loses updates or creates duplicates | `references/read-then-update-race.md` |
| Development/test/production endpoints or secrets can be mixed by configuration fallback | `references/environment-config-contamination.md` |
| A background job relies on process memory and has no durable progress or recovery record | `references/unrecoverable-background-work.md` |

If no reference matches, create a new one rather than hiding the new pitfall in an existing reference. Use a short kebab-case English filename so references remain portable across systems; the body may be written in the user's language.

## How to use a reference

When diagnosing or changing code:

1. Identify the observed symptom and map it to one or more references.
2. Read the complete matching reference(s) before proposing a fix.
3. Confirm the reference's preconditions; do not apply a solution mechanically when the data lifecycle is different.
4. State the root cause, the smallest safe solution, and what must remain independent.
5. Verify the solution using the reference's checks. Prefer evidence from query logs, request traces, tests, measurements, or rendered behavior over assumptions.
6. If the incident reveals a new variant, append it to the matching reference only when the root cause and solution are the same. Otherwise create a new reference.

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
