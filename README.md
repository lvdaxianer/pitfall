# Pitfall

[English](README.md) | [简体中文](README.zh-CN.md)

An open, language-agnostic engineering pitfall notebook and Agent Skill, pairing recurring failure modes with verified solutions.

## What this skill does

`pitfall-skill` helps an AI coding agent do two things well:

1. **Diagnose and fix known traps.** When you describe a bug, performance issue, design smell, or reliability concern, the agent matches the symptom against focused reference documents in `references/`, reads only the relevant ones, and proposes a bounded fix plus concrete verification steps.
2. **Preserve lessons learned.** When you ask to record a pitfall ("把这个坑记下来" / "record this pitfall"), the agent writes a reusable, standalone reference instead of a loose chat summary. Each pitfall captures the symptom, root cause, tempting wrong pattern, validated solution, boundary conditions, and regression checks.

It is deliberately **language-, framework-, and stack-agnostic**: the rules are about data-access shape, API boundaries, transaction scope, concurrency, and failure handling, not about a specific syntax.

## What problems it solves

Engineering lessons are easy to lose and easy to relearn the hard way:

- **Recurring failure modes in code and design reviews.** Loops that query per row, full-table reads sliced in memory, list endpoints returning full detail content, statistics computed by loading detail rows, transactions wrapping remote calls, retries creating duplicate orders, batch queries leaking cross-tenant data, and background jobs losing progress on restart.
- **Chat-only knowledge that disappears.** Root causes and fixes discovered during an incident usually stay in chat history or personal notes, so the next person (or next agent session) repeats the same investigation.
- **Fixes applied mechanically without boundaries.** Not every case should be merged or batched, and not every consistency rule can be relaxed. Every reference states *when to split versus batch* or *when consistency may be relaxed* so solutions are not overgeneralized.
- **Unverified guesses treated as facts.** Recording rules distinguish validated solutions from hypotheses and require verification through tests, query logs, traces, or measurements.

## How it works

1. `SKILL.md` is the entry point. It holds the core rules (including the hard ban on I/O inside per-item mapping loops) and routes symptoms to references.
2. The agent reads **only** the matching reference files. A problem with several independent pitfalls (for example, N+1 plus in-memory pagination) routes to several references, keeping each pitfall's boundary explicit.
3. The agent checks preconditions, explains the root cause and smallest safe fix, and verifies with evidence. Responses follow a compact structure:

```text
Matched pitfall: [reference]
Observed risk: [specific failure mode]
Recommended solution: [specific action and boundary]
Verification: [test/measurement/check]
```

4. If nothing matches, or a genuinely different pitfall appears, the agent creates a new kebab-case reference file rather than stuffing it into an unrelated document.

## How to use it

### Option 1: Install as an Agent Skill (recommended)

Clone or copy this repository into your agent's skills directory so the folder contains `SKILL.md` directly. For example:

```bash
# Kimi Code (user-level skill)
git clone <this-repo-url> ~/.kimi-code/skills/pitfall-skill

# Or project-level skill (shared with the repository)
git clone <this-repo-url> .kimi-code/skills/pitfall-skill
```

For Claude Code or other compatible agents, place the directory under `~/.claude/skills/pitfall-skill` or `.claude/skills/pitfall-skill`. If you already cloned the repo, symlink it instead so `git pull` updates the skill in place.

### Option 2: Read the references directly

You can also use `references/*.md` as a human-readable review checklist without installing anything — open the matching file and follow its *Correct solution* and *Verification* sections.

### Example prompts that trigger the skill

- "项目列表在循环里逐个查工作区数量，还查出全部再 `slice`，帮我看看怎么改。"
- "编辑页一打开就返回正文、文件、统计和历史，用户大多数只看卡片，是不是接口合并过度了？"
- "支付接口超时重试导致创建了两笔订单，把这次排查到的坑沉淀下来。"
- "This batch query only filters by `id IN (...)` without tenant scope — review it with the pitfall skill."
- "Document this pitfall as a reusable reference; keep each pitfall independent."

## What is in each reference

All 15 initial references, grouped by theme:

### Data access and query shape

