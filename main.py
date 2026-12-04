#!/usr/bin/env python3
"""World News front page — Friday 4 December 2026.

Draws a newspaper front page summing up the day's world news in one
image: a masthead, a dawn hero illustration, one lead story and four
more stories in a grid. Writes the finished page to /output/entry.png.
Only the Python standard library and Pillow are used.
"""

import os
import random
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- page setup

PAGE_W, PAGE_H = 724, 1024
MARGIN = 28
RED = (176, 30, 36)
INK = (24, 24, 22)
PAPER = (247, 242, 231)
MUTED = (110, 105, 95)
GREEN_DARK = (30, 70, 54)
GREEN_MID = (46, 96, 70)
SKY_TOP = (246, 196, 83)
SKY_MID = (238, 164, 66)
SKY_LOW = (226, 134, 58)

OUT_DIR = "/output"
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

# ------------------------------------------------------------------- fonts

_SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
]
_SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
]
_SANS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
_SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def _load(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def serif_bold(size):
    return _load(_SERIF_BOLD, size)


def serif(size):
    return _load(_SERIF, size)


def sans_bold(size):
    return _load(_SANS_BOLD, size)


def sans(size):
    return _load(_SANS, size)


# ---------------------------------------------------------------- text flow

def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def flow(draw, x, y, text, font, width, fill, leading):
    """Draw wrapped text starting at (x, y); return y below the last line."""
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


# ------------------------------------------------------------------- stories

LEAD = {
    "num": "1",
    "kicker": "CARACAS, VENEZUELA",
    "headline": "GONZÁLEZ COMES HOME",
    "body": "Venezuela's opposition leader ends two years in exile, greeted "
            "at the airport by María Corina Machado and crowds chanting "
            "'elections now'.",
}

GRID = [
    {
        "num": "2",
        "kicker": "KYIV, UKRAINE",
        "headline": "Ukraine fires hundreds of drones at Russia",
        "body": "Russia says it downed 918 drones overnight; Kyiv holds a "
                "day of mourning for 13 killed in strikes.",
        "art": "drones",
    },
    {
        "num": "3",
        "kicker": "NEW DELHI",
        "headline": "India's central bank hikes by half a point",
        "body": "The RBI lifts its repo rate to 6% as inflation tops its "
                "tolerance band: its biggest rise in four years.",
        "art": "chart",
    },
    {
        "num": "4",
        "kicker": "GAZA",
        "headline": "500 peacekeepers for Gaza within 60 days",
        "body": "General Jasper Jeffers says the first troops will deploy "
                "to Rafah to disarm Hamas; no US forces will go.",
        "art": "helmet",
    },
    {
        "num": "5",
        "kicker": "WASHINGTON",
        "headline": "Nvidia chief grilled over chips reaching China",
        "body": "Jensen Huang admits Nvidia chips were smuggled to China "
                "in three hours of Senate questioning.",
        "art": "chip",
    },
]

# ------------------------------------------------------------ hero artwork

def draw_sky(draw, box):
    x0, y0, x1, y1 = box
    bands = [SKY_TOP, (243, 182, 74), SKY_MID, (232, 148, 62), SKY_LOW]
    step = (y1 - y0) / len(bands)
    for i, colour in enumerate(bands):
        draw.rectangle([x0, y0 + i * step, x1, y0 + (i + 1) * step + 1],
                       fill=colour)


def draw_sun(draw, cx, cy, r):
    draw.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14],
                 fill=(250, 222, 140))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 236, 170))


def draw_mountains(draw, box):
    x0, y0, x1, y1 = box
    # Back ridge, lighter green.
    back = [(x0, y1), (x0 + 70, y0 + 62), (x0 + 150, y1),
            (x0 + 230, y0 + 40), (x0 + 330, y1), (x0 + 430, y0 + 70),
            (x0 + 520, y1), (x0 + 600, y0 + 48), (x1, y1)]
    draw.polygon(back, fill=GREEN_MID)
    # Front ridge, darker green.
    front = [(x0, y1), (x0 + 55, y0 + 88), (x0 + 130, y1),
             (x0 + 260, y0 + 58), (x0 + 380, y1), (x0 + 470, y0 + 96),
             (x0 + 590, y1), (x1, y0 + 110), (x1, y1)]
    draw.polygon(front, fill=GREEN_DARK)


