# Detail Reads Used for Statistics

## Symptom

A stats, counter, badge, or summary endpoint loads detail entities or an entire list and then counts or groups them in application memory. The output is small, but the work scales with every underlying row.

## Root cause

The implementation reused a detail/list query because it was convenient. It optimized the response shape but not the computation boundary.

## Wrong pattern

```text
projects = repository.findAllVisible(scope)
workspaces = repository.findAllVisible(scope)
active = tasks.filter(isActive).size
return { projectCount: projects.size, ... }
```

## Correct solution

Use database-side `count`, `sum`, `exists`, or grouped aggregate projections with the same authorization scope as the list. Keep aggregates bounded and independent from detail/card reads. If several metrics are naturally one aggregate query, group them deliberately; do not load detail rows to avoid adding a count method.

## When to split versus batch

Keep stats separate from cards when the card payload and refresh cadence differ. Batch grouped counts for the current page when a card needs a small count per item. Use a direct aggregate over the scope for global stats.

## Verification

- Stats queries return scalar or grouped projections, not full entity collections.
- Empty platforms return zero without an unnecessary ID-list query.
- Owner/tenant/platform scope is applied in the aggregate query.
- The result remains correct with a large fixture while memory use stays bounded.

## Example

Dashboard project count, workspace count, and active task count should use count/aggregate queries. A project list may separately batch workspace counts only for the projects on the current page.

## Related pitfalls

- `unnecessary-interface-merge.md`
- `memory-pagination.md`
