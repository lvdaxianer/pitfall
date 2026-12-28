# AI 写的接口本地秒回，数据一多跑了 20 秒：我把踩过的坑做成了“排坑 Skill”

先聊几句真心话。最近写的技术文章越来越多，更让我受触动的是，看到它们被一次次转发、点赞，被越来越多陌生的同行认可。

每次刷到文章被转到群里，或者收到一句“这篇帮我少绕了弯路”，我都觉得下班后敲字、改稿、复盘的时间，花得值。

我自认是个技术还可以的社区开源爱好者。技术不敢说多顶尖，但把踩过的坑写成别人能直接拿走用的东西，社区愿意接住它，这件事本身就值得我继续做下去。今天这篇，就是这份动力下的新作业。

> 说明：文中“用 GPT 生成后端代码、初期正常、数据量上来后一个列表查询耗时 20s、排查出长事务与接口过度合并等问题”来自作者真实经历；部分现场对话与排查动作顺序为叙事压缩示意，代码模式、规则、文件路径与验证结果均来自 pitfall-skill 真实仓库。

## 一、本地秒回的接口，数据一多跑了 20 秒

前阵子赶后端需求，我把大部分接口交给 GPT 生成。代码出来看着真舒服：分层规整，命名像模像样，本地塞几条测试数据跑自测，响应快得让人放心。我的老习惯是只要代码工整、本地跑通就放行了——心里默认 GPT 见过那么多代码，写出来的实现多少该有点工程分寸。

直到数据量上来：那个列表查询，实打实跑了 **20 秒**。页面一直转圈，按期交付验收的节奏被它卡死。开发时省下的时间，正在连本带利地被拉回救火现场。

![20 秒还在转圈梗图](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/meme-20s.png)

*图 1：本地几条数据秒回给的错觉，数据量一上来就被戳破了。*

当时我只盯着“20 秒”，第一反应也很常规：是不是数据多了哪条 SQL 没走好索引？顺着列表接口翻代码和调用链，单条 SQL 还没看出大毛病，外围包着的东西先把我拦住了。

## 二、第一处伤口：事务把慢活全包进去了

接口外层的事务边界里，装的不只是数据库状态变更：远程调用、文件处理和一批数据上的循环操作，跟写库被裹在同一个事务里。AI 爱这么写，是因为“一个事务包整个流程”在它眼里最稳，代码也最省事。可数据量上来后，连接和锁被一路拖着不放，跟仓库 `references/long-transaction.md` 里的错误写法一个模子：

```text
begin transaction
  load rows
  call remote service
  read/write files
  process a large collection
  update several states
commit
```

有人会补一句“我加了只读标记应该没事吧？”原文说得很直白：只读标记救不了慢事务，它照样占着连接、拖着隔离快照不放。

![长事务与短事务对比](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/ex-transaction-compare.png)

*图 2：左边是 long-transaction.md 原始错误块；右边是 Correct solution 五步节选，第 4、5 步点出了短事务的隐性成本。*

正确方向是把事务砍到最小原子状态变更。比如同步外部系统：先在短事务里落 `SYNC_PENDING` 状态和幂等任务记录；提交后调远程服务；再开短事务更新成 `SYNC_SUCCEEDED` 或 `SYNC_FAILED`。代价很清楚：代码多了状态、重试和补偿逻辑。所以原文也划了红线——看板计数、缓存、通知可以接受追赶窗口，但余额、权限、唯一性和不可逆承诺不能为了快乱松手。

可事务缩短后，列表响应还是臃肿：用户还没点开详情，卡片、完整详情内容、统计已经被一起查出来塞进一个大响应。顺着这个问题往下查，更具体的数据访问问题露了出来。

## 三、拆开接口后更露馅：循环里还在一条条查

为了少发请求，卡片、统计、选项、详情、历史常被塞进同一个接口，但它们刷新时机和失败影响完全不同：统计慢一下，凭什么连卡片都不给看？而且即便保留一个接口，服务端往往还在逐项查关联（`references/missing-batch-assembly.md` 的真实错误块）：

