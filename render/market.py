"""Market open / market close Shorts for Capitol Trades Watch.

Usage:
  python3 market.py spec.json out.mp4            # render the Short
  python3 market.py spec.json out.mp4 --stills   # only save a still of every scene to preview/
  python3 market.py spec.json thumb.png --thumb  # 1280x720 thumbnail

spec.json (all numbers come from the day-trader-skill tools / Yahoo bars):
{
  "kind": "open" | "close",
  "date": "Tue Dec 1, 2026",
  "time_label": "10:00 AM ET",            # when the data was cut
  "hook": ["STOCKS OPEN", "HIGHER"],      # 2-3 short lines, words in "highlight" go gold
  "highlight": ["HIGHER"],
  "sub": "Opening bell recap · Dec 1",    # shown only with "clean_hook": false (default true: hook text alone)
  "indices": [{"name": "S&P 500", "sym": "SPY", "last": 684.12, "chg_pct": 0.42, "spark": [..closes..]}],
  "spy": {"sym": "SPY", "bars": [[o,h,l,c,v], ...5-min bars from 9:30], "or_bars": 3, "prev_close": 681.2},
  "range": {"sym": "SPY", "prev_close": 681.2, "open": 682.0, "low": 679.9, "high": 685.4, "last": 684.1},  # use INSTEAD of "spy" when no 5-min bars
  "movers_title": "Biggest movers at the open",
  "movers": [{"sym": "NVDA", "name": "NVIDIA", "chg_pct": 3.1, "price": 181.2, "why": "earnings beat"}],  # optional "chg_txt": "−16%" shows a rounded move
  "orb": [{"sym": "AMD", "price": 151.2, "level": 150.4, "note": "broke 15-min high"}],   # optional
  "headlines": [{"tag": "MACRO", "text": "ISM manufacturing 49.1 vs 48.6 expected"}],     # optional
  "watch": ["Fed's Powell speaks 1 PM", "CRM earnings after the bell"],                  # optional
  "sources": "Prices: Yahoo Finance (15-min delayed). News: Yahoo Finance, SEC EDGAR.",
  "broll": {"style": "skyline|candles|coins|network", "caption": "CHIPS RALLY", "up": true},  # optional; default: style rotates by date,
           # caption = last hook line, up = first index's sign; narrate it with "say": {"broll": "..."} (the WHY); false = off
}
"""
import json, sys, os
from ctw import *
from broll import s_broll, style_for


def pct(v):
    return f"{'+' if v >= 0 else '−'}{abs(v):.2f}%"


def money(v):
    return f'${v:,.2f}'


def s_board(d, L, t, dur, A, title, indices, time_label):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    d.text((x0, L['top'] + dy), title, font=font(BLACK, 76 * s), fill=fc(WHITE, a * A), anchor='la')
    d.text((x0, L['top'] + 100 * s + dy), time_label, font=font(SEMI, 34 * s), fill=fc(MUTED, a * A), anchor='la')
    y = L['top'] + 190 * s
    rh, gap = 190 * s, 22 * s
    for i, ix in enumerate(indices):
        a, dy = appear(t, 0.35 + i * 0.3)
        aa = a * A
        top = y + i * (rh + gap) + dy
        col = GREEN if ix['chg_pct'] >= 0 else RED
        d.rounded_rectangle([x0, top, x0 + colw, top + rh], radius=22 * s, fill=fc(PANEL, aa), outline=fc(LINE, aa), width=2)
        d.rounded_rectangle([x0, top, x0 + 12 * s, top + rh], radius=6, fill=fc(col, aa))
        if ix.get('last') is None:   # % change only (no verified closing level)
            d.text((x0 + 40 * s, top + rh / 2), ix['name'], font=font(BOLD, 50 * s), fill=fc(WHITE, aa, PANEL), anchor='lm')
        else:
            d.text((x0 + 40 * s, top + 52 * s), ix['name'], font=font(BOLD, 44 * s), fill=fc(WHITE, aa, PANEL), anchor='lm')
            d.text((x0 + 40 * s, top + 120 * s), f"{ix['last']:,.2f}", font=font(MONO_B, 46 * s), fill=fc(MUTED, aa, PANEL), anchor='lm')
        d.text((x0 + colw - 36 * s, top + rh / 2), ix.get('chg_txt') or pct(ix['chg_pct']), font=font(BLACK, 66 * s), fill=fc(col, aa, PANEL), anchor='rm')
        sp = ix.get('spark') or []
        if len(sp) > 2:
            g = ease((t - 0.6 - i * 0.3) / 1.0)
            sx0, sx1 = x0 + colw * 0.42, x0 + colw * 0.66
            sy0, sy1 = top + 40 * s, top + rh - 40 * s
            lo, hi = min(sp), max(sp)
            rng = (hi - lo) or 1
            n = max(2, int(len(sp) * g))
            pts = [(sx0 + (sx1 - sx0) * k / (len(sp) - 1), sy1 - (v - lo) / rng * (sy1 - sy0)) for k, v in enumerate(sp[:n])]
            d.line(pts, fill=fc(col, aa, PANEL), width=max(3, int(4 * s)), joint='curve')


