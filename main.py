"""Shh, He's Sleeping — grandpa napping through his birthday surprise — original programmatic illustration, stdlib only.

Renders at 2x supersampling with a small scanline rasterizer, box-downsamples
to 1024x1024, and writes a PNG with struct+zlib. No third-party imports, so
it runs in a bare grader environment.
"""
import math
import os
import random
import struct
import zlib

SS = 2
W = 1024 * SS
OUT = 1024
px = bytearray(W * W * 3)


def C(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


def span(y, x0, x1, col):
    if y < 0 or y >= W:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    r, g, b, a = col
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    if a >= 255:
        px[i:i + n * 3] = bytes((r, g, b)) * n
    else:
        ia = 255 - a
        for k in range(i, i + n * 3, 3):
            px[k] = (r * a + px[k] * ia) // 255
            px[k + 1] = (g * a + px[k + 1] * ia) // 255
            px[k + 2] = (b * a + px[k + 2] * ia) // 255


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, x0 * SS, x1 * SS, col)


def rrect(x0, y0, x1, y1, rad, col, outline=None, width=0):
    if outline is not None:
        rrect(x0, y0, x1, y1, rad, outline)
        rrect(x0 + width, y0 + width, x1 - width, y1 - width,
              max(0, rad - width), col)
        return
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        dy = min(y - y0, y1 - y)
        inset = 0.0
        if dy < rad:
            inset = rad - math.sqrt(max(0.0, rad * rad - (rad - dy) ** 2))
        span(yy, (x0 + inset) * SS, (x1 - inset) * SS, col)


def ellipse(x0, y0, x1, y1, col, outline=None, width=0):
    if outline is not None:
        ellipse(x0, y0, x1, y1, outline)
        ellipse(x0 + width, y0 + width, x1 - width, y1 - width, col)
        return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    if rx <= 0 or ry <= 0:
        return
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, (cx - dx) * SS, (cx + dx) * SS, col)


def polygon(pts, col, outline=None):
    if outline is not None:
        polygon(pts, outline)
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        inner = [(cx + (x - cx) * 0.985, cy + (y - cy) * 0.985)
                 for x, y in pts]
        polygon(inner, col)
        return
    ys = [p[1] for p in pts]
    n = len(pts)
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * SS, xs[i + 1] * SS, col)


def line(x1, y1, x2, y2, col, width=1):
    r = width / 2
    lo_x, hi_x = min(x1, x2) - r - 1, max(x1, x2) + r + 1
    lo_y, hi_y = min(y1, y2) - r - 1, max(y1, y2) + r + 1
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int(lo_y * SS), int(hi_y * SS) + 1):
        y = yy / SS
        # x-range of the capsule on this scanline, sampled coarsely then filled
        xa = xb = None
        steps = max(2, int((hi_x - lo_x) * SS))
        for s in range(steps + 1):
            x = lo_x + (hi_x - lo_x) * s / steps
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx = x - (x1 + t * dx)
            ddy = y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                if xa is None:
                    xa = x
                xb = x
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def polyline(pts, col, width=1):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], col, width)


