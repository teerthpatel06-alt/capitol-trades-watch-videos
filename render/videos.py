import sys
from ctw import *

FOOT_C = 'Public STOCK Act disclosures. Amounts are ranges, not exact.'
DISC = 'Education only · Not financial advice'

HERN = dict(chamber='House', name='Rep. Kevin Hern', party='R', state='OK', owner='Joint',
            rows=[('SOLD', 'ROK', 'Rockwell Automation', '$100K–$250K', 'Traded Nov 16'),
                  ('SOLD', 'ROK', 'Rockwell Automation', '$50K–$100K', 'Traded Nov 17'),
                  ('SOLD', 'CMI', 'Cummins Inc.', '$15K–$50K', 'Traded Nov 16')],
            foot='Filed Nov 24 — 7 to 8 days after the trades.')
HICK = dict(chamber='Senate', name='Sen. John Hickenlooper', party='D', state='CO', owner='Spouse',
            rows=[('SOLD', 'SIRI', 'SiriusXM Holdings', '$100K–$250K', 'Traded Oct 29'),
                  ('SOLD', 'FWONK', 'Liberty Media Series C', '$100K–$250K', 'Traded Nov 9'),
                  ('SOLD', 'SIRI', 'SiriusXM Holdings', '$50K–$100K', 'Traded Nov 4')],
            foot='Filed Nov 29 — 20 to 31 days after the trades.')
PAUL = dict(chamber='Senate', name='Sen. Rand Paul', party='R', state='KY', owner='Self',
            rows=[('BOUGHT', 'NVDA', 'NVIDIA', '$1K–$15K', 'Traded Nov 5'),
                  ('BOUGHT', 'NVDA', 'NVIDIA', '$1K–$15K', 'Traded Nov 7'),
                  ('BOUGHT', 'NVDA', 'NVIDIA', '$1K–$15K', 'Traded Nov 9')],
            foot='Filed Nov 25. Three small buys before Nvidia reported on Nov 17.')
TAYL = dict(chamber='House', name='Rep. David Taylor', party='R', state='OH', owner='Self',
            rows=[('BOUGHT', 'LRCX', 'Lam Research', '$1K–$15K', 'Traded Nov 24'),
                  ('SOLD', 'HD', 'Home Depot', '$1K–$15K', 'Traded Nov 24'),
                  ('SOLD', 'PG', 'Procter & Gamble', '$1K–$15K', 'Traded Nov 24')],
            foot='Filed Nov 29 — just 5 days later.')
REALITY = dict(title='Before you copy anyone', kicker='READ THIS', icon_col=GOLD,
               bullets=['Filed up to 45 days after the trade — this is old news by law.',
                        'Amounts are ranges, never exact dollars.',
                        'A filing is not a signal. Check the chart and your own plan.'])

NV_BARS = dict(title='Nvidia quarterly revenue', badge='+103% YoY',
               bars=[('Q3 FY26', 57.0, False), ('Q2 FY27', 96.2, False), ('Q3 FY27', 115.8, True)],
               foot='Quarter ended Oct 25, 2026. Source: NVIDIA Q3 FY2027 press release, Nov 17, 2026.')
NV_DC = dict(kicker='Data Center revenue', value=107.6, fmt='{:.1f}', prefix='$', suffix='B',
             sub='About 93% of everything Nvidia sold. Up 110% from a year ago.')
NV_EPS = dict(kicker='Adjusted earnings per share', value=2.68, fmt='{:.2f}', prefix='$', col=GREEN,
              sub='Wall Street expected about $2.48. Revenue beat too: $115.8B vs ~$109B.',
              note='GAAP EPS was $2.70.')
NV_GUIDE = dict(kicker='Next quarter forecast', value=130, fmt='{:.0f}', prefix='$', suffix='B',
                sub='Plus or minus 3%. Assumes zero China data center compute sales.',
                note='Q4 includes an extra week.')
NV_CEO = dict(title='The plot twist', kicker='LEADERSHIP', icon_col=RED,
              bullets=['Jensen Huang resigned as CEO on Nov 12, five days before the report.',
                       'CFO Colette Kress delivered the results as interim CEO.',
                       'The board reinstated Huang as CEO on Nov 23.'])

BO_RULES = dict(title='The rules', kicker='BREAKOUT CHECKLIST', icon_col=GREEN,
                bullets=['Find the highest close of the last 20 days.',
                         'Wait for a candle to CLOSE above it. A wick is not enough.',
                         'Bigger-than-usual volume adds confirmation.'])
BO_WARN = dict(title='Most breakouts fail', kicker='THE CATCH', icon_col=RED,
               bullets=['Set your stop before you enter — a close back inside the range is the warning.',
                        'Size the trade so a failed breakout is a small loss, not a disaster.'])


