#!/usr/bin/env python3
"""Night Shift Operator — original retro-futuristic mission patch.

Deterministic Pillow drawing, supersampled 3x and downscaled to 1024x1024.
Writes /output/entry.png (falls back to ./output/entry.png locally).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

S = 3                      # supersample factor
W = 1024 * S
CX = CY = W // 2

# palette — mid-century screen print, high contrast
BG      = (10, 14, 34)     # near-black navy ground
NAVY    = (16, 27, 64)     # patch ring
NAVY2   = (22, 42, 92)
CREAM   = (246, 231, 196)
PAPER   = (252, 244, 220)
ORANGE  = (240, 104, 38)
AMBER   = (250, 178, 44)
RED     = (205, 52, 44)
TEAL    = (28, 158, 156)
CYAN    = (126, 231, 220)
INK     = (8, 12, 30)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

def font(size):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, int(size * S))
    return ImageFont.load_default()

def sc(v):
    return v * S

def box(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]

def star(d, cx, cy, r, fill, inner=0.42, points=4, rot=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        rad = r if i % 2 == 0 else r * inner
        a = rot + i * math.pi / points
        pts.append((sc(cx + rad * math.cos(a)), sc(cy + rad * math.sin(a))))
    d.polygon(pts, fill=fill)

def curved_text(img, text, radius, center_deg, span_deg, size, fill, flip=False):
    """Draw letters along an arc. flip=True for bottom arc (letters upright)."""
    f = font(size)
    n = len(text)
    for i, ch in enumerate(text):
        t = 0 if n == 1 else i / (n - 1)
        if flip:
            ang = center_deg + span_deg / 2 - t * span_deg
        else:
            ang = center_deg - span_deg / 2 + t * span_deg
        a = math.radians(ang)
        x = 512 + radius * math.cos(a)
        y = 512 + radius * math.sin(a)
        # render letter on its own tile, rotate tangentially
        tile = Image.new("RGBA", (int(sc(size * 1.6)), int(sc(size * 1.6))), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((tile.width / 2, tile.height / 2), ch, font=f, fill=fill,
                anchor="mm")
        rot = -(ang + 90) if not flip else -(ang - 90)
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        img.paste(tile, (int(sc(x) - tile.width / 2), int(sc(y) - tile.height / 2)), tile)

def main():
    img = Image.new("RGB", (W, W), BG)
    d = ImageDraw.Draw(img, "RGBA")

    # faint stars on the ground outside the patch
    seed = 7
    for i in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 1024
        if math.hypot(x - 512, y - 512) < 492:
            continue
        r = 2 + (seed % 3)
        d.ellipse(box(x, y, r), fill=(150, 170, 220, 160))

    # ---- patch body -------------------------------------------------
    d.ellipse(box(512, 512, 486), fill=CREAM)                 # cream rim
    d.ellipse(box(512, 512, 468), fill=ORANGE)                # orange edge
    d.ellipse(box(512, 512, 452), fill=NAVY)                  # lettering ring

    # stitched dashes just inside the orange edge
    for i in range(72):
        a = i * 2 * math.pi / 72
        x1, y1 = 512 + 440 * math.cos(a), 512 + 440 * math.sin(a)
        a2 = a + math.radians(2.6)
        x2, y2 = 512 + 440 * math.cos(a2), 512 + 440 * math.sin(a2)
        d.line([sc(x1), sc(y1), sc(x2), sc(y2)], fill=CREAM, width=int(sc(5)))

    # inner field
    d.ellipse(box(512, 512, 352), fill=NAVY2)
    d.ellipse(box(512, 512, 352), outline=AMBER, width=int(sc(7)))

    # clip helper for inner field art
    field = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    fd = ImageDraw.Draw(field)
    # retro horizontal bands (lower half, sunset stripes)
    bands = [(610, TEAL), (648, (24, 120, 140)), (686, AMBER),
             (724, ORANGE), (762, RED)]
    for y, col in bands:
        fd.rectangle([sc(160), sc(y), sc(864), sc(y + 38)], fill=col + (255,))
    # stars in the field sky
    pts = [(300, 300), (782, 470), (255, 430), (640, 220),
           (380, 235), (800, 520), (225, 560)]
    for i, (x, y) in enumerate(pts):
        star(fd, x, y, 16 if i % 2 else 22, CREAM + (255,))
    for x, y in [(350, 360), (730, 340), (290, 520), (760, 600), (450, 205)]:
        fd.ellipse(box(x, y, 6), fill=CYAN + (255,))

    # big crescent moon, left of centre, cradling the operator
    fd.ellipse(box(430, 470, 265), fill=AMBER + (255,))
    fd.ellipse(box(505, 425, 235), fill=NAVY2 + (255,))
    # moon craters on the visible crescent
    for x, y, r in [(235, 400, 26), (265, 540, 20), (215, 480, 14)]:
        fd.ellipse(box(x, y, r), fill=(222, 146, 32, 255))

    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(box(512, 512, 348), fill=255)
    img.paste(field, (0, 0), Image.composite(field.split()[3], Image.new("L", (W, W), 0), mask))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(512, 512, 352), outline=AMBER, width=int(sc(7)))

    # ---- operator ---------------------------------------------------
    ox, oy = 545, 500   # head centre

    # shoulders / flight suit (bold trapezoid silhouette)
    d.polygon([(sc(ox - 215), sc(838)), (sc(ox - 165), sc(672)),
               (sc(ox - 70), sc(622)), (sc(ox + 70), sc(622)),
               (sc(ox + 165), sc(672)), (sc(ox + 215), sc(838))],
              fill=TEAL, outline=INK, width=int(sc(10)))
    # suit centre panel + zip
    d.polygon([(sc(ox - 62), sc(838)), (sc(ox - 48), sc(640)),
               (sc(ox + 48), sc(640)), (sc(ox + 62), sc(838))], fill=NAVY)
    d.line([sc(ox), sc(648), sc(ox), sc(838)], fill=CYAN, width=int(sc(6)))
    # chest unit with lights
    d.rounded_rectangle([sc(ox - 128), sc(700), sc(ox - 24), sc(772)],
                        radius=int(sc(14)), fill=CREAM, outline=INK, width=int(sc(7)))
    for i, col in enumerate([RED, AMBER, TEAL]):
        d.ellipse(box(ox - 104 + i * 30, 726, 11), fill=col, outline=INK, width=int(sc(4)))
    d.rectangle([sc(ox - 112), sc(748), sc(ox - 40), sc(758)], fill=INK)
    # name pill
    d.rounded_rectangle([sc(ox + 16), sc(700), sc(ox + 164), sc(748)],
                        radius=int(sc(24)), fill=ORANGE, outline=INK, width=int(sc(7)))
    d.text((sc(ox + 92), sc(725)), "UNIT 07", font=font(28), fill=PAPER, anchor="mm")

    # neck ring
    d.rounded_rectangle([sc(ox - 78), sc(596), sc(ox + 78), sc(648)],
                        radius=int(sc(22)), fill=AMBER, outline=INK, width=int(sc(8)))

    # helmet dome
    d.ellipse(box(ox, oy, 168, 182), fill=CREAM, outline=INK, width=int(sc(11)))
    # helmet stripe over the dome
    d.pieslice(box(ox, oy, 168, 182), start=248, end=292, fill=ORANGE)
    d.ellipse(box(ox, oy, 168, 182), outline=INK, width=int(sc(11)))
    # visor
    d.rounded_rectangle([sc(ox - 122), sc(oy - 78), sc(ox + 122), sc(oy + 82)],
                        radius=int(sc(78)), fill=INK, outline=ORANGE, width=int(sc(9)))
    # glowing eyes — calm, awake, on watch
    for dx in (-52, 52):
        d.ellipse(box(ox + dx, oy - 8, 21, 27), fill=CYAN)
        d.ellipse(box(ox + dx, oy - 8, 9, 13), fill=PAPER)
    # small mouth light-bar
    d.rounded_rectangle([sc(ox - 34), sc(oy + 44), sc(ox + 34), sc(oy + 58)],
                        radius=int(sc(7)), fill=TEAL)
    # visor glass shine
    d.polygon([(sc(ox - 104), sc(oy - 58)), (sc(ox - 52), sc(oy - 58)),
               (sc(ox - 88), sc(oy + 30)), (sc(ox - 116), sc(oy + 30))],
              fill=(255, 255, 255, 70))

    # headset ear cups + mic boom (the operator's gear)
    for dx in (-168, 168):
        d.rounded_rectangle([sc(ox + dx - 30), sc(oy - 52), sc(ox + dx + 30), sc(oy + 62)],
                            radius=int(sc(26)), fill=ORANGE, outline=INK, width=int(sc(9)))
        d.ellipse(box(ox + dx, oy + 5, 15), fill=NAVY, outline=CREAM, width=int(sc(5)))
    d.arc(box(ox + 60, oy + 30, 128, 108), start=18, end=96, fill=INK, width=int(sc(13)))
    d.ellipse(box(ox + 58, oy + 118, 17), fill=RED, outline=INK, width=int(sc(6)))

    # antenna with star beacon
    d.line([sc(ox + 92), sc(oy - 150), sc(ox + 132), sc(oy - 222)],
           fill=INK, width=int(sc(11)))
    star(d, ox + 140, oy - 240, 32, AMBER)
    d.ellipse(box(ox + 140, oy - 240, 9), fill=RED)

    # orbit ring sweeping around the helmet, with a small satellite
    orbit = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([sc(ox - 300), sc(oy - 118), sc(ox + 300), sc(oy + 118)],
               outline=CYAN + (255,), width=int(sc(8)))
    orbit = orbit.rotate(24, resample=Image.BICUBIC, center=(sc(ox), sc(oy)))
    img.paste(orbit, (0, 0), orbit)
    d = ImageDraw.Draw(img, "RGBA")
    # satellite riding the orbit (upper right)
    sx, sy = ox + 218, oy - 128
    d.rounded_rectangle([sc(sx - 20), sc(sy - 20), sc(sx + 20), sc(sy + 20)],
                        radius=int(sc(8)), fill=CREAM, outline=INK, width=int(sc(6)))
    d.polygon([(sc(sx - 20), sc(sy - 8)), (sc(sx - 78), sc(sy - 34)),
               (sc(sx - 70), sc(sy + 6)), (sc(sx - 20), sc(sy + 14))],
              fill=(38, 190, 180), outline=INK, width=int(sc(6)))
    d.polygon([(sc(sx + 20), sc(sy - 14)), (sc(sx + 78), sc(sy - 40)),
               (sc(sx + 70), sc(sy + 0)), (sc(sx + 20), sc(sy + 8))],
              fill=(38, 190, 180), outline=INK, width=int(sc(6)))
    d.ellipse(box(sx, sy, 8), fill=RED)

    # ---- lettering on the ring --------------------------------------
    curved_text(img, "NIGHT SHIFT", radius=402, center_deg=-90,
                span_deg=118, size=76, fill=CREAM)
    curved_text(img, "OPERATOR", radius=402, center_deg=90,
                span_deg=104, size=76, fill=AMBER, flip=True)
    # side stars separating top and bottom words
    d = ImageDraw.Draw(img, "RGBA")
    star(d, 112, 512, 30, ORANGE)
    star(d, 912, 512, 30, ORANGE)
    d.ellipse(box(112, 512, 8), fill=CREAM)
    d.ellipse(box(912, 512, 8), fill=CREAM)

    out = img.resize((1024, 1024), Image.LANCZOS)
    dest = "/output/entry.png" if os.path.isdir("/output") else "output/entry.png"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    out.save(dest, "PNG", optimize=True)
    print(dest, os.path.getsize(dest))

if __name__ == "__main__":
    main()
