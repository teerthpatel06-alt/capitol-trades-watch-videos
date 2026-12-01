import os
import numpy as np
from PIL import Image, ImageDraw
from ctw import *

os.makedirs('out', exist_ok=True)


def bg(W, H, glow=(0.5, 0.0), gm=1.0):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    b = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    g = np.exp(-(((x - W * glow[0]) / (W * 0.6)) ** 2 + ((y - H * glow[1]) / (H * 0.6)) ** 2))
    b += g[..., None] * np.array([55, 38, 8], np.float32) * gm
    g2 = np.exp(-(((x - W) / (W * 0.5)) ** 2 + ((y - H) / (H * 0.6)) ** 2))
    b += g2[..., None] * np.array([8, 22, 60], np.float32)
    grid = ((x % 64) < 2) | ((y % 64) < 2)
    b[grid] += 8
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))


def ss(img, f):  # supersampled draw helper
    big = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    f(d, 2)
    return big.resize(img.size, Image.LANCZOS)


# ---------- profile picture 800x800
def avatar():
    im = bg(800, 800, (0.5, 0.2))
    def f(d, k):
        draw_logo(d, 410 * k, 430 * k, 470 * k, WHITE, GOLD)
    im = ss(im, f)
    im.save('out/channel_profile_picture_800.png')


# ---------- banner 2560x1440 (safe area 1546x423 centred)
def banner():
    W, H = 2560, 1440
    im = bg(W, H, (0.5, 0.5), 0.45)
    # faint candle strip across the full width (visible on TV only)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    p = 0
    for i in range(0, W, 40):
        p += rng.normal(0.3, 2.5)
        cy = H * 0.5 - p * 6
        col = fc(GREEN if rng.random() > 0.45 else RED, 0.18)
        d.rectangle([i + 12, cy - 30, i + 28, cy + 30], fill=col)
    def f(d, k):
        cx, cy = W / 2 * k, H / 2 * k
        draw_logo(d, cx - 600 * k, cy + 10 * k, 250 * k, WHITE, GOLD)
        d.text((cx - 430 * k, cy - 55 * k), 'CAPITOL TRADES WATCH', font=font(BLACK, 86 * k), fill=WHITE, anchor='lm')
        d.text((cx - 428 * k, cy + 45 * k), 'Congress trades  ·  Earnings  ·  Chart setups', font=font(SEMI, 44 * k), fill=GOLD, anchor='lm')
        d.text((cx - 428 * k, cy + 110 * k), 'New videos every week · Education, not financial advice', font=font(MED, 30 * k), fill=MUTED, anchor='lm')
    im = ss(im, f)
    im.save('out/channel_banner_2560x1440.png')
    dd = ImageDraw.Draw(im)
    dd.rectangle([W / 2 - 773, H / 2 - 211, W / 2 + 773, H / 2 + 211], outline=(255, 0, 255), width=4)
    im.save('chk/banner_safe.png')


# ---------- thumbnails 1280x720
def outline_text(d, xy, text, f, fill, anchor='la', sw=6):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))


def thumb_base(glow=(0.25, 0.3)):
    return bg(1280, 720, glow)


def corner_brand(d, k):
    draw_logo(d, 1200 * k, 70 * k, 70 * k, WHITE, GOLD)


def t_congress():
    im = thumb_base()
    def f(d, k):
        outline_text(d, (60 * k, 70 * k), 'CONGRESS', font(BLACK, 150 * k), GOLD, sw=8 * k)
        outline_text(d, (60 * k, 230 * k), 'JUST TRADED', font(BLACK, 118 * k), WHITE, sw=8 * k)
        x = 60 * k
        for tk, up in [('ROK', False), ('SIRI', False), ('NVDA', True), ('LRCX', True)]:
            col = GREEN if up else RED
            ff = font(BLACK, 66 * k)
            lab = tk + (' ▲' if up else ' ▼')
            lab = tk
            w = ff.getlength(lab) + 110 * k
            d.rounded_rectangle([x, 430 * k, x + w, 540 * k], radius=22 * k, fill=fc(col, 0.22), outline=col, width=int(5 * k))
            d.text((x + 30 * k, 485 * k), lab, font=ff, fill=WHITE, anchor='lm')
            ax = x + w - 45 * k
            if up:
                d.polygon([(ax - 18 * k, 500 * k), (ax + 18 * k, 500 * k), (ax, 468 * k)], fill=col)
            else:
                d.polygon([(ax - 18 * k, 470 * k), (ax + 18 * k, 470 * k), (ax, 502 * k)], fill=col)
            x += w + 22 * k
        d.text((62 * k, 610 * k), 'Nov 2026 STOCK Act filings', font=font(BOLD, 44 * k), fill=MUTED, anchor='lm')
        draw_logo(d, 1110 * k, 210 * k, 260 * k, fc(WHITE, 0.9), GOLD)
    ss(im, f).save('out/thumb_short1_congress_trades.png')


