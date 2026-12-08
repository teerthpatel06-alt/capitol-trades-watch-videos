"""Business-growth B-roll clips for Capitol Trades Watch (added Dec 7, 2026).

Original, code-drawn motion clips (no stock footage, nothing to license):
  skyline  - a city of office towers rising, lit windows, a trend arrow across the roofs
  candles  - a candlestick chart scrolling and climbing, with volume bars
  coins    - stacks of gold coins growing left to right under a rising arrow
  network  - a world-trade map: hubs lighting up and shipments flying between them

Use as a Scene in any video (Short or long):
    from broll import s_broll
    Scene(3.5, s_broll, style='skyline', caption='CHIPS RALLY', kicker='BUSINESS', up=True, say='...')
`up=False` turns the clip red and bends the trend down at the end (for down days).
The clips are illustrations, never data: a small "Illustration" tag is always drawn.
"""
import math, random
from ctw import *

STYLES = ('skyline', 'candles', 'coins', 'network')


def style_for(key):
    """Rotate styles by a date/string so consecutive videos look different."""
    return STYLES[sum(map(ord, str(key))) % len(STYLES)]


def _mix(c1, c2, k):
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


def _arrow(d, pts, col, w):
    if len(pts) < 2:
        return
    d.line(pts, fill=col, width=w, joint='curve')
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ang = math.atan2(y1 - y0, x1 - x0)
    L = w * 3.2
    a1, a2 = ang + 2.6, ang - 2.6
    d.polygon([(x1 + math.cos(ang) * w, y1 + math.sin(ang) * w),
               (x1 + math.cos(a1) * L, y1 + math.sin(a1) * L),
               (x1 + math.cos(a2) * L, y1 + math.sin(a2) * L)], fill=col)


def _trend(n, up, seed):
    rnd = random.Random(seed)
    v, out = 0.0, []
    for i in range(n):
        drift = 1.0 if up or i < n * 0.6 else -2.2
        v += drift + rnd.uniform(-1.4, 1.4)
        out.append(v)
    return out


def _area(L):
    """Region the clip fills: below the caption, above the bottom edge."""
    W, H = L['W'], L['H']
    if L['kind'] == 'short':
        return 0, 640, W, 1840
    return 0, 330, W, H - 40


