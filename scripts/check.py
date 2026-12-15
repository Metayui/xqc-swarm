#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xqc-swarm 一致性校验
====================

这套文档的核心主张是"证据制验收"。所以它自己也必须能被验。
本脚本在 CI 里跑，断言七类东西：

  1. 文件齐全   —— 声明的每个文件真实存在
  2. 计数       —— 五大要点 / 12 条铁律 / 9 个阶段（0–8）/ 4 道门禁 / 16 个命令词 / 暴君六律
  3. 交叉一致   —— 同一组数字在入口文件里说法一致，无旧口径残留
  4. 引用与术语 —— 文档提到的 references/ assets/ adapters/ 路径存在；旧叫法未回流
  5. 入口可用   —— 启动指令不自锁、CAP 有占位值、BIBLE 六段齐全、素材存在
  6. 入口规则   —— 入口闸 / 被骂不返工 / 一任务一会话在入口文件与 adapter 里齐全；
                   17-context 六个污染源、05-tyrant 四条边界四种演砸、翻车现场 20、
                   提示词 20、术语 100（分域与 README 声明对账）
  7. 三条新规则 —— 调研先行 / 游戏评审团（5 席派生）/ 施压模式在入口文件与四个 adapter 里齐全；
                   prompts 18–20、翻车现场 18–20、40-roster 仍 12 张角色卡、模板含新栏

设计约束：任何一条"通过"都必须由条件得出，不允许无条件报喜。
通过数本身是指标，虚高的通过数等于假证据。

用法：
    python scripts/check.py            # 通过退出码 0，失败退出码 1
    python scripts/check.py -v         # 同时打印每个通过项
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERBOSE = "-v" in sys.argv or "--verbose" in sys.argv

CANON = {"laws": 12, "stages": 9, "gates": 4, "commands": 16, "pillars": 5,
         "failures": 20, "prompts": 20, "words": 100}
PILLARS = ["SWARM", "PERSIST", "BURN", "PURGE", "TYRANT"]
TYRANT_LAWS = [
    "只下命令，不解释",
    "只问证据，不问过程",
    "不夸，不骂",
    "不许重复",
    "不给选择题，只给判定",
    "话说死，手留闸",
]

STAGE_NAMES = ["装弹", "圣经", "拆片", "编队", "开群", "盯盘", "收尸", "固化", "重置"]
GATES = ["G0", "G1", "G2", "G3"]

ENTRY_FILES = ["SKILL.md", "QUICKSTART.md", "adapters/AGENTS.md", "README.md"]
STARTUP_FILES = ["README.md", "QUICKSTART.md", "adapters/INSTALL.md"]

REQUIRED_FILES = [
    "README.md", "SKILL.md", "QUICKSTART.md", "LICENSE", "CHANGELOG.md",
    ".gitignore", ".gitattributes",
    "references/00-doctrine.md", "references/05-tyrant.md",
    "references/10-arsenal.md", "references/15-persist.md", "references/17-context.md",
    "references/20-bible.md",
    "references/30-split.md", "references/40-roster.md", "references/50-spawn.md",
    "references/60-proof.md", "references/70-prompts.md", "references/80-words.md",
    "references/90-failure-modes.md",
    "assets/BIBLE.md.tmpl", "assets/WORK-BREAKDOWN.md.tmpl", "assets/TASK-CARD.md.tmpl",
    "assets/PROOF.md.tmpl", "assets/ROSTER.md.tmpl", "assets/JUDGE.md.tmpl",
    "assets/LEDGER.md.tmpl", "assets/SKILL-RULE.md.tmpl", "assets/config-snippets.md",
    "adapters/INSTALL.md", "adapters/AGENTS.md", "adapters/CLAUDE.md",
    "adapters/GEMINI.md", "adapters/copilot-instructions.md",
    "examples/README.md", "examples/01-game-prototype.md", "examples/02-software-export.md",
    "promo/storyboard.md", "promo/render.py", "promo/audio.py", "promo/preview.gif",
    "promo/cover.png", "scripts/check.py", ".github/workflows/check.yml",
]