def s_spy(d, L, t, dur, A, spy, title, show_close):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    bars = spy['bars']
    orn = spy.get('or_bars', 3)
    a, dy = appear(t, 0)
    d.text((x0, L['top'] + dy), title, font=font(BLACK, 72 * s), fill=fc(WHITE, a * A), anchor='la')
    d.text((x0, L['top'] + 95 * s + dy), f"{spy['sym']} · 5-minute candles", font=font(SEMI, 32 * s), fill=fc(MUTED, a * A), anchor='la')
    top, bot = L['top'] + 200 * s, L['bottom'] - 150 * s
    lo = min(b[2] for b in bars)
    hi = max(b[1] for b in bars)
    pc = spy.get('prev_close')
    if pc:
        lo, hi = min(lo, pc), max(hi, pc)
    pad = (hi - lo) * 0.12 or 1
    lo, hi = lo - pad, hi + pad
    Y = lambda p: bot - (p - lo) / (hi - lo) * (bot - top)
    n = len(bars)
    slots = max(n, 26 if L['kind'] == 'short' else 40)
    cw = colw / slots
    orh = max(b[1] for b in bars[:orn])
    orl = min(b[2] for b in bars[:orn])
    g = ease((t - 0.5) / 0.6)
    if g > 0:
        d.rectangle([x0, Y(orh), x0 + colw, Y(orl)], fill=fc(fc(GOLD, 0.10), g * A))
        d.line([x0, Y(orh), x0 + colw, Y(orh)], fill=fc(GOLD, g * A), width=3)
        d.line([x0, Y(orl), x0 + colw, Y(orl)], fill=fc(GOLD, g * A), width=3)
    if pc:
        yy, xx = Y(pc), x0
        while xx < x0 + colw:
            d.line([xx, yy, min(xx + 14 * s, x0 + colw), yy], fill=fc(MUTED, A * 0.8), width=2)
            xx += 26 * s
        pf = font(MED, 26 * s)
        bb = d.textbbox((x0 + colw, yy + 8 * s), f'prev close {pc:,.2f}', font=pf, anchor='rt')
        d.rectangle([bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4], fill=fc(BG, A))
        d.text((x0 + colw, yy + 8 * s), f'prev close {pc:,.2f}', font=pf, fill=fc(MUTED, A), anchor='rt')
    shown = int(clamp((t - 0.9) / 2.6) * n)
    for i in range(shown):
        o, h, l, c, v = bars[i][:5]
        x = x0 + i * cw + cw / 2
        col = GREEN if c >= o else RED
        d.line([x, Y(h), x, Y(l)], fill=fc(col, A), width=max(2, int(cw * 0.12)))
        y1, y2 = sorted([Y(o), Y(c)])
        d.rectangle([x - cw * 0.34, y1, x + cw * 0.34, max(y2, y1 + 3)], fill=fc(col, A))
    if g > 0:
            lf = font(BOLD, 28 * s)
            for txt, yy, anc in [(f'15-min high {orh:,.2f}', Y(orh) - 10 * s, 'lb'), (f'15-min low {orl:,.2f}', Y(orl) + 10 * s, 'lt')]:
                bb = d.textbbox((x0 + 8 * s, yy), txt, font=lf, anchor=anc)
                d.rectangle([bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4], fill=fc(BG, g * A))
                d.text((x0 + 8 * s, yy), txt, font=lf, fill=fc(GOLD, g * A), anchor=anc)
    if shown == n and n:
        a2, dy2 = appear(t, 3.6)
        last = bars[-1][3]
        state = 'ABOVE the opening range' if last > orh else 'BELOW the opening range' if last < orl else 'INSIDE the opening range'
        col = GREEN if last > orh else RED if last < orl else GOLD
        if show_close and pc:
            chg = (last - pc) / pc * 100
            msg = f'Closed {last:,.2f} ({pct(chg)})'
        else:
            msg = f'Now {last:,.2f}: {state}'
        d.text((L['cx'], bot + 60 * s + dy2), msg, font=font(XB, 44 * s), fill=fc(col, a2 * A), anchor='mt')


