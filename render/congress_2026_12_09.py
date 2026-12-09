"""Congress Short, Wed Dec 9, 2026. Run from render/: python3 congress_2026_12_09.py stills|render|thumb"""
import sys
from PIL import Image, ImageDraw, ImageFont
from ctw import *
from broll import s_broll
from mascot import draw_mascot

DATE = '2026-12-09'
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


DINGELL = dict(chamber='House', name='Rep. Debbie Dingell', party='D', state='MI', owner='Spouse (trust)',
               rows=[('SOLD', 'KO', 'Coca-Cola', '$15K–$50K', 'Traded Nov 23')],
               foot='Filed Dec 2, 2026.')
HAGEMAN = dict(chamber='House', name='Rep. Harriet Hageman', party='R', state='WY', owner='Spouse',
               rows=[('BOUGHT', 'PEP', 'PepsiCo', '$15K–$50K', 'Traded Nov 9'),
                     ('SOLD', 'CVS', 'CVS Health', '$15K–$50K', 'Traded Nov 9')],
               foot='Filed Dec 3, 2026. Plus smaller PEP and CVS trades the same day.')


def scenes():
    return [
        Scene(2.0, s_bigline, lines=['CONGRESS', 'JUST TRADED', 'COKE & PEPSI'], highlight={'COKE', 'PEPSI', '&'},
              no_brand=True,
              say='Two members of Congress just disclosed trades in Coca-Cola and PepsiCo.'),
        Scene(6.0, s_trade, **DINGELL,
              say="Democrat Debbie Dingell's spouse trust sold Coca-Cola, fifteen to fifty thousand dollars. "
                  "Traded November twenty-third, filed December second."),
        Scene(6.0, s_trade, **HAGEMAN,
              say="Republican Harriet Hageman's spouse bought PepsiCo and sold CVS Health, "
                  "fifteen to fifty thousand dollars each, on November ninth."),
        Scene(3.0, s_broll, style='coins', caption='COKE SOLD · PEPSI BOUGHT', kicker='BUSINESS', up=True, no_host=True,
              say='One sold a soda giant. The other bought its biggest rival.'),
        Scene(3.0, s_bigline, lines=['FILED 9 & 24', 'DAYS AFTER', 'THE TRADES'], highlight={'9', '24', '&'},
              sub='The STOCK Act allows up to 45 days.',
              say='They were filed nine and twenty-four days after the trades. The law allows up to forty-five.'),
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
    d.text((60, 190), 'JUST TRADED', font=font(BLACK, 96), fill=WHITE, anchor='la', stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((60, 320), 'COKE & PEPSI', font=font(BLACK, 128), fill=WHITE, anchor='la', stroke_width=7, stroke_fill=(0, 0, 0))
    x = 60
    for lab, col in [('KO SOLD', RED), ('PEP BOUGHT', GREEN)]:
        f = font(BLACK, 54)
        w = f.getlength(lab) + 50
        d.rounded_rectangle([x, 500, x + w, 590], radius=20, fill=fc(col, 0.22), outline=col, width=5)
        d.text((x + 25, 545), lab, font=f, fill=WHITE, anchor='lm')
        x += w + 20
    d.text((62, 650), 'STOCK Act filings · Dec 2–3, 2026', font=font(BOLD, 38), fill=MUTED, anchor='lm')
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
