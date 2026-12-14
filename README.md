# xqc-swarm · 蜂群

**An agent skill for parallel swarm execution: terminology-level orders, one artifact per agent, evidence-graded delivery.**
把"一次问一个问题"换成"同时开一群人，各交一个产物，只验证据"——面向游戏开发、软件工程与任何可拆解的通用重活。

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Metayui/xqc-swarm)
[![Language](https://img.shields.io/badge/文档-中文-red.svg)](https://github.com/Metayui/xqc-swarm)
[![AI Agents](https://img.shields.io/badge/AI-Agents-6f42c1.svg)](https://github.com/Metayui/xqc-swarm)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/Metayui/xqc-swarm)

## 30 秒看懂

| | 一句话 |
|---|---|
| 普通用法 | 一次问一个问题，等它答完再看。 |
| 蜂群 | 同时开一群人，每人一个产物，只验证据，留最好的删其余。 |
| 本质 | 把"我觉得不好看"换成术语，把"它说做完了"换成证据分级。 |

只记一件事就够：**进度只看证据，不看汇报。**

## 它解决什么

- 把一个模糊大目标 → 拆成互不踩脚的并行件
- 把"我觉得不好看" → 换成术语（`silhouette readability`、`hitstop`、`N+1`）
- 把"它说做完了" → 换成证据分级（L0–L3）
- 把每次纠正 → 沉淀成可复用 skill 和测试

协议本体是 **12 条铁律 + 9 个阶段（0–8）+ 4 个门禁（G0–G3）+ 16 个命令词**。

9 个阶段：**装弹 → 圣经 → 拆片 → 编队 → 开群 → 盯盘 → 收尸 → 固化 → 重置**。

G3 原句：**PROOF 台账里无 L0，功能类 ≥L2，体验/性能类 ≥L3，方可进入阶段 6。**

## 三个必须理解的前提

1. **不设限的是成本，不是后果。** token 随便烧；删文件、动生产、发对外消息永远要人确认。
2. **并行不是默认快。** 只有"拆完互不需要"的活才并行。耦合的活并行 = 把误解也并行了。
3. **术语是最大的加速器。** 知道词的人拿 90% 的收益。不知道词，写三百字也会拿到废品。

## 怎么开始

- 只想马上用 → 看 [`QUICKSTART.md`](./QUICKSTART.md)，一页速查卡，不读别的文件也能照着跑。
- 想看两个完整实战 → 看 [`examples/`](./examples/)，一份游戏原型、一份软件导出，含被打回的 L0、越权改文件、假证据。
- 想装到自己的 agent 里 → 看 [`adapters/INSTALL.md`](./adapters/INSTALL.md)。
- 想看完整协议 → 看 [`SKILL.md`](./SKILL.md)。

把下面这句丢给 agent：

```
读 xqc-swarm/SKILL.md，按蜂群协议推进：先跑阶段 0-2，把 CAP、BIBLE、拆片表拿给我看，我确认后再开群。预算档 L。
```

之后你只需要用命令词：`扇出五份`、`压测一千`、`要证据`、`砍半`、`缩小地图`、`交接再走`。

## 适合 / 不适合

| 适合 | 不适合 |
|---|---|
| **游戏原型**：从零到可玩，快速验证玩法与手感 | **单文件小修**：拆不出独立产物，并行只增加合并成本 |
| **后端接口**：多端点并行实现，接口契约先写死 | **安全审计**：结论依赖人的经验与威胁建模，证据分级管不到 |
| **批量重构**：机械改动可拆分、可回归 | **需要人类判断的决策**：优先级、取舍、对外承诺 |
| **多方案选型**：扇出 N 份，验完证据留 1 份 | **无法自动验证的领域**：验收退化成"我觉得" |
| **内容生产线**：脚本 / 素材 / 文案按流水线分工推进 | **强耦合的单点改动**：一处改动牵动全部文件 |

## 文件结构

```
xqc-swarm/
├─ SKILL.md                    主控：铁律 / 9 阶段（0–8）/ 4 门禁 / 16 命令词 / 护栏（canonical 核心）
├─ README.md                   本文件
├─ QUICKSTART.md               一页速查卡：30 秒启动、8 项开群自查、五个最常见错
├─ CHANGELOG.md                版本记录（Keep a Changelog 格式）
├─ LICENSE                     MIT
├─ .gitignore                  隔离运行期产物与密钥
├─ references/
│  ├─ 00-doctrine.md           12 条铁律的推导：哪些暴力有效，哪些是表演
│  ├─ 10-arsenal.md            并发上限、预算档、模型分工、持久模式、远端、配置片段
│  ├─ 20-bible.md              圣经怎么填：不变量与可验验收的写法
│  ├─ 30-split.md              可并行性判定表 + 三种切分范式
│  ├─ 40-roster.md             12 张角色卡（含游戏/软件/通用）
│  ├─ 50-spawn.md              spawn 协议、任务卡、上下文最小化
│  ├─ 60-proof.md              证据分级、性能与体验类验收清单
│  ├─ 70-prompts.md            12 条可复制暴力提示词
│  ├─ 80-words.md              40+ 术语词典（游戏 / 软件 / 数据 / 通用）
│  └─ 90-failure-modes.md      15 个翻车现场与对策
├─ assets/
│  ├─ BIBLE.md.tmpl            项目宪法模板（六段）
│  ├─ WORK-BREAKDOWN.md.tmpl   拆片表模板（7 列）+ 冲突清单
│  ├─ TASK-CARD.md.tmpl        工人任务卡模板（6 段）
│  ├─ PROOF.md.tmpl            证据台账模板（L1–L3 允许形式）
│  ├─ ROSTER.md.tmpl           编队表模板（Boss / 组长 / 工人 + 预算份额）
│  ├─ JUDGE.md.tmpl            判定 / 交接 / 归档模板
│  ├─ LEDGER.md.tmpl           回合账本模板
│  ├─ SKILL-RULE.md.tmpl       阶段 7 固化的规则模板（触发条件 / 规则 / 反例 / 验证方式 / 来源）
│  └─ config-snippets.md       各 agent 的并发/持久模式配置片段（含风险警告）
├─ adapters/
│  ├─ INSTALL.md               各平台安装路径与命令
│  ├─ AGENTS.md                通用紧凑版（Codex / Cline / Windsurf / 任意支持 AGENTS.md 的）
│  ├─ CLAUDE.md                Claude Code 版
│  ├─ GEMINI.md                Gemini CLI 版
│  └─ copilot-instructions.md  GitHub Copilot 版
└─ examples/
   ├─ README.md                两份实战的读法与锚点索引
   ├─ 01-game-prototype.md     游戏：8 分钟一局撤离射击，CAP 12 / 11 个代理
   └─ 02-software-export.md    软件：20 万行订单 xlsx 流式导出，CAP 10 / 10 个代理
```

运行期产物都落在**你的项目**里，不进本仓库：

- 台账与任务卡：`.swarm/`（证据根目录 `.swarm/proof/`）
- 淘汰产物：`archive/<round>-<name>/`（目录，**不入库**）
- 交接信：`handover/<round>-<name>.md`（**入库**，淘汰者的结论要能被人读到）
- 每轮留存 **1 份**；要留第 2 份，必须在 `LEDGER.md` 写明理由。

## 适配的 agent

| Agent | 用法 |
|---|---|
| Claude Code | `SKILL.md` 放进 `.claude/skills/xqc-swarm/`，自动按需加载 |
| OpenAI Codex | `adapters/AGENTS.md` → 项目根 `AGENTS.md` 或 `~/.codex/AGENTS.md` |
| Codex（高并发配置） | 见 `assets/config-snippets.md`，注意 usage 熔断警告 |
| Cursor | `adapters/AGENTS.md` 内容 → `.cursor/rules/xqc-swarm.mdc`（加 frontmatter） |
| GitHub Copilot | `adapters/copilot-instructions.md` → `.github/copilot-instructions.md` |
| Gemini CLI | `adapters/GEMINI.md` → 项目根 `GEMINI.md` |
| Cline / Roo / Windsurf | 用 `adapters/AGENTS.md` |
| 任意聊天模型 | 把 `adapters/AGENTS.md` 全文粘进系统提示 |

详细步骤见 `adapters/INSTALL.md`。

## Known limitations

1. **并发上限因机器差异极大。** `CAP` 只能实测：普通工作站常见 12–20，单机跑引擎/图形实例常常只有 4–6。文档里的区间只是起点，不是建议值。
2. **证据分级不能阻止伪造截图。** 它只能提高造假成本（要求原始输出、未剪辑录屏、均值+p99），关键节点仍需人工抽查。
3. **术语表以游戏与 Web 后端为主。** 嵌入式、数据合规、硬件等领域覆盖不足，需要自己补词条，否则协议退化回"写三百字换废品"。
4. **协议本身不提供进程隔离与成本硬上限。** "不计成本"的实际拦截依赖宿主 agent 的权限与计费策略，护栏是条款，不是沙箱。

## 来源与归属

- 灵感来自 xQc（Félix Lengyel）2026 年 12 月的直播实验：用自然语言 + 多会话并行在 Roblox Studio 里做游戏（据公开片段转述，本仓库未做独立核实）。
- 结构参考了粉丝站 **xQc AI Academy**（xqc.academy，作者 @gogainda，页面自带声明"非官方、非 xQc 授权"）整理的课程、7 条提示词与 28 个游戏术语（据该站页面，2026-12 抓取）。
- 并行配置参考了据公开可查的表述（2026 年 12 月，X 平台）：某运行时负责人曾给出高并发子代理与持久模式的配置建议，并同时提示会显著消耗用量——据公开信息，未独立验证。另参考 Anthropic 关于 Subagents 与 Agent Teams 的官方说明。
- **本 skill 与原版的关系是"提取机制、剔除表演"**：原切片里的脏话、人身攻击、无验收的功能勒索全部去掉，只保留真正起作用的四件事——术语、并行、验收、固化。原话引用一律改写为可执行条款。

非官方项目，与 xQc、OpenAI、Anthropic、Roblox 均无隶属关系。
