#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xqc-swarm 宣传片音轨合成（纯标准库，无第三方依赖）

产出 promo/bed.wav：极简氛围垫 + 场景切换的轻点击，音量刻意压低，
不抢画面，也不会像罐头配乐。

用法：python promo/audio.py
"""

import array
import math
import os
import struct
import wave

SR = 44100
DUR = 52.0
N = int(SR * DUR)

# 场景起点（与 render.py 的 SCENES 对齐）
CUTS = [0.0, 4.6, 12.2, 19.6, 28.2, 36.4, 43.6]


def env_fade(t):
    """整体淡入淡出"""
    if t < 2.5:
        return t / 2.5
    if t > DUR - 2.5:
        return max(0.0, (DUR - t) / 2.5)
    return 1.0


def drone(t):
    """低频垫：55Hz 与五度 82.5Hz，加一个缓慢的呼吸包络"""
    lfo = 0.75 + 0.25 * math.sin(2 * math.pi * 0.055 * t - math.pi / 2)
    a = math.sin(2 * math.pi * 55.0 * t)
    b = math.sin(2 * math.pi * 82.5 * t)
    c = math.sin(2 * math.pi * 110.0 * t) * 0.5 + math.sin(2 * math.pi * 164.8 * t) * 0.25
    return (a * 0.55 + b * 0.30 + c * 0.15) * lfo


def tick(t):
    """场景切换的轻点击：两个高频衰减 + 一个低频闷响"""
    out = 0.0
    for cut in CUTS:
        d = t - cut
        if 0 <= d < 0.12:
            e = math.exp(-d / 0.014)
            out += (math.sin(2 * math.pi * 1800 * d) * 0.5 +
                    math.sin(2 * math.pi * 2900 * d) * 0.3) * e
            out += math.sin(2 * math.pi * 95 * d) * math.exp(-d / 0.045) * 0.8
    return out * 0.10


def swell(t):
    """收尾前的低频推进，制造结束感"""
    d = t - 45.5
    if 0 <= d < 4.0:
        k = math.sin(math.pi * d / 4.0) ** 2
        return math.sin(2 * math.pi * 41.2 * (d)) * k * 0.55
    return 0.0


def main():
    buf = array.array("h", [0]) * N
    for i in range(N):
        t = i / SR
        s = drone(t) * 0.16 + tick(t) + swell(t) * 0.25
        s *= env_fade(t)
        # 软限幅
        s = math.tanh(s * 1.2) * 0.85
        buf[i] = int(max(-1.0, min(1.0, s)) * 32000)

    os.makedirs("promo", exist_ok=True)
    path = "promo/bed.wav"
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(buf.tobytes())

    peak = max(abs(x) for x in buf[::997])
    print(f"wrote {path}  {DUR:.0f}s  peak≈{peak}/32767")


if __name__ == "__main__":
    main()