def s_range(d, L, t, dur, A, rng, title, show_close):
    """Day range bar for SPY when no intraday bars are available: prev close, open, low, high, last."""
    s = L['s']
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    d.text((x0, L['top'] + dy), title, font=font(BLACK, 72 * s), fill=fc(WHITE, a * A), anchor='la')
    d.text((x0, L['top'] + 95 * s + dy), f"{rng['sym']} · today's range", font=font(SEMI, 32 * s), fill=fc(MUTED, a * A), anchor='la')
    lo, hi, op, last, pc = rng['low'], rng['high'], rng['open'], rng['last'], rng['prev_close']
    a0, a1 = min(lo, pc), max(hi, pc)
    pad = (a1 - a0) * 0.15 or 1
    a0, a1 = a0 - pad, a1 + pad
    X = lambda p: x0 + (p - a0) / (a1 - a0) * colw
    cy = (L['top'] + L['bottom']) / 2
    g = ease((t - 0.4) / 0.8)
    d.rounded_rectangle([x0, cy - 10 * s, x0 + colw, cy + 10 * s], radius=10 * s, fill=fc(LINE, A))
    col = GREEN if last >= pc else RED
    if g > 0:
        xa, xb = X(lo), X(lo) + (X(hi) - X(lo)) * g
        d.rounded_rectangle([xa, cy - 22 * s, max(xb, xa + 4), cy + 22 * s], radius=14 * s, fill=fc(fc(col, 0.55), A))
    marks = [(pc, 'prev close', MUTED, -1, 0.9), (op, 'open', WHITE, 1, 1.3), (last, 'close' if show_close else 'now', col, -1, 1.8)]
    for i, (p, lab, c, side, t0) in enumerate(marks):
        a2, dy2 = appear(t, t0)
        if a2 <= 0:
            continue
        x = X(p)
        y1 = cy - 34 * s if side < 0 else cy + 34 * s
        y2 = cy - (110 + 70 * (i == 2)) * s if side < 0 else cy + 110 * s
        d.line([x, y1, x, y2], fill=fc(c, a2 * A), width=max(3, int(4 * s)))
        d.text((x, y2 + (-8 if side < 0 else 8) * s), f'{lab} {p:,.2f}', font=font(XB, 34 * s), fill=fc(c, a2 * A),
               anchor='mb' if side < 0 else 'mt')
    a3, dy3 = appear(t, 2.4)
    d.text((L['cx'], cy + 230 * s + dy3), f'Range {lo:,.2f} – {hi:,.2f}', font=font(SEMI, 38 * s), fill=fc(MUTED, a3 * A), anchor='mt')
    chg = (last - pc) / pc * 100
    d.text((L['cx'], cy + 290 * s + dy3), f"{'Closed' if show_close else 'Now'} {last:,.2f} ({pct(chg)})", font=font(XB, 46 * s),
           fill=fc(col, a3 * A), anchor='mt')


def s_movers(d, L, t, dur, A, title, movers):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    tf = font(BLACK, 72 * s)
    tl = wrap(title, tf, colw)
    for k, l in enumerate(tl):
        d.text((x0, L['top'] + dy + k * 82 * s), l, font=tf, fill=fc(WHITE, a * A), anchor='la')
    y = L['top'] + len(tl) * 82 * s + 50 * s
    rh, gap = (150 if L['kind'] == 'short' else 118) * s, 18 * s
    for i, m in enumerate(movers[:5]):
        a, dy = appear(t, 0.4 + i * 0.28)
        aa = a * A
        top = y + i * (rh + gap) + dy
        col = GREEN if m['chg_pct'] >= 0 else RED
        d.rounded_rectangle([x0, top, x0 + colw, top + rh], radius=20 * s, fill=fc(PANEL, aa), outline=fc(LINE, aa), width=2)
        d.rounded_rectangle([x0, top, x0 + 12 * s, top + rh], radius=6, fill=fc(col, aa))
        tf2 = font(MONO_B, 54 * s)
        d.text((x0 + 36 * s, top + rh * 0.38), m['sym'], font=tf2, fill=fc(WHITE, aa, PANEL), anchor='lm')
        sub = m.get('why') or m.get('name', '')
        sf = font(MED, 28 * s)
        maxw = colw - 330 * s
        if sf.getlength(sub) > maxw:
            while sf.getlength(sub + '…') > maxw and len(sub) > 4:
                sub = sub[:-1]
            sub += '…'
        d.text((x0 + 36 * s, top + rh * 0.74), sub, font=sf, fill=fc(MUTED, aa, PANEL), anchor='lm')
        d.text((x0 + colw - 30 * s, top + rh * 0.38), (m.get('chg_txt') or pct(m['chg_pct'])), font=font(BLACK, 52 * s), fill=fc(col, aa, PANEL), anchor='rm')
        if m.get('price') is not None:
            d.text((x0 + colw - 30 * s, top + rh * 0.74), money(m['price']), font=font(SEMI, 30 * s), fill=fc(MUTED, aa, PANEL), anchor='rm')