def draw_plane(draw, cx, cy):
    # Small white jet flying right, red tail fin.
    body = [(cx - 78, cy + 2), (cx - 30, cy - 8), (cx + 52, cy - 8),
            (cx + 82, cy), (cx + 52, cy + 8), (cx - 30, cy + 8)]
    draw.polygon(body, fill=(250, 250, 248))
    draw.polygon([(cx - 78, cy + 2), (cx - 62, cy - 26), (cx - 44, cy - 8)],
                 fill=RED)
    draw.polygon([(cx - 6, cy + 6), (cx + 22, cy + 26), (cx + 34, cy + 6)],
                 fill=(235, 235, 230))
    for i in range(5):
        wx = cx - 18 + i * 13
        draw.ellipse([wx, cy - 4, wx + 5, cy + 1], fill=(40, 60, 80))


def draw_crowd(draw, box, rng):
    x0, y0, x1, y1 = box
    colours = [(34, 52, 96), (176, 30, 36), (214, 158, 32), (38, 110, 110),
               (96, 52, 110), (60, 90, 40), (200, 90, 40)]
    x = x0 + 4
    while x < x1 - 8:
        c = rng.choice(colours)
        head_r = 3
        # Head and shoulders of one person in the crowd.
        draw.ellipse([x - head_r, y0 + 2, x + head_r, y0 + 2 + 2 * head_r],
                     fill=(232, 196, 160))
        draw.rectangle([x - 4, y0 + 9, x + 4, y1], fill=c)
        x += rng.randint(11, 17)
    # A few small red flags held above the crowd.
    for fx in (x0 + 90, x0 + 250, x0 + 420, x0 + 580):
        draw.line([fx, y0 - 16, fx, y0 + 8], fill=(60, 50, 40), width=2)
        draw.polygon([(fx, y0 - 16), (fx + 16, y0 - 11), (fx, y0 - 6)],
                     fill=RED)


def draw_hero(draw, box):
    draw_sky(draw, box)
    x0, y0, x1, y1 = box
    draw_sun(draw, x0 + 92, y0 + 52, 30)
    draw_mountains(draw, (x0, y0 + 30, x1, y1 - 22))
    draw_plane(draw, x0 + 400, y0 + 78)
    rng = random.Random(4)
    draw_crowd(draw, (x0, y1 - 22, x1, y1), rng)


# --------------------------------------------------------- small spot art

