#!/usr/bin/env python3
"""Draw 'The World Today' — a one-page newspaper image summing up
Thursday 3 December 2026, and write it to entry.png.

Standard library + Pillow only. Deterministic: no network, no clock,
no randomness, so two runs produce identical bytes.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

CREAM = (247, 243, 232)
NAVY = (22, 35, 63)
GOLD = (212, 175, 55)
RED = (179, 39, 30)
INK = (24, 24, 24)
GREY = (96, 96, 96)
CARD = (255, 255, 255)
BEIGE = (238, 232, 214)
BORDER = (190, 182, 160)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Split text into lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def star_points(cx, cy, r_out, r_in, rot=-90.0):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 36.0)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_star(draw, cx, cy, r_out, color, r_in=None):
    if r_in is None:
        r_in = r_out * 0.42
    draw.polygon(star_points(cx, cy, r_out, r_in), fill=color)


def tag(draw, x, y, text, fnt, bg, fg=(255, 255, 255)):
    """Small rounded label."""
    tw = draw.textlength(text, font=fnt)
    pad_x, pad_y = 10, 5
    w = int(tw + 2 * pad_x)
    h = fnt.size + 2 * pad_y
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=fnt, fill=fg)


def text_block(draw, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def card_frame(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=2)


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 62)
    f_date = font(SANS_B, 25)
    f_side = font(SANS_B, 21)
    f_head = font(SERIF_B, 52)
    f_sub = font(SERIF_B, 27)
    f_body = font(SANS, 19)
    f_body_b = font(SANS_B, 19)
    f_tag = font(SANS_B, 15)
    f_src = font(SANS, 17)
    f_foot = font(SANS_B, 17)
    f_age = font(SANS_B, 28)

    # ---- header band -------------------------------------------------
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((28, 12), "THE WORLD TODAY", font=f_mast, fill=(255, 255, 255))
    d.text((28, 82), "THURSDAY  \u00b7  3 DECEMBER 2026",
           font=f_date, fill=GOLD)
    d.text((W - 28, 16), "ONE DAY,", font=f_side, fill=(255, 255, 255),
           anchor="ra")
    d.text((W - 28, 42), "ONE PAGE", font=f_side, fill=(255, 255, 255),
           anchor="ra")
    d.text((W - 28, 72), "SIX STORIES", font=f_side, fill=GOLD, anchor="ra")
    d.rectangle([0, 118, W, 124], fill=RED)

    # ---- lead story (132..420) --------------------------------------
    ly, lh = 132, 288
    ax, aw = 24, 376          # art panel
    tx, tw = 412, 588         # text column
    d.rectangle([ax, ly, ax + aw, ly + lh], fill=(200, 16, 46))
    draw_star(d, ax + 72, ly + 56, 32, GOLD)
    for sx, sy in ((146, 26), (180, 46), (180, 82), (146, 100)):
        draw_star(d, ax + sx, ly + sy, 12, GOLD)
    base = ly + lh
    for bx, bw, bh in ((0, 62, 72), (66, 58, 104), (128, 66, 60),
                       (198, 60, 88), (262, 58, 52), (322, 54, 78)):
        d.rectangle([ax + bx, base - bh, ax + bx + bw, base],
                    fill=(84, 10, 20))
    d.text((ax + 16, base - 32), "BEIJING", font=f_body_b,
           fill=(255, 255, 255))

    d.rectangle([tx - 12, ly, tx + tw, ly + lh], fill=CARD,
                outline=BORDER, width=2)
    tag(d, tx, ly + 14, "ASIA  \u00b7  LEAD STORY", f_tag, RED)
    d.text((tx, ly + 52), "KIM IN BEIJING", font=f_head, fill=INK)
    body = ("North Korea's Kim Jong Un is welcomed by Xi Jinping on his "
            "first state visit to China in fifteen years \u2014 a warm show "
            "of unity as tensions over Russia and Trump linger.")
    text_block(d, tx, ly + 118, wrap(d, body, f_body, tw - 8), f_body,
               INK, leading=25)
    d.text((tx, ly + lh - 32), "Reuters, 3 December 2026",
           font=f_src, fill=GREY)

    # ---- rows 2 and 3 -------------------------------------------------
    cols = [(24, 317), (353, 317), (682, 318)]
    row2_y, row2_h = 432, 268
    row3_y, row3_h = 712, 256

    # --- card 1: Gaza tents (rain + tents), art 96 tall ---
    x, w = cols[0]
    ay = row2_y
    card_frame(d, x, ay, w, row2_h)
    d.rectangle([x + 2, ay + 2, x + w - 2, ay + 98], fill=(110, 126, 148))
    for tx0 in (x + 40, x + 130, x + 220):
        d.polygon([(tx0 - 34, ay + 92), (tx0, ay + 48), (tx0 + 34, ay + 92)],
                  fill=(222, 196, 140))
        d.polygon([(tx0 - 6, ay + 92), (tx0, ay + 58), (tx0 + 6, ay + 92)],
                  fill=(90, 60, 40))
    for rx in range(x + 24, x + w - 16, 26):
        d.line([(rx, ay + 12), (rx - 7, ay + 30)], fill=(210, 225, 240),
               width=2)
        d.line([(rx, ay + 60), (rx - 7, ay + 78)], fill=(210, 225, 240),
               width=2)
    tag(d, x + 12, ay + 106, "MIDDLE EAST", f_tag, (146, 74, 30))
    d.text((x + 12, ay + 134), "GAZA TENTS", font=f_sub, fill=INK)
    d.text((x + 12, ay + 162), "FLOODED", font=f_sub, fill=INK)
    text_block(d, x + 12, ay + 194,
               wrap(d, "Heavy rain swamps about 20,000 tents; Israel razes "
                       "six settler outposts.", f_body, w - 24),
               f_body, INK, leading=22)

    # --- card 2: Epstein files (capitol dome), art 96 tall ---
    x, w = cols[1]
    ay = row2_y
    card_frame(d, x, ay, w, row2_h)
    d.rectangle([x + 2, ay + 2, x + w - 2, ay + 98], fill=BEIGE)
    cx = x + w // 2
    d.ellipse([cx - 50, ay + 14, cx + 50, ay + 66], fill=NAVY)
    d.rectangle([cx - 56, ay + 60, cx + 56, ay + 98], fill=NAVY)
    for i in range(5):
        px = cx - 42 + i * 21
        d.rectangle([px, ay + 68, px + 9, ay + 90], fill=BEIGE)
    d.rectangle([cx - 68, ay + 90, cx + 68, ay + 98], fill=NAVY)
    d.rectangle([cx - 5, ay + 4, cx + 5, ay + 14], fill=RED)
    tag(d, x + 12, ay + 106, "UNITED STATES", f_tag, NAVY)
    d.text((x + 12, ay + 134), "EPSTEIN FILES TO", font=f_sub, fill=INK)
    d.text((x + 12, ay + 162), "BE RELEASED", font=f_sub, fill=INK)
    text_block(d, x + 12, ay + 194,
               wrap(d, "Senate votes to publish more files; judge approves "
                       "a $35m settlement.", f_body, w - 24),
               f_body, INK, leading=22)

    # --- card 3: Nvidia (AI chip), art 96 tall ---
    x, w = cols[2]
    ay = row2_y
    card_frame(d, x, ay, w, row2_h)
    d.rectangle([x + 2, ay + 2, x + w - 2, ay + 98], fill=(18, 92, 60))
    cx = x + w // 2
    for i in range(5):
        px = cx - 42 + i * 21
        d.rectangle([px - 3, ay + 6, px + 3, ay + 22], fill=GOLD)
        d.rectangle([px - 3, ay + 76, px + 3, ay + 92], fill=GOLD)
    d.rounded_rectangle([cx - 50, ay + 22, cx + 50, ay + 76], radius=8,
                        fill=(20, 20, 20))
    d.rectangle([cx - 32, ay + 34, cx + 32, ay + 64], outline=GOLD, width=3)
    d.text((cx, ay + 38), "AI", font=font(SANS_B, 28), fill=GOLD,
           anchor="ma")
    tag(d, x + 12, ay + 106, "TECH", f_tag, (18, 92, 60))
    d.text((x + 12, ay + 134), "NVIDIA ON", font=f_sub, fill=INK)
    d.text((x + 12, ay + 162), "THE HILL", font=f_sub, fill=INK)
    text_block(d, x + 12, ay + 194,
               wrap(d, "CEO Jensen Huang grilled by Congress over AI chips "
                       "reaching China.", f_body, w - 24),
               f_body, INK, leading=22)

    # --- card 4: 224 dead at sea (boat), art 88 tall ---
    x, w = cols[0]
    ay = row3_y
    card_frame(d, x, ay, w, row3_h)
    d.rectangle([x + 2, ay + 2, x + w - 2, ay + 90], fill=(24, 68, 110))
    d.polygon([(x + 90, ay + 72), (x + 230, ay + 72), (x + 210, ay + 50),
               (x + 110, ay + 50)], fill=(122, 74, 34))
    d.rectangle([x + 158, ay + 16, x + 164, ay + 50], fill=(90, 60, 40))
    d.polygon([(x + 164, ay + 18), (x + 206, ay + 46), (x + 164, ay + 46)],
              fill=(245, 240, 225))
    d.ellipse([x + 246, ay + 22, x + 278, ay + 54], outline=(230, 120, 40),
              width=4)
    for wx in range(x + 12, x + w - 12, 34):
        d.arc([wx, ay + 70, wx + 30, ay + 86], 180, 360,
              fill=(200, 220, 235), width=3)
    tag(d, x + 12, ay + 98, "AFRICA", f_tag, (24, 68, 110))
    d.text((x + 12, ay + 126), "224 DEAD AT SEA", font=f_sub, fill=INK)
    text_block(d, x + 12, ay + 158,
               wrap(d, "Migrant boat carrying 300 sinks off Mauritania.",
                    f_body, w - 24), f_body, INK, leading=22)

    # --- card 5: obituaries (two stars), art 88 tall ---
    x, w = cols[1]
    ay = row3_y
    card_frame(d, x, ay, w, row3_h)
    d.rectangle([x + 2, ay + 2, x + w - 2, ay + 90], fill=(16, 16, 28))
    draw_star(d, x + 74, ay + 36, 28, GOLD)
    draw_star(d, x + 243, ay + 36, 28, GOLD)
    draw_star(d, x + 158, ay + 20, 7, GOLD)
    d.text((x + 74, ay + 60), "96", font=f_age, fill=(255, 255, 255),
           anchor="ma")
    d.text((x + 243, ay + 60), "93", font=f_age, fill=(255, 255, 255),
           anchor="ma")
    tag(d, x + 12, ay + 98, "OBITUARIES", f_tag, (40, 40, 40))
    d.text((x + 12, ay + 126), "TWO LEGENDS,", font=f_sub, fill=INK)
    d.text((x + 12, ay + 154), "ONE DAY", font=f_sub, fill=INK)
    text_block(d, x + 12, ay + 186,
               wrap(d, "Tributes for Warren Buffett, 96, and Michael Caine, "
                       "93 \u2014 both died 1 December.", f_body, w - 24),
               f_body, INK, leading=22)

    # --- card 6: Also Today ---
    x, w = cols[2]
    ay = row3_y
    d.rectangle([x, ay, x + w, ay + row3_h], fill=BEIGE,
                outline=BORDER, width=2)
    tag(d, x + 12, ay + 12, "ALSO TODAY", f_tag, RED)
    items = [
        "Yen breaks 160 to the dollar; Japan warns of action.",
        "Germany plans a \u20ac6.7bn space defence package.",
        "Trump clears Syria for US military aid.",
        "Putin in five-hour talks with Trump envoys.",
    ]
    yy = ay + 44
    for item in items:
        d.rectangle([x + 14, yy + 5, x + 22, yy + 13], fill=RED)
        yy = text_block(d, x + 30, yy,
                        wrap(d, item, f_body, w - 46), f_body, INK,
                        leading=21)
        yy += 6

    # ---- footer band ---------------------------------------------------
    d.rectangle([0, 976, W, H], fill=NAVY)
    d.text((W // 2, 990), "THE WORLD TODAY  \u00b7  THURSDAY 3 DECEMBER 2026",
           font=f_foot, fill=(255, 255, 255), anchor="ma")

    return img


def main():
    img = build()
    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), format="PNG")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(outdir, exist_ok=True)
        img.save(os.path.join(outdir, "entry.png"), format="PNG")
    except OSError:
        pass


if __name__ == "__main__":
    main()