# 已统一掉的旧叫法 —— 回流即视为回归
BANNED = {"账本": "台账", "子智能体": "子代理", "工单": "任务卡", "可验验收": "可验的验收"}
BANNED_SOFT = {"检查点": "门禁（指流程节点时）"}

fails = []
passes = []


def ok(msg):
    passes.append(msg)
    if VERBOSE:
        print(f"  ✓ {msg}")


def bad(msg):
    fails.append(msg)
    print(f"  ✗ {msg}")


def verdict(cond, good, bad_msg):
    """条件成立才算通过 —— 避免无条件报喜"""
    if cond:
        ok(good)
    else:
        bad(bad_msg)
    return bool(cond)


def read(rel):
    p = ROOT / rel
    if not p.exists():
        bad(f"缺少文件：{rel}")
        return ""
    return p.read_text(encoding="utf-8", errors="replace")


def section(text, start_pat, stop_pat=None, level=2):
    """取从 start_pat 匹配行之后，到 stop_pat（或下一个同级标题）之前的内容"""
    m = re.search(start_pat, text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    if stop_pat:
        m2 = re.search(stop_pat, rest, re.M)
        return rest[: m2.start()] if m2 else rest
    m2 = re.search(r"^#{1,%d} " % level, rest, re.M)
    return rest[: m2.start()] if m2 else rest


def table_rows(text):
    """统计 markdown 表格里带反引号内容的行（命令词表用）"""
    return len(re.findall(r"^\|.*?`[^`]+`", text, re.M))


def strip_explainers(raw):
    """剔除"旧叫法不得回流"这类说明行，避免校验自我触发"""
    keep = []
    for ln in raw.splitlines():
        if any(k in ln for k in ("旧叫法", "旧口径", "BANNED", "应改为", "不得回流")):
            continue
        keep.append(ln)
    return "\n".join(keep)


# ---------------------------------------------------------------- 1
def check_files():
    print("[1/7] 文件齐全")
    missing = [f for f in REQUIRED_FILES if not (ROOT / f).exists()]
    for f in missing:
        bad(f"缺少必需文件：{f}")
    verdict(not missing, f"{len(REQUIRED_FILES)} 个必需文件全部存在",
            f"{len(missing)} 个必需文件缺失")


# ---------------------------------------------------------------- 2
def check_counts():
    print("[2/7] 计数口径")
    skill = read("SKILL.md")
    if not skill:
        return

    laws = len(re.findall(r"^\d{1,2}\.\s+\*\*",
                          section(skill, r"^## 铁律 12 条.*$", r"^---\s*$"), re.M))
    verdict(laws == CANON["laws"], f"SKILL.md 铁律 {laws} 条",
            f"SKILL.md 铁律应为 {CANON['laws']} 条，实得 {laws} 条")

    cmds = table_rows(section(skill, r"^## 命令词表.*$", r"^---\s*$"))
    verdict(cmds == CANON["commands"], f"SKILL.md 命令词 {cmds} 个",
            f"SKILL.md 命令词应为 {CANON['commands']} 个，实得 {cmds} 个")

    miss_stage = [n for n in STAGE_NAMES if n not in skill]
    verdict(not miss_stage, f"{CANON['stages']} 个阶段名齐全",
            f"SKILL.md 缺少阶段名：{'、'.join(miss_stage)}")

    miss_gate = [g for g in GATES if g not in skill]
    verdict(not miss_gate, f"{CANON['gates']} 道门禁齐全",
            f"SKILL.md 缺少门禁：{'、'.join(miss_gate)}")

    m = re.search(r"命令词表（(\d+)\s*个", skill)
    if m:
        verdict(int(m.group(1)) == cmds, "命令词表标题声明与实际行数一致",
                f"命令词表标题写 {m.group(1)} 个，实际 {cmds} 行")

    pillar_sec = section(skill, r"^## 五大要点.*$", r"^## ")
    n_pillar = len(re.findall(r"^\|\s*\d+\s*\|", pillar_sec, re.M))
    verdict(n_pillar == CANON["pillars"], f"SKILL.md 五大要点 {n_pillar} 条",
            f"SKILL.md 五大要点应为 {CANON['pillars']} 条，实得 {n_pillar} 条")
    miss_pillar = [x for x in PILLARS if x not in skill]
    verdict(not miss_pillar, "五大要点名称齐全",
            f"SKILL.md 缺少要点名：{'、'.join(miss_pillar)}")
    miss_law = [x for x in TYRANT_LAWS if x not in skill]
    verdict(not miss_law, "冷面暴君六律齐全",
            f"SKILL.md 缺少暴君律：{'、'.join(miss_law)}")


# ---------------------------------------------------------------- 3
def check_cross():
    print("[3/7] 跨文件一致")
    for rel in ENTRY_FILES:
        text = read(rel)
        if not text:
            continue
        body = strip_explainers(text)

        verdict(not re.search(r"8\s*(个)?阶段", body),
                f"{rel} 无旧口径「8 阶段」",
                f"{rel} 仍在使用旧口径「8 阶段」")

        verdict(("9 个阶段" in body) or ("9 阶段" in body),
                f"{rel} 标注了 9 个阶段",
                f"{rel} 未标注「9 个阶段」")

        if rel in ("QUICKSTART.md", "adapters/AGENTS.md"):
            n_cmd = table_rows(section(text, r"^##\s*.*命令词.*$", r"^##\s|\Z"))
            if n_cmd:
                verdict(n_cmd == CANON["commands"],
                        f"{rel} 命令词表 {n_cmd} 行",
                        f"{rel} 命令词表 {n_cmd} 行，应为 {CANON['commands']}")

    card = read("assets/TASK-CARD.md.tmpl")
    n_forb = len(re.findall(r"^-\s+不许", section(card, r"^## FORBIDDEN.*$", r"^---\s*$"), re.M))
    verdict(n_forb == 5, "TASK-CARD 的 FORBIDDEN 为 5 条",
            f"TASK-CARD 的 FORBIDDEN 应为 5 条，实得 {n_forb} 条")

    proof = read("references/60-proof.md")
    miss_lv = [lv for lv in ("L0", "L1", "L2", "L3") if lv not in proof]
    verdict(not miss_lv, "证据四级 L0–L3 齐全",
            f"references/60-proof.md 缺少证据级：{'、'.join(miss_lv)}")

    for rel in ("README.md", "QUICKSTART.md", "adapters/AGENTS.md"):
        body = read(rel)
        if not body:
            continue
        miss = [x for x in PILLARS if x not in body]
        verdict(not miss, f"{rel} 含五大要点",
                f"{rel} 缺少要点名：{'、'.join(miss)}")
        miss_law = [x for x in TYRANT_LAWS if x not in body]
        verdict(not miss_law, f"{rel} 含冷面暴君六律",
                f"{rel} 缺少暴君律：{'、'.join(miss_law)}")

    for rel in ("SKILL.md", "adapters/AGENTS.md"):
        body = read(rel)
        if not body:
            continue
        verdict("五级熔断" in body and "四级熔断" not in body,
                f"{rel} 为五级熔断且无旧口径「四级熔断」",
                f"{rel} 熔断级数未更新（应五级、且不得残留「四级熔断」）")

    cfg = read("assets/config-snippets.md")
    if cfg:
        verdict("persistent" in cfg, "config-snippets 含持久模式配置",
                "config-snippets 未含 persistent 配置片段")

    ex = read("examples/README.md")
    verdict(bool(re.search(r"合成|推演|不是.*真实", ex)),
            "examples 已声明为合成示例",
            "examples/README.md 未声明合成示例（会被当成真实运行记录）")


# ---------------------------------------------------------------- 4
def check_refs_and_terms():
    print("[4/7] 引用完整与术语纪律")
    files = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts]
    files += list(ROOT.rglob("*.tmpl"))

    pat = re.compile(r"`(references/[\w\-.]+\.md|assets/[\w\-.]+|adapters/[\w\-.]+)`")
    checked, missing = 0, []
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        for ref in set(pat.findall(text)):
            checked += 1
            if not (ROOT / ref).exists():
                missing.append(f"{p.relative_to(ROOT)} → {ref}")
    for m in missing:
        bad(f"引用了不存在的路径：{m}")
    verdict(not missing, f"{checked} 处文件引用全部有效", f"{len(missing)} 处引用失效")

    hits = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("scripts/", "promo/")):
            continue
        body = strip_explainers(p.read_text(encoding="utf-8", errors="replace"))
        for word, repl in BANNED.items():
            if word in body:
                hits.append(f"{rel}：「{word}」→「{repl}」")
        for word, repl in BANNED_SOFT.items():
            if word in body and "Agent Teams" not in body:
                hits.append(f"{rel}：「{word}」→「{repl}」")
    for h in hits:
        bad(f"旧叫法回流：{h}")
    verdict(not hits, "术语纪律：无旧叫法回流", f"{len(hits)} 处旧叫法回流")


