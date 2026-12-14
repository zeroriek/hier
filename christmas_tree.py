#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""终端圣诞树 —— 用 Python 在命令行打印一棵会闪灯的圣诞树。

用法：
    python3 christmas_tree.py              # 一直播放动画，Ctrl+C 退出
    python3 christmas_tree.py -f 1         # 只打印一帧（截图用）
    python3 christmas_tree.py -H 16 -s 0.2 # 更高的树、更快的闪烁

原理很简单：把树看成一堆"行"，每行由「左缩进 + 树叶宽度」组成，
再随机在树叶上放几颗装饰球，每一帧换一种颜色，就成了闪烁效果。
"""

import argparse
import random
import sys
import time

# ---------- 终端颜色（ANSI 转义码） ----------
RESET = "\033[0m"
GREEN = "\033[32m"
DARK_GREEN = "\033[2;32m"
BROWN = "\033[33m"
YELLOW = "\033[1;33m"
RED = "\033[91m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
WHITE = "\033[97m"

BULB_COLORS = [RED, YELLOW, CYAN, MAGENTA, BLUE, WHITE]  # 彩灯可循环使用的颜色
BULBS = "oO@*"                                          # 彩灯的字符形状


class ChristmasTree:
    """一棵圣诞树：负责计算形状，并渲染出某一帧的画面。"""

    def __init__(self, height=12, seed=None):
        self.height = height
        # 第 i 行：左缩进 height-1-i，树叶宽度 2*i+1，逐行变宽形成三角形
        self.rows = [(height - 1 - i, 2 * i + 1) for i in range(height)]

        # 在树叶范围内随机挑选装饰球的位置，位置固定，只有颜色随帧变化
        rng = random.Random(seed)
        self.bulb_positions = []
        for r in range(1, height):
            width = self.rows[r][1]
            count = max(1, width // 4)
            for c in rng.sample(range(width), min(count, width)):
                self.bulb_positions.append((r, c))
        self.bulb_positions = set(self.bulb_positions)

    def render(self, tick):
        """渲染第 tick 帧，返回整屏文本。"""
        left = " " * 2  # 整体左边距
        lines = [left + " " * self.rows[0][0] + YELLOW + "★" + RESET]  # 树顶的星星

        for r, (pad, width) in enumerate(self.rows):
            chars = []
            for c in range(width):
                if (r, c) in self.bulb_positions:
                    # 彩灯：按帧号轮换颜色，看起来就在闪
                    color = BULB_COLORS[(tick + r * 3 + c) % len(BULB_COLORS)]
                    chars.append(color + BULBS[(r + c) % len(BULBS)] + RESET)
                elif width > 1 and (tick * 7 + r * 5 + c * 3) % 31 == 0:
                    # 偶尔闪一下的雪光
                    chars.append(WHITE + "+" + RESET)
                elif c in (0, width - 1) and width > 1:
                    chars.append(DARK_GREEN + "*" + RESET)  # 两侧边缘用深绿，增加层次
                else:
                    chars.append(GREEN + "*" + RESET)
            lines.append(left + " " * pad + "".join(chars))

        # 树干
        trunk_pad = self.height - 2
        for _ in range(3):
            lines.append(left + " " * trunk_pad + BROWN + "|||" + RESET)

        # 地面积雪
        lines.append(left + " " * max(0, self.height - 6) + WHITE + "*  *  *  *" + RESET)

        # 祝福语，逐字换色形成彩虹效果
        lines.append("")
        lines.append(self._rainbow("Merry Christmas", tick, max(0, self.height - 9)))
        lines.append("")
        lines.append(" " * max(0, self.height - 5) + WHITE + "圣诞快乐" + RESET)
        return "\n".join(lines) + "\n"

    @staticmethod
    def _rainbow(text, tick, indent=0):
        colors = [RED, YELLOW, GREEN, CYAN, BLUE, MAGENTA]
        out = [" " * indent]
        for i, ch in enumerate(text):
            if ch == " ":
                out.append(ch)
            else:
                out.append(colors[(i + tick) % len(colors)] + ch + RESET)
        return "".join(out)


def main():
    parser = argparse.ArgumentParser(description="在终端打印一棵会闪灯的圣诞树")
    parser.add_argument("-H", "--height", type=int, default=12, help="树冠层数，默认 12")
    parser.add_argument("-f", "--frames", type=int, default=0, help="播放几帧，0 表示一直播放")
    parser.add_argument("-s", "--speed", type=float, default=0.35, help="每帧间隔秒数，默认 0.35")
    parser.add_argument("--seed", type=int, default=None, help="随机种子，固定装饰球的位置")
    args = parser.parse_args()

    tree = ChristmasTree(height=max(6, args.height), seed=args.seed)
    sys.stdout.write("\033[?25l")  # 隐藏光标，画面更干净
    frame = 0
    try:
        while args.frames <= 0 or frame < args.frames:
            # \033[H 把光标移回左上角，逐帧覆盖，避免整屏清空导致的闪烁
            sys.stdout.write("\033[H" + tree.render(frame))
            sys.stdout.flush()
            time.sleep(args.speed)
            frame += 1
    except KeyboardInterrupt:
        sys.stdout.write("\033[?25h\n")  # 恢复光标
        print("圣诞快乐，我们明年见 :)")
        return
    # 退出前恢复光标显示，避免终端里光标消失
    sys.stdout.write("\033[?25h\n")


if __name__ == "__main__":
    main()
