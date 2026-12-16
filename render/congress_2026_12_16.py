"""Congress Short, Wed Dec 16, 2026. Run from render/: python3 congress_2026_12_16.py stills|render|thumb"""
import sys
from PIL import Image, ImageDraw, ImageFont
from ctw import *
from broll import s_broll
from mascot import draw_mascot

DATE = '2026-12-16'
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


TAYLOR = dict(chamber='House', name='Rep. David Taylor', party='R', state='OH', owner='Self (his trust)',
              rows=[('BOUGHT', 'JPM', 'JPMorgan Chase', '$1K–$15K', 'Traded Dec 9'),
                    ('SOLD', 'T', 'AT&T', '$1K–$15K', 'Traded Dec 9')],
              foot='Filed Dec 10, 2026. Same trades in two accounts.')
AUCH = dict(chamber='House', name='Rep. Jake Auchincloss', party='D', state='MA', owner='Spouse',
            rows=[('SOLD', 'STT', 'State Street (part)', '$50K–$100K', 'Traded Nov 17')],
            foot='Filed Dec 10, 2026.')


def scenes():
    return [
        Scene(2.0, s_bigline, lines=['CONGRESS', 'JUST TRADED', 'JPMORGAN'], highlight={'JPMORGAN'},
              no_brand=True,
              say='Two members of Congress just disclosed trades in JPMorgan, AT&T and State Street.'),
        Scene(6.0, s_trade, **TAYLOR,
              say="Republican David Taylor bought JPMorgan and sold AT&T through his trust, "
                  "one to fifteen thousand dollars each, in two accounts. Traded December ninth."),
        Scene(6.0, s_trade, **AUCH,
              say="Democrat Jake Auchincloss's spouse sold part of a State Street stake, "
                  "fifty to one hundred thousand dollars. Traded November seventeenth."),
        Scene(3.0, s_broll, style='candles', caption='BANK STOCKS IN FOCUS', kicker='BUSINESS', up=True, no_host=True,
              say='Both filings include a big bank stock.'),
        Scene(3.0, s_bigline, lines=['FILED 1 & 23', 'DAYS AFTER', 'THE TRADES'], highlight={'1', '23', '&'},
              sub='The STOCK Act allows up to 45 days.',
              say='Both were filed December tenth: one day and twenty-three days after the trades. The law allows up to forty-five.'),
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
    d.text((60, 320), 'JPMORGAN', font=font(BLACK, 140), fill=WHITE, anchor='la', stroke_width=7, stroke_fill=(0, 0, 0))
    x = 60
    for lab, col in [('JPM BOUGHT', GREEN), ('STT SOLD', RED)]:
        f = font(BLACK, 54)
        w = f.getlength(lab) + 50
        d.rounded_rectangle([x, 500, x + w, 590], radius=20, fill=fc(col, 0.22), outline=col, width=5)
        d.text((x + 25, 545), lab, font=f, fill=WHITE, anchor='lm')
        x += w + 20
    d.text((62, 650), 'STOCK Act filings · Dec 10, 2026', font=font(BOLD, 38), fill=MUTED, anchor='lm')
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
