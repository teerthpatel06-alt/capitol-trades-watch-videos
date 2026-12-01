"""Capitol Trades Watch - shared drawing + rendering library."""
import functools, math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/opentype/inter/'
MONO_B = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'


@functools.lru_cache(None)
def font(name, size):
    path = name if name.startswith('/') else FD + name + '.otf'
    return ImageFont.truetype(path, max(8, int(size)))


BLACK, XB, BOLD, SEMI, MED, REG = ('InterDisplay-Black', 'InterDisplay-ExtraBold', 'Inter-Bold',
                                  'Inter-SemiBold', 'Inter-Medium', 'Inter-Regular')
BG = (8, 13, 25)
PANEL = (17, 26, 45)
PANEL2 = (24, 36, 60)
LINE = (40, 55, 84)
GOLD = (242, 184, 64)
GREEN = (34, 197, 94)
RED = (239, 68, 68)
BLUE = (59, 130, 246)
WHITE = (244, 246, 250)
MUTED = (148, 163, 184)
FPS = 30


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def fc(c, a, bg=BG):
    a = clamp(a)
    return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if f.getlength(test) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(text_lines, name, size, maxw):
    while size > 20 and max(font(name, size).getlength(l) for l in text_lines) > maxw:
        size -= 2
    return size


# ---------------------------------------------------------------- layouts
def layout(kind):
    if kind == 'short':
        return dict(kind='short', W=1080, H=1920, cx=540, top=290, bottom=1470, x0=80, colw=920, s=1.1)
    return dict(kind='long', W=1920, H=1080, cx=960, top=140, bottom=985, x0=200, colw=1520, s=0.95)