# ---------------------------------------------------------------- 5
def check_entry():
    print("[5/7] 入口可用")
    for rel in STARTUP_FILES:
        body = strip_explainers(read(rel))
        if not body:
            continue
        verdict(not re.search(r"阶段\s*0\s*[-–—]\s*2", body),
                f"{rel} 启动指令无「阶段 0-2」自锁写法",
                f"{rel} 仍是「阶段 0-2」自锁写法（与铁律 7 / G0 冲突）")
        verdict("未实测" in body,
                f"{rel} 标注了 CAP 占位值",
                f"{rel} 未标注「CAP 先填 4（未实测）」")

    qs = read("QUICKSTART.md")
    verdict(all(k in qs for k in ("目标", "不变量", "参考", "验收", "禁止", "基线状态")),
            "QUICKSTART 的 BIBLE 六段齐全",
            "QUICKSTART 的 BIBLE 六段有缺项")
    verdict("拆片表 7 列" in qs and "角色卡" in qs,
            "QUICKSTART 给出了拆片表 7 列的列名",
            "QUICKSTART 只说「7 列」却没给列名")

    for rel in ("promo/preview.gif", "promo/cover.png"):
        verdict((ROOT / rel).exists(), f"README 引用的 {rel} 存在", f"README 引用的 {rel} 缺失")

    rb, sb = read("promo/render.py"), read("promo/storyboard.md")
    if rb and sb:
        m = re.search(r"^DURATION\s*=\s*([\d.]+)", rb, re.M)
        if m:
            dur = m.group(1).rstrip("0").rstrip(".")
            verdict(f"{dur} 秒" in sb or f"{dur}s" in sb,
                    f"storyboard 与 render.py 时长一致（{m.group(1)}s）",
                    f"storyboard 未写 render.py 的时长 {m.group(1)}s")


