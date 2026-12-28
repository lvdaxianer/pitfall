# Pitfall（工程踩坑经验库 Skill）

[English](README.md) | [简体中文](README.zh-CN.md)

一个开放、与语言和框架无关的工程坑记录库，同时也是一个可直接给 AI 编程助手使用的 Agent Skill：把反复出现的工程陷阱和**经过验证的解决方案**一一对应地沉淀下来。

## 这个 Skill 是干什么的

`pitfall-skill` 主要帮 AI 编程助手做好两件事：

1. **识别并解决已知的坑。** 当你描述一个 bug、性能问题、接口设计坏味道或稳定性隐患时，助手会按症状匹配 `references/` 下对应的专题文档，只读取相关的坑记录，给出有边界约束的修复方案和可执行的验证方式。
2. **把踩坑经验留下来复用。** 当你要求“把这个坑记下来 / 沉淀一下经验”时，助手不会随便写一段聊天记录摘要，而是按统一模板新增一篇独立的 reference，记录现象、根因、诱惑性的错误写法、已验证的正确方案、适用边界和回归验证方法。

它刻意做到**不绑定具体语言、框架、数据库或前后端技术栈**：关注的是数据访问形态、接口边界、事务范围、并发与失败处理这些通用规律，而不是某门语言的语法细节。

## 能解决什么问题

工程经验很容易丢失，也很容易一次次用昂贵的代价重新学到：

- **代码和方案评审中反复出现的典型故障。** 比如循环里逐条查库（N+1）、查出全表再内存分页、列表接口提前返回完整正文/文件、统计接口读出明细行再内存计数、事务里调远程接口导致连接池耗尽、重试导致重复下单、批量查询没带租户条件造成越权、后台任务重启后进度丢失等。
- **只留在聊天记录里的经验。** 排障时查清的根因和解法往往只存在于当次对话或个人笔记里，下次换人、换个会话又会重新踩一遍。这个库把经验变成可检索、可路由的长期记忆。
- **脱离边界生搬硬套方案。** 不是所有接口都该拆，也不是所有数据都该批量合并，更不是所有一致性都能放松。每篇 reference 都会写明“什么时候拆、什么时候批量”或“什么时候可以放松一致性”，避免过度泛化。
- **把未验证的猜测当成结论。** 记录规则要求区分已验证方案与假设（hypothesis），并要求通过测试、SQL/查询日志、链路追踪或实际测量来验证，而不是凭感觉下结论。

## 工作原理

1. 入口是 `SKILL.md`，里面定义了核心硬规则（例如严禁在逐条映射循环里做数据库/HTTP/存储 I/O）以及按症状到 reference 的路由指南。
2. 助手**只读取匹配的 reference**。如果一个问题包含多个独立的坑（例如 N+1 叠加内存分页），会同时命中多篇文档，但每篇的职责和边界保持独立。
3. 助手确认前置条件后，给出根因、最小安全修复和验证证据，并按紧凑结构输出：

```text
Matched pitfall: [命中的 reference]
Observed risk: [具体失败模式]
Recommended solution: [具体措施和边界]
Verification: [测试/测量/检查方式]
```

4. 如果没有匹配的 reference，或者出现了本质不同的新坑，助手会新建一篇独立的短横线命名（kebab-case）英文文件名文档，而不是硬塞进已有文档里。

## 怎么用

### 方式一：作为 Agent Skill 安装（推荐）

把本仓库克隆或复制到你的 Agent 技能目录下，保证目录里直接就是 `SKILL.md`。例如：

```bash
# Kimi Code（用户级技能，所有项目可用）
git clone <本仓库地址> ~/.kimi-code/skills/pitfall-skill

# 或者项目级技能（可随项目仓库共享给团队）
git clone <本仓库地址> .kimi-code/skills/pitfall-skill
```

如果使用 Claude Code 或其他兼容 Agent，放到 `~/.claude/skills/pitfall-skill` 或项目的 `.claude/skills/pitfall-skill` 下即可。如果本地已经有仓库，也可以用软链接（`ln -s`）挂到技能目录，这样以后 `git pull` 就能直接更新。

### 方式二：直接当人工排障清单读

不安装任何工具也可以直接把 `references/*.md` 当作代码评审和自查手册，打开对应文件看 **Correct solution（正确方案）** 和 **Verification（验证方式）** 即可。

### 会触发这个 Skill 的示例提问

- “项目列表在循环里逐个查工作区数量，还查出全部再 `slice`，帮我看看怎么改。”
- “编辑页一打开就返回正文、文件、统计和历史，但用户大多数只看卡片，是不是接口合并过度了？”
- “支付接口超时重试导致创建了两笔订单，把这次排查到的坑沉淀下来，每个坑单独一篇。”
- “这个批量查询只写了 `id in (...)` 没带租户条件，错误还直接返回数据库异常，帮我按坑库排查一下。”
- “Record this pitfall as a reusable reference and link related pitfalls.”

## 每个 Reference 是干什么的

现有 15 篇 reference，按主题分组如下：

### 数据访问与查询形态

