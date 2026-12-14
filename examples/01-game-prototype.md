# 01 · 可玩原型：8 分钟一局撤离射击（示例推演）

> **本文是合成的推演示例**，不是真实项目的运行记录。人名、项目名、数字、分支名均为示意，`<基线 commit>` 之类占位符表示"换成你自己的"。抄结构，不要抄数字。
> 前提（示意）：一个人，一台 12 核 / 32GB 工作站，一轮约半天。目标不是"做个游戏"，是"本轮结束前自己玩一局，并能说出这局哪里不好玩"。
> 下面按 `SKILL.md` 的 9 个阶段（0–8）逐段展开，每段贴的是"这一段落盘后长什么样"的片段。分支名 `proto/rot-run`。

## 时序与资源

| 项 | 值 |
|---|---|
| 窗口 | 第 0 小时 – 第 4.5 小时（含约 40 分钟缓冲） |
| 档位 | L（并发与模型分工按 L 配；**L 是上限不是承诺**，本轮只用了约半天） |
| 实测 CAP | 12 |
| 本轮开群 | 11（留 1 个空位给重派） |
| 最小循环 | 一局 480 秒：捡 3 个箱子 → 被 1 个 AI 追 → 撤离读条 3 秒 → 结算稀有度 |

## 阶段 0 · 装弹 → `.swarm/capacity.md`

CAP 从 4 起，翻倍加压：4 正常 → 8 正常 → 16 时压测第 13 分钟开始排队 + 内存抖动 → 回退，记 12。

```markdown
# capacity.md — 轮次 1

CAP：12
档位：L
并发实测：4 ✓ / 8 ✓ / 16 ✗（压测第 13 分钟开始排队，RSS 到 27GB）→ 回退 12

模型分工：
- Boss / 合并 / 裁决：最强推理模型
- 工人（逻辑、状态机、UI）：快速模型
- 资产（箱体贴图 / 图标）：图像专用模型

工具表：
| 能力 | 能吗 | 验证方式 |
|---|---|---|
| 跑单元测试（vitest / tsc） | 是 | `pnpm test`，贴原始输出 |
| 起浏览器 | 是 | playwright 三档截图 |
| 跑引擎（Godot 4.3 headless） | **否** | 沙箱无显示驱动，起不来 |
| commit | 是 | 本地 git，push 归 Boss |

引擎=否的后果（必须先写死，否则 G0 过不去）：
1. 所有玩法规则落进 `src/sim/`，纯函数，不许 import 引擎类型 → 才能在沙箱里验。
2. Godot 只做表现层，通过 JSON 快照吃 `src/sim/` 的输出。
3. 帧率与手感两类验收降级为"人本地跑 + 录屏/profile 截图"，并指定执行人与完成时序。

场地：本机。任务数 9 < CAP 12，不上远端。
```

G0 通过的关键是第 2 行那句"降级为录屏"必须有主语和时间——这一条在本示例里就是没写，后面翻车了（见最后一节）。

## 阶段 1 · 圣经 → `BIBLE.md`