# ---------------------------------------------------------------- 6
def check_intake():
    """入口闸 / 被骂不返工 / 一任务一会话 —— 规则在入口文件与 adapter 里必须齐全"""
    print("[6/7] 入口闸与多任务隔离")
    skill = read("SKILL.md")
    for kw, label in (("## 入口净化", "入口净化节"), ("被骂不返工", "被骂不返工"),
                      ("## 多任务：一任务一会话", "一任务一会话节"), ("另加 3 条", "另加 3 条")):
        verdict(kw in skill, f"SKILL.md 含「{label}」", f"SKILL.md 缺少「{label}」")
    verdict("四条，硬规则" in skill, "SKILL.md 暴君边界为四条",
            "SKILL.md 暴君边界未更新为四条")

    for rel in ("SKILL.md", "README.md", "QUICKSTART.md", "adapters/AGENTS.md",
                "adapters/CLAUDE.md", "adapters/GEMINI.md", "adapters/copilot-instructions.md"):
        body = read(rel)
        if not body:
            continue
        miss = [k for k in ("入口闸", "一任务一会话", "被骂不返工") if k not in body]
        verdict(not miss, f"{rel} 含入口闸 / 一任务一会话 / 被骂不返工",
                f"{rel} 缺少：{'、'.join(miss)}")

    ctx = read("references/17-context.md")
    verdict("## 三、六个污染源" in ctx and "五个污染源" not in ctx,
            "17-context 为六个污染源",
            "17-context 污染源口径未更新（应六个、不得残留「五个污染源」）")
    verdict("## 二、入口闸" in ctx and "## 九、一任务一会话" in ctx,
            "17-context 含 §二 入口闸与 §九 一任务一会话",
            "17-context 缺少入口闸或一任务一会话小节")

    ars = read("references/10-arsenal.md")
    verdict("六个污染源" in ars and "五个污染源" not in ars,
            "10-arsenal 污染源口径为六个",
            "10-arsenal 仍写五个污染源")

    ty = read("references/05-tyrant.md")
    verdict("四条硬规则" in ty and "用户的火气不是验收信号" in ty and "## 八、四种演砸" in ty,
            "05-tyrant 为四条边界、四种演砸",
            "05-tyrant 边界 / 演砸口径未更新（应四条边界、四种演砸）")

    fm = read("references/90-failure-modes.md")
    n_fail = len(re.findall(r"^## \d+ ·", fm, re.M))
    verdict(n_fail == CANON["failures"] and f"{CANON['failures']} 个现场" in fm,
            f"90-failure-modes 为 {n_fail} 个现场",
            f"90-failure-modes 现场数应为 {CANON['failures']}，实得 {n_fail}")
    verdict("## 16 · 用户骂了两句" in fm and "## 17 · 三个不相关的任务" in fm,
            "90-failure-modes 含 16、17 两则新现场",
            "90-failure-modes 缺少 16 / 17 两则新现场")

    pr = read("references/70-prompts.md")
    n_pr = len(re.findall(r"^## \d+ ·", pr, re.M))
    verdict(n_pr == CANON["prompts"] and "## 16 · 入口闸" in pr and "## 17 · 一任务一会话" in pr,
            f"70-prompts 为 {n_pr} 条提示词（含 16 入口闸、17 一任务一会话）",
            f"70-prompts 提示词应为 {CANON['prompts']} 条（含 16 入口闸、17 一任务一会话），实得 {n_pr}")

    wd = read("references/80-words.md")
    counts = {}
    for s in re.split(r"^## ", wd, flags=re.M)[1:]:
        counts[s.splitlines()[0]] = len(re.findall(r"^\|\s*\*\*", s, re.M))
    n_words = sum(counts.values())
    verdict(n_words == CANON["words"], f"80-words 术语 {n_words} 条",
            f"80-words 术语应为 {CANON['words']} 条，实得 {n_words}")

    readme = read("README.md")
    m = re.search(r"(\d+) 个术语（游戏 (\d+) / 软件 (\d+) / 数据 (\d+) / 代理协作 (\d+) / 通用 (\d+)）",
                  readme)
    if not m:
        bad("README 未声明术语分域数字")
    else:
        def sec_count(prefix):
            for title, n in counts.items():
                if title.startswith(prefix):
                    return n
            return -1
        declared = [int(m.group(i)) for i in range(1, 7)]
        actual = [n_words, sec_count("一、"), sec_count("二、"), sec_count("三、"),
                  sec_count("四、"), sec_count("五、")]
        verdict(declared == actual, "README 术语分域数字与 80-words 实际一致",
                f"README 术语数字 {declared} 与 80-words 实际 {actual} 不一致")

    verdict(f"{CANON['prompts']} 条可复制提示词" in readme
            and f"{CANON['failures']} 个翻车现场" in readme,
            "README 的提示词 / 翻车现场数字与 CANON 一致",
            "README 的提示词或翻车现场数字与 CANON 不一致")
    verdict(f"（{CANON['prompts']} 条）" in skill and f"{CANON['failures']} 个翻车现场" in skill,
            "SKILL.md 索引的提示词 / 翻车现场数字与 CANON 一致",
            "SKILL.md 索引的提示词或翻车现场数字与 CANON 不一致")

    inst = read("adapters/INSTALL.md")
    verdict(all(k in inst for k in ("入口闸生效", "多任务隔离生效", "调研先行生效",
                                    "游戏评审团生效", "施压模式生效", "十一项里任一项")),
            "INSTALL 自检含入口闸 / 多任务 / 调研 / 游戏评审 / 施压（十一项）",
            "INSTALL 自检未补到十一项，或缺调研 / 游戏评审 / 施压自检项")

    entry = ("SKILL.md", "README.md", "QUICKSTART.md", "adapters/AGENTS.md",
             "adapters/CLAUDE.md", "adapters/GEMINI.md", "adapters/copilot-instructions.md")
    miss_exc = [rel for rel in entry if "这是废品" not in read(rel)]
    verdict(not miss_exc, "入口文件都写明了「被骂不返工」的例外：显式判定（`这是废品` / `停`）照走流程",
            f"以下文件缺显式判定例外（`这是废品` / `停`）：{'、'.join(miss_exc)}")

    ledger = read("assets/LEDGER.md.tmpl")
    verdict("入口闸" in ledger and "噪声" in ledger,
            "LEDGER 模板含入口闸噪声计数栏",
            "LEDGER 模板缺入口闸噪声计数栏（与「只在 LEDGER 记一行计数」对不上）")

    verdict("用户另外交办的任务" in skill and "不是噪声" in skill
            and "不是噪声" in ctx and "不是噪声" in readme,
            "入口闸写明「用户交办的其它任务不是噪声」",
            "入口闸未区分「无关闲话」与「用户交办的其它任务」（会被误丢）")


