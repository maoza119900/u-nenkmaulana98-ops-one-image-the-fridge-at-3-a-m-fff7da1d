#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Inside the fridge, long after the kitchen lights go out, the food
holds its nightly poker game: a smug milk carton deals, a pizza slice
sweats over its hand, a cheese wedge plays it cool behind sunglasses,
and a little egg sits in the front seat. Up on the top shelf a pickle
jar sleeps through all of it, and the clock says exactly 3:00.

Deterministic: Python stdlib + Pillow only, no network, no external
images, no timestamps, no randomness. Writes one 1024x1024 PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default ./output/entry.png).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

NIGHT = (15, 21, 43)
FLOOR = (24, 30, 58)
SHELL = (228, 239, 245)
SHELL_EDGE = (38, 52, 72)
COLD_TOP = (214, 236, 247)
COLD_BOT = (168, 205, 228)
SHELF = (240, 248, 252)
SHELF_EDGE = (120, 155, 178)
INK = (26, 30, 44)
WHITE = (255, 255, 255)
FELT = (31, 122, 82)
FELT_DARK = (22, 92, 61)
RIM = (122, 74, 42)
RIM_DARK = (92, 52, 28)
MILK_BLUE = (52, 110, 190)
PIZZA = (246, 196, 92)
CRUST = (214, 142, 62)
PEPPERONI = (190, 62, 52)
CHEESE = (250, 205, 66)
CHEESE_HOLE = (232, 172, 40)
YOLK = (248, 164, 32)
PICKLE = (96, 160, 84)
JAM = (196, 48, 72)
CARD_RED = (200, 40, 48)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), size)


def rr(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def face(d, cx, cy, eye_dx=34, eye_r=11, mood="smug"):
    """Two eyes and a mouth, centred on (cx, cy)."""
    for s in (-1, 1):
        ex = cx + s * eye_dx
        if mood == "shades":
            continue
        d.ellipse([ex - eye_r, cy - eye_r, ex + eye_r, cy + eye_r], fill=WHITE)
        px = ex + (3 if mood == "nervous" else 0)
        py = cy + (4 if mood == "nervous" else 1)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=INK)
        if mood == "smug":  # heavy eyelids: this dealer has seen everything
            d.rectangle([ex - eye_r - 2, cy - eye_r - 2, ex + eye_r + 2, cy - 2],
                        fill=(240, 246, 250))
            d.line([(ex - eye_r - 2, cy - 2), (ex + eye_r + 2, cy - 2)],
                   fill=INK, width=4)
    my = cy + 34
    if mood == "smug":
        d.arc([cx - 26, my - 16, cx + 30, my + 18], start=15, end=150,
              fill=INK, width=6)
    elif mood == "nervous":
        pts = [(cx - 24 + i * 8, my + (6 if i % 2 else -4)) for i in range(7)]
        d.line(pts, fill=INK, width=6, joint="curve")
    elif mood == "grin":
        d.pieslice([cx - 32, my - 24, cx + 32, my + 28], start=0, end=180,
                   fill=(120, 44, 36), outline=INK, width=4)
        d.pieslice([cx - 32, my - 24, cx + 32, my + 10], start=0, end=180,
                   fill=WHITE)
    elif mood == "determined":
        d.line([(cx - 16, my + 6), (cx + 16, my + 6)], fill=INK, width=7)
        for s in (-1, 1):  # angled brows
            d.line([(cx + s * 52, cy - 26), (cx + s * 20, cy - 14)],
                   fill=INK, width=7)


def card(img, cx, cy, angle, suit=CARD_RED, w=54, h=76):
    """One playing card, rotated, pasted centred on (cx, cy)."""
    pad = 8
    tile = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    rr(td, [pad, pad, pad + w, pad + h], 9, fill=WHITE, outline=(150, 160, 175), width=3)
    sx, sy = pad + w // 2, pad + h // 2
    if suit == CARD_RED:  # heart-ish diamond
        td.polygon([(sx, sy - 14), (sx + 11, sy), (sx, sy + 14), (sx - 11, sy)],
                   fill=CARD_RED)
    else:  # spade-ish blob
        td.ellipse([sx - 11, sy - 13, sx + 11, sy + 9], fill=INK)
        td.polygon([(sx - 4, sy + 16), (sx + 4, sy + 16), (sx, sy + 4)], fill=INK)
    tile = tile.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)


