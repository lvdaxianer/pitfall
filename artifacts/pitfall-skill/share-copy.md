# 发布配套：标题、摘要、分享文案与封面

## 推荐标题

AI 写的接口本地秒回，数据一多跑了 20 秒：我把踩过的坑做成了“排坑 Skill”

备选标题：

- 一个列表查询 20s：AI 帮我省下的开发时间，最后都拿去救火了
- 别让 GPT 边写边挖坑：长事务、N+1 这些坑，我做成 Skill 让它自己排

## 微信公众号摘要（≤120 字）

用 GPT 写后端本地秒回，数据一多列表查 20 秒：长事务、接口硬合并、循环查库接踵而来。我把这些踩过的坑做成了 pitfall-skill，让 AI 先排坑再交付，附真实代码、验证脚本和开源地址。

## 封面文件与在线地址

- 头条封面（1125×480）：本地 `cover.png`，上传公众号后台时直接选本地文件。
  - CDN：`https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/cover.png`
- 方形分享封面（1080×1080）：本地 `cover-square.png`。
  - CDN：`https://cdn.jsdelivr.net/gh/lvdaxianer/pitfall@337e8d5b48555f872b8056f1055214a1453fce49/artifacts/pitfall-skill/cover-square.png`
- 「阅读原文」填写：`https://github.com/lvdaxianer/pitfall`

## 分享文案

### 1. 常规版（带话题标签）

AI 写的后端代码，本地自测秒回，数据量一上来一个列表查询跑了 20 秒——这是我真实踩过的一次坑。

顺着调用链扒下去，长事务包着慢调用、本可解耦的接口硬塞一个返回、循环里逐条查关联轮番冒出来。模型没写错语法，它只是在按“最快把功能写出来”的默认逻辑办事。

后来我把这些验证过的教训做成了一坑一篇的 `pitfall-skill`：按症状路由、只读匹配的坑文档、每篇都带边界条件和 Verification 清单。文章里附了真实代码对比、实跑验证脚本和安装命令，仓库已开源，欢迎来排坑、也来补坑。

#AI编程 #后端开发 #GPT #工程效率 #开源项目 #AgentSkills

### 2. 短酷版

本地秒回是 AI 给的体面，数据一多查 20 秒是工程欠的债。我把踩过的坑做成 `pitfall-skill`，让 AI 先排坑再交付。

GitHub：lvdaxianer/pitfall

### 3. 整活版

GPT 写代码前：相信自己，它见过几百万个项目。

GPT 写代码后：列表查了 20 秒，事务里还包着文件处理，错误信息把数据库底裤都返回了。

一气之下给它立了个“坑谱”——`pitfall-skill`，15 篇独立坑文档，什么症状翻哪篇，治好还得拿验证证据出院。专治 AI 边写边挖坑（提示词级治疗，不搞包治百病那一套）。

仓库开源在 GitHub，搜 lvdaxianer/pitfall 自取；踩过新坑的欢迎带坑来 PR，别让兄弟一个人独享福报。