```text
items = queryPage()
return items.map(item => {
    related = repository.findById(item.relatedId)
    return combine(item, related)
})
```

1 次主查询拖着 N 次关联查询。我当时的合理尝试是：把循环里的单条调用改成并发发出去，不就快了？这正是 `SKILL.md` 用硬规则专门堵住的假批处理：

```text
Running many single-item calls concurrently is still not batch processing.
```

![并发就不是 N+1 梗图](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/meme-concurrent.png)

*图 3：把串行单查改成并发单查，数据库连接和远程配额该扛的压力一点没少，查询次数还是 N 次。*

`SKILL.md` 的核心规则要求：严禁在逐条映射循环里调 SQL、Repository、HTTP/RPC 或对象存储；先收集 ID 做带范围的批量读，再在内存里聚合组装。

拿“项目卡片显示工作区数量”走一遍完整链路：先用数据库分页查出当前页项目；收集非空去重后的项目 ID，一次按项目 ID 分组 count 工作区；最后在内存填回卡片、保持主查询顺序。空页直接返回，零关联查询。注意批量查询必须带上 `scope`（租户/平台/归属范围），只写 `IN (...)` 很容易把越权问题一并带进来。

![N+1 循环查与批量组装对比](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/ex-nplus1-compare.png)

*图 4：左右两段代码均来自 n-plus-one.md 原文，右边三行就完成了收集 ID、批量查、Map 组装。*

接口怎么拆、关联怎么查，按生命周期固定成对照表（同源的内存分页一并归位）：

| 数据 | 策略 | 触发时机 | 边界原因 |
| --- | --- | --- | --- |
| 卡片列表 | 精简 DTO 独立接口 | 首次进页面 | 只放首屏必需字段 |
| 统计指标 | 独立接口+聚合查询 | 按需刷新 | 挂了不拖垮卡片 |
| 下拉选项 | 独立紧凑接口 | 点开选择器 | 非每次必用 |
| 详情/文件 | 独立详情接口 | 显式打开时 | 大内容懒加载 |
| 全量内存分页 | 数据库分页+稳定排序 | 每次查询 | 杜绝 slice 全量切 |

## 四、转折点：不是 GPT 爱挖坑，是我只给了它“快”的目标

改完这几处，我把几个坑的根因并排贴在一起对比（摘要自各 reference 的 Root cause）：

| 坑 | 根因共性 | 模型的省事逻辑 |
| --- | --- | --- |
| 长事务 | 事务包住整个工作流而非最小变更 | 一个大事务最“稳” |
| 接口合并/提前详情 | 按实体形状返回，不看生命周期 | 一次全给最省事 |
| N+1/内存分页 | mapper 顺手 I/O，分页没当下推边界 | 逐条处理最直白 |

并排放着时共性藏不住了：模型默认优化的是**当前这一个任务写得短、少建文件、一次返回完整对象**，而我的提示词只说了“实现功能”，没给数据量级和生命周期边界。更关键的是，教训只留在旧聊天记录里，换个新会话模型照样再踩一遍。

所以核心观点在这里说透：

> All in AI 时代，AI 把“写出能跑的代码”的成本打到极低，系统能不能扛住，瓶颈变成了人能不能给 AI 划清事务、接口和数据访问的边界。与其祈祷模型每次自觉，不如把验证过的坑沉淀成它会查的 Skill，让排坑成为出活的必经步骤。

但记坑不能靠复述聊天流水账，没验证的点子也只能标 hypothesis（假设），不许冒充解法：

![坑规则怎么记对比](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/ex-recording-compare.png)

*图 5：五行红线摘自 SKILL.md 的 Recording a new pitfall 一节，把“为什么诱惑写法会失败”写进去，下次才不会只背结论。*

工具名字就叫坑 skill（`pitfall-skill`），它是边踩边长出来的，仓库提交记录就是轨迹：

```text
6194b55  初始化工程坑经验 Skill
9f22c0e  增加长事务经验记录
4be6364  精简坑经验分类（去掉两个重复分类，收敛到 7 个核心问题）
624bc03  强化批量查询硬规则（明确并发单条调用仍不算批处理）
affa6ea  补充后端可靠性坑记录（扩展到 15 篇）
```