# ---------------------------------------------------------------- 7
def check_new_rules():
    """调研先行 / 游戏评审团 / 施压模式 —— 三条新规则在入口文件、提示词、编队与模板里必须齐全"""
    print("[7/7] 调研 / 游戏批判 / 施压模式")
    skill = read("SKILL.md")
    for kw, label in (("## 调研先行", "调研先行节"),
                      ("## 游戏开发：调满子代理，高标准批判当前工程", "游戏批判节"),
                      ("## 施压模式：提速不降质", "施压模式节"),
                      ("先查资料，再用词", "铁律 10 先查资料"),
                      ("先查资料，再开工", "另加第 3 条"),
                      ("## 施压模式", "施压模式节")):
        verdict(kw in skill, f"SKILL.md 含「{label}」", f"SKILL.md 缺少「{label}」")
    verdict("另加 2 条" not in skill, "SKILL.md 已无「另加 2 条」旧口径",
            "SKILL.md 仍残留「另加 2 条」旧口径")

    entry = ("SKILL.md", "README.md", "QUICKSTART.md", "adapters/AGENTS.md",
             "adapters/CLAUDE.md", "adapters/GEMINI.md", "adapters/copilot-instructions.md")
    for rel in entry:
        body = read(rel)
        if not body:
            continue
        miss = [k for k in ("调研先行", "游戏评审团", "施压模式", "验收不降") if k not in body]
        verdict(not miss, f"{rel} 含调研先行 / 游戏评审团 / 施压模式 / 验收不降",
                f"{rel} 缺少：{'、'.join(miss)}")

    for rel in ("README.md", "QUICKSTART.md", "adapters/AGENTS.md",
                "adapters/CLAUDE.md", "adapters/GEMINI.md"):
        body = read(rel)
        if not body:
            continue
        verdict(("另加 2 条" not in body) and ("另加两条" not in body),
                f"{rel} 无「另加 2 条」旧口径",
                f"{rel} 仍残留「另加 2 条 / 另加两条」旧口径")

    pr = read("references/70-prompts.md")
    ok_pr = all(k in pr for k in ("## 18 · 调研先行", "## 19 · 游戏评审团", "## 20 · 施压模式",
                                  "二十条可复制提示词"))
    verdict(ok_pr, "70-prompts 含第 18–20 条（调研先行 / 游戏评审团 / 施压模式）",
            "70-prompts 缺少第 18–20 条，或标题未改为「二十条可复制提示词」")

    fm = read("references/90-failure-modes.md")
    ok_fm = all(k in fm for k in ("## 18 · 凭记忆写 API", "## 19 · 游戏评审团", "## 20 · 用户一催",
                                  "20 个现场"))
    verdict(ok_fm, "90-failure-modes 含 18–20 三则新现场",
            "90-failure-modes 缺少 18 / 19 / 20 三则新现场，或标题不是 20 个现场")

    roster = read("references/40-roster.md")
    n_cards = len(re.findall(r"^### \d+\. ", roster, re.M))
    verdict(n_cards == 12, "40-roster 仍为 12 张角色卡（游戏评审团为派生席）",
            f"40-roster 角色卡应为 12 张，实得 {n_cards} 张")
    verdict("## 游戏评审团（5 席" in roster and "任一维度 ≤2 分不许宣布" in roster,
            "40-roster 含游戏评审团 5 席与评分红线",
            "40-roster 缺少游戏评审团 5 席或评分红线")

    wd = read("references/80-words.md")
    miss_w = [k for k in ("research-first", "high-bar critique", "vertical slice", "crunch mode")
              if k not in wd]
    verdict(not miss_w, "80-words 含四个新术语（调研先行 / 高标准批判 / 竖切 / 施压模式）",
            f"80-words 缺少新术语：{'、'.join(miss_w)}")

    ledger = read("assets/LEDGER.md.tmpl")
    verdict(all(k in ledger for k in ("调研", "游戏评审", "施压模式", "backlog")),
            "LEDGER 模板含调研 / 游戏评审 / 施压与 backlog 栏",
            "LEDGER 模板缺调研 / 游戏评审 / 施压与 backlog 栏")
    bible = read("assets/BIBLE.md.tmpl")
    verdict("先查再写" in bible and "research.md" in bible,
            "BIBLE 模板第 3 段含「先查再写」与调研台账",
            "BIBLE 模板第 3 段未补「先查再写」/ 调研台账")

    ty = read("references/05-tyrant.md")
    verdict("演砸四：把施压演成降验收" in ty and "## 八、四种演砸" in ty,
            "05-tyrant 含「演砸四：把施压演成降验收」",
            "05-tyrant 缺少「演砸四：把施压演成降验收」")
    for rel in ("SKILL.md", "README.md"):
        body = read(rel)
        if not body:
            continue
        verdict("四种演砸" in body and "三种演砸" not in body,
                f"{rel} 已同步为四种演砸且无旧口径",
                f"{rel} 未同步四种演砸，或仍残留「三种演砸」")


def main():
    print(f"校验根目录：{ROOT}\n")
    check_files()
    check_counts()
    check_cross()
    check_refs_and_terms()
    check_entry()
    check_intake()
    check_new_rules()

    print()
    if fails:
        print(f"结果：{len(fails)} 项失败 / {len(passes)} 项通过")
        return 1
    print(f"结果：全部通过（{len(passes)} 项断言）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