- [`n-plus-one.md`](references/n-plus-one.md) — Per-item DB/API/storage calls inside list mapping; solved with current-page ID collection, one scoped batch read, and in-memory map assembly.
- [`memory-pagination.md`](references/memory-pagination.md) — Loading all rows then slicing in memory; solved with database-level bounded pagination and deterministic sorting.
- [`missing-batch-assembly.md`](references/missing-batch-assembly.md) — Single endpoint kept for good reasons, but still querying per item internally; solved with a three-phase batch-and-assemble boundary.

### API boundaries and payload shape

- [`eager-detail-loading.md`](references/eager-detail-loading.md) — List/card responses carrying full content, files, or full config; solved with small summary DTOs and on-demand detail endpoints.
- [`unnecessary-interface-merge.md`](references/unnecessary-interface-merge.md) — Forcing cards, stats, options, detail, and history into one oversized endpoint despite different lifecycles; solved by splitting by user intent and lifecycle.
- [`detail-read-for-statistics.md`](references/detail-read-for-statistics.md) — Computing counts/summaries by loading detail rows; solved with scoped database aggregate queries (`count`, `sum`, `group by`).

### Transactions, concurrency, and external calls

- [`long-transaction.md`](references/long-transaction.md) — Remote calls, file work, or long loops inside a DB transaction; solved with short transactions, state machines, outbox/async jobs, and explicit consistency boundaries.
- [`idempotency-and-retries.md`](references/idempotency-and-retries.md) — Retries, double-clicks, or webhook redelivery causing duplicate effects; solved with idempotency keys, unique constraints, and response replay.
- [`read-then-update-race.md`](references/read-then-update-race.md) — Non-atomic read-check-write losing updates or exceeding quotas under concurrency; solved with uniqueness, optimistic versions, conditional updates, or short locks.
- [`external-call-reliability.md`](references/external-call-reliability.md) — Remote calls without timeouts, retry classification, or degradation; solved with bounded timeouts, classified backoff retries, circuit breaking, and reconciliation.

### Security, configuration, and error contracts

- [`authorization-scope-leak.md`](references/authorization-scope-leak.md) — Trusting ID lists without tenant/owner filtering at the data boundary; solved by propagating and enforcing scope in every query, cache key, and job.
- [`unstable-error-contract.md`](references/unstable-error-contract.md) — Returning raw exception messages to callers; solved with a stable error envelope (code, safe message, status, trace ID) and central mapping.
- [`environment-config-contamination.md`](references/environment-config-contamination.md) — Config fallbacks mixing dev/test/prod endpoints or secrets; solved with explicit environment isolation, fail-fast startup checks, and secret managers.

### Ingestion and background work

- [`unbounded-batch-ingestion.md`](references/unbounded-batch-ingestion.md) — Row-by-row inserts or whole-file transactions during imports; solved with bounded buffers, size/time flushes, short batch transactions, and durable batch status.
- [`unrecoverable-background-work.md`](references/unrecoverable-background-work.md) — Jobs tracking progress only in memory; solved with persisted status/progress, idempotent consumption, bounded retries, dead-letter handling, and resume.

## Repository structure

```text
SKILL.md                 # Skill entry point: core rules, routing guide, recording rules
README.md                # English documentation (this file)
README.zh-CN.md          # 中文说明文档
references/              # One focused Markdown document per pitfall
evals/
  evals.json             # Evaluation scenarios and expected behaviors for the skill
```

Every reference follows a shared structure:

```markdown
# [Pitfall title]
## Symptom
## Root cause
## Wrong pattern
## Correct solution
## When to split versus batch   # or a boundary section such as "When consistency may be relaxed"
## Verification
## Example
## Related pitfalls
```

## Adding a new pitfall

1. Check the routing guide in `SKILL.md` — if an existing reference has the same root cause and solution, append a variant or example there instead of duplicating it.
2. Otherwise create `references/<short-kebab-case-name>.md` using the structure above, written in your preferred language and kept language-neutral where possible.
3. Only record verified solutions; label unverified ideas as hypotheses.
4. Update the routing guide in `SKILL.md` and the reference lists in both `README.md` and `README.zh-CN.md`.
5. Add a scenario to `evals/evals.json` if the pitfall represents a distinct triggering pattern.