其中 `4be6364` 专门做减法，拿掉两个重复分类——根因和解法一样的合并，不同的才单开一篇。文件名用英文 kebab-case，正文可用中文。

## 五、“坑 skill”怎么干活：按症状抓药，一坑一篇

做 Skill 时我最怕写成几千字的大提示词每次全塞给模型，反而淹没重点。`pitfall-skill` 用急诊分诊台思路：先看症状查分诊表，只把对应科室的病历拿进诊室。`SKILL.md` 当分诊台放硬规则和路由；`references/` 一坑一篇；`Verification` 当出院标准。一个问题同时踩了 N+1 和内存分页，就同时读两篇，但根因边界互不混淆。

拿 `evals/evals.json` 第 1 题试路由：一句话里同时藏着循环查库和内存分页，路由结果分别指向两篇 reference，按四行格式收口，不揉成一锅粥：

```text
Matched pitfall: [reference]
Observed risk: [specific failure mode]
Recommended solution: [specific action and boundary]
Verification: [test/measurement/check]
```

![路由与输出示例](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/ex-routing-io.png)

*图 6：输入为 evals.json 第 1 题原文，输出要点对齐该题预期。*

每篇 reference 遵循统一模板（边界小节可按坑的性质换成 `When consistency may be relaxed`）：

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

15 篇 reference 按五组归纳如下：

| 分组 | 包含文件 | 分别解决什么 |
| --- | --- | --- |
| 数据访问 | `n-plus-one.md`、`memory-pagination.md`、`missing-batch-assembly.md` | 循环查库；内存分页；单接口缺批量组装 |
| 接口边界 | `eager-detail-loading.md`、`unnecessary-interface-merge.md`、`detail-read-for-statistics.md` | 提前塞详情；生命周期硬合并；统计读明细 |
| 事务并发 | `long-transaction.md`、`idempotency-and-retries.md`、`read-then-update-race.md`、`external-call-reliability.md` | 长事务；缺幂等；读写竞争；外部调用无保护 |
| 安全配置 | `authorization-scope-leak.md`、`unstable-error-contract.md`、`environment-config-contamination.md` | 漏租户范围；返回原始异常；环境配置混用 |
| 导入后台 | `unbounded-batch-ingestion.md`、`unrecoverable-background-work.md` | 无界导入；后台任务进度不可恢复 |

## 六、高潮验证：不吹“提速多少倍”，先跑真命令

规则库会不会也只是“看起来很美”？我写了核对脚本查小节、路由和评测引用（在仓库里可自行复核）：

```bash
python3 artifacts/pitfall-skill/verify_refs.py
```

本地实跑输出如下，一行没改：

```text
references on disk: 15
routed in SKILL.md: 15
references missing required sections: 0
orphan references (not routed): 0
eval scenarios: 7, referenced ref files missing: 0
```

![实跑验证终端卡片](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/ex-verification-terminal.png)

*图 7：15 篇全部在 SKILL.md 登记路由，必需小节 0 缺失，0 孤儿文件，7 条评测引用的坑文件全存在。*

再用评测集里的真实场景题验证多坑命中：第 4 题“事务里写库后调远程、处理文件导致连接池耗尽”预期命中 `long-transaction.md`；第 6 题“大文件逐条写库、事务一直不提交”要求同时命中 `unbounded-batch-ingestion.md` 和 `long-transaction.md`；第 7 题“id in (...) 没带租户且返回数据库异常”则指向 `authorization-scope-leak.md` 和 `unstable-error-contract.md` 两篇。

边界也要说清楚：上面验证的是规则完整、路由不丢坑，不等于我给那次 20 秒事故编个“优化到多少毫秒”的数字。真实业务快多少要落地实测；落地时该信的证据是每篇的 `Verification` 清单——比如查询日志证明 1 行和 N 行关联查询次数恒定、事务计时不再包含远程调用。

## 七、习惯变了：先排坑，再交付（以及它管不了什么）

