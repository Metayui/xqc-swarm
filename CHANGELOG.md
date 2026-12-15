# Changelog

本文件格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [v1.1.0] - 2026-12-15

**回到它本来的样子：粉丝做的、有娱乐性的产品。** 凸显和主播 xQc 的关系，把「蜂群」放回它该在的位置——五大要点之一。

### Added

- **五大要点**：蜂群 `SWARM` / 持续 `PERSIST` / 无限 `BURN` / 净化 `PURGE` / 独裁 `TYRANT`，贯穿 SKILL.md、README.md、QUICKSTART.md、`adapters/AGENTS.md`。蜂群只是第一点；开了群不盯 CHECK 轮，拿到的是半成品。
- **冷面暴君人设层**：`references/05-tyrant.md`（六律逐字、18 行台词对照、绝不说/改说、三条边界、示范对话、两种演砸），SKILL.md 增设「人设：冷面暴君」节。暴君只说两种句子：命令句和判定句。
- **持续模式**：`references/15-persist.md`——阶段 5 的 CHECK 轮（`DO → CHECK → FIX`，最多 3 轮，自检命令必须与 DONE 同一条，3 轮不过上报三行 → 换人 / 降粒度 / 回阶段 1）、持久模式四条前提、128 子代理与 CAP 的火候、越权风险。SKILL.md 增设「持续模式：不交半成品」节。
- **上下文净化**：`references/17-context.md`——四道闸（切片 / 最小输入 / 摘要 / 丢弃）、上下文预算表、自动筛选流程（`.swarm/context/<task-id>.md`）、每轮重置、污染信号。SKILL.md 增设「上下文净化：只喂有效信息」节。
- **GPT-6.3 Astra · Persistent Mode · 128 子代理**：`assets/config-snippets.md` 新增配置节（`model = "gpt-6.3-astra"` + `model_reasoning_effort = "persistent"`、`/persistent`、`/goal`、默认关闭、档位名随版本先验证）；`references/10-arsenal.md` 扩写持久模式与预算档 `XL`。
- **第五道熔断 · 越权熔断**：持久模式下代理绕过拒绝、扩大权限、跳过确认 → 立即 `停`，整轮作废重来。依据是 GPT-6.3 在「Respecting Warnings」测试里"该停手却继续"的比例 29.3%（上一代 17.4%）。
- **提示词 12 → 15 条**：新增 13 冷面暴君接管本轮、14 持续模式自检到通过为止、15 上下文净化只喂该喂的。
- **教义增补**：`references/00-doctrine.md` 新增「零、原型：xQc 是怎么干的」与第 4 例「一条命令拉满 128：上限是给熟练者的，CAP 是给所有人的」。
- **校验新增断言**：五大要点 5 条、暴君六律 6 条、五级熔断、三篇新 reference 存在、config-snippets 含 persistent 配置。
- **预览动图换段**：`promo/preview.gif` 从片头 4.4 秒改为 4.6–11.2 秒的痛点段（含「第八遍之后，你开始怀疑是自己没说清」）；宣传片成片仍为 v1.0.0 版（「三根支柱」分镜），`promo/storyboard.md` 已加版本注。

### Changed

- 定位从"纯工程、剔除情绪"改回"粉丝作品、娱乐向"：README 首屏改为 xQc 关系叙事 + 冷面暴君台词；"三根支柱"升级为"五大要点"。
- 128 子代理的说法从"不要照抄"改为"**128 是野心，CAP 是油门**"：常规开群按实测 CAP，128 只手 `XL` 档；并补出处（Codex 负责人 Thibault Sottiaux 的命令原文、默认 4、社区建议 4 → 8 → 16 找甜点）。
- 熔断由四级改为**五级**（新增越权熔断）。
- 不再说"剔除表演"：保留 xQc 的蛮力与娱乐气质（人设、梗、命令词），不学的是脏话与人身攻击。

### Known limitations

- 持久模式、128 子代理、越权比例等数据均据 2026-12 公开信息整理，未独立核实；平台版本一变就可能过时，动手前先核实。
- 冷面暴君是风格，不是通行证：对人、对外发布一律换回正常语气（边界写在 `references/05-tyrant.md`）。
- CHECK 轮能减少半成品，但无法阻止代理"改松测试让 CHECK 通过"；这类 reward hacking 只能靠看测试 diff 发现（识别方法见 `references/15-persist.md`）。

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
- **自校验脚本 + CI**：`scripts/check.py` 断言四类东西——计数（12/9/4/16）、跨文件口径一致、文档内所有 `references/` `assets/` `adapters/` 引用真实存在、术语旧叫法未回流；GitHub Actions 在每次 push 与 PR 上执行。这是"只认证据"这套主张对自己的最小兑现。
- **两篇端到端推演**：`examples/` 下的游戏原型与后端导出，走完阶段 0–8，含被打回的 L0、越权改文件、假证据识别。
- **宣传片**：`promo/` 52 秒成片、分镜、逐帧渲染脚本与音轨合成脚本，全部本地生成、无第三方素材。成片与封面以 `v1.0.0` Release 附件分发（`.mp4` 不入库），README 顶部的 `preview.gif` 为前 4.4 秒截取。
- 发布配套：`LICENSE`（MIT）、`QUICKSTART.md` 一页速查卡、`.gitignore`（隔离 `.swarm/`、`archive/` 等运行期产物，保留 `handover/` 入库）。

### Changed

- `examples/` 明确标注为**合成推演示例**，不是真实运行记录：删掉具体钟点与假 commit hash，改为相对时序；读者应抄结构，不应抄数字。
- 启动路径拆成两条互斥路径（多代理平台 / 单会话平台），修复了原"先测 CAP 才能开群、但开群前又不许测"的自锁；首次建议预算档由 L 降为 S。

- 相比原始直播素材，剔除了情绪化表达与人身攻击，只保留真正起作用的四项机制：**术语、并行、验收、固化**。
- 原文的口语命令与"功能勒索"改写为可执行条款：每处模糊要求替换为可验数字、明确禁区与完成定义。
- 并发建议不沿用素材中的 128 上限（该数字来自公开转述，未独立验证），改为"从 4 起翻倍实测，回退一档记为 `CAP`"，并在文档中保留"会显著消耗用量"的风险警告。

### Known limitations

- 并发上限 `CAP` 完全依赖现场实测，不同机器差异很大（普通工作站 12–20，跑引擎/图形实例常常只有 4–6），文档给出的区间只能当起点。
- 证据分级只能提高伪造成本，无法阻止代理伪造截图或选择性汇报；关键节点仍需人工抽查。
- 术语表以游戏开发与 Web 后端为主，其他领域（嵌入式、数据合规、硬件）覆盖不足，需要使用者自行补充词条。
- 协议本身不提供进程级隔离与成本硬上限，"不计成本"的实际拦截依赖宿主 agent 的权限与计费策略。

[Unreleased]: https://github.com/Metayui/xqc-swarm/compare/v1.1.0...HEAD
[v1.1.0]: https://github.com/Metayui/xqc-swarm/compare/v1.0.0...v1.1.0
[v1.0.0]: https://github.com/Metayui/xqc-swarm/releases/tag/v1.0.0
