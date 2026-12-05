#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news image (1024x1024 PNG).

One header, ten numbered story cards in two columns, one footer.
All drawing is plain PIL shapes and text; no external assets.
Run: python3 render.py  -> writes entry.png next to this script.
"""
import math
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

NAVY = (13, 32, 61)
NAVY2 = (20, 48, 88)
GOLD = (201, 162, 39)
PAPER = (247, 243, 235)
CARD = (255, 255, 255)
INK = (18, 22, 30)
MUTED = (84, 90, 102)
LINE = (214, 208, 194)

SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIFB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = font(SERIFB, 64)
F_DATE = font(SANSB, 28)
F_KICK = font(SANSB, 17)
F_HEAD = font(SANSB, 21)
F_BODY = font(SANS, 16)
F_NUM = font(SANSB, 24)
F_FOOT = font(SANSB, 19)

# (kicker, headline, body, accent colour, icon key)
STORIES = [
    ("INDONESIA", "Papua riots kill at least 62",
     "Police raise the toll from two days of unrest; 69 hurt and 11,000 evacuated.",
     (178, 34, 34), "flame"),
    ("RUSSIA", "Blast at Sarov nuclear centre kills 5",
     "A powder charge detonates at the weapons research site; officials say no radiation leaked.",
     (196, 30, 30), "blast"),
    ("USA", "US jobs report: payrolls fall, rate 4%",
     "The economy unexpectedly sheds jobs in November, but unemployment dips to 4%.",
     (21, 101, 192), "chart"),
    ("INDIA", "RBI lifts repo rate to 6%",
     "The central bank hikes by 50 points, its sharpest rise since 2022, to fight inflation.",
     (0, 121, 107), "bank"),
    ("ISRAEL", "Eisenkot spurns Netanyahu unity bid",
     "The ex-general vows a government next week, majority or minority, and warns of new elections.",
     (21, 101, 160), "star"),
    ("SWITZERLAND", "Lagarde to chair World Economic Forum",
     "The ECB chief, stepping down in February, takes the WEF chair from March.",
     (94, 53, 177), "globe"),
    ("USA", "Bolton jailed for six months",
     "The ex-national security adviser is sentenced for mishandling classified notes; $2.25m fine.",
     (121, 85, 72), "gavel"),
    ("TECH", "Google, Mozilla drop key crypto standard",
     "The browsers will phase out P-256 certificates after an NSA warning on AI-driven risks.",
     (230, 126, 34), "lock"),
    ("JAPAN", "Court recognises overseas same-sex marriage",
     "A first in Japan: a couple wed in France in 2018 is ruled legally married.",
     (178, 34, 120), "rings"),
    ("USA", "Trump silent on Epstein files bill",
     "Congress passed the bill letting victims and states sue for the files; Trump won't say if he'll sign.",
     (21, 101, 192), "document"),
]


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_icon(d, key, x, y, s, colour):
    """Simple pictogram inside a square of side s at (x, y)."""
    if key == "flame":
        d.polygon([(x + s / 2, y + 6), (x + s - 10, y + s * 0.55),
                   (x + s * 0.68, y + s * 0.55), (x + s * 0.62, y + s - 8),
                   (x + s * 0.38, y + s - 8), (x + s * 0.32, y + s * 0.55),
                   (x + 10, y + s * 0.55)], fill=colour)
        d.rectangle([x + 6, y + s - 6, x + s - 6, y + s - 2], fill=colour)
    elif key == "blast":
        cx, cy, r = x + s / 2, y + s / 2, s / 2 - 3
        pts = []
        for i in range(16):
            ang = -math.pi / 2 + i * math.pi / 8
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=colour)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 255, 255))
    elif key == "chart":
        d.rectangle([x + 4, y + s - 8, x + s - 4, y + s - 4], fill=colour)
        bars = [0.35, 0.6, 0.45, 0.85]
        for i, h in enumerate(bars):
            bx = x + 8 + i * (s - 16) / 4
            d.rectangle([bx, y + s - 10 - h * (s - 18), bx + 7, y + s - 10],
                        fill=colour)
        d.line([(x + 6, y + s * 0.3), (x + s * 0.4, y + s * 0.45),
                (x + s * 0.62, y + s * 0.25), (x + s - 6, y + s * 0.18)],
               fill=(178, 34, 34), width=3)
    elif key == "bank":
        d.polygon([(x + s / 2, y + 4), (x + 6, y + s * 0.42),
                   (x + s - 6, y + s * 0.42)], fill=colour)
        d.rectangle([x + 6, y + s * 0.42, x + s - 6, y + s * 0.5], fill=colour)
        for i in range(3):
            cx = x + s * 0.28 + i * s * 0.22
            d.rectangle([cx - 2.5, y + s * 0.54, cx + 2.5, y + s - 8],
                        fill=colour)
        d.rectangle([x + 4, y + s - 8, x + s - 4, y + s - 2], fill=colour)
    elif key == "star":
        cx, cy, r = x + s / 2, y + s / 2, s / 2 - 4
        pts = []
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=colour)
    elif key == "globe":
        cx, cy, r = x + s / 2, y + s / 2, s / 2 - 4
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=colour, width=3)
        d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                  outline=colour, width=2)
        d.line([cx - r, cy, cx + r, cy], fill=colour, width=2)
        d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 0, 180,
              fill=colour, width=2)
        d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 180, 360,
              fill=colour, width=2)
    elif key == "gavel":
        d.line([(x + 8, y + s - 10), (x + s - 8, y + 10)], fill=colour, width=5)
        d.rectangle([x + s * 0.5, y + 6, x + s - 4, y + 18], fill=colour)
        d.rectangle([x + s * 0.62, y + s * 0.5, x + s - 2, y + s * 0.62],
                    fill=colour)
        d.rectangle([x + 6, y + s - 8, x + s - 6, y + s - 3], fill=colour)
    elif key == "lock":
        d.rounded_rectangle([x + 6, y + s * 0.45, x + s - 6, y + s - 4],
                            radius=4, fill=colour)
        d.arc([x + s * 0.28, y + 6, x + s * 0.72, y + s * 0.6], 180, 360,
              fill=colour, width=5)
        d.rectangle([x + s / 2 - 2, y + s * 0.6, x + s / 2 + 2, y + s * 0.78],
                    fill=(255, 255, 255))
        d.ellipse([x + s / 2 - 4, y + s * 0.52, x + s / 2 + 4, y + s * 0.64],
                  fill=(255, 255, 255))
    elif key == "rings":
        d.ellipse([x + 2, y + 10, x + s * 0.55, y + s - 8], outline=colour,
                  width=4)
        d.ellipse([x + s * 0.45, y + 10, x + s - 2, y + s - 8],
                  outline=colour, width=4)
        d.polygon([(x + s * 0.42, y + 4), (x + s * 0.5, y + 12),
                   (x + s * 0.58, y + 4)], fill=colour)
    elif key == "document":
        d.rectangle([x + 8, y + 4, x + s - 8, y + s - 4], outline=colour,
                    width=3)
        d.polygon([(x + s - 8, y + 4), (x + s - 8, y + 16), (x + s - 20, y + 4)],
                  fill=colour)
        for i in range(3):
            ly = y + 24 + i * 9
            d.line([(x + 14, ly), (x + s - 14, ly)], fill=colour, width=3)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    d.text((32, 14), "WORLD NEWS", font=F_TITLE, fill=(255, 255, 255))
    d.text((W - 32 - d.textlength("SATURDAY \u00b7 5 DECEMBER 2026", font=F_DATE), 34),
           "SATURDAY \u00b7 5 DECEMBER 2026", font=F_DATE, fill=GOLD)
    d.text((W - 32 - d.textlength("THE DAY IN ONE IMAGE", font=F_KICK), 76),
           "THE DAY IN ONE IMAGE", font=F_KICK, fill=(180, 196, 220))

    # Cards: 2 columns x 5 rows
    margin, gap = 24, 16
    cw = (W - 2 * margin - gap) // 2
    ch = 152
    top = 138
    for idx, (kick, head, body, colour, icon) in enumerate(STORIES):
        row, col = divmod(idx, 2)
        x = margin + col * (cw + gap)
        y = top + row * (ch + 14)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=10, fill=CARD,
                            outline=LINE, width=1)
        # number badge
        d.ellipse([x + 12, y + 12, x + 44, y + 44], fill=colour)
        d.text((x + 28 - d.textlength(str(idx + 1), font=F_NUM) / 2, y + 15),
               str(idx + 1), font=F_NUM, fill=(255, 255, 255))
        # icon
        draw_icon(d, icon, x + 54, y + 10, 40, colour)
        # kicker
        d.text((x + 104, y + 14), kick, font=F_KICK, fill=colour)
        # headline (max 2 lines)
        hl = wrap(d, head, F_HEAD, cw - 24)
        hy = y + 52
        for line in hl[:2]:
            d.text((x + 12, hy), line, font=F_HEAD, fill=INK)
            hy += 24
        # body (max 3 lines)
        bl = wrap(d, body, F_BODY, cw - 24)
        by = hy + 4
        for line in bl[:3]:
            d.text((x + 12, by), line, font=F_BODY, fill=MUTED)
            by += 20

    # Footer
    fy = top + 5 * ch + 4 * 14 + 8
    d.rectangle([0, fy, W, H], fill=NAVY2)
    d.rectangle([0, fy, W, fy + 4], fill=GOLD)
    d.text((32, fy + 16), "SATURDAY 5 DECEMBER 2026", font=F_FOOT,
           fill=(255, 255, 255))
    d.text((W - 32 - d.textlength("10 STORIES \u00b7 ONE DAY", font=F_FOOT), fy + 16),
           "10 STORIES \u00b7 ONE DAY", font=F_FOOT, fill=GOLD)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