现在我自己的习惯反过来了：以前 GPT 代码贴过来，看分层顺眼、本地跑两条数据通了就合；现在遇到列表、导入、重试、同步场景，先让挂着坑 skill 的 Agent 报命中了哪几篇坑，按 `Correct solution` 改，再按 `Verification` 要证据。遇到库外的新坑，确认有效后再让它单开一篇记录下来。

### 坑 skill 之外，顺手再安利几个 Skill

坑 skill 只管排“坑”。如果你还想看看我维护的其他 skill，在 lvdaxianer/skills 仓库里可以按角色对号入座：

![更多 Skill 按角色指路](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@9ed2ef440fc896ceb089146eef45e8bdb2983d5d/artifacts/pitfall-skill/ex-more-skills.png)

*图 8：左卡摘自 design-to-development 定位与技术栈，右卡摘自 development-workflow 流程与部分被调度 skill。*

- **如果你是设计者或项目经理**：想让设计出的 demo 开发能直接接着用，看 [design-to-development](https://github.com/lvdaxianer/skills/tree/master/design-to-development)。它把文字需求或设计图做成可运行的全栈切片（Vue 3 + TS 前端、Java 21 + Spring Boot 后端），表单、列表、详情、增删改都是真交互，强调能复用到正式开发，不做一次性页面。
- **如果你是开发**：前端交互规范、后端可靠性规范、worktree 规范都得注意，推荐看 [DEVELOPMENT_WORKFLOW_GUIDE.md](https://github.com/lvdaxianer/skills/blob/master/DEVELOPMENT_WORKFLOW_GUIDE.md)。里面的 development-workflow 把仓库内置 9 个配套 skill（含 worktree 命名、前后端规范）和外部 12 个 skill（superpowers、OpenSpec 等）共 21 个 skill 串进固定任务循环按门禁调度，覆盖分支隔离、TDD、文档、审计到合并。

更多 skill 就不一一展开了，仓库里还有代码审查、日志、DDD、API 文档、部署等各种方向的 skill，直接去 [lvdaxianer/skills](https://github.com/lvdaxianer/skills) 自己逛（公众号读者在 GitHub 搜 lvdaxianer/skills）。

![先排坑再交付梗图](https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/meme-habit.png)

*图 9：能跑只是起点，边界才是验收。*

反方意见也得摆在明面上：

- 它是提示词层约束，不是编译器或拦截 SQL 的钩子，模型仍可能漏判，最后还得靠人 review、数据库约束和测试兜底。
- 它不是“接口越碎越好”或“一致性都能放松”，不少篇幅恰恰在拦着过度拆分和乱松不变量。
- 前期记坑和定期去重都要花心思，换来的是每次新会话不用从零叮嘱。

安装很简单，克隆到技能目录并保证 `SKILL.md` 在根层即可：

```bash
# Kimi Code（用户级；项目级把路径换成 .kimi-code/skills/pitfall-skill）
git clone https://github.com/lvdaxianer/pitfall.git ~/.kimi-code/skills/pitfall-skill

# Claude Code 等兼容 Agent
git clone https://github.com/lvdaxianer/pitfall.git ~/.claude/skills/pitfall-skill
```

装好后正常说人话就会触发：“列表循环里查工作区数量还全量 slice，帮我看看”“事务里调远程把连接池拖垮了怎么办”“把这次排查到的坑按独立坑记下来”。仓库里有中英双语 README 可直接照着配。

开源对我一直是相互的：我把踩过的坑拿出来，你少绕一次弯；你遇到库里 15 篇之外的新坑，也欢迎丢回社区。如果它帮你排掉了一次雷，欢迎点个 Star；更欢迎提 Issue 讲你的踩坑现场，或直接 PR 一篇符合模板的新 reference。

- 公众号读者：正文外部链接不可直接点开，去 **GitHub 搜索 lvdaxianer/pitfall** 即可；发布时也可把仓库地址填进底部「阅读原文」。
- 非公众号读者：[非公众号读者可直接访问仓库](https://github.com/lvdaxianer/pitfall)。

All in AI 让我们跑得更快了。剩下的功夫，就是把以前熬夜换来的工程分寸留下来，传给每一个替我们写代码的 AI。