def s_list(d, L, t, dur, A, title, kicker, items, col=GOLD):
    s_bullets(d, L, t, dur, A, title=title, bullets=items, icon_col=col, kicker=kicker, step=0.45)


def sp_pct(v):
    return f"{'up' if v >= 0 else 'down'} {abs(v):.2f} percent".replace('.00 percent', ' percent')


def narration(spec):
    """Spoken lines per scene, built from the same numbers shown on screen.
    spec["say"] = {"hook": "...", "board": "...", ...} overrides any line; "" mutes one."""
    k = spec['kind']
    day = spec['date'].split(',')[0]
    ix = spec['indices']
    lines = {}
    lines['hook'] = f"{', '.join(h.capitalize() if i == 0 else h.lower() for i, h in enumerate(spec['hook']))}. Here's your market {'open' if k == 'open' else 'close'} for {day}."
    parts = [f"the {i['name']} {'is' if k == 'open' else 'closed'} {sp_pct(i['chg_pct'])}" if i.get('last') is None else
             f"the {i['name']} is {sp_pct(i['chg_pct'])} at {i['last']:,.0f}" if k == 'open' else
             f"the {i['name']} closed {sp_pct(i['chg_pct'])} at {i['last']:,.0f}" for i in ix[:3]]
    lines['board'] = (parts[0][0].upper() + parts[0][1:] + (', ' + ', '.join(parts[1:-1]) if len(parts) > 2 else '')
                      + (f", and {parts[-1]}." if len(parts) > 1 else '.'))
    r = spec.get('range')
    if r:
        lines['chart'] = (f"The S and P 500 has traded between {r['low']:,.0f} and {r['high']:,.0f} so far." if k == 'open' else
                          f"The S and P 500 traded between {r['low']:,.0f} and {r['high']:,.0f}, and closed at {r['last']:,.0f}.")
    elif spec.get('spy'):
        last = spec['spy']['bars'][-1][3]
        lines['chart'] = f"Here's the S and P 500 in five-minute candles. It's at {last:,.0f} {'right now' if k == 'open' else 'at the close'}."
    if spec.get('movers'):
        ms = [f"{m.get('name') or m['sym']} {sp_pct(m['chg_pct'])}" + (f", {m['why']}" if m.get('why') else '') for m in spec['movers'][:3]]
        lines['movers'] = 'Biggest movers. ' + '. '.join(ms) + '.'
    if spec.get('orb'):
        lines['orb'] = 'Breaking above their fifteen-minute highs: ' + ', '.join(o['sym'] for o in spec['orb'][:3]) + '.'
    if spec.get('headlines'):
        lines['headlines'] = 'What moved the market. ' + '. '.join(h['text'].rstrip('.') for h in spec['headlines'][:2]) + '.'
    if spec.get('watch'):
        lines['watch'] = ('Watch next: ' if k == 'open' else 'Tomorrow, watch for ') + ', and '.join(w[0].lower() + w[1:] if w[:2].istitle() and not w.split()[0].isupper() and k == 'close' and i else w for i, w in enumerate(spec['watch'][:2])) + '.'
    lines['outro'] = ('Subscribe for the closing recap at four twenty Eastern.' if k == 'open' else
                      'Subscribe for the opening recap at ten A M Eastern.') + ' Education only, not financial advice.'
    lines.update(spec.get('say', {}))
    return lines


def s_hook_now(d, L, t, dur, A, **kw):
    s_hook(d, L, t + 3, dur, A, **kw)   # fully drawn from frame 1, so the first frame already shows the hook


