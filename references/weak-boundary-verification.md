# Weak Query-Boundary Verification

## Symptom

A change is described as “batching,” “pagination,” or “lazy loading,” but tests cover only one happy-path row. Regressions reintroduce per-item calls, empty-page queries, cross-scope leakage, unstable ordering, or eager detail reads.

## Root cause

The test asserts returned values without asserting the boundary that produced them. Query count, request timing, payload shape, and failure isolation are left implicit.

## Wrong pattern

```text
assert response.items == expected
```

This can pass even when the implementation made one query per item or loaded every detail field.

## Correct solution

For each list/summary/detail boundary, test the smallest matrix that proves the contract:

- Empty page: no association/detail reads.
- One item and many items: fixed query count.
- Maximum supported page: bounded data access.
- Page boundaries and stable order.
- Cross-tenant/platform/owner IDs: no leakage.
- List payload excludes detail-only fields.
- Explicit detail open triggers the detail read.
- One section or detail request fails: local retry and unrelated data remain usable.
- Delayed old response: cannot overwrite current state.

Use repository mocks for invocation counts where appropriate and integration/controller tests for real pagination, envelope, authorization, and serialization behavior.

## When to split versus batch

Verification must reflect the chosen boundary. A split endpoint needs tests proving it is not called early; a batched endpoint needs tests proving it is called once per relation type, not once per row.

## Verification

Record the command, test scope, and evidence. A passing test is insufficient if it does not exercise the relevant boundary. Add query tracing or an inventory scan when static review cannot reliably detect hidden calls.

## Example

For a dashboard, verify database page requests for projects and activities, aggregate stats, empty platforms, page 2 ordering, and independent frontend failure/retry. Do not rely only on the rendered presence of three cards.

## Related pitfalls

- `n-plus-one.md`
- `memory-pagination.md`
- `shared-ui-state.md`