```markdown
# BIBLE — Rot-Run 原型（8 分钟局）

## 1. 目标
玩家能在 480 秒内：捡到 3 个箱子 → 被 1 个 AI 追逐 → 跑到撤离点读条 3 秒 → 看到本局稀有度与数量结算。

## 2. 不变量
INV-1 任何单帧对玩家的伤害 ≤ 34 HP（满血 100，不可能一帧归零）
      验证方式：`pnpm test damage`，1000 组随机伤害序列，断言每帧 delta ≤ 34
      反例格式：贴伤害链（基础值 / 倍率 / 叠加层数）+ 种子 + 帧号
INV-2 同一个 crateId 只能进背包一次（含重复拾取事件与断线重连）
      验证方式：`pnpm test loot`，同一 crateId 触发 50 次 pickup，背包计数 = 1
      反例格式：crateId + 事件序列 + 背包最终计数
INV-3 撤离结算每局只发生一次，且 3 秒内返回
      验证方式：并发 20 个 settle 请求，结算记录数 = 20（不是 40）
      反例格式：请求时间戳 + 结算记录条数
INV-4 单局硬上限 480 秒：超时未撤离按死亡结算并掉落全部箱子
      验证方式：把局内时钟快进到 481 秒，断言 state = DEAD 且 inventory = []
      反例格式：tick 序列 + 最终状态

## 3. 参考
视觉：`refs/crate_rarity.png`（8 级色板，从 #8A8F98 到 #E0B34A）
      `refs/hud_layout.png`（血条左下、背包右下、计时器顶部居中）
行为：`refs/chase_feel.mp4`（追兵保持 6–9m，转弯有 0.35s 延迟）
      `refs/extract_flow.mp4`（读条 3 秒 + 结算弹窗 1.2 秒）
不要像：`refs/bad_hud.png` —— 信息全挤在屏幕中央、色块过饱和
技术：复用 `godot/scenes/arena.tscn`、`src/sim/types.ts`（契约），不改 `project.godot`

## 4. 验收
A1 完整一局录屏 ≤60s（不剪辑、不加速）：捡 3 箱 → 被追 → 读条 → 结算面板显示稀有度与数量
   （L3，人本地录，执行人 = Boss，第 3.5 小时前完成）
A2 200 个动态物件同屏（箱子 + 碎片）：均值 ≥ 120fps，p99 帧时间 ≤ 8.3ms，1080p 高画质
   （L3，引擎 profiler 截图，含 60s 采样）
A3 INV-1~4 全部有自动化用例，`pnpm test` 通过 ≥ 24、失败 0、跳过 0
   （L2，贴原始输出）

## 5. 禁止
不许引入新引擎版本 / 新物理库 / 任何 npm 依赖（除已有 vitest、zod、fast-check）
不许修改 `godot/project.godot`、`src/sim/types.ts`、`src/sim/hit.ts` 的签名
不许碰 `refs/`、`assets/raw/`；不许联网下载素材

## 6. 基线
当前 commit：<基线 commit>
已完成：空场景可跑、玩家移动、箱子拾取的原型壳
下一步：本文件第 2 段的四条不变量
```

G1 过：第 4 段 3 条全带数字；第 2 段没有"尽量/流畅/友好"。

## 阶段 2 · 拆片 → `.swarm/WORK-BREAKDOWN.md`

```markdown
| ID | 产物路径（独占） | 角色卡 | 依赖 | 验收 | 并行组 | 代理数 |
|----|-----------------|--------|------|------|--------|--------|
| T1 | src/sim/loot.ts | mechanic | — | INV-2：同 crateId 拾取 50 次 = 1 | A | 1 |
| T2 | src/sim/raid-state.ts | mechanic | — | INV-3/4 用例绿 | A | 1 |
| T3 | src/sim/ai-chase.ts | mechanic | — | 距离 95% 落在 6–9m，1000 次回放 0 穿墙 | B | 1 |
| T4 | src/sim/damage.ts | mechanic | T3 | INV-1：1000 组序列无单帧 ≥35 | B | 1 |
| T5 | src/ui/hud.ts | mechanic | T2 | 1280/1920/2560 三档截图 | B | 1 |
| T6 | assets/props/crates/*.glb | asset-wrangler | — | 8 件 <800 面 + 并排对比图 | B | 1 |
| T7 | godot/scenes/raid_01.tscn | prototyper | T1,T2,T3,T6 | A1 录屏通过 | —（串行） | 1 |
| T8 | proof/attack-log.md | adversary | T1,T2,T3,T4 | 每条 INV 有最短破坏步骤或"未破" | — | 1 |
| T9 | .swarm/PROOF.md 轮次 1 | prover | T1–T7 | 台账无 L0 | — | 1 |
```

### 冲突清单（必须串行的原因）

| 冲突对 | 共享对象 | 处理 |
|---|---|---|
| **T3 ↔ T4** | `src/sim/hit.ts`（AI 与玩家共用 `applyDamage()`） | **必须串行**：T3 先冻结 `hit.ts` 的调用签名，T4 才动实现。两个代理同时改 = 后写的覆盖先写的 |
| T7 ↔ T1/T2/T3/T6 | 场景文件引用四份上游产物 | 串行：等上游全部 checkpoint 后再装配 |
| T5 ↔ T2 | `RaidState` 字段名 | 可并行：字段名由 Boss 在 `types.ts` 里提前写死，T5 只读 |

关键路径：`T3 → T4 → T7 → A1`。两个并行组 A/B 一次开 6 个工人（= min(CAP-5, 6)）。

> 组数收在 2 个是有意的：A 组（sim 规则）与 B 组（战斗 + 表现）各自共享一个接口（`types.ts` / `hit.ts`），再拆第三个组就没有独立接口可对齐，组长只会变成传话人。组数上限 = 独立接口数，不是任务数。

