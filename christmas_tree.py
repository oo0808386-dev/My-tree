#!/usr/bin/env python3
import math
import os
import random
import shutil
import sys
import time

MESSAGE = "MERRY CHRISTMAS"
T_MSG = 6.0
FPS = 30
SHADES = ".:-=+*%#@"

random.seed(7)
GREENS = [22, 28, 34, 40, 46, 71]
LIGHTS = [196, 220, 39, 15, 201, 208]

points = []
for _ in range(3200):
    y = random.random() ** 0.9
    tier = (y * 5) % 1.0
    r = (1 - y) * (0.55 + 0.45 * (1 - tier)) * (0.85 + 0.15 * random.random())
    th = random.random() * 2 * math.pi
    light = random.random() < 0.08
    color = random.choice(LIGHTS) if light else random.choice(GREENS)
    points.append((y, th, r, color, light, random.random() * 6.28))
for _ in range(200):
    y = -0.12 * random.random()
    th = random.random() * 2 * math.pi
    points.append((y, th, 0.07, random.choice([94, 130, 52]), False, 0))

snow = [[random.random(), random.random(), 0.05 + random.random() * 0.15]
        for _ in range(120)]
stars = [(random.random(), random.random(), random.random() * 6.28)
         for _ in range(70)]


def render(t, W, H):
    rows = H - 1
    chars = [[" "] * W for _ in range(rows)]
    cols = [[0] * W for _ in range(rows)]
    zb = [[-9.0] * W for _ in range(rows)]

    def put(r, c, ch, color, z=-8.0):
        if 0 <= r < rows and 0 <= c < W and z >= zb[r][c]:
            zb[r][c] = z
            chars[r][c] = ch
            cols[r][c] = color

    for sx, sy, ph in stars:
        if math.sin(t * 2 + ph) > -0.3:
            put(int(sy * rows * 0.75), int(sx * W), "+" if ph > 3 else ".", 250, -9)

    for f in snow:
        f[1] += f[2] / FPS
        f[0] += math.sin(t + f[1] * 9) * 0.0008
        if f[1] > 1:
            f[1], f[0] = 0, random.random()
        put(int(f[1] * rows), int((f[0] % 1) * W), "*" if f[2] > 0.15 else ".", 255, -8)

    ang = t * 0.6
    ca, sa = math.cos(ang), math.sin(ang)
    th_rows = rows - 6
    base = rows - 3
    cx = W // 2
    rr = th_rows * 0.42
    for y, th, r, color, light, ph in points:
        x0, z0 = r * math.cos(th), r * math.sin(th)
        x = x0 * ca + z0 * sa
        z = -x0 * sa + z0 * ca
        row = int(base - y * th_rows)
        col = int(cx + x * rr * 2)
        n = max(0.0, min(0.999, (z + 0.6) / 1.2))
        if light:
            on = math.sin(t * 3 + ph) > -0.2
            ch = "@" if on else "o"
            c = color if on else 22
        else:
            ch = SHADES[int(n * (len(SHADES) - 1))]
            c = color
        put(row, col, ch, c, z)

    top = base - th_rows - 1
    flash = 0.5 + 0.5 * math.sin(t * 4)
    sc = 226 if flash > 0.4 else 220
    put(top, cx, "*", sc, 5)
    put(top - 1, cx, "|", sc, 5)
    put(top + 1, cx, "|", 220, 5)
    for d in (-2, -1, 1, 2):
        if flash > 0.5:
            put(top, cx + d, "-", 226, 5)
    if flash > 0.7:
        put(top - 1, cx - 2, "\\", 226, 5)
        put(top - 1, cx + 2, "/", 226, 5)

    for c in range(W):
        put(rows - 1, c, "_" if c % 3 else "~", 255, -7)

    if t > T_MSG:
        shown = min(len(MESSAGE), int((t - T_MSG) * 8))
        x0 = (W - len(MESSAGE)) // 2
        palette = [196, 220, 46]
        for i, ch in enumerate(MESSAGE[:shown]):
            if ch != " ":
                put(rows - 2, x0 + i, ch, palette[(i // 2 + int(t * 1.5)) % 3], 9)

    out = []
    last = -1
    for r in range(rows):
        line = []
        for c in range(W):
            col = cols[r][c]
            if chars[r][c] == " ":
                line.append(" ")
                continue
            if col != last:
                line.append("\x1b[38;5;%dm" % col)
                last = col
            line.append(chars[r][c])
        out.append("".join(line))
    return "\x1b[H" + "\n".join(out) + "\x1b[0m"


def main():
    if os.name == "nt":
        os.system("")
    sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[2J")
    start = time.time()
    try:
        while True:
            W, H = shutil.get_terminal_size((80, 24))
            t = time.time() - start
            sys.stdout.write(render(t, W, H))
            sys.stdout.flush()
            time.sleep(1 / FPS)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\x1b[?1049l")
        print("Merry Christmas!")


if __name__ == "__main__":
    main()