def short_congress():
    return [Scene(3.8, s_hook, lines=['CONGRESS JUST', 'DISCLOSED', 'THESE TRADES'], highlight={'CONGRESS'},
                  sub='STOCK Act filings · Nov 24–29, 2026', kicker='NEW FILINGS'),
            Scene(7.0, s_trade, **HERN), Scene(7.0, s_trade, **HICK), Scene(7.0, s_trade, **PAUL),
            Scene(6.5, s_trade, **TAYL), Scene(6.5, s_bullets, **REALITY),
            Scene(4.0, s_outro, cta='Follow for every new filing', sub=DISC, hold_end=True)]


def short_nvidia():
    return [Scene(3.8, s_hook, lines=['NVIDIA MADE', '$115.8 BILLION', 'IN 3 MONTHS'], highlight={'$115.8', 'BILLION'},
                  sub='Q3 fiscal 2027 earnings in 30 seconds', kicker='EARNINGS'),
            Scene(6.5, s_bars, **NV_BARS), Scene(5.5, s_stat, **NV_DC), Scene(5.5, s_stat, **NV_EPS),
            Scene(5.5, s_stat, **NV_GUIDE), Scene(6.5, s_bullets, **NV_CEO),
            Scene(4.0, s_outro, cta='Follow for earnings in 30 seconds', sub=DISC, hold_end=True)]


def short_breakout():
    return [Scene(3.6, s_hook, lines=['HOW TO SPOT', 'A BREAKOUT'], highlight={'BREAKOUT'},
                  sub='The 20-day high rule, in 30 seconds', kicker='TRADING 101'),
            Scene(9.0, s_breakout), Scene(7.0, s_bullets, **BO_RULES), Scene(6.0, s_bullets, **BO_WARN),
            Scene(4.0, s_outro, cta='Follow for one trading lesson a week', sub=DISC, hold_end=True)]


def short_2r():
    return [Scene(3.8, s_hook, lines=['WRONG 6 TIMES', 'OUT OF 10', 'AND STILL AHEAD?'], highlight={'6', '10', 'AHEAD?'},
                  sub='The 2R rule explained', kicker='TRADING 101'),
            Scene(9.5, s_2r), Scene(8.0, s_tentrades), Scene(7.0, s_sizing),
            Scene(4.0, s_outro, cta='Follow for one trading lesson a week', sub=DISC, hold_end=True)]


def long_weekly():
    return [Scene(5.5, s_hook, lines=["NVIDIA'S $115.8B QUARTER", '+ WHAT CONGRESS DISCLOSED'], highlight={'$115.8B', 'CONGRESS'},
                  sub='Week of Nov 24–30, 2026 · plus a 60-second trading lesson', kicker='THIS WEEK'),
            Scene(3.0, s_section, part='PART 1', title='Nvidia earnings'),
            Scene(7.5, s_bars, **NV_BARS), Scene(6.5, s_stat, **NV_DC), Scene(6.5, s_stat, **NV_EPS),
            Scene(6.5, s_stat, **NV_GUIDE), Scene(8.0, s_bullets, **NV_CEO),
            Scene(3.0, s_section, part='PART 2', title='What Congress disclosed'),
            Scene(8.0, s_trade, **HERN), Scene(8.0, s_trade, **HICK), Scene(8.0, s_trade, **PAUL), Scene(7.5, s_trade, **TAYL),
            Scene(8.5, s_bullets, **REALITY),
            Scene(3.0, s_section, part='PART 3', title='Lesson: the 2R rule'),
            Scene(10.0, s_2r), Scene(9.0, s_tentrades), Scene(8.0, s_sizing),
            Scene(6.0, s_outro, cta='Subscribe for every new filing & earnings report', sub=DISC, hold_end=True)]


VIDEOS = {
    'short1_congress_trades': ('short', short_congress),
    'short2_nvidia_earnings': ('short', short_nvidia),
    'short3_breakout': ('short', short_breakout),
    'short4_2r_rule': ('short', short_2r),
    'video1_weekly_recap': ('long', long_weekly),
}

if __name__ == '__main__':
    mode = sys.argv[1]
    names = sys.argv[2:] or list(VIDEOS)
    os.makedirs('out', exist_ok=True)
    os.makedirs('preview', exist_ok=True)
    for nm in names:
        kind, fn = VIDEOS[nm]
        scenes = fn()
        if mode == 'preview':
            for i, sc in enumerate(scenes):
                still(sc, kind, sc.dur - 0.5 if not sc.kw.get('hold_end') else sc.dur - 0.1, f'preview/{nm}_{i:02d}.png')
        else:
            tot = render(scenes, kind, f'out/{nm}.mp4')
            print(nm, round(tot, 1), 's')
