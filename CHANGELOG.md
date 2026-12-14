# Changelog

本文件格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [v1.0.0] - 2026-12-15

首个公开版本。作为一套可安装的 agent skill 发布，覆盖游戏开发、软件工程与通用重活。

### Added

- **12 条铁律**：把"暴力有效"的部分写成可执行条款，从"成本不是约束，后果是"到"范围失控时缩小地图，不是加人"，每条附门禁或判定方式。
- **9 个阶段 + 4 个门禁**：装弹 → 圣经 → 拆片 → 编队 → 开群 → 盯盘 → 收尸 → 固化 → 重置（阶段 0–8）；G0（并发与工具就绪）、G1（验收可验）、G2（路径不冲突）、G3（证据准入）四处卡点。G3 原句：PROOF 台账里无 L0，功能类 ≥L2，体验/性能类 ≥L3，方可进入阶段 6。
- **16 个命令词**：一词对应一段完整指令，含 `蜂群全开`、`扇出五份`、`压测一千`、`要证据`、`砍半`、`缩小地图`、`交接再走`、`停` 等。
- **10 篇 references**：`00-doctrine` 铁律推导、`10-arsenal` 并发与预算、`20-bible` 不变量写法、`30-split` 可并行性判定、`40-roster` 12 张角色卡、`50-spawn` spawn 协议、`60-proof` 证据清单、`70-prompts` 提示词库、`80-words` 术语词典、`90-failure-modes` 翻车现场。
- **8 个模板**：`BIBLE`、`WORK-BREAKDOWN`（7 列拆片表）、`TASK-CARD`、`PROOF`、`ROSTER`、`JUDGE`、`LEDGER`、`SKILL-RULE`（阶段 7 固化用：触发条件 / 规则 / 反例 / 验证方式 / 来源）。
- **6 个平台适配**：Claude Code、OpenAI Codex、Cursor、GitHub Copilot、Gemini CLI、Cline / Roo / Windsurf（通用 `AGENTS.md`），附安装路径与命令。
- **12 条可复制提示词**：按阶段组织的现成指令，可直接粘贴使用。
- 发布配套：`LICENSE`（MIT）、`QUICKSTART.md` 一页速查卡、`.gitignore`（隔离 `.swarm/`、`archive/` 等运行期产物，保留 `handover/` 入库）。

### Changed

- 相比原始直播素材，剔除了情绪化表达与人身攻击，只保留真正起作用的四项机制：**术语、并行、验收、固化**。
- 原文的口语命令与"功能勒索"改写为可执行条款：每处模糊要求替换为可验数字、明确禁区与完成定义。
- 并发建议不沿用素材中的 128 上限（该数字来自公开转述，未独立验证），改为"从 4 起翻倍实测，回退一档记为 `CAP`"，并在文档中保留"会显著消耗用量"的风险警告。

### Known limitations

- 并发上限 `CAP` 完全依赖现场实测，不同机器差异很大（普通工作站 12–20，跑引擎/图形实例常常只有 4–6），文档给出的区间只能当起点。
- 证据分级只能提高伪造成本，无法阻止代理伪造截图或选择性汇报；关键节点仍需人工抽查。
- 术语表以游戏开发与 Web 后端为主，其他领域（嵌入式、数据合规、硬件）覆盖不足，需要使用者自行补充词条。
- 协议本身不提供进程级隔离与成本硬上限，"不计成本"的实际拦截依赖宿主 agent 的权限与计费策略。

[Unreleased]: https://github.com/Metayui/xqc-swarm/compare/v1.0.0...HEAD
[v1.0.0]: https://github.com/Metayui/xqc-swarm/releases/tag/v1.0.0
