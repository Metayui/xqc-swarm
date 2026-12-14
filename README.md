# xqc-swarm · 蜂群

**一套让多个 AI 代理同时干活、只按证据验收的协作协议。** 把"一次问一个问题"换成"同时开一群人，各交一个产物，只验证据"——面向游戏开发、软件工程与任何可拆解的通用重活。

[![license](https://img.shields.io/badge/license-MIT-F5B300?style=flat-square)](./LICENSE)
[![check](https://github.com/Metayui/xqc-swarm/actions/workflows/check.yml/badge.svg)](https://github.com/Metayui/xqc-swarm/actions/workflows/check.yml)
[![docs](https://img.shields.io/badge/%E6%96%87%E6%A1%A3-%E4%B8%AD%E6%96%87-F5B300?style=flat-square)](./SKILL.md)
[![agents](https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Copilot-2b2b2b?style=flat-square)](./adapters/INSTALL.md)

![预览](./promo/preview.gif)

<p align="center"><a href="https://github.com/Metayui/xqc-swarm/releases/latest">▶ 完整 52 秒宣传片（1080p，带音轨）</a></p>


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
3. **术语是最大的加速器。** 知道词的人拿走大部分收益。不知道词，写三百字也会拿到废品。

## 怎么开始

- 只想马上用 → 看 [`QUICKSTART.md`](./QUICKSTART.md)，一页速查卡；拿不准细节时回 `SKILL.md` 对应阶段查。
- 想看两个完整实战 → 看 [`examples/`](./examples/)，一份游戏原型、一份软件导出，含被打回的 L0、越权改文件、假证据。
- 想装到自己的 agent 里 → 看 [`adapters/INSTALL.md`](./adapters/INSTALL.md)。
- 想看完整协议 → 看 [`SKILL.md`](./SKILL.md)。

把下面这段丢给 agent（两条路，按你的平台二选一）：

**路径 A · 有多代理能力的平台**（Claude Code / Codex / Cursor 等）

```
读 SKILL.md。只做阶段 1–2，不要开群：
1. 写 BIBLE.md 六段，第 4 段至少 2 条可验项
2. 给拆片表（7 列）
3. capacity.md 里 CAP 先填「4（未实测）」，标注"压测后替换"
先给我看这三样，我确认后再做阶段 0 的压测。
```

**路径 B · 单会话平台**（Copilot 等）

```
读 adapters/copilot-instructions.md。跳过阶段 0–3，把 BIBLE.md 与任务卡当 checklist 用：
每一轮只做一个任务卡，交付必须给「产物路径 / 复现命令与原始输出 / 证据级」。
```

首次建议预算档 **S**（≈1 小时、单模型、≤4 并发）；跑顺了再换 M / L / XL。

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
├─ SKILL.md                    主控：12 铁律 / 9 阶段（0–8）/ 4 门禁 / 16 命令词 / 护栏（唯一事实源）
├─ README.md                   本文件
├─ QUICKSTART.md               一页速查卡：两条启动路径、9 阶段表、开群前 7 项自查
├─ CHANGELOG.md                版本记录（Keep a Changelog 格式）
├─ LICENSE                     MIT
├─ .gitignore                  隔离运行期产物与密钥
├─ scripts/check.py            一致性校验：计数 / 跨文件 / 引用 / 术语（CI 执行）
├─ .github/workflows/check.yml CI
├─ references/
│  ├─ 00-doctrine.md           12 条铁律的推导：哪些暴力有效，哪些是表演
│  ├─ 10-arsenal.md            并发上限、预算档、模型分工、持久模式、远端、配置片段
│  ├─ 20-bible.md              圣经怎么填：不变量与可验的验收怎么写
│  ├─ 30-split.md              可并行性判定表 + 三种切分范式
│  ├─ 40-roster.md             12 张角色卡（含游戏/软件/通用）
│  ├─ 50-spawn.md              spawn 协议、任务卡、上下文最小化
│  ├─ 60-proof.md              证据分级、性能与体验类验收清单
│  ├─ 70-prompts.md            12 条可复制提示词
│  ├─ 80-words.md              62 个术语（游戏 32 / 软件 28 / 数据 12 / 代理协作 12 / 通用 8）
│  └─ 90-failure-modes.md      15 个翻车现场与排查决策树
├─ assets/
│  ├─ BIBLE.md.tmpl            项目宪法模板（六段）
│  ├─ WORK-BREAKDOWN.md.tmpl   拆片表模板（7 列）+ 冲突清单
│  ├─ TASK-CARD.md.tmpl        工人任务卡模板（6 段）
│  ├─ PROOF.md.tmpl            证据台账模板（L1–L3 允许形式）
│  ├─ ROSTER.md.tmpl           编队表模板（Boss / 组长 / 工人 + 预算份额）
│  ├─ JUDGE.md.tmpl            判定 / 交接 / 归档模板
│  ├─ LEDGER.md.tmpl           回合台账模板
│  ├─ SKILL-RULE.md.tmpl       阶段 7 固化的规则模板（触发条件 / 规则 / 反例 / 验证方式 / 来源）
│  └─ config-snippets.md       各 agent 的并发/持久模式配置片段（含风险警告）
├─ adapters/
│  ├─ INSTALL.md               各平台安装路径与命令
│  ├─ AGENTS.md                通用紧凑版（Codex / Cline / Windsurf / 任意支持 AGENTS.md 的）
│  ├─ CLAUDE.md                Claude Code 版
│  ├─ GEMINI.md                Gemini CLI 版
│  └─ copilot-instructions.md  GitHub Copilot 版
├─ examples/
│  ├─ README.md                两份推演的读法与锚点索引（合成示例，非运行日志）
│  ├─ 01-game-prototype.md     游戏：8 分钟一局撤离射击，CAP 12 / 11 个代理
│  └─ 02-software-export.md    软件：20 万行订单 xlsx 流式导出，CAP 10 / 10 个代理
└─ promo/
   ├─ storyboard.md            52 秒宣传片分镜与实现说明
   ├─ render.py                逐帧渲染（Pillow → 原始管道 → ffmpeg）
   ├─ audio.py                 音轨合成（纯标准库）
   ├─ preview.gif              README 动图
   ├─ cover.png                1280×640 封面
   └─ xqc-swarm-promo.mp4      成片 1080p / 52s（不入库，从 Releases 下载）
```

> 成片不进仓库（`.gitignore` 排除 `*.mp4`，避免 clone 拖体积），挂在 [Releases](https://github.com/Metayui/xqc-swarm/releases/latest) 上；README 顶部那张动图是前 4.4 秒的截取。想自己改文案重渲：`python promo/audio.py && python promo/render.py`，约 7 分钟出片。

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

## 它怎么验证自己

这套文档的主张是"只认证据"，所以它自己也必须能被验，而不能只靠作者自述。

```bash
python scripts/check.py      # 加 -v 看每条断言
```

它断言四类东西：

1. **计数**：12 条铁律 / 9 阶段（0–8）/ 4 门禁 / 16 命令词
2. **跨文件一致**：同一组数字在四份入口文件里说法一致，且没有旧口径残留
3. **引用完整**：文档里提到的每个 `references/`、`assets/`、`adapters/` 路径都真实存在
4. **术语纪律**：被统一掉的旧叫法不得回流（对照表在脚本里）

CI 在每次 push 与 PR 上跑同一份脚本。它不是装饰徽章——改坏一处，构建变红。

## Known limitations

1. **并发上限因机器差异极大。** `CAP` 只能实测：普通工作站常见 12–20，单机跑引擎/图形实例常常只有 4–6。文档里的区间只是起点，不是建议值。
2. **证据分级不能阻止伪造截图。** 它只能提高造假成本（要求原始输出、未剪辑录屏、均值+p99），关键节点仍需人工抽查。
3. **术语表以游戏与 Web 后端为主。** 嵌入式、数据合规、硬件等领域覆盖不足，需要自己补词条，否则协议退化回"写三百字换废品"。
4. **协议本身不提供进程隔离与成本硬上限。** "不计成本"的实际拦截依赖宿主 agent 的权限与计费策略，护栏是条款，不是沙箱。

## 来源与归属

- 机制提炼自 2026 年 12 月一场公开的直播实验：一位主播用自然语言加多会话并行，在引擎里现做游戏，全程不读代码（据公开片段转述，本仓库未做独立核实）。
- 术语表与部分提示词结构参考了 [xQc AI Academy](https://xqc.academy/)——粉丝站（作者 [@gogainda](https://x.com/gogainda)），页面自带"非官方、非 xQc 授权"声明（2026-12 抓取）。
- 过程时间线参考 [Dexerto 报道](https://www.dexerto.com/twitch/xqc-is-building-a-roblox-game-with-claude-and-his-ai-workers-already-took-a-break-to-play-it-3436077)。
- 并行配置参考了公开可查的表述（2026-12，X 平台）：某运行时负责人给出高并发子代理与持久模式的配置建议，同时提示会显著消耗用量。另参考 Anthropic 关于 Subagents 与 Agent Teams 的官方说明——协调开销随成员数上升。
- **本 skill 与原版的关系是"提取机制、剔除表演"**：原切片里的脏话、人身攻击、无验收的功能勒索全部去掉，只保留真正起作用的四件事——术语、并行、验收、固化。原话引用一律改写为可执行条款。

以上来源均为公开转述，其中的模型名、额度、并发数字随平台版本变化，不构成技术建议。可复核的只有协议本身的行为，那由 `scripts/check.py` 和 `examples/` 负责。

非官方项目，与 xQc、OpenAI、Anthropic、Roblox 均无隶属关系。