# ---------------------------------------------------------------- styles
def _skyline(d, L, t, A, up, seed):
    x0, y0, x1, y1 = _area(L)
    rnd = random.Random(seed)
    accent = GREEN if up else RED
    ground = y1 - (40 if L['kind'] == 'short' else 20)
    for layer, (dark, speed, scale) in enumerate([(0.55, 18, 0.75), (1.0, 40, 1.0)]):
        n = 9 if L['kind'] == 'short' else 14
        bw = (x1 - x0) / n
        shift = -(t * speed) % bw
        for i in range(-1, n + 1):
            r = random.Random(seed * 31 + layer * 97 + i)
            hmax = (ground - y0) * scale * (0.45 + 0.5 * (i + 1) / (n + 1)) * r.uniform(0.75, 1.0)
            if not up and layer == 1:
                hmax *= 1 - 0.25 * ease((t - 2.0) / 1.2) * r.uniform(0.4, 1)
            g = ease((t - 0.08 * i - 0.15 * layer) / 1.0)
            h = hmax * (0.35 + 0.65 * g)
            bx = x0 + i * bw + shift + bw * 0.08
            w = bw * r.uniform(0.62, 0.86)
            col = _mix(BG, PANEL2 if layer else PANEL, dark)
            d.rectangle([bx, ground - h, bx + w, ground], fill=fc(col, A), outline=fc(LINE, A * dark), width=2)
            # lit windows
            ww, wh = max(6, w / 7), max(8, w / 5.5)
            cols = int((w - ww) // (ww * 1.9))
            rows = int((h - wh) // (wh * 1.8))
            for cy in range(rows):
                for cx in range(cols):
                    lit = r.random() < 0.38 + 0.25 * math.sin(t * 1.7 + cx + cy * 1.3 + i)
                    if lit:
                        wx = bx + ww * 0.9 + cx * ww * 1.9
                        wy = ground - h + wh * 0.9 + cy * wh * 1.8
                        d.rectangle([wx, wy, wx + ww, wy + wh * 0.8], fill=fc(_mix(GOLD, WHITE, 0.3), A * 0.55 * dark))
    d.rectangle([x0, ground, x1, ground + 6], fill=fc(LINE, A))
    # trend arrow over the roofs
    vals = _trend(40, up, seed)
    lo, hi = min(vals), max(vals)
    p = ease((t - 0.4) / 2.6)
    n = max(2, int(len(vals) * p))
    pts = [(x0 + 60 + (x1 - x0 - 140) * k / (len(vals) - 1),
            y0 + 60 + (1 - (v - lo) / ((hi - lo) or 1)) * (ground - y0) * 0.45) for k, v in enumerate(vals[:n])]
    _arrow(d, pts, fc(accent, A), int(10 * L['s']))


def _candles(d, L, t, A, up, seed):
    x0, y0, x1, y1 = _area(L)
    rnd = random.Random(seed)
    N, vis = 70, 24
    o, bars = 100.0, []
    for i in range(N):
        drift = 0.9 if up or i < N * 0.65 else -1.6
        c = o + drift + rnd.uniform(-2.2, 2.2)
        hi, lo = max(o, c) + rnd.uniform(0.2, 1.6), min(o, c) - rnd.uniform(0.2, 1.6)
        bars.append((o, hi, lo, c, rnd.uniform(0.3, 1.0)))
        o = c + rnd.uniform(-0.4, 0.4)
    pos = min(N - 1.0, vis + t * 9.5)
    start = pos - vis
    shown = [(k, b) for k, b in enumerate(bars) if start - 1 <= k <= pos]
    lo = min(b[2] for _, b in shown)
    hi = max(b[1] for _, b in shown)
    pad_t, vol_h = 70, (y1 - y0) * 0.14
    cy0, cy1 = y0 + pad_t, y1 - vol_h - 50
    cw = (x1 - x0 - 120) / vis
    # grid
    for g in range(5):
        gy = cy0 + (cy1 - cy0) * g / 4
        d.line([(x0 + 40, gy), (x1 - 40, gy)], fill=fc(LINE, A * 0.6), width=1)

    def Y(v):
        return cy1 - (v - lo) / ((hi - lo) or 1) * (cy1 - cy0)
    for k, (op, h, l, c, vol) in shown:
        x = x0 + 60 + (k - start) * cw
        frac = clamp(pos - k + 1)        # the newest candle grows in
        col = GREEN if c >= op else RED
        top, bot = Y(max(op, c)), Y(min(op, c))
        mid = Y(op)
        top = mid + (top - mid) * frac
        bot = mid + (bot - mid) * frac
        d.line([(x + cw / 2, Y(h)), (x + cw / 2, Y(l))], fill=fc(col, A * frac), width=max(2, int(3 * L['s'])))
        d.rectangle([x + cw * 0.18, min(top, bot), x + cw * 0.82, max(top, bot) + 2], fill=fc(col, A))
        vh = vol * vol_h * frac
        d.rectangle([x + cw * 0.18, y1 - 30 - vh, x + cw * 0.82, y1 - 30], fill=fc(_mix(BG, col, 0.45), A))
    last = shown[-1][1][3]
    ly = Y(last)
    accent = GREEN if up else RED
    d.line([(x0 + 40, ly), (x1 - 40, ly)], fill=fc(accent, A * 0.7), width=2)
    gx = x0 + 60 + (shown[-1][0] - start) * cw + cw / 2
    for rr, aa in ((34, 0.12), (20, 0.25), (9, 1.0)):
        d.ellipse([gx - rr, ly - rr, gx + rr, ly + rr], fill=fc(accent, A * aa))


def _coins(d, L, t, A, up, seed):
    x0, y0, x1, y1 = _area(L)
    rnd = random.Random(seed)
    n = 5 if L['kind'] == 'short' else 8
    ground = y1 - 60
    span = (x1 - x0 - 160)
    cw = span / n
    rx, ry, th = cw * 0.40, cw * 0.12, cw * 0.085
    tops = []
    for i in range(n):
        maxc = (ground - y0) * 0.62 / th
        target = maxc * (0.22 + 0.78 * (i + 1) / n) * rnd.uniform(0.9, 1.0)
        if not up and i >= n - 2:
            target *= 0.6
        g = ease((t - 0.15 * i) / 1.2)
        cnt = int(target * g)
        cx = x0 + 80 + cw * (i + 0.5)
        for k in range(cnt):
            cy = ground - k * th
            wob = math.sin(k * 1.7 + i) * 2
            d.ellipse([cx - rx + wob, cy - ry, cx + rx + wob, cy + ry], fill=fc(_mix(GOLD, BG, 0.35), A))
            d.ellipse([cx - rx + wob, cy - ry - th * 0.55, cx + rx + wob, cy + ry - th * 0.55], fill=fc(GOLD, A),
                      outline=fc(_mix(GOLD, BG, 0.45), A), width=2)
        if cnt:
            top = ground - cnt * th - ry
            d.ellipse([cx - rx * 0.55, top + ry * 0.25, cx + rx * 0.55, top + ry * 1.15], outline=fc(_mix(GOLD, WHITE, 0.5), A * 0.8), width=3)
            tops.append((cx, top - 50))
    # sparkles
    for k in range(14):
        r2 = random.Random(seed + k)
        px = x0 + 80 + r2.random() * span
        py = ground - ((t * 120 + r2.random() * 900) % ((ground - y0) * 0.9))
        a = 0.5 + 0.5 * math.sin(t * 5 + k)
        s = 5 + 4 * a
        d.line([(px - s, py), (px + s, py)], fill=fc(WHITE, A * a * 0.7), width=2)
        d.line([(px, py - s), (px, py + s)], fill=fc(WHITE, A * a * 0.7), width=2)
    if len(tops) == n:
        _arrow(d, tops, fc(GREEN if up else RED, A), int(10 * L['s']))


def _network(d, L, t, A, up, seed):
    x0, y0, x1, y1 = _area(L)
    rnd = random.Random(seed)
    # dotted "globe" grid
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R = min(x1 - x0, y1 - y0) * 0.44
    rot = t * 0.25
    for la in range(-75, 90, 15):
        for lo in range(0, 360, 10):
            a = math.radians(lo) + rot
            if math.cos(a) < 0:
                continue
            x = cx + R * math.cos(math.radians(la)) * math.sin(a)
            y = cy - R * math.sin(math.radians(la))
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=fc(_mix(LINE, BLUE, 0.35), A))
    hubs = [(cx + rnd.uniform(-0.8, 0.8) * R, cy + rnd.uniform(-0.75, 0.75) * R) for _ in range(12)]
    accent = GREEN if up else RED
    for k in range(16):
        a_, b_ = hubs[k % 12], hubs[(k * 5 + 3) % 12]
        if a_ == b_:
            continue
        ph = (t * 0.6 + k * 0.17) % 1.6
        g = clamp(ph)
        mx, my = (a_[0] + b_[0]) / 2, min(a_[1], b_[1]) - R * 0.35
        pts = []
        for s in range(0, 21):
            u = s / 20 * g
            pts.append(((1 - u) ** 2 * a_[0] + 2 * (1 - u) * u * mx + u * u * b_[0],
                        (1 - u) ** 2 * a_[1] + 2 * (1 - u) * u * my + u * u * b_[1]))
        d.line(pts, fill=fc(GOLD, A * 0.85), width=5)
        if 0 < g < 1:
            px, py = pts[-1]
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=fc(WHITE, A))
    for i, (hx, hy) in enumerate(hubs):
        pulse = 0.5 + 0.5 * math.sin(t * 3 + i)
        rr = 10 + 8 * pulse
        d.ellipse([hx - rr * 2, hy - rr * 2, hx + rr * 2, hy + rr * 2], fill=fc(accent, A * 0.12))
        d.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], fill=fc(accent, A * 0.9))


