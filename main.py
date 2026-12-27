#!/usr/bin/env python3
"""The penguin on the lighthouse: one wordless picture.

Original procedural Pillow illustration, no assets and no text anywhere
in the image. Writes entry.png (1024x1024) into $MAKEFUN_OUTPUT_DIR
(default /output).
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2
W = H = 1024
INK = (24, 28, 52)
WHITE = (255, 252, 244)
SNOW = (238, 246, 252)
RED = (216, 62, 58)
RED_D = (172, 40, 46)
CREAM = (252, 240, 214)
NAVY = (34, 42, 78)
TEAL = (28, 110, 128)
YELLOW = (255, 196, 66)
ORANGE = (244, 138, 44)

img = Image.new("RGB", (W * S, H * S), NAVY)
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return [x * S for x in v]


def rect(b, fill, outline=None, width=1, radius=0):
    if radius:
        d.rounded_rectangle(sc(b), radius=radius * S, fill=fill,
                            outline=outline, width=width * S)
    else:
        d.rectangle(sc(b), fill=fill, outline=outline, width=width * S)


def ell(b, fill, outline=None, width=1):
    d.ellipse(sc(b), fill=fill, outline=outline, width=width * S)


def line(pts, fill, width=4):
    d.line([(x * S, y * S) for x, y in pts], fill=fill,
           width=width * S, joint="curve")


def poly(pts, fill, outline=None, width=1):
    p = [(x * S, y * S) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=width * S, joint="curve")


def curve(pts, fill, width):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(len(P) - 3):
        for t in [j / 16 for j in range(16)]:
            x = 0.5 * ((2 * P[i + 1][0]) + (-P[i][0] + P[i + 2][0]) * t +
                       (2 * P[i][0] - 5 * P[i + 1][0] + 4 * P[i + 2][0] - P[i + 3][0]) * t * t +
                       (-P[i][0] + 3 * P[i + 1][0] - 3 * P[i + 2][0] + P[i + 3][0]) * t ** 3)
            y = 0.5 * ((2 * P[i + 1][1]) + (-P[i][1] + P[i + 2][1]) * t +
                       (2 * P[i][1] - 5 * P[i + 1][1] + 4 * P[i + 2][1] - P[i + 3][1]) * t * t +
                       (-P[i][1] + 3 * P[i + 1][1] - 3 * P[i + 2][1] + P[i + 3][1]) * t ** 3)
            out.append((x, y))
    out.append(pts[-1])
    line(out, fill, width)


def star(cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(pts, fill)


def build():
    rng = random.Random(20261228)
    # ---- dusk sky, fading from deep blue to a warm horizon ----
    top, mid, low = (24, 34, 84), (62, 84, 148), (244, 150, 96)
    for y in range(0, 760, 6):
        t = y / 760
        if t < 0.62:
            a, b, u = top, mid, t / 0.62
        else:
            a, b, u = mid, low, (t - 0.62) / 0.38
        c = tuple(int(p + (q - p) * u) for p, q in zip(a, b))
        rect([0, y, 1024, y + 6], c)
    # stars fading out toward the horizon
    for _ in range(150):
        x, y = rng.uniform(8, 1016), rng.uniform(10, 520)
        if 360 < x < 680 and y < 430:
            continue
        r = rng.uniform(1.4, 3.4)
        a = int(230 * max(0.0, 1 - y / 560))
        ell([x - r, y - r, x + r, y + r], (255, 250, 225, a))
    for cx, cy, r in [(128, 118, 17), (884, 92, 14), (790, 238, 11), (196, 300, 10)]:
        star(cx, cy, r, (255, 244, 196, 235))
    # crescent moon, upper left
    ell([66, 58, 178, 170], (255, 238, 188), INK, 5)
    ell([104, 44, 204, 156], (28, 40, 92))
    # soft clouds
    for cx, cy, w in [(250, 210, 190), (820, 330, 220), (150, 430, 160)]:
        for dx, dy, rw in [(-0.42, 8, 0.55), (0, -10, 0.72), (0.42, 8, 0.55)]:
            ell([cx + dx * w - rw * w / 2, cy + dy - 26,
                 cx + dx * w + rw * w / 2, cy + dy + 26], (70, 84, 140, 150))

    # ---- sea ----
    rect([0, 742, 1024, 1024], (22, 82, 116))
    for y in range(742, 1024, 7):
        t = (y - 742) / 282
        c = tuple(int(p + (q - p) * t) for p, q in zip((34, 112, 140), (14, 52, 92)))
        rect([0, y, 1024, y + 7], c)
    # moonlit / lamp-lit glitter path on the water
    for _ in range(90):
        y = rng.uniform(756, 1008)
        spread = 60 + (y - 756) * 0.55
        x = 512 + rng.gauss(0, spread / 2.4)
        ln = rng.uniform(14, 54) * (0.5 + (y - 756) / 282)
        line([(x - ln / 2, y), (x + ln / 2, y)],
             (255, 214, 140, rng.randint(70, 190)), 5)
    # wave scallops
    for row, y in enumerate(range(772, 1010, 46)):
        for x in range(-30 + (row % 2) * 44, 1050, 88):
            d.arc(sc([x, y, x + 72, y + 34]), 15, 165,
                  fill=(190, 232, 240, 150), width=5 * S)

    # ---- rocky, snow-dusted island ----
    poly([(238, 1024), (292, 884), (392, 818), (640, 818), (748, 884),
          (806, 1024)], (74, 76, 98), INK, 7)
    poly([(292, 884), (392, 818), (512, 818), (470, 1024), (300, 1024)],
         (92, 94, 118))
    poly([(640, 818), (748, 884), (806, 1024), (650, 1024), (612, 880)],
         (58, 60, 82))
    for pts in [[(360, 900), (452, 876), (512, 930)], [(560, 884), (668, 916), (620, 972)],
                [(420, 972), (520, 946), (596, 1000)]]:
        curve(pts, (44, 46, 68), 6)
    # snow caps on the rocks
    for cx, cy, w in [(392, 830, 150), (648, 830, 140), (512, 862, 210)]:
        ell([cx - w / 2, cy - 22, cx + w / 2, cy + 24], SNOW)
    # foam only where sea meets rock, along the two sloping shores
    for x, y in [(214, 986), (258, 958), (306, 928), (700, 928), (752, 958),
                 (796, 990)]:
        ell([x, y, x + 64, y + 22], (232, 248, 250, 205))

    # ---- light beams (behind the tower top, over the sky) ----
    beam_y = 392
    poly([(492, beam_y - 26), (18, beam_y - 150), (18, beam_y + 96),
          (492, beam_y + 26)], (255, 224, 150, 74))
    poly([(532, beam_y - 26), (1006, beam_y - 132), (1006, beam_y + 82),
          (532, beam_y + 26)], (255, 224, 150, 58))
    poly([(492, beam_y - 13), (30, beam_y - 84), (30, beam_y + 48),
          (492, beam_y + 13)], (255, 240, 190, 84))
    poly([(532, beam_y - 13), (994, beam_y - 72), (994, beam_y + 40),
          (532, beam_y + 13)], (255, 240, 190, 66))

    # ================= lighthouse tower =================
    cx = 512
    # tapered tower with red / cream bands, clipped by hand per band
    bands = [(452, 540, CREAM), (540, 628, RED), (628, 716, CREAM),
             (716, 804, RED), (804, 872, CREAM)]
    for y0, y1, col in bands:
        def half(y):
            return 74 + (y - 452) * (118 - 74) / (872 - 452)
        poly([(cx - half(y0), y0), (cx + half(y0), y0),
              (cx + half(y1), y1), (cx - half(y1), y1)], col)
    # tower outline + soft shading on the right side
    poly([(cx - 74, 452), (cx + 74, 452), (cx + 118, 872), (cx - 118, 872)],
         (0, 0, 0, 0), INK, 7)
    poly([(cx + 34, 452), (cx + 74, 452), (cx + 118, 872), (cx + 66, 872)],
         (30, 30, 70, 42))
    poly([(cx - 74, 452), (cx - 40, 452), (cx - 72, 872), (cx - 118, 872)],
         (255, 255, 255, 46))
    for y in (540, 628, 716, 804):
        hw = 74 + (y - 452) * 44 / 420
        line([(cx - hw, y), (cx + hw, y)], INK, 5)
    # little round windows glowing down the tower
    for wy in (584, 672, 760):
        ell([cx - 24, wy - 30, cx + 24, wy + 30], (255, 216, 128), INK, 6)
        line([(cx, wy - 30), (cx, wy + 30)], INK, 5)
        line([(cx - 24, wy), (cx + 24, wy)], INK, 5)
    # arched door at the base, warm light in the crack
    rect([cx - 40, 788, cx + 40, 872], (96, 54, 44), INK, 6, 34)
    line([(cx, 800), (cx, 872)], (255, 206, 110), 6)
    ell([cx + 18, 828, cx + 30, 840], YELLOW, INK, 3)
    # stone step + path of footprints in the snow toward the door
    ell([cx - 66, 862, cx + 66, 892], SNOW, INK, 4)
    for i, (fx, fy) in enumerate([(430, 906), (468, 926), (436, 950), (476, 972)]):
        ell([fx - 13, fy - 7, fx + 13, fy + 7], (198, 216, 234))

    # gallery deck + railing
    rect([cx - 118, 428, cx + 118, 456], NAVY, INK, 6, 10)
    for x in range(cx - 104, cx + 108, 26):
        line([(x, 392), (x, 430)], INK, 6)
    line([(cx - 112, 392), (cx + 112, 392)], INK, 7)
    # lamp room: glowing glass, mullions, conical roof
    rect([cx - 62, 330, cx + 62, 430], (255, 226, 150), INK, 7, 8)
    ell([cx - 34, 352, cx + 34, 414], (255, 248, 205))
    ell([cx - 15, 368, cx + 15, 398], (255, 196, 80))
    for x in (cx - 31, cx, cx + 31):
        line([(x, 332), (x, 428)], INK, 6)
    line([(cx - 62, 380), (cx + 62, 380)], INK, 5)
    poly([(cx - 88, 336), (cx, 248), (cx + 88, 336)], RED_D, INK, 7)
    poly([(cx, 248), (cx + 88, 336), (cx + 30, 336)], (140, 30, 38))
    # snow on the roof's left slope
    curve([(cx - 80, 328), (cx - 44, 282), (cx - 8, 254)], SNOW, 13)

    # ================= the penguin, on top of it all =================
    # It stands astride the roof peak, one flipper raised in a wave,
    # scarf streaming in the sea wind. Feet grip either side of the peak.
    px, py = cx, 252          # feet line at the roof peak
    # scarf tail streaming left, behind the body
    poly([(px - 34, py - 128), (px - 150, py - 104), (px - 196, py - 138),
          (px - 128, py - 158), (px - 172, py - 182), (px - 92, py - 166),
          (px - 30, py - 158)], RED, INK, 6)
    for fx in range(3):
        line([(px - 196 + fx * 4, py - 138), (px - 214 + fx * 5, py - 124 + fx * 8)],
             RED_D, 6)
    # tail feathers peeking behind, right side
    poly([(px + 52, py - 52), (px + 104, py - 18), (px + 56, py - 6)],
         NAVY, INK, 5)
    # body: plump teardrop
    ell([px - 74, py - 196, px + 74, py + 6], NAVY, INK, 7)
    # white belly
    ell([px - 48, py - 138, px + 48, py - 2], WHITE)
    ell([px - 48, py - 150, px + 48, py - 66], WHITE)
    # left flipper down, balancing
    poly([(px - 62, py - 140), (px - 118, py - 66), (px - 104, py - 40),
          (px - 52, py - 92)], NAVY, INK, 6)
    # right flipper raised high, waving at the ships
    poly([(px + 56, py - 152), (px + 118, py - 212), (px + 138, py - 194),
          (px + 74, py - 118)], NAVY, INK, 6)
    # motion arcs by the waving flipper, kept inside the frame
    for r in (30, 50):
        d.arc(sc([px + 122 - r, py - 208 - r, px + 122 + r, py - 208 + r]),
              -58, 36, fill=(255, 240, 200, 220), width=7 * S)
    # face: white mask, happy closed eye, orange beak
    ell([px - 46, py - 196, px + 46, py - 116], WHITE)
    d.arc(sc([px - 34, py - 176, px - 6, py - 148]), 200, 340,
          fill=INK, width=7 * S)
    d.arc(sc([px + 8, py - 176, px + 36, py - 148]), 200, 340,
          fill=INK, width=7 * S)
    poly([(px - 17, py - 146), (px + 17, py - 146), (px, py - 118)],
         ORANGE, INK, 5)
    # rosy cheeks
    ell([px - 52, py - 140, px - 26, py - 120], (250, 160, 150, 190))
    ell([px + 26, py - 140, px + 52, py - 120], (250, 160, 150, 190))
    # scarf wrap around the neck with stripes
    rect([px - 56, py - 126, px + 56, py - 96], RED, INK, 6, 16)
    for x in range(px - 40, px + 48, 22):
        line([(x, py - 124), (x - 8, py - 98)], YELLOW, 7)
    # orange feet gripping the peak
    for fx in (px - 44, px + 16):
        poly([(fx, py - 8), (fx + 34, py - 8), (fx + 44, py + 10),
              (fx + 22, py + 6), (fx + 12, py + 12), (fx + 2, py + 6),
              (fx - 8, py + 10)], ORANGE, INK, 5)

    # ---- small friends: two penguins below, gulls, a boat ----
    def mini_penguin(mx, my, s, flip=1):
        ell([mx - 26 * s, my - 64 * s, mx + 26 * s, my], NAVY, INK, 5)
        ell([mx - 16 * s, my - 44 * s, mx + 16 * s, my - 2 * s], WHITE)
        ell([mx - 15 * s, my - 64 * s, mx + 15 * s, my - 38 * s], WHITE)
        ell([mx - 9 * s, my - 56 * s, mx - 2 * s, my - 48 * s], INK)
        ell([mx + 3 * s, my - 56 * s, mx + 10 * s, my - 48 * s], INK)
        poly([(mx - 6 * s, my - 46 * s), (mx + 6 * s, my - 46 * s),
              (mx, my - 36 * s)], ORANGE, INK, 3)
        poly([(mx + flip * 20 * s, my - 44 * s), (mx + flip * 42 * s, my - 62 * s),
              (mx + flip * 26 * s, my - 26 * s)], NAVY, INK, 4)
        ell([mx - 20 * s, my - 4 * s, mx - 2 * s, my + 6 * s], ORANGE, INK, 3)
        ell([mx + 3 * s, my - 4 * s, mx + 21 * s, my + 6 * s], ORANGE, INK, 3)

    mini_penguin(356, 880, 1.0, flip=1)    # waving up at the hero
    mini_penguin(676, 892, 0.82, flip=-1)
    # gulls wheeling in the beam light
    for gx, gy, gs in [(238, 330, 1.0), (318, 262, 0.75), (756, 286, 0.9),
                       (838, 386, 0.7)]:
        curve([(gx - 34 * gs, gy), (gx - 12 * gs, gy - 16 * gs), (gx, gy)],
              WHITE, 7)
        curve([(gx, gy), (gx + 14 * gs, gy - 16 * gs), (gx + 36 * gs, gy - 2 * gs)],
              WHITE, 7)
    # little boat answering the light, lower right
    bx, by = 842, 884
    poly([(bx - 66, by), (bx + 66, by), (bx + 42, by + 36), (bx - 42, by + 36)],
         RED_D, INK, 6)
    line([(bx, by), (bx, by - 96)], INK, 7)
    poly([(bx + 6, by - 92), (bx + 6, by - 8), (bx + 54, by - 8)], CREAM, INK, 5)
    poly([(bx - 6, by - 80), (bx - 6, by - 8), (bx - 42, by - 8)],
         (240, 226, 196), INK, 5)
    ell([bx - 9, by - 112, bx + 9, by - 94], YELLOW, INK, 4)
    for x in range(bx - 70, bx + 76, 34):
        ell([x, by + 40, x + 30, by + 54], (232, 248, 250, 200))
    # ice floe, lower left
    poly([(58, 934), (150, 902), (252, 918), (286, 952), (220, 978),
          (96, 976)], SNOW, INK, 6)
    # a third tiny penguin on the floe, looking up too
    mini_penguin(172, 938, 0.92, flip=1)

    # gentle vignette
    for i in range(26):
        a = int(84 * (1 - i / 26))
        d.rectangle([i * S, i * S, (1024 - i) * S, (1024 - i) * S],
                    outline=(10, 14, 40, a), width=S)


def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.resize((W, H), Image.LANCZOS).save(
        os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
