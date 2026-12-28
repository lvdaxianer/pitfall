# Pitfall

An open, language-agnostic collection of engineering pitfalls and verified solutions.

Each pitfall has its own reference document so a recurring problem can be recognized, understood, and solved without tying the guidance to a specific language, framework, database, or frontend/backend stack.

## Structure

```text
SKILL.md
references/
  n-plus-one.md
  memory-pagination.md
  eager-detail-loading.md
  unnecessary-interface-merge.md
  missing-batch-assembly.md
  detail-read-for-statistics.md
  shared-ui-state.md
  weak-boundary-verification.md
  long-transaction.md
```

Every reference records the symptom, root cause, wrong pattern, correct solution, boundary conditions, example, and verification approach.

## Use

Read `SKILL.md` first. It routes a problem to the relevant reference document. If a new pitfall does not match an existing reference, add a new focused reference instead of merging unrelated problems into one document.
