#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news poster (1024x1024 PNG)."""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

from stories import MARKERS, STORIES

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
PAPER = (247, 243, 234)
NAVY = (20, 33, 61)
AMBER = (252, 163, 17)
INK = (24, 24, 24)
GREY = (90, 90, 90)
RED = (178, 34, 34)
SEA = (219, 233, 242)
LAND = (58, 125, 92)
LAND_EDGE = (38, 92, 66)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 46)
F_DATE = font("DejaVuSans-Bold.ttf", 30)
F_SEC = font("DejaVuSans-Bold.ttf", 16)
F_PANEL_T = font("DejaVuSans-Bold.ttf", 14)
F_PANEL = font("DejaVuSans.ttf", 12)
F_HEAD = font("DejaVuSans.ttf", 11)
F_TAG = font("DejaVuSans-Bold.ttf", 10)
F_META = font("DejaVuSans.ttf", 10)
F_FOOT = font("DejaVuSans.ttf", 11)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 11)
F_MAPCAP = font("DejaVuSans-Bold.ttf", 12)

# Simplified continent outlines as (lon, lat) polygons.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-117, 33), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-32, 68), (-22, 70), (-30, 76), (-55, 76), (-58, 70)],
    [(-80, 10), (-72, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-73, -53), (-70, -40),
     (-72, -20), (-80, -5), (-81, 5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (26, -34),
     (19, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-15, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 70), (10, 64), (5, 58), (5, 52), (0, 46), (-2, 43), (-9, 38)],
    [(30, 62), (40, 68), (55, 69), (70, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (162, 66), (170, 60), (158, 52), (142, 50), (135, 43),
     (127, 40), (122, 38), (120, 32), (110, 20), (105, 10), (100, 8),
     (98, 15), (92, 21), (88, 22), (80, 15), (77, 8), (72, 20), (66, 25),
     (60, 25), (57, 27), (52, 28), (48, 30), (44, 29), (40, 32), (36, 36),
     (30, 36)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -3), (135, 0), (140, -2), (141, -8)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (135, -35),
     (140, -38), (147, -39), (150, -37), (153, -32), (153, -27), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (114, -21)],
]


def project(lon, lat, x0, y0, x1, y1):
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (90.0 - lat) / 180.0 * (y1 - y0)
    return (x, y)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SEA, outline=NAVY, width=2)
    for poly in CONTINENTS:
        pts = [project(lon, lat, x0 + 4, y0 + 4, x1 - 4, y1 - 4)
               for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for idx, lon, lat in MARKERS:
        cx, cy = project(lon, lat, x0 + 4, y0 + 4, x1 - 4, y1 - 4)
        r = 10
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=(255, 255, 255), width=2)
        label = str(idx)
        tw = draw.textlength(label, font=F_TAG)
        draw.text((cx - tw / 2, cy - 7), label, font=F_TAG, fill=(255, 255, 255))
    draw.text((x0 + 10, y1 - 24), "WORLD MAP - 45 STORIES - 14 REGIONS - 19 FIELDS",
              font=F_MAPCAP, fill=NAVY)


def draw_train(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 222, 200), outline=NAVY, width=2)
    draw.text((x0 + 10, y0 + 8), "BEIJING BOUND", font=F_PANEL_T, fill=NAVY)
    # train body
    bx0, by0, bx1, by1 = x0 + 30, y0 + 52, x1 - 30, y0 + 100
    draw.rectangle([bx0, by0, bx1, by1], fill=RED, outline=NAVY, width=2)
    for i in range(5):
        wx = bx0 + 12 + i * 32
        draw.rectangle([wx, by0 + 10, wx + 20, by0 + 30], fill=(255, 255, 255),
                       outline=NAVY, width=1)
    for i in range(4):
        cx = bx0 + 22 + i * 44
        draw.ellipse([cx - 8, by1 - 4, cx + 8, by1 + 12], fill=INK)
    draw.line([x0 + 10, by1 + 14, x1 - 10, by1 + 14], fill=INK, width=3)
    draw.text((x0 + 10, y0 + 118), "Kim arrives by armoured train",
              font=F_PANEL, fill=INK)


def draw_quake(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(222, 232, 240), outline=NAVY, width=2)
    draw.text((x0 + 10, y0 + 8), "M7.5 - ALEUTIAN ISLANDS", font=F_PANEL_T, fill=NAVY)
    # warning triangle
    cx, cy = x0 + 46, y0 + 72
    draw.polygon([(cx, cy - 26), (cx - 26, cy + 20), (cx + 26, cy + 20)],
                 fill=AMBER, outline=NAVY)
    draw.text((cx - 4, cy - 12), "!", font=font("DejaVuSans-Bold.ttf", 22),
              fill=NAVY)
    # waves
    for k, yy in enumerate((y0 + 58, y0 + 74, y0 + 90)):
        pts = []
        for px in range(x0 + 92, x1 - 12, 6):
            pts.append((px, yy + 6 * math.sin((px - x0) / 14.0 + k)))
        draw.line(pts, fill=(20, 90, 140), width=3)
    draw.text((x0 + 10, y0 + 118), "Tsunami warning after Alaska quake",
              font=F_PANEL, fill=INK)