- [`n-plus-one.md`](references/n-plus-one.md) — 列表映射时按条查库或调远程接口；通过收集当前页 ID、一次带权限范围的批量查询、内存 Map 组装解决。
- [`memory-pagination.md`](references/memory-pagination.md) — 查出全量数据再用 `slice`/`subList` 内存分页；改为数据库层有界分页加稳定排序。
- [`missing-batch-assembly.md`](references/missing-batch-assembly.md) — 接口出于合理设计保持单个，但服务端内部仍按 ID 逐个查；用“主查询 → 分关系批量查 → 无 I/O 内存组装”三阶段解决。

### 接口边界与返回载荷

- [`eager-detail-loading.md`](references/eager-detail-loading.md) — 列表/卡片接口提前返回完整正文、文件内容或完整配置；改为精简摘要 DTO + 用户显式打开时再调的详情接口。
- [`unnecessary-interface-merge.md`](references/unnecessary-interface-merge.md) — 为了“少发请求”把生命周期、刷新频率、权限和失败模式不同的卡片、统计、下拉选项、详情、历史硬塞进一个接口；按用户意图和生命周期拆分。
- [`detail-read-for-statistics.md`](references/detail-read-for-statistics.md) — 统计/角标接口读出明细实体列表再内存计数分组；改为带相同权限范围的数据库聚合查询（`count`、`sum`、`group by` 等）。

### 事务、并发与外部调用

- [`long-transaction.md`](references/long-transaction.md) — 事务里包着远程调用、文件处理或大循环，拖住连接和锁；缩小到最小原子状态变更的短事务，配合状态机、Outbox、异步任务和幂等补偿。
- [`idempotency-and-retries.md`](references/idempotency-and-retries.md) — 超时重试、双击、Webhook 重投造成重复下单/重复任务；用幂等键、业务请求 ID、唯一约束和原结果重放解决，前端防抖不能替代后端幂等。
- [`read-then-update-race.md`](references/read-then-update-race.md) — 先读后写缺乏并发保护导致丢更新、超配额或重复创建；用唯一约束、乐观版本/CAS、条件更新或短临界区锁保护不变量。
- [`external-call-reliability.md`](references/external-call-reliability.md) — 外部调用无超时、盲目立即重试或本地状态提前标记成功；补齐连接/读取/总超时、错误分类、带抖动的有限退避重试、熔断和降级/对账路径。

### 安全、配置与错误契约

- [`authorization-scope-leak.md`](references/authorization-scope-leak.md) — 批量 `IN` 查询或详情查询只按 ID 取数、不带租户/归属范围导致越权；把权限范围贯穿到每条数据查询、缓存键、消息和异步任务中。
- [`unstable-error-contract.md`](references/unstable-error-contract.md) — 直接把原始异常信息或数据库报错返回给前端；改为统一的稳定错误信封（机器可读 code、安全提示、HTTP 状态、trace ID）并在边界集中映射。
- [`environment-config-contamination.md`](references/environment-config-contamination.md) — 配置缺省回退把测试指向生产、或生产回退到 localhost/dev 密码；隔离各环境端点和凭据，生产缺失必需配置时启动即失败，密钥不进代码库。

### 数据导入与后台任务

- [`unbounded-batch-ingestion.md`](references/unbounded-batch-ingestion.md) — 大文件导入逐条写库或整文件一个大事务，撑爆内存和连接池；改为有界缓冲、按批大小/时间窗口双阈值刷写、每批短事务、背压和批次状态记录。
- [`unrecoverable-background-work.md`](references/unrecoverable-background-work.md) — 后台任务/队列消费只把进度放在内存里，重启即丢或失败静默丢弃；持久化任务状态、进度位点、重试次数和失败原因，配合幂等消费、死信和断点恢复。

## 目录结构

```text
SKILL.md                 # Skill 入口：核心硬规则、reference 路由指南、记录规范
README.md                # 英文说明文档
README.zh-CN.md          # 中文说明文档（本文件）
references/              # 每坑一篇独立 Markdown 文档
evals/
  evals.json             # Skill 的评测场景与预期表现
```

每篇 reference 遵循统一结构：

```markdown
# [坑的标题]
## Symptom                 # 现象
## Root cause              # 根因
## Wrong pattern           # 错误写法
## Correct solution        # 正确方案
## When to split versus batch  # 或对应的边界小节，如 When consistency may be relaxed
## Verification            # 验证方式
## Example                 # 示例
## Related pitfalls        # 相关坑
```

## 如何补充一个新坑

1. 先看 `SKILL.md` 的路由指南：如果根因和解法与某篇已有 reference 相同，把新场景作为变体或示例追加进去即可，不要重复建文件。
2. 如果确实是新坑，新建 `references/<简短-kebab-case-英文名>.md`，按上面的统一结构编写；正文可以用中文，示例尽量保持语言无关。
3. 只把验证过的方案写成结论，未验证的想法明确标注为假设。
4. 同步更新 `SKILL.md` 的路由指南，以及 `README.md` 和 `README.zh-CN.md` 里的 reference 列表。
5. 如果新坑代表了一类独立的触发场景，在 `evals/evals.json` 里补一条评测用例。
