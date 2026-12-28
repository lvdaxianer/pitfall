# Unnecessary Interface Merge

## Symptom

Several concepts are forced into one endpoint because “one request is simpler,” even though they have different refresh cycles, failure modes, permissions, payload sizes, or user actions. A small card request becomes coupled to statistics, options, detail, history, or storage content.

## Root cause

Request count was optimized in isolation while lifecycle boundaries were ignored. The implementation treats fewer endpoints as automatically better, even when one slow or failing resource blocks unrelated content.

## Wrong pattern

```text
GET /page
  -> cards
  -> counts
  -> selector options
  -> full detail
  -> history
```

This creates a large response contract and makes every consumer pay for data it may not display.

## Correct solution

Split by lifecycle and user intent:

- `card/list`: bounded fields needed for the initial list.
- `summary/stats`: independent aggregates or dashboard metrics.
- `options`: compact selector values, loaded when the selector is needed.
- `detail`: full content after explicit open.
- `history/versions`: loaded when the history view is opened.

The client may request several endpoints in parallel on page entry. The important boundary is independent failure and loading behavior, not an artificial goal of exactly one request.

## When to split versus batch

Split when data has a different lifecycle or can fail independently. Keep one endpoint when the data is small, always required together, has the same authorization boundary, and can be queried in a bounded way. Within a retained endpoint, batch all same-page relations and assemble them in memory.

## Verification

- Each response contains only the fields its consumer needs.
- A failure in stats/options/detail does not blank unrelated cards.
- Explicit detail/history requests are absent until their UI is opened.
- API documentation states the purpose and loading boundary of each route.

## Example

Dashboard stats, recent projects, and recent activities are three independent resources. The page can display successful projects even when activities fail and can refresh one section without reloading the others.

## Related pitfalls

- `eager-detail-loading.md`
- `detail-read-for-statistics.md`
- `shared-ui-state.md`