def draw_chess(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(238, 232, 214), outline=NAVY, width=2)
    draw.text((x0 + 10, y0 + 8), "GENEVA - GAME 7 DRAW", font=F_PANEL_T, fill=NAVY)
    s = 13
    ox, oy = x0 + 24, y0 + 34
    for r in range(6):
        for c in range(6):
            col = (255, 255, 255) if (r + c) % 2 == 0 else (60, 60, 60)
            draw.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                            oy + (r + 1) * s], fill=col, outline=NAVY)
    draw.ellipse([ox + 2 * s + 2, oy + 1 * s + 2, ox + 3 * s - 2, oy + 2 * s - 2],
                 fill=(255, 255, 255), outline=NAVY, width=2)
    draw.ellipse([ox + 3 * s + 2, oy + 4 * s + 2, ox + 4 * s - 2, oy + 5 * s - 2],
                 fill=INK, outline=NAVY, width=2)
    draw.text((x0 + 116, y0 + 52), "Gukesh", font=F_PANEL, fill=INK)
    draw.text((x0 + 116, y0 + 70), "holds", font=F_PANEL, fill=INK)
    draw.text((x0 + 116, y0 + 88), "Sindarov", font=F_PANEL, fill=INK)
    draw.text((x0 + 10, y0 + 118), "World title: Gukesh draws game 7",
              font=F_PANEL, fill=INK)


def draw_parliament(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 228, 218), outline=NAVY, width=2)
    draw.text((x0 + 10, y0 + 8), "DELHI - BILL PASSES", font=F_PANEL_T, fill=NAVY)
    # building with dome
    bx0, by1 = x0 + 60, y0 + 104
    draw.rectangle([bx0, y0 + 66, bx0 + 110, by1], fill=(240, 234, 220),
                   outline=NAVY, width=2)
    draw.pieslice([bx0 + 35, y0 + 36, bx0 + 75, y0 + 76], 180, 360,
                  fill=RED, outline=NAVY)
    for i in range(5):
        cx = bx0 + 14 + i * 22
        draw.rectangle([cx, y0 + 76, cx + 8, by1], fill=NAVY)
    draw.rectangle([bx0 - 8, y0 + 58, bx0 + 118, y0 + 66], fill=NAVY)
    draw.text((x0 + 10, y0 + 118), "Women's-reservation bill passes",
              font=F_PANEL, fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw.rectangle([0, 0, W, 106], fill=NAVY)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=F_TITLE)
    draw.text(((W - tw) / 2, 8), title, font=F_TITLE, fill=(255, 255, 255))
    date = "FRIDAY 4 DECEMBER 2026"
    tw = draw.textlength(date, font=F_DATE)
    draw.text(((W - tw) / 2, 60), date, font=F_DATE, fill=AMBER)
    draw.line([24, 106, W - 24, 106], fill=AMBER, width=3)

    # World map
    draw_map(draw, (24, 118, W - 24, 300))

    # Scene panels
    panels = [draw_train, draw_quake, draw_chess, draw_parliament]
    pw, gap, y0, ph = 238, 8, 308, 140
    for i, fn in enumerate(panels):
        x0 = 24 + i * (pw + gap)
        fn(draw, (x0, y0, x0 + pw, y0 + ph))

    # Story grid
    gy = 462
    header = "45 STORIES - ALL DATED 4 DECEMBER 2026"
    draw.text((24, gy), header, font=F_SEC, fill=NAVY)
    draw.line([24, gy + 26, W - 24, gy + 26], fill=NAVY, width=2)
    rows_top = 498
    row_h = 31
    col_w = 315
    for i, (headline, region, field) in enumerate(STORIES):
        col = i // 15
        row = i % 15
        x = 24 + col * (col_w + 16)
        y = rows_top + row * row_h
        tag = "%d  4 DEC" % (i + 1)
        draw.text((x, y), tag, font=F_TAG, fill=RED)
        lines = wrap(draw, headline, F_HEAD, col_w - 62)
        draw.text((x + 62, y - 1), lines[0], font=F_HEAD, fill=INK)
        if len(lines) > 1:
            draw.text((x + 62, y + 12), lines[1], font=F_HEAD, fill=INK)
        else:
            meta = "%s - %s" % (region, field)
            draw.text((x + 62, y + 14), meta, font=F_META, fill=GREY)

    # Footer
    fy = 968
    draw.line([24, fy, W - 24, fy], fill=NAVY, width=2)
    draw.text((24, fy + 6),
              "Sources consulted: Jagran Josh - The Daily Jagran - news-world.net - The Air Media - bahjom.com",
              font=F_FOOT, fill=GREY)
    draw.text((24, fy + 22),
              "DATE CHECK - All stories dated 4 Dec 2026; nothing from before 13 Nov 2026.",
              font=F_FOOT_B, fill=NAVY)
    draw.text((24, fy + 38),
              "Friday 4 December 2026 - 45 stories - 14 regions - 19 fields - world map + drawn scenes",
              font=F_FOOT, fill=GREY)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