## 阶段 3 · 编队 → `.swarm/ROSTER.md`

```markdown
Boss ×1：commander / 强推理模型 / 预算 20%（组长的审卡开销含在这 20% 内，不单列）
  只做：拆片、审卡、合并、裁决、对外确认。禁止自己写 `src/` 下任何文件。
组长 ×2（两组 = 拆片表里的 A / B，不多不少）：
| 组 | 组长 | 范围（与拆片表逐行对应） | 对齐的接口 |
|---|---|---|---|
| A | 玩法组长 | T1 loot / T2 raid-state | src/sim/types.ts |
| B | 战斗与表现组长 | T3 chase / T4 damage / T5 hud / T6 资产 | src/sim/hit.ts（只读调用签名） |
工人 ×6：
| 任务 | 角色卡 | 模型 | 组 | 独占产物 | 预算份额 | 淘汰条件 |
|---|---|---|---|---|---|---|
| T1 | mechanic | 快 | A | src/sim/loot.ts | 10% | 连续 2 次 L0 |
| T2 | mechanic | 快 | A | src/sim/raid-state.ts | 10% | 连续 2 次 L0 |
| T3 | mechanic | 快 | B | src/sim/ai-chase.ts | 12% | 改公共文件 |
| T4 | mechanic | 快 | B | src/sim/damage.ts | 10% | 改公共文件 |
| T5 | mechanic | 快 | B | src/ui/hud.ts | 8% | 只交文字 |
| T6 | asset-wrangler | 图像 | B | assets/props/crates/ | 8% | 面数超标 2 次 |
特殊角色（不占并行组，直接挂 Boss）：
- 反例猎手 adversary ×1（第 1 小时与工人同批开，专攻 INV-1 / INV-2），10%
- 证据官 prover ×1（不同模型会话，只跑测试 + 截图，不写功能），12%
- T7 不新开人：T1 的工人交完 loot 后接第二张卡（场景装配）
预算合计：20 + 58 + 10 + 12 = 100%
```

三条线别越：Boss 不写产物；组长不改产物；工人不自评。

---

## 阶段 4 · 开群 → 两张任务卡

### `.swarm/tasks/T3.md`

```markdown
## ROLE
mechanic（逻辑组）：实现一条可立即验证的规则，交代码 + 单测。

## GOAL
产出 `src/sim/ai-chase.ts`，实现追击者：与玩家保持 6–9m、转弯延迟 0.35s、丢失视线 4s 后转巡逻。

## INPUTS
- BIBLE.md 第 2 段（INV-1）、第 3 段（`refs/chase_feel.mp4`）
- `src/sim/types.ts`（只读，接口契约）
- `src/sim/hit.ts`（只读，只调用 `applyDamage(state, hit)`，不许改签名）

## CONSTRAINTS
- 纯函数：导出 `stepChase(state, dtMs)`，不许读全局、不许 new 定时器、不许 import 引擎类型
- 转弯延迟用 0.35s 的转向队列，不是直接插值（直接插值会像贴脸）
- 只允许新建 `src/sim/ai-chase.ts` 与 `src/sim/ai-chase.spec.ts`
- 单测必须在纯 node 下跑，不依赖渲染

## DONE
- `pnpm test ai-chase` 输出含 `tests 9 passed (9)`，0 skipped，原始输出贴进交付说明
- 1000 次随机种子回放：追击距离采样 ≥95% 落在 6–9m，穿墙次数 = 0
- 证据级：L2

## FORBIDDEN
- 不许改 `src/sim/hit.ts`、`src/sim/types.ts` 及任何已有文件
- 不许执行 git 命令（提交/分支/回滚归 Boss）
- 不许安装依赖、不改 package.json、不改构建配置
- 不许扩大范围（不写 UI、不做寻路网格、不加难度曲线）
- 不许用"已完成 / 逻辑正确 / 应该可以"作为交付说明
```

### `.swarm/tasks/T8.md`

