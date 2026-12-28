# Eager Detail Loading

## Symptom

A list or card response includes large or sensitive fields that the screen does not need yet: full prompt text, file contents, snapshots, complete configuration, history, or nested detail objects. Opening the page is slow even when the user never opens a detail view.

## Root cause

The response shape was designed around the database entity or detail screen instead of the list's rendering contract. The implementation confuses “available on the server” with “needed now.”

## Wrong pattern

```text
list = queryCards()
return list.map(item => detailResponse(item, loadContent(item.id)))
```

Do not solve this by returning the same detail object and asking the client to ignore fields. The server still paid the query, serialization, transfer, and memory cost.

## Correct solution

Define a small card/summary DTO containing only fields required for the current view. Add an explicit detail endpoint or request that loads the large fields after the user opens the editor, drawer, preview, or diff. Keep detail loading state, error state, and retry local to the opened resource.

## When to split versus batch

Split when content is large, optional, sensitive, independently refreshed, or needed only after an action. Batch only compact metadata needed to render every item on the current page. A split endpoint and batch metadata are complementary, not competing strategies.

## Verification

- The list response excludes full content and detail-only fields.
- The detail request is absent on initial list mount and occurs on explicit open.
- Detail failure does not erase the list and exposes a local retry.
- Closing or switching resources prevents stale detail responses from overwriting the current resource.

## Example

A prompt marketplace card can return a bounded preview and version summary. The editor loads the selected version's full content only when opened.

## Related pitfalls

- `unnecessary-interface-merge.md`
- `shared-ui-state.md`
- `missing-batch-assembly.md`
