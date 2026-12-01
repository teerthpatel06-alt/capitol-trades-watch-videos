"""'Cap' the Bull: the channel's original cartoon host. Drawn with PIL so it costs nothing.

draw_mascot(d, cx, cy, size, mouth=0..1, blink=0..1, tilt=-1..1)
  cx, cy = centre of the head; size = head width in px. The suit shoulders extend below.
"""
import math

FUR = (201, 132, 58)
FUR_D = (150, 92, 36)
SNOUT = (240, 196, 150)
HORN = (250, 238, 210)
HORN_D = (205, 186, 150)
SUIT = (24, 42, 84)
SUIT_L = (38, 62, 116)
SHIRT = (244, 246, 250)
TIE = (242, 184, 64)
INK = (16, 18, 28)
MOUTH = (90, 22, 30)
TONGUE = (226, 92, 98)


def _e(d, cx, cy, rx, ry, fill, outline=None, w=0):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=outline, width=w)


def draw_mascot(d, cx, cy, size, mouth=0.0, blink=0.0, tilt=0.0):
    s = size / 100.0
    ow = max(2, int(2.2 * s))
    cx = cx + tilt * 2 * s
    # ---- suit shoulders (below head)
    sy = cy + 46 * s
    d.polygon([(cx - 40 * s, sy), (cx + 40 * s, sy), (cx + 68 * s, sy + 26 * s), (cx + 72 * s, sy + 70 * s), (cx - 72 * s, sy + 70 * s), (cx - 68 * s, sy + 26 * s)], fill=SUIT, outline=INK)
    d.polygon([(cx - 20 * s, sy - 2 * s), (cx + 20 * s, sy - 2 * s), (cx, sy + 40 * s)], fill=SHIRT, outline=INK)
    d.polygon([(cx - 20 * s, sy), (cx - 6 * s, sy + 44 * s), (cx - 38 * s, sy + 12 * s)], fill=SUIT_L, outline=INK)   # lapels
    d.polygon([(cx + 20 * s, sy), (cx + 6 * s, sy + 44 * s), (cx + 38 * s, sy + 12 * s)], fill=SUIT_L, outline=INK)
    d.polygon([(cx - 6 * s, sy + 4 * s), (cx + 6 * s, sy + 4 * s), (cx + 9 * s, sy + 34 * s), (cx, sy + 44 * s), (cx - 9 * s, sy + 34 * s)],
              fill=TIE, outline=INK)
    # ---- horns: tapered curve of overlapping discs (outline pass, then fill pass)
    for side in (-1, 1):
        pts = []
        for k in range(22):
            u = k / 21
            x = cx + side * (30 * s + 34 * s * u)
            y = cy - 28 * s - 30 * s * math.sin(math.pi * 0.62 * u) + 4 * s * u * u
            pts.append((x, y, 9.5 * s * (1 - 0.78 * u)))
        for x, y, r in pts:
            _e(d, x, y, r + ow, r + ow, INK)
        for x, y, r in pts:
            _e(d, x, y, r, r, HORN)
        for x, y, r in pts[:12]:
            _e(d, x, y + r * 0.45, r * 0.35, r * 0.35, HORN_D)
    # ---- ears
    for side in (-1, 1):
        ex = cx + side * 52 * s
        d.polygon([(cx + side * 34 * s, cy - 14 * s), (ex + side * 20 * s, cy - 24 * s), (ex + side * 6 * s, cy + 2 * s)], fill=FUR_D, outline=INK)
    # ---- head
    _e(d, cx, cy, 44 * s, 46 * s, FUR, INK, ow)
    # forehead tuft
    d.polygon([(cx - 14 * s, cy - 40 * s), (cx - 4 * s, cy - 52 * s), (cx + 2 * s, cy - 41 * s), (cx + 10 * s, cy - 51 * s), (cx + 14 * s, cy - 38 * s)],
              fill=FUR_D)
    # ---- eyes (eyebrows give a friendly, confident look)
    for side in (-1, 1):
        ex, ey = cx + side * 17 * s, cy - 12 * s
        h = 9 * s * (1 - blink) + 1.2 * s
        _e(d, ex, ey, 8 * s, h, SHIRT, INK, max(1, ow - 1))
        if blink < 0.7:
            _e(d, ex + 1.5 * s, ey + 1 * s, 4.2 * s, min(4.6 * s, h), INK)
            _e(d, ex + 3 * s, ey - 1.5 * s, 1.4 * s, 1.4 * s, SHIRT)
        d.line([(ex - side * 9 * s, ey - 15 * s), (ex + side * 8 * s, ey - 13 * s - 2 * s)], fill=INK, width=max(2, int(3 * s)))
    # ---- snout
    my = cy + 22 * s
    _e(d, cx, my, 30 * s, 20 * s, SNOUT, INK, ow)
    for side in (-1, 1):
        _e(d, cx + side * 11 * s, my - 8 * s, 4.5 * s, 3.2 * s, FUR_D)
    # nose ring
    d.arc([cx - 7 * s, my - 6 * s, cx + 7 * s, my + 6 * s], 20, 160, fill=TIE, width=max(2, int(3 * s)))
    # ---- mouth: closed smile -> open
    m = max(0.0, min(1.0, mouth))
    if m < 0.08:
        d.arc([cx - 13 * s, my - 4 * s, cx + 13 * s, my + 11 * s], 20, 160, fill=INK, width=max(2, int(2.6 * s)))
    else:
        mh = 4 * s + 17 * s * m
        top = my + 3 * s
        d.chord([cx - 16 * s, top - mh * 0.25, cx + 16 * s, top + mh], 0, 180, fill=MOUTH, outline=INK, width=max(1, ow - 1))
        if m > 0.35:
            _e(d, cx, top + mh * 0.62, 7 * s, mh * 0.22, TONGUE)


def blink_at(t):
    """Blink for ~0.15 s roughly every 3.7 s."""
    ph = (t % 3.7)
    return 1.0 if 3.52 < ph < 3.67 else 0.0


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (900, 330), (8, 13, 25))
    d = ImageDraw.Draw(im)
    for i, (m, b) in enumerate([(0, 0), (0.5, 0), (1, 0), (0.3, 1)]):
        draw_mascot(d, 120 + i * 220, 130, 150, mouth=m, blink=b)
    im.save('/tmp/mascot.png')