def chip_stack(d, cx, base_y, colour, n=4):
    for i in range(n):
        y = base_y - i * 11
        d.ellipse([cx - 30, y - 12, cx + 30, y + 12], fill=colour, outline=INK, width=3)
        for a in range(0, 360, 60):
            ex = cx + 24 * math.cos(math.radians(a))
            ey = y + 9 * math.sin(math.radians(a))
            d.ellipse([ex - 4, ey - 3, ex + 4, ey + 3], fill=WHITE)


def arm(d, x0, y0, x1, y1, colour, width=17):
    d.line([(x0, y0), (x1, y1)], fill=colour, width=width)
    d.ellipse([x1 - 13, y1 - 13, x1 + 13, y1 + 13], fill=colour, outline=INK, width=3)


def draw():
    img = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(img, "RGBA")

    # dark kitchen, a sliver of floor, fridge shell
    d.rectangle([0, 950, W, H], fill=FLOOR)
    rr(d, [66, 36, 958, 986], 42, fill=SHELL, outline=SHELL_EDGE, width=7)
    # cold interior, paler at the top where the lamp is
    for i in range(48):
        t = i / 47
        col = tuple(int(COLD_TOP[k] + (COLD_BOT[k] - COLD_TOP[k]) * t) for k in range(3))
        y0 = 82 + i * 18
        d.rectangle([112, y0, 912, min(y0 + 18, 940)], fill=col)
    d.rectangle([112, 82, 912, 940], outline=SHELF_EDGE, width=5)

    # lamp glow at the top centre
    for r, alpha in [(300, 26), (210, 34), (130, 44)]:
        d.ellipse([512 - r, 118 - r // 2, 512 + r, 118 + r // 2],
                  fill=(255, 236, 170, alpha))
    d.ellipse([488, 94, 536, 142], fill=(255, 224, 130), outline=(214, 170, 70), width=4)
    d.rectangle([498, 82, 526, 98], fill=(150, 160, 170))

    # top shelf: clock at 3:00, sleeping pickle jar, jam, a bottle
    d.rectangle([112, 322, 912, 338], fill=SHELF, outline=SHELF_EDGE, width=3)
    cx, cy, r = 232, 218, 64
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=INK, width=7)
    for a in range(0, 360, 30):
        x0 = cx + (r - 14) * math.cos(math.radians(a))
        y0 = cy + (r - 14) * math.sin(math.radians(a))
        x1 = cx + (r - 5) * math.cos(math.radians(a))
        y1 = cy + (r - 5) * math.sin(math.radians(a))
        d.line([(x0, y0), (x1, y1)], fill=INK, width=5)
    d.line([(cx, cy), (cx, cy - 44)], fill=INK, width=8)          # minute hand: 12
    d.line([(cx, cy), (cx + 34, cy)], fill=CARD_RED, width=10)    # hour hand: 3
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=INK)

    # pickle jar, asleep through the whole game
    rr(d, [648, 196, 748, 322], 18, fill=(196, 228, 200), outline=SHELF_EDGE, width=4)
    for px, py, ph in [(668, 238, 66), (696, 228, 76), (722, 242, 60)]:
        rr(d, [px - 13, py, px + 13, py + ph], 13, fill=PICKLE)
    d.rectangle([644, 182, 752, 202], fill=(120, 140, 150))
    d.arc([676, 262, 700, 282], start=200, end=340, fill=INK, width=4)
    d.arc([702, 262, 726, 282], start=200, end=340, fill=INK, width=4)
    d.text((756, 150), "z", font=font(34), fill=(90, 120, 160))
    d.text((782, 116), "Z", font=font(48), fill=(90, 120, 160))
    # jam jar and a sauce bottle keeping quiet beside it
    rr(d, [796, 238, 862, 322], 14, fill=JAM, outline=SHELF_EDGE, width=4)
    d.rectangle([792, 222, 866, 242], fill=(240, 220, 120))
    rr(d, [428, 232, 478, 322], 16, fill=(240, 150, 60), outline=SHELF_EDGE, width=4)
    d.polygon([(438, 232), (468, 232), (458, 196), (448, 196)], fill=(240, 150, 60))
    d.rectangle([444, 182, 462, 200], fill=CARD_RED)

    # crisper drawer hinted behind the table
    rr(d, [150, 852, 874, 932], 16, outline=SHELF_EDGE, width=5)
    d.line([(452, 878), (572, 878)], fill=SHELF_EDGE, width=9)

    # --- the players, behind the table -------------------------------------
    # milk carton, the dealer, dead centre and smug about it
    d.polygon([(448, 452), (512, 392), (576, 452)], fill=(210, 228, 246),
              outline=INK)
    rr(d, [442, 448, 582, 652], 10, fill=WHITE, outline=INK, width=5)
    d.rectangle([442, 540, 582, 652], fill=MILK_BLUE)
    d.ellipse([484, 546, 540, 602], fill=WHITE)
    d.polygon([(512, 556), (526, 584), (498, 584)], fill=MILK_BLUE)
    face(d, 512, 500, eye_dx=36, mood="smug")

    # pizza slice on the left, sweating over a bad hand
    d.polygon([(196, 446), (382, 446), (289, 668)], fill=PIZZA, outline=INK)
    d.pieslice([188, 392, 390, 500], start=180, end=360, fill=CRUST, outline=INK, width=5)
    for px, py, pr in [(232, 478, 20), (346, 478, 20), (289, 600, 18)]:
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=PEPPERONI, outline=INK, width=3)
    face(d, 289, 522, eye_dx=32, eye_r=13, mood="nervous")
    d.polygon([(392, 452), (406, 486), (378, 486)], fill=(110, 190, 240))  # sweat drop
    d.ellipse([378, 472, 406, 500], fill=(110, 190, 240))

    # cheese wedge on the right, sunglasses on, grinning
    d.polygon([(646, 640), (646, 452), (846, 640)], fill=CHEESE, outline=INK)
    for px, py, pr in [(700, 560, 26), (786, 606, 20), (700, 622, 16), (676, 492, 15)]:
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=CHEESE_HOLE)
    d.line([(646, 452), (846, 640)], fill=INK, width=5)
    face(d, 716, 548, eye_dx=34, mood="grin")
    rr(d, [664, 524, 716, 562], 12, fill=INK)   # sunglasses
    rr(d, [722, 524, 774, 562], 12, fill=INK)
    d.line([(716, 538), (722, 538)], fill=INK, width=7)
    d.line([(664, 534), (640, 522)], fill=INK, width=7)

    # --- the poker table ----------------------------------------------------
    d.ellipse([168, 592, 856, 884], fill=RIM, outline=RIM_DARK, width=6)
    d.ellipse([204, 618, 820, 858], fill=FELT, outline=FELT_DARK, width=5)
    d.ellipse([330, 664, 694, 812], outline=(255, 255, 255, 90), width=4)

    # arms reaching in, then everybody's hole cards
    arm(d, 452, 596, 396, 690, WHITE)
    arm(d, 572, 596, 628, 690, WHITE)
    arm(d, 252, 620, 300, 712, PIZZA)
    arm(d, 668, 626, 716, 716, CHEESE)
    card(img, 392, 700, 18, suit=CARD_RED)
    card(img, 430, 706, -14, suit=INK)
    card(img, 632, 700, -18, suit=INK)
    card(img, 594, 706, 14, suit=CARD_RED)
    card(img, 296, 726, 24, suit=INK)
    card(img, 334, 732, -10, suit=CARD_RED)
    card(img, 712, 730, -22, suit=CARD_RED)
    card(img, 674, 736, 12, suit=INK)

    # community cards face-up in the middle, chips piled beside them
    d = ImageDraw.Draw(img, "RGBA")
    for i, suit in enumerate([CARD_RED, INK, CARD_RED, INK, CARD_RED]):
        card(img, 424 + i * 44, 756, 0, suit=suit, w=40, h=56)
    d = ImageDraw.Draw(img, "RGBA")
    chip_stack(d, 330, 800, CARD_RED, n=5)
    chip_stack(d, 700, 800, MILK_BLUE, n=4)
    chip_stack(d, 512, 706, (240, 180, 40), n=3)  # the pot, centre table

    # the little egg in the front seat, all in
    d.ellipse([428, 800, 596, 964], fill=WHITE, outline=INK, width=5)
    d.ellipse([462, 838, 562, 938], fill=YOLK, outline=(214, 132, 24), width=4)
    face(d, 512, 884, eye_dx=30, eye_r=10, mood="determined")
    arm(d, 448, 884, 396, 824, WHITE)
    arm(d, 576, 884, 628, 824, WHITE)
    card(img, 392, 812, 16, suit=CARD_RED, w=46, h=64)
    card(img, 632, 812, -16, suit=INK, w=46, h=64)

    # door handle on the shell's right edge, hinges on the left
    d = ImageDraw.Draw(img, "RGBA")
    rr(d, [926, 400, 946, 620], 10, fill=(170, 190, 205), outline=SHELL_EDGE, width=4)
    for hy in (180, 840):
        rr(d, [72, hy, 96, hy + 44], 8, fill=(170, 190, 205), outline=SHELL_EDGE, width=4)

    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(".", "output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