_DRAW = {'skyline': _skyline, 'candles': _candles, 'coins': _coins, 'network': _network}


def s_broll(d, L, t, dur, A, style='skyline', caption='', kicker='BUSINESS', up=True, seed=7):
    """Full-frame growth clip with a big caption on top."""
    _DRAW.get(style, _skyline)(d, L, t, A, up, seed)
    s = L['s']
    if caption:
        f = font(BLACK, fit([caption], BLACK, (104 if L['kind'] == 'short' else 96) * s, L['colw']))
        ytop = L['top'] - (40 if L['kind'] == 'short' else 60) * s
        if kicker:
            a, dy = appear(t, 0.0)
            chip(d, L['cx'], ytop, kicker, GOLD, font(BOLD, 32 * s), a * A, anchor='m')
        lines = wrap(caption, f, L['colw'])
        for k, ln in enumerate(lines):
            a, dy = appear(t, 0.15 + 0.1 * k)
            d.text((L['cx'], ytop + 60 * s + k * f.size * 1.08 + dy), ln, font=f, fill=fc(WHITE, a * A), anchor='mt',
                   stroke_width=6, stroke_fill=BG)
    # tag away from the host (bull sits bottom-left in Shorts, bottom-right in long videos)
    if L['kind'] == 'short':
        d.text((L['W'] - 40, 1880), 'Illustration', font=font(MED, 24 * s), fill=fc(MUTED, A * 0.8), anchor='rb')
    else:
        d.text((40, L['H'] - 30), 'Illustration', font=font(MED, 24 * s), fill=fc(MUTED, A * 0.8), anchor='lb')
