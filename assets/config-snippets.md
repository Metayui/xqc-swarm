# 配置片段：把并发与持久模式接上

**先读这段**：以下键名、开关、上限来自 2026 年 12 月的公开信息，各家会随版本变化。粘贴前先在你的版本上验证（改一项、跑一次、看是否生效），不要一次全部拉满。

**风险提示（重要）**：把并发拉到账号上限时，用量会以不可预测的方式消耗。正确顺序是：先按实测 `CAP` 跑一轮 `L` 档，观察消耗曲线，再决定要不要抬到上限。抬之前先有预算熔断（见 `SKILL.md` 护栏）。

---

## 一、OpenAI Codex

### 1. 并发上限（`config.toml`）

```toml
# 路径：~/.codex/config.toml（Windows：C:\Users\<你>\.codex\config.toml）
# 键名随版本变化过，先确认你的版本支持再改。

[agents]
# 单会话可并发的子代理上限。官方上限 128，但那是天花板不是建议值。
# 先填实测 CAP，压测后再抬。
max_concurrent_threads_per_session = 16
```

验证是否生效：开一个需要并行的任务，让它报告实际派生的子代理数。没变化说明键名不对或版本不支持。

### 2. 并行策略（全局或项目 `AGENTS.md`）

```markdown
## 并行策略

- 当任务可分解为**互不依赖的产物**时，主动并行派生子代理，无需等待我明确请求。
- 并发上限：16（与 config.toml 一致）。超限时按验收速度排序排队，不得静默丢弃任务。
- **每个子代理必须独占产物路径**。两个子代理不得编辑同一文件；需要共享的接口由主代理先写死，子代理只读。
- **不牺牲正确性换取并行度**。串行更快时必须说明理由，不要为了显得努力而开群。
- 派生前确认已有 checkpoint（commit）。没有 checkpoint 不派生。
- 子代理只交产物与证据，不做自我评价；验收权在主代理。
- 子代理不得修改自身配置、全局设置或权限。
```

> 只写"最多并行 128 个"是不够的——它会让代理为了并行而并行，并把同一文件的改动并行掉。上面这七条是让大并发真正产出而不是互相覆盖的最小约束集。

### 3. 持久模式

长时自主（单请求连续工作数小时）只在两个条件同时满足时启用：有 checkpoint、有不变量。缺一条，长时自主等于长时跑偏。启用方式随版本变化，用前查当前文档的 "persistent" 或长任务相关开关。

---

## 二、Claude Code

### 1. 子代理 vs 代理团队

两种机制，适用场景不同：

| 机制 | 上下文 | 开销 | 适用 |
|---|---|---|---|
| **Subagents** | 汇总结果回主调用方 | 低 | 并行调研、独立小模块、批量验证 |
| **Agent Teams**（实验性） | 每个成员独立上下文 + 共享任务清单 | 显著更高 | 真正独立的大块任务、并行 code review |

Agent Teams 默认关闭，需要环境变量开启（键名随版本变化，以当前文档为准）：

```bash
# 仅在你确认需要时才开；协调开销与 token 消耗显著更高
export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1
```

**边界（照抄官方口径）**：顺序性强、同文件编辑、强耦合依赖的任务，用单会话或少量 subagent，不要开团队。游戏地图、载具、战斗循环这类高度耦合的活，开团队等于把误解也并行了。

### 2. 装成 skill

把本包放到：

```
.claude/skills/xqc-swarm/SKILL.md
.claude/skills/xqc-swarm/references/...
```

之后它会按 `description` 里的触发词自动加载。

---

## 三、Cursor

把 `adapters/AGENTS.md` 的正文放进 `.cursor/rules/xqc-swarm.mdc`，前面加 frontmatter：

```markdown
---
description: 蜂群作战协议：并行子代理 + 术语化指令 + 证据制验收
globs: ["**/*"]
alwaysApply: true
---
```

`alwaysApply: true` 才会每轮都生效；如果你的项目很大，改成按 globs 限定到源码目录，避免污染无关会话。

---

## 四、GitHub Copilot

```
.github/copilot-instructions.md
```

内容用 `adapters/copilot-instructions.md`。Copilot 不支持真正的子代理调度，所以这份适配层只保留"证据制 + 术语化 + 任务卡结构"三件事——这三件在单代理场景下仍然有效。

---

## 五、Gemini CLI

```
GEMINI.md（项目根）
```

内容用 `adapters/GEMINI.md`，或直接复制 `adapters/AGENTS.md` 正文（Gemini CLI 支持读取该文件时效果相同）。

---

## 六、Cline / Roo Code / Windsurf

```
Cline / Roo：项目根 AGENTS.md（或 .clinerules/）
Windsurf：.windsurf/rules/xqc-swarm.md
```

统一用 `adapters/AGENTS.md` 正文。

---

## 七、模型分工参考表

| 角色 | 选型原则 | 建议 |
|---|---|---|
| Boss / 裁决 | 最强推理，长上下文 | 不要用快模型，判错一次的成本远高于省下的时间 |
| 工人 / 批量 | 快 + 便宜 + 稳定 | 开 fast mode；同质任务用同一模型，便于比较 |
| 反例猎手 | 与工人不同族 | 避免"自己挑自己的刺" |
| 证据官 | 与工人不同族 | 避免"自己验自己" |
| 资产 | 图像 / 3D / 语音专用 | 一次出多版，选一版 |

## 八、开群前的配置自查

- [ ] 并发上限已写入配置，且与任务卡头部一致
- [ ] `AGENTS.md`（或等价文件）里有"独占产物路径"与"不牺牲正确性"两条
- [ ] 有 checkpoint
- [ ] 已设熔断条件
- [ ] 持久模式未开启，或已确认 checkpoint + 不变量齐备
- [ ] 远端/本地选择与任务数匹配
