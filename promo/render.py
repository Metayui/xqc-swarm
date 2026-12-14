#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xqc-swarm 宣传片渲染器
=====================

逐帧合成 -> 原始 RGB 管道 -> ffmpeg 编码。
不依赖任何浏览器/Canvas，中文字形完全可控。

用法：
    python promo/render.py                     # 渲染完整成片
    python promo/render.py --stills 1.2 6.0    # 只导出若干静帧用于检查
    python promo/render.py --seconds 20        # 只渲染前 20 秒

依赖：Pillow、ffmpeg（需在 PATH 中）
字体：Windows 自带 msyhbd.ttc / msyh.ttc / consolab.ttf
"""

import argparse
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
DURATION = 52.0

# ---------------------------------------------------------------- 调色板
BG = (10, 11, 13)
INK = (242, 244, 247)
DIM = (128, 134, 143)
FAINT = (44, 47, 53)
AMBER = (255, 176, 32)
PASS = (74, 222, 128)
FAIL = (226, 90, 78)
PANEL = (17, 19, 24)

# ---------------------------------------------------------------- 字体
FONT_DIR = r"C:\Windows\Fonts"
F_CN_BOLD = os.path.join(FONT_DIR, "msyhbd.ttc")
F_CN = os.path.join(FONT_DIR, "msyh.ttc")
F_MONO = os.path.join(FONT_DIR, "consolab.ttf")

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


# ---------------------------------------------------------------- 缓动
def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def band(t, start, dur):
    """0→1 的线性区间进度"""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return clamp((t - start) / dur)


def pulse(t, start, dur):
    """淡入 -> 保持 -> 淡出，返回 0..1 的可见度"""
    if t < start:
        return 0.0
    p = band(t, start, dur)
    return ease_out(p) if p < 0.18 else (1.0 if p < 0.82 else 1 - ease_in_out((p - 0.82) / 0.18))


# ---------------------------------------------------------------- 基础绘制
SS = 2  # 文字图块超采样倍数，显著改善边缘


def draw_text(base, xy, text, path, size, color, alpha=1.0, anchor="la", tracking=0.0):
    """带超采样与逐字间距的文字绘制。xy 为左上角（anchor 目前只支持 la）。"""
    if alpha <= 0.003 or not text:
        return
    a = int(255 * clamp(alpha))
    if a <= 0:
        return

    f = font(path, size * SS)
    track_px = tracking * SS

    if tracking:
        widths = [f.getbbox(ch)[2] - (f.getbbox(ch)[0] if f.getbbox(ch)[0] > 0 else 0) for ch in text]
        widths = [f.getlength(ch) for ch in text]
        total = sum(widths) + track_px * (len(text) - 1)
        tw, th = int(total) + 8, size * SS * 2
    else:
        tw = int(f.getlength(text)) + 8
        th = size * SS * 2

    tile = Image.new("RGBA", (max(tw, 4), max(th, 4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)

    if tracking:
        x = 4
        for ch in text:
            d.text((x, size * SS * 0.35), ch, font=f, fill=color + (a,))
            x += f.getlength(ch) + track_px
    else:
        d.text((4, size * SS * 0.35), text, font=f, fill=color + (a,))

    tile = tile.resize((max(tile.width // SS, 1), max(tile.height // SS, 1)), Image.LANCZOS)
    base.paste(tile, (int(xy[0]) - 2, int(xy[1]) - int(size * 0.35)), tile)


def text_w(text, path, size, tracking=0.0):
    f = font(path, size)
    if tracking:
        return sum(f.getlength(c) for c in text) + tracking * (len(text) - 1)
    return f.getlength(text)


def center_x(text, path, size, tracking=0.0):
    return (W - text_w(text, path, size, tracking)) / 2


def rect(base, box, color, alpha=1.0, radius=0):
    if alpha <= 0.003:
        return
    layer = Image.new("RGBA", (int(box[2] - box[0]) + 2, int(box[3] - box[1]) + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([1, 1, layer.width - 2, layer.height - 2], radius=radius,
                        fill=color + (int(255 * clamp(alpha)),))
    base.paste(layer, (int(box[0]), int(box[1])), layer)


def line(base, p1, p2, color, width=2, alpha=1.0):
    if alpha <= 0.003:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line([p1, p2], fill=color + (int(255 * clamp(alpha)),), width=width)
    base.paste(layer, (0, 0), layer)


def dot(base, cx, cy, r, color, alpha=1.0):
    if alpha <= 0.003 or r <= 0:
        return
    layer = Image.new("RGBA", (int(r * 2) + 4, int(r * 2) + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([2, 2, layer.width - 2, layer.height - 2], fill=color + (int(255 * clamp(alpha)),))
    base.paste(layer, (int(cx - r), int(cy - r)), layer)


# ---------------------------------------------------------------- 背景
def make_background():
    small = Image.new("RGB", (480, 270), BG)
    px = small.load()
    cx, cy = 240, 120
    for y in range(270):
        for x in range(480):
            dx, dy = (x - cx) / 480, (y - cy) / 270
            d = math.sqrt(dx * dx + dy * dy * 0.9)
            g = max(0.0, 1.0 - d * 1.9)
            px[x, y] = (
                int(BG[0] + 16 * g),
                int(BG[1] + 15 * g),
                int(BG[2] + 11 * g),
            )
    bg = small.resize((W, H), Image.BICUBIC).convert("RGB")

    # 网格
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grid)
    step = 80
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 6), width=1)
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 6), width=1)
    bg.paste(grid, (0, 0), grid)

    # 暗角
    vig = Image.new("L", (480, 270), 0)
    vp = vig.load()
    for y in range(270):
        for x in range(480):
            dx, dy = (x - 240) / 240, (y - 135) / 135
            v = min(1.0, (dx * dx + dy * dy) ** 1.4)
            vp[x, y] = int(150 * v)
    vig = vig.resize((W, H), Image.BICUBIC)
    shadow = Image.new("RGB", (W, H), (0, 0, 0))
    bg = Image.composite(shadow, bg, vig)

    return bg


# ---------------------------------------------------------------- 场景
def s1_title(base, t):
    """0–4.6 片头"""
    a = pulse(t, 0.1, 4.3)
    if a <= 0:
        return

    # 顶部细线展开
    lp = ease_out(band(t, 0.15, 0.8))
    if lp > 0:
        w = 220 * lp
        line(base, (W / 2 - w, 330), (W / 2 + w, 330), AMBER, 2, 0.85 * a)

    draw_text(base, (center_x("PROTOCOL 001", F_MONO, 20, 8), 352),
              "PROTOCOL 001", F_MONO, 20, DIM, a * 0.9, tracking=8)

    # 主标题：蜂群
    ty = 400 + 26 * (1 - ease_out(band(t, 0.35, 0.9)))
    draw_text(base, (center_x("蜂群", F_CN_BOLD, 190, 12), ty),
              "蜂群", F_CN_BOLD, 190, INK, a, tracking=12)

    # 英文名
    draw_text(base, (center_x("xqc-swarm", F_MONO, 46, 4), 660),
              "xqc-swarm", F_MONO, 46, AMBER, a * 0.95, tracking=4)

    draw_text(base, (center_x("面向 AI 代理的并行作战协议", F_CN, 26), 760),
              "面向 AI 代理的并行作战协议", F_CN, 26, DIM, a * 0.9)

    lp2 = ease_out(band(t, 1.1, 0.8))
    if lp2 > 0:
        w = 90 * lp2
        line(base, (W / 2 - w, 830), (W / 2 + w, 830), FAINT, 1, a)


S2_LINES = [
    "你问一句，它答一句。",
    "然后你说：不是这样。",
    "第八遍之后，你开始怀疑是自己没说清。",
]


def s2_pain(base, t):
    """4.6–12.2 痛点"""
    lt = t - 4.6
    a = pulse(lt, 0.0, 7.4)
    if a <= 0:
        return

    draw_text(base, (230, 292), "现在", F_CN_BOLD, 34, AMBER, a * 0.9)

    starts = [0.6, 2.6, 4.8]
    last = -1
    for i, st in enumerate(starts):
        if lt >= st:
            last = i

    # 左侧竖线 + 行号（像一段日志）
    rail = ease_out(band(lt, 0.3, 0.9))
    if rail > 0:
        line(base, (206, 372), (206, 372 + (3 * 122 - 26) * rail), FAINT, 1, a * 0.9)

    for i, s in enumerate(S2_LINES):
        st = starts[i]
        if lt < st:
            continue
        prog = clamp((lt - st) / (len(s) * 0.07))
        shown = s[: max(1, int(len(s) * prog))] if prog < 1 else s
        done = prog >= 1
        alpha = a * (1.0 if i == last else 0.72)
        y = 384 + i * 122

        draw_text(base, (150, y + 16), f"0{i + 1}", F_MONO, 19, DIM,
                  a * 0.5 * clamp(band(lt, st, 0.3)))
        draw_text(base, (230, y), shown, F_CN, 56, INK, alpha)

        # 光标只在最新一行闪烁
        if i == last and (not done or (lt - st) % 1.0 < 0.5):
            cw = text_w(shown, F_CN, 56)
            rect(base, (230 + cw + 8, y + 8, 230 + cw + 22, y + 60),
                 AMBER, alpha * (0.85 if not done else 0.5))

    lp = ease_out(band(lt, 6.4, 0.7))
    if lp > 0:
        line(base, (230, 792), (230 + 700 * lp, 792), FAINT, 2, a * 0.7)


def s3_swarm(base, t):
    """12.2–19.6 转折 + 蜂群可视化"""
    lt = t - 12.2
    a = pulse(lt, 0.0, 7.2)
    if a <= 0:
        return

    draw_text(base, (center_x("换一种用法。", F_CN_BOLD, 96), 180), "换一种用法。",
              F_CN_BOLD, 96, INK, a * clamp(band(lt, 0.1, 0.6)))

    draw_text(base, (center_x("同时开一群人，每人一个产物。", F_CN, 40), 330),
              "同时开一群人，每人一个产物。", F_CN, 40, DIM, a * clamp(band(lt, 0.9, 0.7)))

    # 蜂群点阵
    cols, rows = 7, 4
    x0, y0 = 498, 450
    dx, dy = 150, 118
    appear0 = 1.8
    pts = []
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            st = appear0 + idx * 0.05
            p = ease_out(band(lt, st, 0.45))
            if p <= 0:
                continue
            cx = x0 + c * dx + (r % 2) * 24
            cy = y0 + r * dy
            pts.append((cx, cy, p, idx))

    # 连线
    for i, (cx1, cy1, p1, _) in enumerate(pts):
        for cx2, cy2, p2, _ in pts[i + 1:]:
            dist = math.hypot(cx2 - cx1, cy2 - cy1)
            if dist < dx * 1.15:
                la = 0.10 * min(p1, p2) * (1 + 0.6 * math.sin(lt * 2.2 + cx1 * 0.01))
                line(base, (cx1, cy1), (cx2, cy2), AMBER, 1, min(0.22, la) * a)

    for cx, cy, p, idx in pts:
        r = 6.5 * p
        col = AMBER if idx % 5 == 0 else INK
        dot(base, cx, cy, r, col, a * (0.9 if idx % 5 == 0 else 0.55) * p)

    draw_text(base, (center_x("只验证据。留最好的，删掉其余。", F_CN, 30), 940),
              "只验证据。留最好的，删掉其余。", F_CN, 30, DIM, a * clamp(band(lt, 2.6, 0.8)))


def s4_pillars(base, t):
    """19.6–28.2 三根支柱"""
    lt = t - 19.6
    a = pulse(lt, 0.0, 8.0)
    if a <= 0:
        return

    draw_text(base, (200, 150), "三根支柱", F_CN_BOLD, 64, INK, a * clamp(band(lt, 0.1, 0.6)))
    draw_text(base, (200 + 300, 186), "t h e   t h r e e   p i l l a r s", F_MONO, 20, DIM,
              a * 0.45 * clamp(band(lt, 0.4, 0.6)))

    rows = [
        ("01", "术语密度", "「手感飘」→ coyote time 6 帧"),
        ("02", "并行试错", "五份草稿，只留一份"),
        ("03", "证据验收", "「已完成」不算完成"),
    ]
    for i, (num, title, sub) in enumerate(rows):
        st = 0.55 + i * 0.55
        p = ease_out(band(lt, st, 0.7))
        if p <= 0:
            continue
        y = 330 + i * 200
        alpha = a * clamp(band(lt, st, 0.5))

        # 编号
        draw_text(base, (200, y), num, F_MONO, 30, AMBER, alpha * 0.9, tracking=2)
        # 标题
        draw_text(base, (200 + 70 + 26 * (1 - p), y - 16), title, F_CN_BOLD, 62, INK, alpha)
        # 副行
        draw_text(base, (200 + 70 + 8 * (1 - p), y + 78), sub, F_CN, 28, DIM, alpha * 0.95)

        # 分隔线
        lw = 1240 * p
        line(base, (200, y + 152), (200 + lw, y + 152), FAINT, 1, alpha * 0.8)


S5_CMD = [
    ("蜂群全开", "按实测上限并行，允许试错"),
    ("扇出五份", "同一目标，五个互斥方案"),
    ("压测一千", "1000 个自动实例跑穿"),
    ("证明或反例", "证明不变量，或给出破坏它的步骤"),
    ("要证据", "L0 不算交付"),
]


def s5_terminal(base, t):
    """28.2–36.4 命令词终端"""
    lt = t - 28.2
    a = pulse(lt, 0.0, 7.8)
    if a <= 0:
        return

    pw, ph = 1240, 620
    px, py = (W - pw) / 2, 240
    rect(base, (px, py, px + pw, py + ph), PANEL, a * 0.96, radius=14)
    line(base, (px, py + 54), (px + pw, py + 54), FAINT, 1, a * 0.9)

    for i, c in enumerate([FAIL, AMBER, PASS]):
        dot(base, px + 34 + i * 26, py + 27, 6, c, a * 0.75)

    draw_text(base, (px + 120, py + 16), "xqc-swarm — bash", F_MONO, 18, DIM, a * 0.8)

    for i, (cmd, desc) in enumerate(S5_CMD):
        st = 0.6 + i * 1.05
        if lt < st:
            continue
        prog = clamp((lt - st) / (len(cmd) * 0.07))
        shown = cmd[: max(1, int(len(cmd) * prog))]
        y = py + 96 + i * 84
        alpha = a * clamp(band(lt, st, 0.3))

        draw_text(base, (px + 56, y), "$", F_MONO, 30, AMBER, alpha)
        draw_text(base, (px + 92, y), shown, F_CN_BOLD, 34, INK, alpha)
        if prog >= 1:
            draw_text(base, (px + 560, y + 6), "# " + desc, F_CN, 22, DIM,
                      alpha * clamp(band(lt, st + 0.25, 0.4)))

    # 结论行
    p = ease_out(band(lt, 6.2, 0.7))
    if p > 0:
        y = py + ph - 92
        line(base, (px + 56, y - 24), (px + pw - 56, y - 24), FAINT, 1, a * p)
        # 对勾用两段线画，不依赖字体字形（Consolas/雅黑在部分机器上是豆腐块）
        cx, cy = px + 64, y + 14
        line(base, (cx - 10, cy - 1), (cx - 3, cy + 7), PASS, 3, a * p)
        line(base, (cx - 3, cy + 7), (cx + 9, cy - 9), PASS, 3, a * p)
        draw_text(base, (px + 92, y), "5 个单元 · 证据落 .swarm/proof/", F_CN_BOLD, 30, PASS, a * p)


def s6_proof(base, t):
    """36.4–43.6 证据阶梯"""
    lt = t - 36.4
    a = pulse(lt, 0.0, 7.2)
    if a <= 0:
        return

    draw_text(base, (center_x("别说做完了。", F_CN_BOLD, 88), 190), "别说做完了。",
              F_CN_BOLD, 88, INK, a * clamp(band(lt, 0.1, 0.6)))
    draw_text(base, (center_x("给我证据。", F_CN_BOLD, 88), 300), "给我证据。",
              F_CN_BOLD, 88, AMBER, a * clamp(band(lt, 0.5, 0.6)))

    rows = [
        ("L0", "自述「已完成」", 0.28, FAIL),
        ("L1", "产物存在", 0.28, (150, 155, 165)),
        ("L2", "自动验证通过", 0.62, AMBER),
        ("L3", "端到端实证", 1.0, PASS),
    ]
    base_y = 560
    for i, (lv, label, frac, col) in enumerate(rows):
        st = 1.1 + i * 0.42
        p = ease_out(band(lt, st, 0.6))
        if p <= 0:
            continue
        y = base_y + i * 88
        alpha = a * clamp(band(lt, st, 0.4))

        draw_text(base, (420, y - 6), lv, F_MONO, 26, col, alpha, tracking=1)
        draw_text(base, (500, y - 4), label, F_CN, 30, INK if i > 0 else FAIL, alpha * 0.95)

        bw = 480 * frac * p
        if bw > 2:
            rect(base, (880, y + 2, 880 + bw, y + 24), col,
                 alpha * (0.75 if i else 0.22), radius=4)
        if i == 0 and p > 0.5:
            line(base, (876, y + 30), (880 + bw + 12, y - 6), FAIL, 2, alpha * 0.65)

    draw_text(base, (880, 950), "功能类 ≥ L2　　体验/性能类 ≥ L3", F_CN, 24, DIM,
              a * clamp(band(lt, 3.2, 0.6)))


def s7_end(base, t):
    """43.6–52 收尾"""
    lt = t - 43.6
    a = pulse(lt, 0.0, 8.4)
    if a <= 0:
        return

    lp = ease_out(band(lt, 0.2, 0.9))
    if lp > 0:
        w = 260 * lp
        line(base, (W / 2 - w, 380), (W / 2 + w, 380), AMBER, 2, a * 0.8)

    draw_text(base, (center_x("xqc-swarm", F_MONO, 88, 6), 430), "xqc-swarm", F_MONO, 88,
              INK, a, tracking=6)

    draw_text(base, (center_x("9 个阶段　·　4 道门禁　·　16 个命令词", F_CN, 30), 590),
              "9 个阶段　·　4 道门禁　·　16 个命令词", F_CN, 30, DIM,
              a * clamp(band(lt, 0.8, 0.7)))

    # 命令胶囊
    tags = ["蜂群全开", "扇出五份", "要证据", "缩小地图"]
    total = sum(text_w(x, F_CN, 22) + 56 for x in tags) + 18 * (len(tags) - 1)
    x = (W - total) / 2
    for i, tag in enumerate(tags):
        p = ease_out(band(lt, 1.4 + i * 0.18, 0.5))
        if p > 0:
            tw = text_w(tag, F_CN, 22) + 56
            rect(base, (x, 680, x + tw, 724), AMBER, a * 0.10 * p, radius=22)
            draw_text(base, (x + 28, 692), tag, F_CN, 22, AMBER, a * 0.85 * p)
        x += text_w(tag, F_CN, 22) + 56 + 18

    draw_text(base, (center_x("github.com/Metayui/xqc-swarm", F_MONO, 26, 2), 828),
              "github.com/Metayui/xqc-swarm", F_MONO, 26, INK, a * 0.7 * clamp(band(lt, 2.4, 0.7)),
              tracking=2)

    # 结尾黑场
    fade = 1 - ease_in_out(band(lt, 7.0, 1.2))
    if fade < 1:
        overlay = Image.new("RGB", (W, H), (0, 0, 0))
        base.paste(Image.blend(base, overlay, 1 - fade), (0, 0))


SCENES = [
    (0.0, 4.6, s1_title),
    (4.6, 12.2, s2_pain),
    (12.2, 19.6, s3_swarm),
    (19.6, 28.2, s4_pillars),
    (28.2, 36.4, s5_terminal),
    (36.4, 43.6, s6_proof),
    (43.6, DURATION, s7_end),
]


def render_frame(bg, t):
    frame = bg.copy()
    for start, end, fn in SCENES:
        if start <= t < end:
            fn(frame, t)
            # 场景切换的快速压黑
            into = t - start
            if into < 0.16:
                k = 1 - ease_out(into / 0.16)
                if k > 0.01:
                    frame.paste(Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), k * 0.55), (0, 0))
            break
    return frame


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="promo/xqc-swarm-promo.mp4")
    ap.add_argument("--seconds", type=float, default=DURATION)
    ap.add_argument("--stills", nargs="*", type=float, default=None)
    args = ap.parse_args()

    bg = make_background()

    if args.stills is not None:
        os.makedirs("promo/stills", exist_ok=True)
        for t in args.stills:
            img = render_frame(bg, t)
            path = f"promo/stills/t{str(t).replace('.', '_')}.png"
            img.save(path)
            print("saved", path)
        return

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ffmpeg 不在 PATH 中", file=sys.stderr)
        sys.exit(1)

    total = int(args.seconds * FPS)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        args.out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    for i in range(total):
        t = i / FPS
        frame = render_frame(bg, t)
        proc.stdin.write(frame.tobytes())
        if i % 60 == 0:
            print(f"  frame {i}/{total}  ({t:.1f}s)", flush=True)

    proc.stdin.close()
    proc.wait()
    print("done ->", args.out)


if __name__ == "__main__":
    main()