def draw_drones(draw, cx, cy):
    for dx, dy, s in ((-52, -8, 1.0), (28, 16, 0.7)):
        x, y = cx + dx, cy + dy
        w, h = int(58 * s), int(10 * s)
        draw.polygon([(x - w // 2, y), (x - w // 4, y - h // 2),
                      (x + w // 4, y - h // 2), (x + w // 2, y),
                      (x + w // 4, y + h // 2), (x - w // 4, y + h // 2)],
                     fill=(35, 45, 70))
        draw.line([x - w // 2 - 8, y - 6, x + w // 2 + 8, y - 6],
                  fill=(35, 45, 70), width=2)


def draw_chart(draw, cx, cy):
    base_y = cy + 18
    heights = [12, 20, 28, 36]
    for i, h in enumerate(heights):
        bx = cx - 66 + i * 34
        draw.rectangle([bx, base_y - h, bx + 22, base_y], fill=(35, 45, 70))
    draw.line([cx - 76, base_y, cx + 76, base_y], fill=INK, width=2)
    draw.line([cx - 70, base_y - 12, cx + 70, base_y - 44], fill=RED, width=3)
    draw.polygon([(cx + 70, base_y - 44), (cx + 52, base_y - 42),
                  (cx + 66, base_y - 28)], fill=RED)


def draw_helmet(draw, cx, cy):
    # Peacekeeper helmet: dark dome, red top, brim line.
    draw.pieslice([cx - 44, cy - 22, cx + 44, cy + 22], 180, 360,
                  fill=(35, 45, 70))
    draw.rectangle([cx - 48, cy + 18, cx + 48, cy + 24], fill=(35, 45, 70))
    draw.rectangle([cx - 10, cy - 28, cx + 10, cy - 22], fill=RED)
    draw.line([cx - 48, cy + 30, cx + 48, cy + 30], fill=(35, 45, 70),
              width=2)


def draw_chip(draw, cx, cy):
    draw.rectangle([cx - 34, cy - 20, cx + 34, cy + 20], fill=(35, 45, 70))
    draw.rectangle([cx - 18, cy - 10, cx + 18, cy + 10], fill=(214, 158, 32))
    for i in range(4):
        px = cx - 23 + i * 15
        draw.line([px, cy - 28, px, cy - 20], fill=(35, 45, 70), width=3)
        draw.line([px, cy + 20, px, cy + 28], fill=(35, 45, 70), width=3)
    for i in range(3):
        py = cy - 11 + i * 11
        draw.line([cx - 44, py, cx - 34, py], fill=(35, 45, 70), width=3)
        draw.line([cx + 34, py, cx + 44, py], fill=(35, 45, 70), width=3)


SPOT_ART = {"drones": draw_drones, "chart": draw_chart,
            "helmet": draw_helmet, "chip": draw_chip}

# ------------------------------------------------------------------- page

def draw_lead(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    pad = 14
    y = y0 + 10
    kicker = sans_bold(16)
    draw.text((x0 + pad, y), LEAD["num"] + "  •  " + LEAD["kicker"],
              font=kicker, fill=RED)
    y += 26
    head = serif_bold(36)
    draw.text((x0 + pad, y), LEAD["headline"], font=head, fill=INK)
    y += 48
    y = flow(draw, x0 + pad, y, LEAD["body"], sans(17),
             x1 - x0 - 2 * pad, INK, 21)


def draw_grid_cell(draw, box, story):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    # Red number badge, top left.
    badge = 46
    draw.rectangle([x0, y0, x0 + badge, y0 + badge], fill=RED)
    num_font = serif_bold(28)
    tw = draw.textlength(story["num"], font=num_font)
    draw.text((x0 + (badge - tw) / 2, y0 + 7), story["num"],
              font=num_font, fill=(255, 255, 255))
    kicker = sans_bold(15)
    draw.text((x0 + badge + 12, y0 + 14), story["kicker"],
              font=kicker, fill=RED)
    pad = 14
    y = y0 + badge + 14
    y = flow(draw, x0 + pad, y, story["headline"], serif_bold(22),
             x1 - x0 - 2 * pad, INK, 26)
    y += 4
    flow(draw, x0 + pad, y, story["body"], sans(16),
         x1 - x0 - 2 * pad, MUTED, 20)
    SPOT_ART[story["art"]](draw, (x0 + x1) // 2, y1 - 28)


def build():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)

    # Top red rule.
    draw.rectangle([0, 0, PAGE_W, 10], fill=RED)

    # Masthead.
    mast = serif_bold(82)
    title = "WORLD NEWS"
    tw = draw.textlength(title, font=mast)
    draw.text(((PAGE_W - tw) / 2, 16), title, font=mast, fill=INK)
    # Double rule under the masthead.
    draw.line([MARGIN, 106, PAGE_W - MARGIN, 106], fill=INK, width=3)
    draw.line([MARGIN, 111, PAGE_W - MARGIN, 111], fill=INK, width=1)

    # Date standfirst.
    stand = sans_bold(17)
    line = "FRIDAY 4 DECEMBER 2026  •  FIVE STORIES FROM AROUND THE WORLD"
    tw = draw.textlength(line, font=stand)
    draw.text(((PAGE_W - tw) / 2, 122), line, font=stand, fill=RED)

    # Hero illustration band.
    hero = (MARGIN, 144, PAGE_W - MARGIN, 296)
    draw_hero(draw, hero)
    draw.rectangle(hero, outline=INK, width=2)

    # Lead story, full width.
    draw_lead(draw, (MARGIN, 308, PAGE_W - MARGIN, 452))

    # Stories 2–5 in a 2x2 grid.
    col_w = (PAGE_W - 2 * MARGIN - 12) // 2
    row_h = 248
    tops = [464, 464 + row_h + 12]
    for i, story in enumerate(GRID):
        col = i % 2
        row = i // 2
        x0 = MARGIN + col * (col_w + 12)
        draw_grid_cell(draw, (x0, tops[row], x0 + col_w, tops[row] + row_h),
                       story)

    # Footer.
    foot_y = 982
    draw.line([MARGIN, foot_y, PAGE_W - MARGIN, foot_y], fill=INK, width=1)
    foot = sans(14)
    line = "Sources: Reuters, AP, BBC  •  Friday 4 December 2026"
    tw = draw.textlength(line, font=foot)
    draw.text(((PAGE_W - tw) / 2, foot_y + 7), line, font=foot, fill=MUTED)

    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT_PATH, "PNG", optimize=True)
    print("wrote", OUT_PATH, img.size)


if __name__ == "__main__":
    build()