@functools.lru_cache(None)
def background(kind):
    L = layout(kind)
    W, H = L['W'], L['H']
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    # gold glow top, blue glow bottom
    g1 = np.exp(-(((x - W * 0.5) / (W * 0.7)) ** 2 + ((y + H * 0.05) / (H * 0.35)) ** 2))
    g2 = np.exp(-(((x - W * 0.9) / (W * 0.6)) ** 2 + ((y - H * 1.05) / (H * 0.4)) ** 2))
    base += g1[..., None] * np.array([40, 28, 6], np.float32)
    base += g2[..., None] * np.array([6, 18, 48], np.float32)
    step = 60
    grid = ((x % step) < 1.5) | ((y % step) < 1.5)
    base[grid] += 7
    vig = ((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2
    base *= (1 - 0.55 * vig)[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- logo
def draw_logo(d, cx, cy, s, col=WHITE, accent=GOLD, line=True):
    """Capitol dome with a rising chart line. s = overall size in px."""
    def R(x0, y0, x1, y1, c):
        d.rectangle([cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s], fill=c)
    R(-0.48, 0.30, 0.48, 0.38, col)            # base step
    R(-0.42, 0.25, 0.42, 0.30, col)
    for i in range(6):                            # columns
        xx = -0.36 + i * 0.144
        R(xx - 0.03, 0.04, xx + 0.03, 0.25, col)
    R(-0.45, -0.02, 0.45, 0.04, col)              # entablature
    d.polygon([(cx - 0.45 * s, cy - 0.02 * s), (cx + 0.45 * s, cy - 0.02 * s), (cx, cy - 0.10 * s)], fill=col)
    R(-0.20, -0.20, 0.20, -0.06, col)             # drum
    d.pieslice([cx - 0.22 * s, cy - 0.44 * s, cx + 0.22 * s, cy + 0.0 * s], 180, 360, fill=col)
    R(-0.025, -0.52, 0.025, -0.40, col)           # spire
    d.ellipse([cx - 0.045 * s, cy - 0.60 * s, cx + 0.045 * s, cy - 0.51 * s], fill=col)
    if line:
        pts = [(-0.62, 0.30), (-0.30, 0.02), (-0.08, 0.16), (0.22, -0.22), (0.52, -0.44)]
        P = [(cx + a * s, cy + b * s) for a, b in pts]
        w = max(3, int(0.075 * s))
        d.line(P, fill=BG, width=w + max(4, int(0.06 * s)), joint='curve')
        d.line(P, fill=accent, width=w, joint='curve')
        ax, ay = P[-1]
        h = 0.17 * s
        d.polygon([(ax + 0.06 * s, ay - 0.06 * s), (ax - h + 0.06 * s, ay - 0.02 * s), (ax + 0.02 * s, ay + h - 0.06 * s)], fill=accent)


def brand_bar(d, L, a=1.0):
    s = L['s']
    if L['kind'] == 'short':
        y = 150
        draw_logo(d, L['x0'] + 34, y, 62, fc(WHITE, a), fc(GOLD, a))
        d.text((L['x0'] + 86, y), 'CAPITOL TRADES WATCH', font=font(XB, 34), fill=fc(WHITE, a), anchor='lm')
    else:
        y = 70
        draw_logo(d, 90, y, 54, fc(WHITE, a), fc(GOLD, a))
        d.text((135, y), 'CAPITOL TRADES WATCH', font=font(XB, 30), fill=fc(WHITE, a), anchor='lm')


def chip(d, x, y, text, col, f, a=1.0, bg=BG, fill_alpha=0.18, anchor='l'):
    tw = f.getlength(text)
    ph, pw = f.size * 0.45, f.size * 0.7
    if anchor == 'm':
        x = x - (tw + 2 * pw) / 2
    box = [x, y - f.size / 2 - ph, x + tw + 2 * pw, y + f.size / 2 + ph]
    d.rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=fc(fc(col, fill_alpha, bg), a, bg), outline=fc(col, a, bg), width=2)
    d.text((x + pw, y), text, font=f, fill=fc(col, a, bg), anchor='lm')
    return box[2]


# ---------------------------------------------------------------- scene base
class Scene:
    def __init__(self, dur, fn, **kw):
        self.dur, self.fn, self.kw = dur, fn, kw


def appear(t, t0, dur=0.45):
    a = ease((t - t0) / dur)
    return a, (1 - a) * 46


def out_alpha(t, dur, fade=0.3):
    return 1 - ease((t - (dur - fade)) / fade)


VOICE_ON = True     # narrate scenes that have say="..." (Piper "Ryan", see voice.py)
MASCOT_ON = True    # draw Cap the Bull, lip-synced to the narration
VOICE_LEAD = 0.25   # seconds of silence before each scene's line
_MOUTH = None       # per-frame mouth openness for the current render


def narrate(scenes, workdir):
    """Synthesize each scene's `say` line, stretch scene durations to fit, return (voice samples @44.1k, mouth per frame)."""
    import voice
    sr = 44100
    clips = []
    for i, sc in enumerate(scenes):
        line = sc.kw.get('say')
        if not line:
            clips.append(None)
            continue
        p = os.path.join(workdir, f'v{i:02d}.wav')
        vd = voice.synth(line, p)
        sc.dur = max(sc.dur, VOICE_LEAD + vd + 0.45)
        with wave.open(p) as w:
            vr = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        a = np.interp(np.arange(int(len(a) * sr / vr)) * vr / sr, np.arange(len(a)), a)
        clips.append(a)
    total = sum(sc.dur for sc in scenes)
    out = np.zeros(int(total * sr) + sr)
    st = 0.0
    for sc, a in zip(scenes, clips):
        if a is not None:
            i0 = int((st + VOICE_LEAD) * sr)
            out[i0:i0 + len(a)] += a
        st += sc.dur
    pk = np.max(np.abs(out)) or 1
    out = out / pk * 0.92
    nf = int(round(total * FPS)) + FPS
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(out[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(out) else 0 for k in range(nf)])
    m = np.clip(rms / (np.percentile(rms[rms > 0.01], 85) if np.any(rms > 0.01) else 1), 0, 1)
    m = np.where(m < 0.12, 0, m)
    mouth = np.convolve(m, [0.25, 0.5, 0.25], 'same')
    return out, mouth


def render(scenes, kind, outpath, music=True, workdir=None):
    global _MOUTH
    L = layout(kind)
    W, H = L['W'], L['H']
    workdir = workdir or os.path.splitext(outpath)[0] + '_parts'
    os.makedirs(workdir, exist_ok=True)
    vox = None
    if VOICE_ON and any(sc.kw.get('say') for sc in scenes):
        vox, _MOUTH = narrate(scenes, workdir)
    total = sum(s.dur for s in scenes)
    parts, gstart = [], 0.0
    for i, sc in enumerate(scenes):
        part = os.path.join(workdir, f'{i:02d}.mp4')
        tmp = os.path.join(workdir, f'{i:02d}.tmp.mp4')
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                              '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18',
                              '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
        n = int(round(sc.dur * FPS))
        for k in range(n):
            t = k / FPS
            img = frame(sc, L, t, gstart + t, total)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError('ffmpeg failed on scene %d' % i)
        os.replace(tmp, part)
        parts.append(part)
        gstart += n / FPS
    _MOUTH = None
    lst = os.path.join(workdir, 'list.txt')
    with open(lst, 'w') as fh:
        fh.writelines(f"file '{os.path.abspath(x)}'\n" for x in parts)
    silent = os.path.join(workdir, 'silent.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent], check=True)
    if music or vox is not None:
        wav = os.path.join(workdir, 'music.wav')
        make_music(wav, total)
        if vox is not None:
            with wave.open(wav) as w:
                mus = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2)[:, 0] / 32768
            mix = np.zeros(max(len(mus), int(total * 44100) + 1))
            mix[:len(mus)] += mus * (0.32 if music else 0)
            v = vox[:len(mix)]
            mix[:len(v)] += v
            mix = np.clip(mix, -0.98, 0.98)
            pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
            with wave.open(wav, 'wb') as w:
                w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(pcm.tobytes())
        tmp = outpath[:-4] + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, outpath)
    else:
        os.replace(silent, outpath)
    return total


def draw_host(d, L, gt):
    """Cap the Bull in the corner; mouth follows the narration."""
    from mascot import draw_mascot, blink_at
    k = int(round(gt * FPS))
    m = float(_MOUTH[k]) if _MOUTH is not None and k < len(_MOUTH) else (0.45 if _MOUTH is None and gt < 0 else 0.0)
    bob = math.sin(gt * 2.1) * 3
    if L['kind'] == 'short':
        draw_mascot(d, 200, 1590 + bob, 210, mouth=m, blink=blink_at(gt), tilt=math.sin(gt * 0.9))
    else:
        draw_mascot(d, 1815, 950 + bob, 125, mouth=m, blink=blink_at(gt), tilt=math.sin(gt * 0.9))


def frame(sc, L, t, gt, total):
    img = background(L['kind']).copy()
    d = ImageDraw.Draw(img)
    a = out_alpha(t, sc.dur) if not sc.kw.get('hold_end') else 1.0
    if not sc.kw.get('no_brand'):
        brand_bar(d, L)
    sc.fn(d, L, t, sc.dur, a, **{k: v for k, v in sc.kw.items() if k not in ('hold_end', 'no_brand', 'say', 'no_host')})
    if MASCOT_ON and not sc.kw.get('no_host'):
        draw_host(d, L, gt)
    # progress bar
    W = L['W']
    if L['kind'] == 'short':
        d.rectangle([0, 0, W, 8], fill=LINE)
        d.rectangle([0, 0, W * gt / total, 8], fill=GOLD)
    else:
        d.rectangle([0, L['H'] - 6, W, L['H']], fill=LINE)
        d.rectangle([0, L['H'] - 6, W * gt / total, L['H']], fill=GOLD)
    return img


def still(scene, kind, t, path):
    L = layout(kind)
    frame(scene, L, t, t, max(scene.dur, 1)).save(path)


# ---------------------------------------------------------------- scene functions
def s_hook(d, L, t, dur, A, lines, sub, highlight=(), kicker=None):
    s = L['s'] * (1.0 if L['kind'] == 'short' else 1.15)
    size = fit(lines, BLACK, 132 * s, L['colw'])
    f = font(BLACK, size)
    lh = size * 1.08
    blockh = lh * len(lines) + 140 * s
    y = (L['top'] + L['bottom']) / 2 - blockh / 2
    if kicker:
        a, dy = appear(t, 0.0)
        chip(d, L['cx'], y - 70 * s, kicker, GOLD, font(BOLD, 34 * s), a * A, anchor='m')
    wi = 0
    for li, line in enumerate(lines):
        words = line.split(' ')
        widths = [f.getlength(w) for w in words]
        sp = f.getlength(' ')
        x = L['cx'] - (sum(widths) + sp * (len(words) - 1)) / 2
        for w, ww in zip(words, widths):
            a, dy = appear(t, 0.1 + wi * 0.09, 0.35)
            col = GOLD if w.strip('$.,!?').upper() in highlight or w in highlight else WHITE
            d.text((x, y + li * lh + dy * 0.6), w, font=f, fill=fc(col, a * A), anchor='la')
            x += ww + sp
            wi += 1
    a, dy = appear(t, 0.25 + wi * 0.09)
    fs = font(SEMI, 46 * s)
    for k, sl in enumerate(wrap(sub, fs, L['colw'])):
        d.text((L['cx'], y + len(lines) * lh + 50 * s + dy + k * 58 * s), sl, font=fs, fill=fc(MUTED, a * A), anchor='mt')


def s_section(d, L, t, dur, A, part, title):
    s = L['s'] * 1.15
    a, dy = appear(t, 0)
    chip(d, L['cx'], L['H'] / 2 - 90 * s, part, GOLD, font(BOLD, 36 * s), a * A, anchor='m')
    a2, dy2 = appear(t, 0.15)
    size = fit([title], BLACK, 110 * s, L['colw'])
    d.text((L['cx'], L['H'] / 2 + 20 * s + dy2), title, font=font(BLACK, size), fill=fc(WHITE, a2 * A), anchor='mm')


def s_trade(d, L, t, dur, A, chamber, name, party, state, owner, rows, foot):
    s = L['s']
    short = L['kind'] == 'short'
    x0, colw = L['x0'], L['colw']
    rh = (205 if short else 150) * s
    gap = 22 * s
    tot = (270 if short else 255) * s + len(rows) * (rh + gap) + 80 * s
    y = max(L['top'], (L['top'] + L['bottom']) / 2 - tot / 2)
    a, dy = appear(t, 0)
    pcol = RED if party == 'R' else BLUE
    xe = chip(d, x0, y + dy, chamber.upper(), GOLD, font(BOLD, 30 * s), a * A)
    chip(d, xe + 16, y + dy, f'{party}-{state}', pcol, font(BOLD, 30 * s), a * A)
    a, dy = appear(t, 0.12)
    nf = font(BLACK, fit([name], BLACK, 92 * s, colw))
    d.text((x0, y + 60 * s + dy), name, font=nf, fill=fc(WHITE, a * A), anchor='la')
    d.text((x0, y + 175 * s + dy), f'Owner: {owner}', font=font(SEMI, 38 * s), fill=fc(MUTED, a * A), anchor='la')
    ry = y + (270 if short else 255) * s
    for i, (act, tick, comp, amt, date) in enumerate(rows):
        a, dy = appear(t, 0.45 + i * 0.35)
        aa = a * A
        top = ry + i * (rh + gap) + dy
        box = [x0, top, x0 + colw, top + rh]
        d.rounded_rectangle(box, radius=22 * s, fill=fc(PANEL, aa), outline=fc(LINE, aa), width=2)
        acol = GREEN if act.startswith('B') else RED
        d.rounded_rectangle([x0, top, x0 + 12 * s, top + rh], radius=6, fill=fc(acol, aa))
        bf = font(BOLD, 30 * s)
        chip(d, x0 + 40 * s, top + 48 * s, act, acol, bf, aa, bg=PANEL, fill_alpha=0.2)
        ty = top + (100 if short else 78) * s
        tf = font(MONO_B, 62 * s)
        d.text((x0 + 40 * s, ty), tick, font=tf, fill=fc(WHITE, aa, PANEL), anchor='lt')
        cf = font(MED, 30 * s)
        cx = x0 + 40 * s + tf.getlength(tick) + 22 * s
        maxc = colw - (cx - x0) - 250 * s
        comp_l = comp if cf.getlength(comp) <= maxc else comp[:16] + '…'
        d.text((cx, ty + 32 * s), comp_l, font=cf, fill=fc(MUTED, aa, PANEL), anchor='lm')
        d.text((x0 + colw - 30 * s, top + 48 * s), amt, font=font(XB, 44 * s), fill=fc(GOLD, aa, PANEL), anchor='rm')
        d.text((x0 + colw - 30 * s, ty), date, font=font(SEMI, 28 * s), fill=fc(MUTED, aa, PANEL), anchor='rt')
        if not short:
            pass
    a, dy = appear(t, 0.6 + len(rows) * 0.35)
    fy = ry + len(rows) * (rh + gap) + 24 * s
    ff = font(SEMI, 34 * s)
    for k, fl in enumerate(wrap(foot, ff, colw)):
        d.text((x0, fy + k * 46 * s + dy), fl, font=ff, fill=fc(WHITE, a * A * 0.85), anchor='la')


def s_bars(d, L, t, dur, A, title, bars, foot, unit='$', suffix='B', badge=None):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    tf = font(BLACK, fit(wrap(title, font(BLACK, 72 * s), colw), BLACK, 72 * s, colw))
    tl = wrap(title, tf, colw)
    for k, l in enumerate(tl):
        d.text((x0, L['top'] + dy + k * tf.size * 1.1), l, font=tf, fill=fc(WHITE, a * A), anchor='la')
    ctop = L['top'] + len(tl) * tf.size * 1.1 + 120 * s
    cbot = L['bottom'] - 170 * s
    vmax = max(b[1] for b in bars)
    n = len(bars)
    slot = colw / n
    bw = slot * 0.58
    d.line([x0, cbot, x0 + colw, cbot], fill=fc(LINE, A), width=3)
    for i, (lab, v, hl) in enumerate(bars):
        g = ease((t - 0.4 - i * 0.35) / 1.1)
        h = (cbot - ctop - 70 * s) * v / vmax * g
        bx = x0 + slot * i + (slot - bw) / 2
        col = GOLD if hl else (70, 90, 125)
        if h > 1:
            d.rounded_rectangle([bx, cbot - h, bx + bw, cbot], radius=min(14 * s, h / 2), fill=fc(col, A))
        val = v * g
        d.text((bx + bw / 2, cbot - h - 16 * s), f'{unit}{val:.1f}{suffix}', font=font(XB, 50 * s),
               fill=fc(GOLD if hl else WHITE, A * clamp(g * 3)), anchor='mb')
        for k, ll in enumerate(lab.split('\n')):
            d.text((bx + bw / 2, cbot + 22 * s + k * 40 * s), ll, font=font(SEMI if k else BOLD, 32 * s),
                   fill=fc(WHITE if k == 0 else MUTED, A), anchor='mt')
    if badge:
        a, dy = appear(t, 1.9)
        chip(d, x0 + colw, ctop - 30 * s, badge, GREEN, font(XB, 44 * s), a * A, anchor='l') if False else None
        bf = font(XB, 46 * s)
        tw = bf.getlength(badge)
        chip(d, x0 + colw - tw - 64 * s, ctop - 40 * s + dy, badge, GREEN, bf, a * A)
    a, dy = appear(t, 2.2)
    ff = font(MED, 32 * s)
    for k, fl in enumerate(wrap(foot, ff, colw)):
        d.text((x0, cbot + 120 * s + k * 42 * s), fl, font=ff, fill=fc(MUTED, a * A), anchor='la')


def s_stat(d, L, t, dur, A, kicker, value, fmt, sub, col=GOLD, prefix='', suffix='', note=None):
    s = L['s'] * (1.0 if L['kind'] == 'short' else 1.1)
    cy = (L['top'] + L['bottom']) / 2 - 80 * s
    a, dy = appear(t, 0)
    kf = font(BOLD, 40 * s)
    for k, kl in enumerate(wrap(kicker.upper(), kf, L['colw'])):
        d.text((L['cx'], cy - 230 * s + dy + k * 52 * s), kl, font=kf, fill=fc(MUTED, a * A), anchor='mm')
    g = ease((t - 0.25) / 1.2)
    txt = prefix + (fmt.format(value * g) if isinstance(value, (int, float)) else value) + suffix
    vf = font(BLACK, fit([prefix + (fmt.format(value) if isinstance(value, (int, float)) else value) + suffix], BLACK, 210 * s, L['colw']))
    d.text((L['cx'], cy), txt, font=vf, fill=fc(col, A * clamp(g * 4)), anchor='mm')
    a, dy = appear(t, 0.9)
    sf = font(SEMI, 48 * s)
    for k, sl in enumerate(wrap(sub, sf, L['colw'])):
        d.text((L['cx'], cy + 160 * s + dy + k * 62 * s), sl, font=sf, fill=fc(WHITE, a * A), anchor='mm')
    if note:
        a, dy = appear(t, 1.4)
        nf = font(MED, 32 * s)
        base = cy + 160 * s + len(wrap(sub, sf, L['colw'])) * 62 * s + 50 * s
        for k, nl in enumerate(wrap(note, nf, L['colw'])):
            d.text((L['cx'], base + k * 44 * s + dy), nl, font=nf, fill=fc(MUTED, a * A), anchor='mm')


def s_bullets(d, L, t, dur, A, title, bullets, icon_col=GOLD, kicker=None, step=0.5):
    s = L['s'] * (1.0 if L['kind'] == 'short' else 1.05)
    x0, colw = L['x0'], L['colw']
    bf = font(SEMI, 46 * s)
    tf = font(BLACK, 80 * s)
    tot = (80 * s if kicker else 0) + len(wrap(title, tf, colw)) * 90 * s + 60 * s
    tot += sum(len(wrap(b, bf, colw - 90 * s)) * 60 * s + 74 * s for b in bullets)
    y = max(L['top'], (L['top'] + L['bottom']) / 2 - tot / 2)
    if kicker:
        a, dy = appear(t, 0)
        chip(d, x0, y + dy, kicker, icon_col, font(BOLD, 32 * s), a * A)
        y += 80 * s
    a, dy = appear(t, 0.05)
    tf = font(BLACK, 80 * s)
    for k, tl in enumerate(wrap(title, tf, colw)):
        d.text((x0, y + dy + k * 90 * s), tl, font=tf, fill=fc(WHITE, a * A), anchor='la')
    y += len(wrap(title, tf, colw)) * 90 * s + 60 * s
    bf = font(SEMI, 46 * s)
    for i, b in enumerate(bullets):
        a, dy = appear(t, 0.5 + i * step)
        lines = wrap(b, bf, colw - 90 * s)
        boxh = len(lines) * 60 * s + 50 * s
        d.rounded_rectangle([x0, y + dy, x0 + colw, y + dy + boxh], radius=20 * s, fill=fc(PANEL, a * A), outline=fc(LINE, a * A), width=2)
        d.ellipse([x0 + 30 * s, y + dy + 34 * s, x0 + 56 * s, y + dy + 60 * s], fill=fc(icon_col, a * A, PANEL))
        for k, l in enumerate(lines):
            d.text((x0 + 80 * s, y + dy + 25 * s + k * 60 * s), l, font=bf, fill=fc(WHITE, a * A, PANEL), anchor='la')
        y += boxh + 24 * s


def s_outro(d, L, t, dur, A, cta, sub):
    s = L['s'] * (1.0 if L['kind'] == 'short' else 1.1)
    cy = (L['top'] + L['bottom']) / 2 - 140 * s
    a, dy = appear(t, 0, 0.6)
    draw_logo(d, L['cx'], cy - 60 * s + dy, 300 * s, fc(WHITE, a * A), fc(GOLD, a * A))
    a2, dy2 = appear(t, 0.25)
    d.text((L['cx'], cy + 190 * s + dy2), 'CAPITOL TRADES WATCH', font=font(BLACK, 70 * s), fill=fc(WHITE, a2 * A), anchor='mm')
    a3, dy3 = appear(t, 0.5)
    cf = font(XB, 56 * s)
    for k, cl in enumerate(wrap(cta, cf, L['colw'])):
        d.text((L['cx'], cy + 300 * s + dy3 + k * 68 * s), cl, font=cf, fill=fc(GOLD, a3 * A), anchor='mm')
    a4, dy4 = appear(t, 0.8)
    d.text((L['cx'], cy + 430 * s + dy4), sub, font=font(MED, 32 * s), fill=fc(MUTED, a4 * A), anchor='mm')


# ---------------------------------------------------------------- education charts
def breakout_series():
    rng = np.random.default_rng(11)
    closes, p = [], 49.6
    for i in range(30):
        p += rng.normal(0, 0.45) + (49.6 - p) * 0.35
        p = min(max(p, 48.3), 50.9)
        closes.append(p)
    closes[18] = 50.95
    closes += [52.4, 53.1, 53.7]
    o = [closes[0] - 0.2] + closes[:-1]
    hi = [max(a, b) + abs(rng.normal(0, 0.25)) for a, b in zip(o, closes)]
    lo = [min(a, b) - abs(rng.normal(0, 0.25)) for a, b in zip(o, closes)]
    o[25], closes[25] = 50.1, 50.5          # fake-out: wick pokes above, close stays inside
    hi[25], lo[25] = 51.9, 49.9
    o[30] = closes[29]
    hi[30], lo[30] = 52.6, closes[29] - 0.2
    vol = [rng.uniform(0.3, 0.55) for _ in closes]
    vol[30], vol[31], vol[32] = 1.0, 0.75, 0.6
    return o, hi, lo, closes, vol


def s_breakout(d, L, t, dur, A):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    o, hi, lo, c, vol = breakout_series()
    n = len(c)
    top = L['top'] + 230 * s
    bot = L['bottom'] - 230 * s
    vtop = bot + 90 * s
    vbot = bot + 210 * s
    pmin, pmax = 47.6, 54.4
    Y = lambda p: bot - (p - pmin) / (pmax - pmin) * (bot - top)
    cw = colw / n
    a, dy = appear(t, 0)
    d.text((x0, L['top'] + dy), 'The 20-day breakout', font=font(BLACK, 78 * s), fill=fc(WHITE, a * A), anchor='la')
    chip(d, x0, L['top'] + 120 * s + dy, 'EXAMPLE CHART · NOT A REAL STOCK', MUTED, font(BOLD, 24 * s), a * A)
    shown = int(clamp((t - 0.3) / 3.2) * n)
    hi20 = max(c[10:30])
    for i in range(shown):
        x = x0 + i * cw + cw / 2
        up = c[i] >= o[i]
        col = GREEN if up else RED
        if i >= 30:
            col = GOLD
        d.line([x, Y(hi[i]), x, Y(lo[i])], fill=fc(col, A), width=max(2, int(3 * s)))
        y1, y2 = sorted([Y(o[i]), Y(c[i])])
        d.rectangle([x - cw * 0.32, y1, x + cw * 0.32, max(y2, y1 + 3)], fill=fc(col, A))
        vh = (vbot - vtop) * vol[i]
        d.rectangle([x - cw * 0.32, vbot - vh, x + cw * 0.32, vbot], fill=fc(col, A * 0.6))
    d.text((x0, vtop - 60 * s), 'Volume', font=font(MED, 24 * s), fill=fc(MUTED, A), anchor='lt')
    # 20-day high line
    g = ease((t - 3.7) / 0.8)
    if g > 0:
        xa = x0 + 10 * cw
        xb = xa + (colw - 10 * cw) * g
        yy = Y(hi20)
        xx = xa
        while xx < xb:
            d.line([xx, yy, min(xx + 18 * s, xb), yy], fill=fc(GOLD, A), width=max(3, int(4 * s)))
            xx += 30 * s
        lf = font(BOLD, 30 * s)
        lab = f'20-day closing high  ${hi20:.2f}'
        d.rounded_rectangle([x0, yy + 16 * s, x0 + lf.getlength(lab) + 30 * s, yy + 66 * s], radius=12 * s, fill=fc(BG, A * g))
        d.text((x0 + 15 * s, yy + 41 * s), lab, font=lf, fill=fc(GOLD, A * g), anchor='lm')
    # fake-out note
    a2, dy2 = appear(t, 5.0)
    if a2 > 0:
        fx = x0 + 25 * cw + cw / 2
        d.ellipse([fx - 26 * s, Y(hi[25]) - 26 * s, fx + 26 * s, Y(hi[25]) + 26 * s], outline=fc(RED, a2 * A), width=4)
        d.text((fx, Y(hi[25]) - 44 * s), 'wick only = no', font=font(BOLD, 28 * s), fill=fc(RED, a2 * A), anchor='mb')
    a3, dy3 = appear(t, 6.0)
    if a3 > 0:
        bx = x0 + 30 * cw + cw / 2
        d.ellipse([bx - 30 * s, Y(c[30]) - 30 * s, bx + 30 * s, Y(c[30]) + 30 * s], outline=fc(GREEN, a3 * A), width=5)
        d.text((bx - 40 * s, Y(c[30]) - 70 * s), 'CLOSE above = signal', font=font(XB, 34 * s), fill=fc(GREEN, a3 * A), anchor='rb')
        d.text((x0 + colw, vtop - 60 * s), 'volume spike confirms', font=font(BOLD, 26 * s), fill=fc(GOLD, a3 * A), anchor='rt')


def s_2r(d, L, t, dur, A):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    d.text((x0, L['top'] + dy), 'Plan the exit first', font=font(BLACK, 78 * s), fill=fc(WHITE, a * A), anchor='la')
    chip(d, x0, L['top'] + 120 * s + dy, 'EXAMPLE TRADE · NOT A RECOMMENDATION', MUTED, font(BOLD, 24 * s), a * A)
    top = L['top'] + 230 * s
    bot = L['bottom'] - 120 * s
    pmin, pmax = 46.5, 55.5
    Y = lambda p: bot - (p - pmin) / (pmax - pmin) * (bot - top)
    xL, xR = x0, x0 + colw
    levels = [(54, 'TARGET  $54.00', '+$4 = 2R', GREEN, 0.4), (50, 'ENTRY  $50.00', '', WHITE, 0.9), (48, 'STOP  $48.00', '−$2 = 1R', RED, 1.4)]
    ga = ease((t - 1.9) / 0.6)
    if ga > 0:
        d.rectangle([xL, Y(54), xR, Y(50)], fill=fc(fc(GREEN, 0.12), ga * A))
        d.rectangle([xL, Y(50), xR, Y(48)], fill=fc(fc(RED, 0.14), ga * A))
    for p, lab, rlab, col, t0 in levels:
        a, dy = appear(t, t0)
        d.line([xL, Y(p), xL + colw * a, Y(p)], fill=fc(col, A), width=max(3, int(5 * s)))
        d.text((xL + 10 * s, Y(p) - 12 * s), lab, font=font(XB, 36 * s), fill=fc(col, a * A), anchor='lb')
        if rlab:
            d.text((xR - 10 * s, Y(p) + (14 if p > 50 else -12) * s), rlab, font=font(XB, 40 * s), fill=fc(col, a * A),
                   anchor='rt' if p > 50 else 'rb')
    # price path
    g = clamp((t - 2.6) / 4.0)
    if g > 0:
        rng = np.random.default_rng(3)
        N = 80
        path = [50.0]
        for i in range(1, N):
            target = 50 + 4 * (i / (N - 1)) ** 1.3
            path.append(target + rng.normal(0, 0.35) * (1 - i / N))
        path[-1] = 54
        path = [min(max(p, 48.4), 54) for p in path]
        m = max(2, int(g * N))
        pts = [(xL + colw * 0.05 + colw * 0.9 * i / (N - 1), Y(path[i])) for i in range(m)]
        d.line(pts, fill=fc(GOLD, A), width=max(3, int(5 * s)), joint='curve')
        ex, ey = pts[-1]
        d.ellipse([ex - 10 * s, ey - 10 * s, ex + 10 * s, ey + 10 * s], fill=fc(GOLD, A))
    a, dy = appear(t, 7.0)
    d.text((L['cx'], bot + 50 * s + dy), 'Risk $2 to make $4. Reward:risk = 2:1', font=font(XB, 40 * s), fill=fc(WHITE, a * A), anchor='mt')


def s_tentrades(d, L, t, dur, A):
    s = L['s']
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    tf = font(BLACK, 76 * s)
    for k, l in enumerate(wrap('10 trades. Only 4 winners.', tf, colw)):
        d.text((x0, L['top'] + dy + k * 86 * s), l, font=tf, fill=fc(WHITE, a * A), anchor='la')
    res = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0]
    cols = 5
    gap = 22 * s
    long = L['kind'] == 'long'
    gw = colw * 0.55 if long else colw
    cell = (gw - gap * (cols - 1)) / cols
    gy = L['top'] + (200 if long else 230) * s
    for i, w in enumerate(res):
        a, dy = appear(t, 0.6 + i * 0.28, 0.3)
        r, cidx = divmod(i, cols)
        x = x0 + cidx * (cell + gap)
        y = gy + r * (cell + gap) + dy * 0.5
        col = GREEN if w else RED
        d.rounded_rectangle([x, y, x + cell, y + cell], radius=18 * s, fill=fc(fc(col, 0.2), a * A), outline=fc(col, a * A), width=3)
        d.text((x + cell / 2, y + cell / 2), '+2R' if w else '−1R', font=font(BLACK, 50 * s), fill=fc(col, a * A), anchor='mm')
    yy = gy + 2 * (cell + gap) + 50 * s
    if long:
        x0, colw, yy = x0 + gw + 90 * s, colw - gw - 90 * s, gy
    a, dy = appear(t, 3.8)
    d.text((x0, yy + dy), '4 wins × 2R  =  +8R', font=font(XB, 52 * s), fill=fc(GREEN, a * A), anchor='la')
    a, dy = appear(t, 4.4)
    d.text((x0, yy + 80 * s + dy), '6 losses × 1R  =  −6R', font=font(XB, 52 * s), fill=fc(RED, a * A), anchor='la')
    a, dy = appear(t, 5.2)
    d.line([x0, yy + 165 * s, x0 + colw, yy + 165 * s], fill=fc(LINE, a * A), width=3)
    d.text((x0, yy + 190 * s + dy), 'Net  +2R', font=font(BLACK, 92 * s), fill=fc(GOLD, a * A), anchor='la')
    a, dy = appear(t, 5.9)
    nf = font(MED, 32 * s)
    for k, l in enumerate(wrap('Before fees and slippage. Small edges disappear fast if you move your stop.', nf, colw)):
        d.text((x0, yy + 320 * s + dy + k * 44 * s), l, font=nf, fill=fc(MUTED, a * A), anchor='la')