def scenes_for(spec, kind_layout):
    k = spec['kind']
    V = narration(spec)
    clean = spec.get('clean_hook', True)   # first frame: the hook alone as huge text (no chip, sub line or brand bar)
    sc = [Scene(3.6, s_hook_now if clean else s_hook, lines=spec['hook'], highlight=set(spec.get('highlight', [])), sub='' if clean else spec['sub'],
                say=V.get('hook'), no_brand=clean, kicker=None if clean else ('MARKET OPEN' if k == 'open' else 'MARKET CLOSE'))]
    sc.append(Scene(6.5, s_board, title='At the opening bell' if k == 'open' else 'How stocks closed',
                    indices=spec['indices'], time_label=spec['time_label'], say=V.get('board')))
    b = spec.get('broll', {})
    if b is not False:   # business-growth B-roll cutaway (owner asked Dec 7, 2026); "broll": false turns it off
        up = b.get('up', spec['indices'][0]['chg_pct'] >= 0)
        sc.append(Scene(3.2, s_broll, style=b.get('style') or style_for(spec['date'] + k), caption=b.get('caption', spec['hook'][-1]),
                        kicker=b.get('kicker', 'WHY IT MOVED'), up=up, say=V.get('broll')))
    if spec.get('spy'):
        sc.append(Scene(7.0, s_spy, spy=spec['spy'], title='The S&P 500 so far' if k == 'open' else "Today's S&P 500 path",
                        show_close=(k == 'close'), say=V.get('chart')))
    elif spec.get('range'):
        sc.append(Scene(6.0, s_range, rng=spec['range'], title='The S&P 500 so far' if k == 'open' else "Today's S&P 500 range",
                        show_close=(k == 'close'), say=V.get('chart')))
    if spec.get('movers'):
        sc.append(Scene(6.5, s_movers, title=spec.get('movers_title', 'Biggest movers'), movers=spec['movers'], say=V.get('movers')))
    if spec.get('orb'):
        items = [f"{o['sym']} {money(o['price'])}: {o.get('note', 'above its 15-min high')}" for o in spec['orb'][:3]]
        sc.append(Scene(6.0, s_list, title='Opening-range breakouts', kicker='SCANNER', items=items, col=GREEN, say=V.get('orb')))
    if spec.get('headlines'):
        items = [f"{h['tag']}: {h['text']}" for h in spec['headlines'][:3]]
        sc.append(Scene(6.5, s_list, title='What moved the market', kicker='NEWS', items=items, col=BLUE, say=V.get('headlines')))
    if spec.get('watch'):
        sc.append(Scene(5.5, s_list, title='Watch next' if k == 'open' else 'Watch tomorrow', kicker='ON DECK',
                        items=spec['watch'][:3], col=GOLD, say=V.get('watch')))
    sc.append(Scene(3.8, s_outro, cta='Subscribe · Close recap at 4:20 PM ET' if k == 'open' else 'Subscribe · Open recap at 10 AM ET', sub='Prices delayed · Education only · Not financial advice',
                    hold_end=True, say=V.get('outro')))
    return sc


def thumb(spec, path):
    from PIL import Image, ImageDraw
    import numpy as np
    W, H = 1280, 720
    im = background('long').resize((W, H))
    d = ImageDraw.Draw(im)
    sp = spec['indices'][0]
    col = GREEN if sp['chg_pct'] >= 0 else RED
    head = 'MARKET OPEN' if spec['kind'] == 'open' else 'MARKET CLOSE'
    d.text((60, 60), head, font=font(BLACK, 92), fill=GOLD, anchor='la', stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((60, 175), spec['date'], font=font(BOLD, 48), fill=MUTED, anchor='la')
    big = spec.get('thumb_big') or {}   # optional {"text": "MONGODB −16%", "up": false}: lead with the day's biggest number
    if big:
        col = GREEN if big.get('up') else RED
    d.text((60, 260), big.get('text') or f"{sp['name']} {pct(sp['chg_pct'])}", font=font(BLACK, 120), fill=col, anchor='la', stroke_width=7, stroke_fill=(0, 0, 0))
    if spec.get('movers'):
        x = 60
        for m in spec['movers'][:3]:
            c = GREEN if m['chg_pct'] >= 0 else RED
            lab = f"{m['sym']} {m.get('chg_txt') or pct(m['chg_pct'])}"
            f = font(BLACK, 50)
            w = f.getlength(lab) + 50
            d.rounded_rectangle([x, 470, x + w, 560], radius=20, fill=fc(c, 0.22), outline=c, width=5)
            d.text((x + 25, 515), lab, font=f, fill=WHITE, anchor='lm')
            x += w + 20
    draw_logo(d, 1170, 90, 120, WHITE, GOLD)
    im.save(path)


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    if '--thumb' in sys.argv:
        thumb(spec, out)
    elif '--stills' in sys.argv:
        os.makedirs('preview', exist_ok=True)
        for i, sc in enumerate(scenes_for(spec, 'short')):
            still(sc, 'short', sc.dur - 0.4 if not sc.kw.get('hold_end') else sc.dur - 0.1, f'preview/{spec["kind"]}_{i:02d}.png')
    else:
        tot = render(scenes_for(spec, 'short'), 'short', out)
        print(out, round(tot, 1), 's')