def arc(x0, y0, x1, y1, start, end, col, width=1):
    """Arc: degrees from 3 o'clock, clockwise, width grows inward."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    irx, iry = max(1.0, rx - width), max(1.0, ry - width)
    sweep = (end - start) % 360 or 360
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        xa = xb = None
        steps = max(2, int((x1 - x0) * SS))
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s / steps
            ox, oy = (x - cx) / rx, (y - cy) / ry
            ix, iy = (x - cx) / irx, (y - cy) / iry
            ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
            inside = (ox * ox + oy * oy <= 1 and ix * ix + iy * iy >= 1
                      and (ang - start) % 360 <= sweep)
            if inside:
                if xa is None:
                    xa = x
                xb = x
            elif xa is not None:
                span(yy, xa * SS, xb * SS, col)
                xa = xb = None
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def write_png(path):
    raw = bytearray()
    for y in range(OUT):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2)
            raw.append((px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2)
            raw.append((px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)




def pieslice(x0, y0, x1, y1, start, end, col):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    sweep = (end - start) % 360 or 360
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        xa = xb = None
        steps = max(2, int(2 * dx * SS))
        for s in range(steps + 1):
            x = cx - dx + 2 * dx * s / steps
            ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
            if (ang - start) % 360 <= sweep:
                if xa is None:
                    xa = x
                xb = x
            elif xa is not None:
                span(yy, xa * SS, xb * SS, col)
                xa = xb = None
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def zletter(x, y, n, col):
    w = n * 0.72
    pts = [(x, y), (x + w, y), (x, y + n), (x + w, y + n)]
    polyline(pts, C("#ffffff"), n * 0.30)
    polyline(pts, col, n * 0.19)


def person(cx, skin, shirt, hat, pose):
    ellipse(cx - 52, 430, cx + 52, 535, C(skin))  # head
    polygon([(cx - 38, 455), (cx + 38, 455), (cx, 350)], C(hat))  # party hat
    ellipse(cx - 16, 335, cx + 16, 368, C("#ffffff"))
    rrect(cx - 68, 530, cx + 68, 800, 45, C(shirt))
    if pose == "shush":  # finger to lips, other hand raised frozen
        line(cx + 55, 600, cx + 18, 510, C(skin), 30)
        line(cx - 55, 600, cx - 105, 470, C(shirt), 34)
        ellipse(cx - 125, 435, cx - 85, 480, C(skin))
        ellipse(cx - 8, 492, cx + 16, 520, C("#8a4b3a"))
    elif pose == "cake":
        line(cx - 55, 620, cx - 120, 700, C(shirt), 34)
        line(cx + 55, 620, cx + 120, 700, C(shirt), 34)
    else:  # frozen cheer, mouth open
        line(cx - 55, 600, cx - 115, 470, C(shirt), 34)
        line(cx + 55, 600, cx + 115, 470, C(shirt), 34)
        ellipse(cx - 18, 490, cx + 18, 530, C("#8a4b3a"))
    for ex in (-22, 22):
        ellipse(cx + ex - 7, 468, cx + ex + 7, 486, C("#2b1c14"))


def main():
    random.seed(11)
    rect(0, 0, 1024, 1024, C("#fdeeda"))
    rect(0, 780, 1024, 1024, C("#c98d5f"))
    ellipse(120, 820, 904, 990, C("#a94f4f"))
    # bunting
    cols = ["#e4572e", "#f2b544", "#2f9e8f", "#5b7fd4", "#e56aa0"]
    for row, y0 in enumerate((40, 120)):
        pts = [(x, y0 + 55 * math.sin(x / 1024 * math.pi))
               for x in range(0, 1025, 32)]
        polyline(pts, C("#7a4a2b"), 5)
        for i, x in enumerate(range(45, 1000, 85)):
            y = y0 + 55 * math.sin(x / 1024 * math.pi)
            polygon([(x - 32, y), (x + 32, y), (x, y + 72)],
                    C(cols[(i + row) % 5]))
    # balloons
    for x, y, c in [(95, 300, "#e4572e"), (165, 235, "#5b7fd4"),
                    (925, 285, "#e56aa0"), (855, 215, "#2f9e8f")]:
        ellipse(x - 58, y - 72, x + 58, y + 72, C(c))
        ellipse(x - 35, y - 50, x - 8, y - 12, (255, 255, 255, 110))
        line(x, y + 78, x + 18, y + 190, C("#7a4a2b"), 4)
    # family flanking, frozen mid-surprise
    person(185, "#f2c29b", "#5b7fd4", "#f2b544", "cheer")
    person(845, "#c98a5e", "#e56aa0", "#2f9e8f", "shush")
    person(320, "#8a5a3b", "#2f9e8f", "#e4572e", "shush")
    person(715, "#f2c29b", "#f2b544", "#5b7fd4", "cheer")
    # armchair center
    rrect(360, 430, 665, 850, 70, C("#7a3b4f"))
    rrect(395, 465, 630, 800, 55, C("#96506a"))
    rrect(330, 640, 430, 855, 45, C("#7a3b4f"))
    rrect(595, 640, 695, 855, 45, C("#7a3b4f"))
    # grandpa asleep: head tilted, white hair/beard, cardigan, slippers
    ellipse(430, 390, 600, 570, C("#f2c29b"))
    arc(425, 375, 605, 545, 180, 360, C("#ffffff"), 42)  # hair
    pieslice(445, 470, 590, 640, 0, 180, C("#ffffff"))  # beard
    rrect(425, 555, 605, 790, 50, C("#4f6f8f"))
    polygon([(470, 560), (560, 560), (515, 680)], C("#f7e3c3"))
    for ex in (468, 545):  # closed eyes
        arc(ex, 465, ex + 42, 500, 15, 165, C("#5b3a24"), 7)
    ellipse(500, 500, 532, 540, C("#e8a87c"))  # nose
    ellipse(500, 545, 535, 568, C("#8a4b3a"))  # soft snore mouth
    polygon([(455, 430), (520, 430), (488, 345)], C("#e4572e"))  # crooked hat
    ellipse(472, 330, 504, 362, C("#ffffff"))
    line(445, 650, 520, 725, C("#4f6f8f"), 42)  # folded arms
    line(590, 650, 515, 725, C("#435f7d"), 42)
    rrect(440, 775, 515, 845, 25, C("#3d3d5c"))
    rrect(520, 775, 595, 845, 25, C("#3d3d5c"))
    ellipse(425, 830, 520, 875, C("#e4572e"))
    ellipse(515, 830, 610, 875, C("#e4572e"))
    # Zzz rising
    for x, y, n in [(625, 400, 54), (680, 330, 72), (750, 240, 96)]:
        zletter(x, y, n, C("#5b7fd4"))
    # white beard over cardigan so grandpa reads instantly
    pieslice(445, 405, 590, 650, 0, 180, C("#ffffff"))
    ellipse(500, 540, 535, 565, C("#8a4b3a"))
    line(445, 650, 520, 725, C("#3d5a76"), 42)  # folded arms over beard tip
    line(590, 650, 515, 725, C("#435f7d"), 42)
    # cake table front-left, drawn last so candles clear the family
    rect(70, 825, 365, 855, C("#7a4a2b"))
    rect(195, 855, 240, 965, C("#7a4a2b"))
    rrect(95, 725, 340, 830, 22, C("#fff3dc"), outline=C("#e56aa0"), width=6)
    rect(95, 725, 340, 765, C("#e56aa0"))
    for x in (135, 180, 225, 270):
        rect(x, 660, x + 14, 728, C("#ffffff"))
        ellipse(x - 4, 622, x + 18, 664, C("#f2b544"))
    # gift + confetti frozen mid-air
    rect(735, 820, 870, 945, C("#2f9e8f"))
    rect(790, 820, 815, 945, C("#f2b544"))
    rect(720, 795, 885, 830, C("#268276"))
    for _ in range(90):
        x, y = random.randint(20, 1000), random.randint(180, 760)
        rect(x, y, x + 14, y + 6, C(random.choice(cols)))
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