def s_sizing(d, L, t, dur, A):
    s = L['s'] * (1.0 if L['kind'] == 'short' else 1.05)
    x0, colw = L['x0'], L['colw']
    a, dy = appear(t, 0)
    tf = font(BLACK, 76 * s)
    tl = wrap('How many shares?', tf, colw)
    for k, l in enumerate(tl):
        d.text((x0, L['top'] + dy + k * 86 * s), l, font=tf, fill=fc(WHITE, a * A), anchor='la')
    y = L['top'] + 200 * s
    rows = [('Max loss per trade', '$50', WHITE), ('Risk per share ($50 − $48)', '$2', RED), ('Shares = $50 ÷ $2', '25', GOLD)]
    for i, (lab, val, col) in enumerate(rows):
        a, dy = appear(t, 0.5 + i * 0.8)
        h = 150 * s
        d.rounded_rectangle([x0, y + dy, x0 + colw, y + dy + h], radius=22 * s, fill=fc(PANEL, a * A), outline=fc(col if i == 2 else LINE, a * A), width=3 if i == 2 else 2)
        d.text((x0 + 36 * s, y + dy + h / 2), lab, font=font(SEMI, 40 * s), fill=fc(MUTED if i < 2 else WHITE, a * A, PANEL), anchor='lm')
        d.text((x0 + colw - 36 * s, y + dy + h / 2), val, font=font(BLACK, 76 * s), fill=fc(col, a * A, PANEL), anchor='rm')
        y += h + 26 * s
    a, dy = appear(t, 3.2)
    bf = font(SEMI, 42 * s)
    for k, l in enumerate(wrap('If the stop hits, you lose $50 — the amount you chose before you clicked buy.', bf, colw)):
        d.text((x0, y + 40 * s + dy + k * 56 * s), l, font=bf, fill=fc(WHITE, a * A), anchor='la')


