"""Congress Short, Wed Dec 23, 2026. Run from render/: python3 congress_2026_12_23.py stills|render|thumb"""
import sys
from PIL import Image, ImageDraw, ImageFont
from ctw import *
from broll import s_broll
from mascot import draw_mascot

DATE = '2026-12-23'
DISC = 'Education only · Not financial advice'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'


def emoji(d, ch, cx, cy, size, a=1.0):
    """Paste a colour emoji centred at (cx, cy)."""
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((70, 70), ch, font=f, embedded_color=True, anchor='mm')
    im = im.resize((int(size), int(size)), Image.LANCZOS)
    if a < 1:
        im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    d._image.paste(im, (int(cx - size / 2), int(cy - size / 2)), im)


def s_bigline(d, L, t, dur, A, lines, highlight=(), sub=None, emo=None):
    """One big statement, word by word. Optional small sub line and emoji."""
    s = L['s']
    size = fit(lines, BLACK, 150 * s, L['colw'])
    f = font(BLACK, size)
    lh = size * 1.1
    extra = (110 * s if sub else 0) + (190 * s if emo else 0)
    y = (L['top'] + L['bottom']) / 2 - (lh * len(lines) + extra) / 2
    wi = 0
    for li, line in enumerate(lines):
        words = line.split(' ')
        widths = [f.getlength(w) for w in words]
        sp = f.getlength(' ')
        x = L['cx'] - (sum(widths) + sp * (len(words) - 1)) / 2
        for w, ww in zip(words, widths):
            a, dy = appear(t, 0.05 + wi * 0.07, 0.3)
            col = GOLD if w.strip('$.,!?').upper() in highlight else WHITE
            d.text((x, y + li * lh + dy * 0.6), w, font=f, fill=fc(col, a * A), anchor='la')
            x += ww + sp
            wi += 1
    yy = y + len(lines) * lh + 30 * s
    if sub:
        a, dy = appear(t, 0.3 + wi * 0.07)
        fs = font(SEMI, 48 * s)
        for k, sl in enumerate(wrap(sub, fs, L['colw'])):
            d.text((L['cx'], yy + dy + k * 60 * s), sl, font=fs, fill=fc(MUTED, a * A), anchor='mt')
        yy += 110 * s
    if emo:
        a, dy = appear(t, 0.5 + wi * 0.07)
        emoji(d, emo, L['cx'], yy + 90 * s + dy, 170 * s, a * A)


MOSK = dict(chamber='House', name='Rep. Jared Moskowitz', party='D', state='FL', owner='Self',
            rows=[('SOLD', 'AMZN', 'Amazon (part)', '$100K–$250K', 'Traded Nov 6')],
            foot='Filed Dec 21, 2026.')
KEAN = dict(chamber='House', name='Rep. Tom Kean Jr.', party='R', state='NJ', owner='Advisor-run accounts',
            rows=[('SOLD', 'SYK', 'Stryker (part)', '$1K–$15K', 'Traded Nov 30'),
                  ('BOUGHT', 'AKAM', 'Akamai', '$1K–$15K', 'Traded Nov 25')],
            foot='Filed Dec 17. Filing says advisors trade with no input from him.')


def scenes():
    return [
        Scene(2.0, s_bigline, lines=['CONGRESS', 'JUST SOLD', 'AMAZON'], highlight={'AMAZON'},
              no_brand=True,
              say='A member of Congress just disclosed selling Amazon stock.'),
        Scene(6.0, s_trade, **MOSK,
              say="Democrat Jared Moskowitz sold part of an Amazon stake, "
                  "one hundred to two hundred fifty thousand dollars, on November sixth."),
        Scene(6.0, s_trade, **KEAN,
              say="Republican Tom Kean Junior's advisor-run accounts sold some Stryker and bought Akamai, "
                  "one to fifteen thousand dollars each."),
        Scene(3.0, s_broll, style='candles', caption='BIG TECH IN FOCUS', kicker='BUSINESS', up=False, no_host=True,
              say='The larger of these trades was in Amazon.'),
        Scene(3.0, s_bigline, lines=['FILED 45 DAYS', 'AFTER THE', 'TRADE'], highlight={'45'},
              sub='The Amazon sale. The STOCK Act allows up to 45 days.',
              say='The Amazon sale was filed forty-five days later, right at the legal limit.'),
        Scene(2.5, s_bigline, lines=['WOULD YOU', 'COPY THIS', 'TRADE?'], highlight={'COPY'}, emo='👇',
              say='Would you copy this trade? Tell me in the comments.'),
        Scene(3.0, s_outro, cta='Subscribe · Market open & close every trading day', sub=DISC, hold_end=True,
              say='Subscribe for the market open and close every trading day. Education only, not financial advice.'),
    ]


def thumb(path):
    W, H = 1280, 720
    im = background('long').resize((W, H))
    d = ImageDraw.Draw(im)
    d.text((60, 50), 'CONGRESS', font=font(BLACK, 120), fill=GOLD, anchor='la', stroke_width=7, stroke_fill=(0, 0, 0))
    d.text((60, 190), 'JUST SOLD', font=font(BLACK, 96), fill=WHITE, anchor='la', stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((60, 320), 'AMAZON', font=font(BLACK, 140), fill=WHITE, anchor='la', stroke_width=7, stroke_fill=(0, 0, 0))
    x = 60
    for lab, col in [('AMZN SOLD', RED), ('$100K–$250K', GOLD)]:
        f = font(BLACK, 54)
        w = f.getlength(lab) + 50
        d.rounded_rectangle([x, 500, x + w, 590], radius=20, fill=fc(col, 0.22), outline=col, width=5)
        d.text((x + 25, 545), lab, font=f, fill=WHITE, anchor='lm')
        x += w + 20
    d.text((62, 650), 'STOCK Act filing · Dec 21, 2026', font=font(BOLD, 38), fill=MUTED, anchor='lm')
    draw_mascot(d, 1110, 520, 260, mouth=0.5)
    emoji(d, '👀', 1150, 170, 150)
    im.save(path)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs('preview', exist_ok=True)
    if mode == 'stills':
        for i, sc in enumerate(scenes()):
            still(sc, 'short', sc.dur - 0.5, f'preview/cg_{i:02d}.png')
    elif mode == 'say':
        for sc in scenes():
            print('-', sc.kw.get('say'))
    elif mode == 'thumb':
        thumb(f'../thumbnails/{DATE}_congress.png')
    else:
        tot = render(scenes(), 'short', f'../videos/{DATE}_congress.mp4')
        print('total', round(tot, 1), 's')