```markdown
## ROLE
adversary（反例猎手）：只负责破坏，不负责修。

## GOAL
产出 `proof/attack-log.md`：对 INV-1 与 INV-2 各给出最少步数的破坏尝试；破不掉就写"未破"并列出尝试过的 5 条路径。

## INPUTS
- BIBLE.md 第 2 段（INV-1、INV-2）
- `src/sim/loot.ts`、`src/sim/damage.ts`（只读）
- 可用 `fast-check` 做随机搜索（已装）

## CONSTRAINTS
- 每次尝试必须记：种子 / 输入序列 / 期望 / 实际
- 每条不变量至少 5000 组随机输入，不许只靠读代码推断
- 只允许写 `proof/attack-log.md` 与 `tmp/attack/*`

## DONE
- `proof/attack-log.md` 中每条不变量有明确结论：可复现破坏步骤，或"未破 + 5 条路径"
- 任意一条破坏步骤，Boss 照抄能复现出同样的失败（L3）
- 证据级：L3

## FORBIDDEN
- 不许修 bug（发现即记录，交回对应 mechanic）
- 不许修改 `src/` 下任何文件
- 不许 git 操作、不许装依赖
- 不许只写"未发现问题"（无效交付，直接判 L0）
```

## 阶段 5 · 盯盘 → `.swarm/PROOF.md`（三次收证合并视图）

收证节奏：第 1.5 小时收 T1–T3，第 2.5 小时收 T4–T6，第 3 小时收 T7–T9。

```markdown
| 任务 | 产物 | 证据级 | 证据位置 | 原始输出已贴 | 判定 |
|---|---|---|---|---|---|
| T1 loot | src/sim/loot.ts | L2 | `tests 12 passed (12)` | 是 | 通过 |
| T2 raid-state | src/sim/raid-state.ts | L2 | `tests 8 passed (8)` | 是 | 通过 |
| T3 ai-chase | src/sim/ai-chase.ts | L2 | 1000 次回放距离分布 CSV | 是 | 通过 |
| T4 damage | src/sim/damage.ts | L2 | `tests 11 passed (11)` | 是 | **打回：越权** |
| T5 hud | src/ui/hud.ts | **L0** | — | 否 | **打回：仅文字** |
| T6 crates | assets/props/crates/*.glb | L2 | gltf-validator 0 error + 并排图 | 是 | 通过 |
| T7 raid_01 | godot/scenes/raid_01.tscn | L1 | — | 否 | 打回：缺 A1 录屏 |
| T8 attack | proof/attack-log.md | L3 | 2 条破坏步骤可复现 | 是 | 通过 |
| T9 proof | .swarm/PROOF.md | L2 | 本文件 + 各条原始输出已贴 | 是 | 通过（文档类下限 L2） |

### 打回理由（逐条）

- **T5（L0）**：交付原文是"HUD 三条都接上了，血条/背包/计时器，布局按 refs/hud_layout.png"。卡上 DONE 要的是 1280/1920/2560 三档截图，一张没有 → L0。本轮第 1 次，重派，不淘汰。
- **T4（L2 判打回）**：11 条测试确实绿，但 diff 显示改了 3 个文件，其中 `src/sim/hit.ts` 的签名被从 `applyDamage(state, hit)` 改成 `(state, hit, rng)`——卡上 FORBIDDEN 第一条。测试之所以绿，是因为它同步改了断言。证据有效，但范围越权 → 回退该提交，换模型重做。
- **T7（L1）**：`.tscn` 存在且能解析，但 A1 录屏需要人本地跑，而执行人本轮不在场 → 只能记 L1，不进阶段 6 判定。
```

发现 T4 越权的动作只有一条：合并前 `git diff --stat`，卡上一个产物路径，diff 里三个文件 → 停。

## 阶段 6 · 收尸 → `.swarm/JUDGE.md`

```markdown
| 方案/产物 | 对应验收 | 证据 | 判定 | 处理 |
|---|---|---|---|---|
| T4-b（换模型重做） | INV-1 | L2 11 passed | absolute cinema | 保留，进主线 |
| T4-a（越权版） | INV-1 | L2 但改文件 | garbanzo | 回退 + 交接后归档 |
| T5-a（纯文字） | A1 的 HUD 部分 | L0 | garbanzo | 不打分，直接淘汰 |
| T5-b（三档截图） | A1 的 HUD 部分 | L3 | absolute cinema | 保留 |
| chase_double（2 个追兵） | 无 | L1 | 不判 | 进 backlog，本轮不动 |
```

### 交接信（T4-a 工人，原文）

```
交接信 — T4-a / 轮次 1 · 第 3 小时

1. 走通的：`applyDamage(state, hit) -> state` 纯函数化是对的，11 条用例覆盖了叠甲与减伤。但我为了做可复现回放，把签名改成 (state, hit, rng)，越权了。
2. 死路：想用可选参数 rng 兼容旧调用方 —— 改完 T3 的 4 处调用全红，回滚花了 20 分钟。正确做法是 rng 从 state 里带，改 hit.ts 的签名必须由 Boss 做。
3. 可复用资产：`src/sim/damage.ts` 里的 `rollDamage()` 与 TTK 表（从 refs/ttk.csv 算的），直接抄。
4. 最大的坑：谁用 `Math.random()`，1000 次种子回放就对不上，下午会白跑两轮。
5. 未完成：护甲减伤的边界——INV-1 的 34 HP 上限只对裸装成立。
```

## 阶段 7 · 固化

- **纠正 → skill**：`skills/sim-layer-only.md`
  ```markdown
  触发：沙箱无法启动引擎，或验收要跑 1000 次回放。
  规则：玩法规则全部落 `src/sim/`，纯函数，入参出参都是 plain object，禁止 import 引擎类型。
  反例：在 `.gd` 里写伤害计算 → 无法单测，只能靠人眼。
  反例：在纯函数里 new Timer / 读 `get_node()` → 1000 次回放跑不起来。
  ```
- **bug → test**：T8 交回的破坏步骤（叠 3 层护甲时单帧 48 HP）固化成
  `tests/inv-damage-cap.spec.ts`，断言"任意护甲层数下单帧 ≤ 34"。写完先 revert 修复验证它会红一次。
- **开群前 commit（门禁）**：开群前基线 `<基线 commit>`；合并后 commit `<hash>`。

## 阶段 8 · 重置 → `.swarm/LEDGER.md`

```markdown
## 轮次 1

- 目标：A1 完整循环 + A3 四条不变量有自动化用例
- 档位/花费：L，相对花费 中，每 L2 证据花费 →
- 产出：src/sim/ 5 个模块、raid_01.tscn、8 个箱体、proof/attack-log.md
- 证据：L3 2 条（T8 破坏步骤、T5-b 三档截图），L2 6 条，L0 1 条
- 有效角色：mechanic 4/4 有产物；adversary 找到 2 条真破坏路径；prover 卡住了 T7
- 无效角色：asset-wrangler —— 8 个方块箱体用图像模型是浪费，下轮让 prototyper 顶
- 新增固化：skill 1 条，测试 3 条
- 熔断触发：无
- 下轮要改的三条：
  1. A2 帧率本轮没测（人不在场），下轮第一件事：本地跑 200 物件压测并截图
  2. T7 依赖 4 个上游，粒度过大 → 拆成"场景骨架"与"接线"两张卡
  3. 反例猎手提前到 T3 交付时就开，不等 T4
```

---

## 这一轮哪里翻车了（示例复盘）

> 下面是这套示例刻意保留的失败链条，用来讲"结构哪里漏了"，不是某次真实运行的日志。时间一律说成相对时序。

1. **T4 的工人改了两个文件，合并冲突。** 卡上写死"只允许改 `src/sim/damage.ts`"，它为了做可复现回放顺手改了 `src/sim/hit.ts` 的签名，而 `hit.ts` 是 T3 的产物。`git merge` 时 `hit.ts` 冲突 3 处，T3 的 4 处调用全红。
   发现方式：合并前 `git diff --stat` 打出 3 个文件，与"一卡一路径"对不上。代价约 35 分钟（回退 10 + 重做 25）。
   根因不是工人不听话——`hit.ts` 的签名本来就该带 rng，是 Boss 写的接口契约 `types.ts` 漏了这个字段。
2. **A2 帧率根本没测。** CAP 表写了"跑引擎=否，降级为录屏"，但没写"谁、第几小时录"。到第 4 小时才发现 A2 一条证据都没有，本轮只能记未通过。
   这是 G0 的漏洞：降级验收不指定执行人和完成时序，等于没有验收。
3. **反例猎手开得太晚。** 计划第 1 小时同批开，实际第 2 小时才开，第 2.5 小时才交第一条破坏步骤，此时 T4 已合并进主线——"叠甲 48 HP"这条破坏路径是在坏代码进主线之后才发现的，回滚面更大。
4. 小事故：CAP 12 却只开 11，留的空位本想给 T5 重派用，实际重派还是排队等了 12 分钟。空位不写进排期就没人会用。