# ---------------------------------------------------------------- music
def make_music(path, dur, bpm=92, seed=1):
    sr = 44100
    N = int(sr * (dur + 0.1))
    tt = np.arange(N) / sr
    out = np.zeros(N)
    beat = 60 / bpm
    bar = beat * 4
    def hz(m): return 440 * 2 ** ((m - 69) / 12)
    prog = [(57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (48, [55, 60, 64, 67]), (55, [55, 59, 62, 67])]
    seg = bar * 2
    for k in range(int(dur / seg) + 1):
        root, notes = prog[k % 4]
        st = k * seg
        i0, i1 = int(st * sr), min(N, int((st + seg + 0.6) * sr))
        if i0 >= N:
            break
        lt = tt[i0:i1] - st
        env = np.minimum(1, lt / 0.9) * np.exp(-np.maximum(0, lt - seg) / 0.25)
        pad = np.zeros_like(lt)
        for m in notes:
            for det in (-0.12, 0.0, 0.11):
                f = hz(m + det)
                pad += np.sin(2 * np.pi * f * lt) + 0.25 * np.sin(4 * np.pi * f * lt)
        out[i0:i1] += pad * env * 0.035
        # bass on each beat
        for b in range(8):
            bs = st + b * beat
            j0, j1 = int(bs * sr), min(N, int((bs + beat) * sr))
            if j0 >= N:
                break
            bt = tt[j0:j1] - bs
            out[j0:j1] += np.sin(2 * np.pi * hz(root - 12) * bt) * np.exp(-bt / 0.35) * 0.16
    # drums
    rng = np.random.default_rng(seed)
    nb = int(dur / beat) + 1
    for b in range(nb):
        bs = b * beat
        j0 = int(bs * sr)
        if j0 >= N:
            break
        if b % 2 == 0:  # kick
            j1 = min(N, j0 + int(0.3 * sr))
            kt = tt[j0:j1] - bs
            out[j0:j1] += np.sin(2 * np.pi * (50 + 90 * np.exp(-kt / 0.03)) * kt) * np.exp(-kt / 0.12) * 0.35
        for half in (0, 0.5):  # hats
            h0 = int((bs + half * beat) * sr)
            h1 = min(N, h0 + int(0.05 * sr))
            if h0 >= N:
                continue
            ht = tt[h0:h1] - (bs + half * beat)
            noise = rng.normal(0, 1, h1 - h0)
            noise = np.diff(np.concatenate([[0], noise]))
            out[h0:h1] += noise * np.exp(-ht / 0.012) * (0.05 if half else 0.035)
    # smooth low-pass on whole mix
    a = 0.35
    y = np.zeros_like(out)
    acc = 0.0
    from scipy.signal import lfilter  # noqa
    y = lfilter([a], [1, a - 1], out)
    fade_in = np.minimum(1, tt / 0.8)
    fade_out = np.minimum(1, np.maximum(0, (dur - tt) / 2.0))
    y *= fade_in * fade_out
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.5
    st = np.stack([y, y], 1)
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
