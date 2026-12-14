#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xqc-swarm 一致性校验
====================

这套文档的核心主张是"证据制验收"。所以它自己也必须能被验。
本脚本在 CI 里跑，断言四类东西：

  1. 计数      —— 12 条铁律 / 9 个阶段（0–8）/ 4 道门禁 / 16 个命令词
  2. 交叉一致  —— 同一组数字在四份入口文件里说法一致，且无旧口径残留
  3. 引用完整  —— 文档里提到的每个 references/ assets/ adapters/ 路径都真实存在
  4. 术语纪律  —— 被统一掉的旧叫法不得回流

用法：
    python scripts/check.py            # 通过退出码 0，失败退出码 1
    python scripts/check.py -v         # 同时打印每个通过的断言
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERBOSE = "-v" in sys.argv or "--verbose" in sys.argv

CANON = {
    "laws": 12,
    "stages": 9,
    "gates": 4,
    "commands": 16,
}

STAGE_NAMES = ["装弹", "圣经", "拆片", "编队", "开群", "盯盘", "收尸", "固化", "重置"]
GATES = ["G0", "G1", "G2", "G3"]

ENTRY_FILES = ["SKILL.md", "QUICKSTART.md", "adapters/AGENTS.md", "README.md"]

REQUIRED_FILES = [
    "README.md", "SKILL.md", "QUICKSTART.md", "LICENSE", "CHANGELOG.md", ".gitignore",
    "references/00-doctrine.md", "references/10-arsenal.md", "references/20-bible.md",
    "references/30-split.md", "references/40-roster.md", "references/50-spawn.md",
    "references/60-proof.md", "references/70-prompts.md", "references/80-words.md",
    "references/90-failure-modes.md",
    "assets/BIBLE.md.tmpl", "assets/WORK-BREAKDOWN.md.tmpl", "assets/TASK-CARD.md.tmpl",
    "assets/PROOF.md.tmpl", "assets/ROSTER.md.tmpl", "assets/JUDGE.md.tmpl",
    "assets/LEDGER.md.tmpl", "assets/SKILL-RULE.md.tmpl", "assets/config-snippets.md",
    "adapters/INSTALL.md", "adapters/AGENTS.md", "adapters/CLAUDE.md",
    "adapters/GEMINI.md", "adapters/copilot-instructions.md",
    "examples/README.md", "examples/01-game-prototype.md", "examples/02-software-export.md",
    "promo/storyboard.md", "promo/render.py", "promo/audio.py", "scripts/check.py",
]

# 已统一掉的旧叫法 —— 回流即视为回归
BANNED = {
    "账本": "台账",
    "子智能体": "子代理",
    "工单": "任务卡",
    "可验验收": "可验的验收",
}
# 只检查正文，不检查本脚本与历史记录
BANNED_EXTRA = {"检查点": "门禁（指流程节点时）"}

fails = []
passes = []


def ok(msg):
    passes.append(msg)
    if VERBOSE:
        print(f"  ✓ {msg}")


def bad(msg):
    fails.append(msg)
    print(f"  ✗ {msg}")


def read(rel):
    p = ROOT / rel
    if not p.exists():
        bad(f"缺少文件：{rel}")
        return ""
    return p.read_text(encoding="utf-8")