def t_nvidia():
    im = thumb_base((0.3, 0.5))
    def f(d, k):
        d.text((60 * k, 60 * k), 'NVIDIA IN 3 MONTHS', font=font(BLACK, 76 * k), fill=WHITE, anchor='la')
        outline_text(d, (50 * k, 150 * k), '$115.8B', font(BLACK, 280 * k), GOLD, sw=10 * k)
        d.rounded_rectangle([60 * k, 520 * k, 560 * k, 640 * k], radius=26 * k, fill=fc(GREEN, 0.22), outline=GREEN, width=int(6 * k))
        d.text((310 * k, 580 * k), '+103% YoY', font=font(BLACK, 76 * k), fill=GREEN, anchor='mm')
        d.text((600 * k, 580 * k), 'Q3 FY27 earnings', font=font(BOLD, 48 * k), fill=MUTED, anchor='lm')
        corner_brand(d, k)
    ss(im, f).save('out/thumb_short2_nvidia_earnings.png')


def t_breakout():
    im = thumb_base((0.8, 0.3))
    def f(d, k):
        o, hi, lo, c, vol = breakout_series()
        x0, x1, top, bot = 640, 1230, 150, 640
        Y = lambda p: (bot - (p - 47.6) / (54.4 - 47.6) * (bot - top)) * k
        cw = (x1 - x0) / len(c)
        for i in range(len(c)):
            x = (x0 + i * cw + cw / 2) * k
            col = GOLD if i >= 30 else (GREEN if c[i] >= o[i] else RED)
            d.line([x, Y(hi[i]), x, Y(lo[i])], fill=col, width=int(3 * k))
            y1, y2 = sorted([Y(o[i]), Y(c[i])])
            d.rectangle([x - cw * 0.33 * k, y1, x + cw * 0.33 * k, max(y2, y1 + 3)], fill=col)
        yy = Y(max(c[10:30]))
        xx = x0 * k
        while xx < x1 * k:
            d.line([xx, yy, xx + 22 * k, yy], fill=GOLD, width=int(6 * k))
            xx += 36 * k
        bx = (x0 + 30 * cw + cw / 2) * k
        d.ellipse([bx - 40 * k, Y(c[30]) - 40 * k, bx + 40 * k, Y(c[30]) + 40 * k], outline=GREEN, width=int(7 * k))
        outline_text(d, (60 * k, 140 * k), 'SPOT THE', font(BLACK, 120 * k), WHITE, sw=8 * k)
        outline_text(d, (60 * k, 280 * k), 'BREAKOUT', font(BLACK, 130 * k), GOLD, sw=8 * k)
        d.text((64 * k, 480 * k), 'The 20-day high rule', font=font(BOLD, 50 * k), fill=MUTED, anchor='la')
        corner_brand(d, k)
    ss(im, f).save('out/thumb_short3_breakout.png')


def t_2r():
    im = thumb_base()
    def f(d, k):
        outline_text(d, (60 * k, 70 * k), 'WRONG 60%', font(BLACK, 140 * k), RED, sw=8 * k)
        outline_text(d, (60 * k, 230 * k), 'STILL AHEAD?', font(BLACK, 116 * k), WHITE, sw=8 * k)
        res = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0]
        cell, gap = 96, 14
        for i, w in enumerate(res):
            r, cidx = divmod(i, 5)
            x = (60 + cidx * (cell + gap)) * k
            y = (420 + r * (cell + gap)) * k
            col = GREEN if w else RED
            d.rounded_rectangle([x, y, x + cell * k, y + cell * k], radius=16 * k, fill=fc(col, 0.25), outline=col, width=int(5 * k))
            d.text((x + cell * k / 2, y + cell * k / 2), '+2R' if w else '−1R', font=font(BLACK, 34 * k), fill=col, anchor='mm')
        d.text((700 * k, 520 * k), '= +2R', font=font(BLACK, 130 * k), fill=GOLD, anchor='lm')
        corner_brand(d, k)
    ss(im, f).save('out/thumb_short4_2r_rule.png')


def t_weekly():
    im = thumb_base((0.2, 0.4))
    def f(d, k):
        d.text((60 * k, 60 * k), 'NVIDIA MADE', font=font(BLACK, 70 * k), fill=WHITE, anchor='la')
        outline_text(d, (50 * k, 130 * k), '$115.8B', font(BLACK, 200 * k), GOLD, sw=10 * k)
        d.rounded_rectangle([60 * k, 380 * k, 1220 * k, 384 * k], radius=2, fill=LINE)
        d.text((60 * k, 420 * k), '+ WHAT CONGRESS', font=font(BLACK, 92 * k), fill=WHITE, anchor='la')
        d.text((60 * k, 525 * k), 'BOUGHT & SOLD', font=font(BLACK, 92 * k), fill=WHITE, anchor='la')
        draw_logo(d, 1080 * k, 220 * k, 280 * k, fc(WHITE, 0.92), GOLD)
        d.rounded_rectangle([900 * k, 560 * k, 1230 * k, 650 * k], radius=22 * k, fill=fc(GOLD, 0.2), outline=GOLD, width=int(5 * k))
        d.text((1065 * k, 605 * k), 'THIS WEEK', font=font(BLACK, 52 * k), fill=GOLD, anchor='mm')
    ss(im, f).save('out/thumb_video1_weekly_recap.png')


if __name__ == '__main__':
    avatar(); banner(); t_congress(); t_nvidia(); t_breakout(); t_2r(); t_weekly()
