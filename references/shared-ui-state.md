# Shared Loading, Error, or Stale Response State

## Symptom

A page contains independent resources, but one shared loading flag, error message, or request lifecycle controls all of them. A failure in one section hides successful data, a retry reloads unrelated sections, or an older response overwrites a newer selection.

## Root cause

The state model follows the page instead of the resource boundary. Request identity and ownership are not tracked per section or per selected resource.

## Wrong pattern

```text
page.loading = true
Promise.all([loadStats(), loadProjects(), loadActivities()])
page.error = anyFailure
```

Using `Promise.all` is not inherently wrong, but making its combined result the only state means one failure controls unrelated UI. Likewise, a request without a generation/resource guard can commit stale data.

## Correct solution

Give each resource its own `loading`, `error`, `data`, and retry action. Track a request sequence or resource ID. Apply a response only when it still belongs to the current request and selection. Preserve successful data during a refresh and keep detail failure local to the opened item.

## When to split versus batch

Split UI state when resources can refresh or fail independently. Batch backend data only when it belongs to the same bounded response. Independent state does not require serial requests; independent requests can run in parallel.

## Verification

- One-section failure leaves other successful sections visible.
- A single-section refresh does not reset unrelated data.
- A retry targets the failed section only.
- Delayed response A cannot overwrite newer response B.
- Loading and error messages are associated with the correct region/resource.

## Example

Dashboard stats, projects, and activities each have separate state and retry actions. Selecting a different session or opening a different detail drawer invalidates the previous request generation.

## Related pitfalls

- `unnecessary-interface-merge.md`
- `eager-detail-loading.md`
- `weak-boundary-verification.md`