def section(text, start_pat, stop_pat=None, level=2):
    """取从 start_pat 匹配行开始，到下一个同级标题（或 stop_pat）之前的内容"""
    m = re.search(start_pat, text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    if stop_pat:
        m2 = re.search(stop_pat, rest, re.M)
        return rest[: m2.start()] if m2 else rest
    m2 = re.search(r"^#{1,%d} " % level, rest, re.M)
    return rest[: m2.start()] if m2 else rest


# ---------------------------------------------------------------- 1. 文件齐全
def check_files():
    print("[1/4] 文件齐全")
    missing = [f for f in REQUIRED_FILES if not (ROOT / f).exists()]
    for f in missing:
        bad(f"缺少必需文件：{f}")
    if not missing:
        ok(f"{len(REQUIRED_FILES)} 个必需文件全部存在")


# ---------------------------------------------------------------- 2. 计数
def check_counts():
    print("[2/4] 计数口径")
    skill = read("SKILL.md")

    laws_sec = section(skill, r"^## 铁律 12 条.*$", r"^---\s*$")
    laws = len(re.findall(r"^\d{1,2}\.\s+\*\*", laws_sec, re.M))
    if laws == CANON["laws"]:
        ok(f"SKILL.md 铁律 {laws} 条")
    else:
        bad(f"SKILL.md 铁律应为 {CANON['laws']} 条，实得 {laws} 条")

    cmd_sec = section(skill, r"^## 命令词表.*$", r"^---\s*$")
    cmds = len(re.findall(r"^\|.*?`[^`]+`", cmd_sec, re.M))
    if cmds == CANON["commands"]:
        ok(f"SKILL.md 命令词 {cmds} 个")
    else:
        bad(f"SKILL.md 命令词应为 {CANON['commands']} 个，实得 {cmds} 个")

    for name in STAGE_NAMES:
        if name not in skill:
            bad(f"SKILL.md 缺少阶段名：{name}")
    ok("9 个阶段名齐全")

    for g in GATES:
        if g not in skill:
            bad(f"SKILL.md 缺少门禁：{g}")
    ok("G0–G3 门禁齐全")


# ---------------------------------------------------------------- 3. 交叉一致
def check_cross():
    print("[3/4] 跨文件一致")
    for rel in ENTRY_FILES:
        text = read(rel)
        if not text:
            continue

        body = "\n".join(
            ln for ln in text.splitlines() if not any(k in ln for k in ("旧口径", "旧叫法"))
        )
        if re.search(r"8\s*(个)?阶段", body):
            bad(f"{rel} 仍在使用旧口径「8 阶段」")
        if "9 个阶段" not in text and "9 阶段" not in text:
            bad(f"{rel} 未标注「9 个阶段」")

        n_cmd = len(re.findall(r"^\|.*?`[^`]+`", section(text, r"^##\s*.*命令词.*$", r"^##\s|\Z"), re.M))
        if rel in ("QUICKSTART.md", "adapters/AGENTS.md") and n_cmd and n_cmd != CANON["commands"]:
            bad(f"{rel} 命令词表 {n_cmd} 行，应为 {CANON['commands']}")

    # 任务卡的 FORBIDDEN 固定 5 条
    card = read("assets/TASK-CARD.md.tmpl")
    forb = section(card, r"^## FORBIDDEN.*$", r"^---\s*$")
    n_forb = len(re.findall(r"^-\s+不许", forb, re.M))
    if n_forb == 5:
        ok("TASK-CARD 的 FORBIDDEN 为 5 条")
    else:
        bad(f"TASK-CARD 的 FORBIDDEN 应为 5 条，实得 {n_forb} 条")

    # 证据分级口径存在且一致
    proof = read("references/60-proof.md")
    for lv in ("L0", "L1", "L2", "L3"):
        if lv not in proof:
            bad(f"references/60-proof.md 缺少证据级 {lv}")
    ok("证据四级 L0–L3 齐全")

    # 示例必须自述为合成推演
    ex = read("examples/README.md")
    if not re.search(r"合成|推演|不是.*真实", ex):
        bad("examples/README.md 未声明这些是合成示例（会被读者当成真实运行记录）")
    else:
        ok("examples 已声明为合成示例")


# ---------------------------------------------------------------- 4. 引用与术语
def check_refs_and_terms():
    print("[4/4] 引用完整与术语纪律")
    md_files = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts]
    md_files += [p for p in ROOT.rglob("*.tmpl")]

    pat = re.compile(r"`(references/[\w\-.]+\.md|assets/[\w\-.]+|adapters/[\w\-.]+)`")
    checked = 0
    for p in md_files:
        text = p.read_text(encoding="utf-8", errors="replace")
        for ref in set(pat.findall(text)):
            checked += 1
            if not (ROOT / ref).exists():
                bad(f"{p.relative_to(ROOT)} 引用了不存在的路径：{ref}")
    ok(f"检查了 {checked} 处文件引用")

    for p in md_files:
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("scripts/", "promo/")):
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        # 解释「旧叫法不得回流」的句子本身会含旧叫法，排除这类说明行
        text = "\n".join(
            ln for ln in raw.splitlines()
            if not any(k in ln for k in ("旧叫法", "旧口径", "BANNED", "应改为"))
        )
        for word, repl in BANNED.items():
            if word in text:
                bad(f"{rel} 出现旧叫法「{word}」，应改为「{repl}」")
        for word, repl in BANNED_EXTRA.items():
            if word in text and "Agent Teams" not in text:
                bad(f"{rel} 出现旧叫法「{word}」，应改为「{repl}」")

    if not any("旧叫法" in f for f in fails):
        ok("术语纪律：无旧叫法回流")


def main():
    print(f"校验根目录：{ROOT}\n")
    check_files()
    check_counts()
    check_cross()
    check_refs_and_terms()

    print()
    if fails:
        print(f"结果：{len(fails)} 项失败 / {len(passes)} 项通过")
        return 1
    print(f"结果：全部通过（{len(passes)} 项断言）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
