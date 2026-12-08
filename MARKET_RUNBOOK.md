# Market Open & Market Close Shorts – runbook (for the scheduled tasks)

Two faceless Shorts every NYSE trading day on **Capitol Trades Watch**:
- **Market Open**: task starts 9:47 AM ET, after the first 15 minutes (the opening range). Upload as soon as it's ready (~10:00–10:20 AM).
- **Market Close**: task starts 4:07 PM ET. Upload as soon as it's ready (~4:20–4:40 PM).

## 0. Setup
1. Attach `teerthpatel06-alt/capitol-trades-watch-videos` (push) and clone `--depth 1`. Clone the public repo `https://github.com/Jakeschincariol/day-trader-skill` (read-only) next to it. Its tools are plain Python 3, no installs.
2. Check the NYSE clock with the day-trader-skill tool: `python3 day-trader-skill/trader-alerts/alerts.py clock`. If today is a weekend or NYSE holiday, **stop: post nothing, send no message**. On a 1:00 PM early-close day the close task still runs at 4:07 PM (data is final by then).
3. Read `posted.json`. If today's `market-open` / `market-close` entry already has a youtube_id, stop (never double post).

## Voice & host (added Dec 1, 2026)
- Every video is narrated by an AI voice (Piper TTS, voice "Ryan", free and offline, see `render/voice.py`) and shows **Cap the Bull**, the channel's original cartoon host, lip-synced in the corner (`render/mascot.py`). Both are on by default (`VOICE_ON`, `MASCOT_ON` in `ctw.py`).
- First run on a new machine: `voice.py` pip-installs `piper-tts` and downloads the voice from Piper's GitHub release (~100 MB, cached in `~/.cache/ctw-voice`). If that fails, set `ctw.VOICE_ON = False` and render silent-with-music rather than skip the video, and say so in the owner message.
- `market.py` writes the narration automatically from the spec (`narration()`): hook, index board, range, movers, headlines, watch list, outro. To fix a line, add `"say": {"hook": "...", "movers": "..."}` to spec.json (keys: hook, board, broll, chart, movers, orb, headlines, watch, outro). Check the printed lines read naturally: `python3 -c "import json,market; print(market.narration(json.load(open('spec.json'))))"`.
- Scenes stretch to fit the speech, so a Short runs about 40–60 s. Keep headlines and `why` text short.
- Long videos: give every `Scene(...)` a `say="..."` line (1–3 short sentences, numbers as on screen) and it is narrated the same way.
- Upload: "Altered or synthetic content" stays **No**. The narrator is a cartoon with a synthetic voice, not a realistic person or event.

## Business-growth B-roll clips (owner asked Dec 7, 2026; every video and Short from Dec 8)
- Every video gets at least one original motion clip about business / market growth, drawn in code by `render/broll.py` (`s_broll`): `skyline` (office towers rising), `candles` (a climbing candlestick chart), `coins` (growing coin stacks), `network` (world-trade hubs). No downloaded stock footage, other channels' clips, logos or news video: everything is original, so there is nothing to license and no copyright claim risk.
- Market Shorts: `market.py` adds a ~3 s "WHY IT MOVED" clip right after the index board automatically. Style rotates by date; the caption is the hook's last line; it turns red and bends down when the first index is down. Narrate it with `"say": {"broll": "<the why, one short sentence>"}` and take that sentence out of the movers line so the Short stays 25–40 s. Override with `"broll": {"style": "coins", "caption": "CHIPS RALLY", "up": true}`; `"broll": false` only if the Short would go over 40 s otherwise.
- Congress Shorts and the weekly recap: add `Scene(3.5, s_broll, style=..., caption=..., kicker='BUSINESS', up=..., say=...)` yourself (`from broll import s_broll`): one in a Short, one per part in the long video (vary the style). The caption and say line carry a real fact from the video, never an invented number.
- The clips are illustrations, not data: they show no prices or tickers, and always carry the small "Illustration" tag. Check in the stills that the caption is not cut off.

## 1. Get the data (day-trader-skill + Yahoo)
- `cd capitol-trades-watch-videos/render && python3 market_data.py open|close > /tmp/data.json`: indices (^GSPC, ^IXIC, ^DJI, ^RUT) with intraday sparklines, SPY 5-minute bars with previous close, and Yahoo's day gainers / losers / most active (price ≥ $5, market cap ≥ $2B).
- **Open only:** run the opening-range breakout scan: `python3 day-trader-skill/trader-scanner/scan.py orb --json --show 10` (after 9:50 ET; add `--limit 400` or `--watchlist` of the most-active symbols if a full universe scan would take too long). Use the top 1–3 hits with real prices.
- **Headlines:** `python3 day-trader-skill/trader-news/news.py --tickers <top movers> --hours 18 --no-sec --json` to learn WHY the biggest movers moved. For the overall market, also WebSearch "stock market today" for today's date and use a reputable source (AP, Reuters, CNBC, Yahoo Finance) for the 1–3 macro drivers.
- **Watch items:** WebSearch today's/tomorrow's economic calendar and big earnings (e.g. "economic calendar this week", "earnings this week"). Only items with a confirmed date and time.
- **If Yahoo is unreachable** (expected: the owner can't allow extra domains): build the data from same-day reporting.
  - Use WebSearch with `mode: "extended"` (standard search and WebFetch return stale cached pages; on Dec 1, 2026 StockAnalysis.com still showed Nov 27 prices). Queries: "stock market today <Weekday> <Month> <day>, <year>", "S&P 500 Nasdaq Dow open <date>" (open) / "How major US stock indexes fared <date>" (close), and "stocks making the biggest moves <date>".
  - Index levels and % changes: prefer Reuters ("…opened higher/lower…" at the open; AP "How major US stock indexes fared" at the close), cross-checked with one more outlet (CNBC, Yahoo Finance, MarketWatch). Use only items dated today. Board rows: "S&P 500", "Nasdaq", "Dow" (add "Russell 2000" only if reported), empty `spark`.
  - Leave out `spy` and `range` unless real open/high/low/last numbers for SPY are reported today.
  - Movers: only stocks with a % move AND a reason reported today by CNBC/Reuters/Yahoo/MarketWatch (no penny stocks, no premarket-only lists). Fewer than 2 → leave `movers` out and put the stories in `headlines` instead.
  - `time_label`: "At the open · Source: Reuters" or "Closing levels · Source: AP".
  - No opening-range breakout scene without real 5-minute data.
  - Description sources line names the outlets used.
  - The NYSE clock check (`alerts.py clock`) works offline; still run it.
- **Never stop silently because data was stale.** If you truly can't verify today's numbers, still send the owner a one-line message saying the Short was skipped and why.

## 2. Write spec.json and render
Spec format is documented at the top of `render/market.py`. Rules:
- `hook`: 2–3 short lines, ≤ 16 characters each, the real story of the day ("NASDAQ JUMPS 1.2%", "STOCKS SLIDE ON JOBS DATA"). Put the key word(s) in `highlight`.
- `date` like "Tue Dec 1, 2026", `time_label` like "As of 10:02 AM ET · prices delayed" or "Closing prices · Dec 1".
- `movers`: 3–5 rows mixing the biggest gainers and losers; `why` = a 3–7 word reason from a headline ("raised full-year guidance"), never invented.
- Open: `movers_title` "Biggest movers at the open", include `orb` if the scanner found breakouts.
- Close: `movers_title` "Biggest movers today", include `headlines` (2–3 macro/market drivers) and `watch` (2–3 items for tomorrow).
- Preview first: `python3 market.py spec.json x --stills` and LOOK at every still in `preview/`. No overlapping or cut-off text; numbers must match the data.
- Render: `python3 market.py spec.json ../videos/YYYY-MM-DD_market-open.mp4` (or `_market-close`), and the thumbnail: `python3 market.py spec.json ../thumbnails/YYYY-MM-DD_market-open.png --thumb`.

## 3. Facts rules (never break)
- Every number comes from today's data. Index moves are vs. the previous close. Say prices are delayed.
- No predictions, no buy/sell calls, no price targets, no "this stock will…". A breakout is "broke above its 15-minute high", never a signal to buy.
- Description always ends with: "Prices delayed. Education only, not financial advice."

## 4. Publish (Zapier, free plan: 100 tasks/month, 2 per call, so ONLY the upload call)
1. Commit video + thumbnail, add an entry to `posted.json` (`date`, `file`, `title`, `topic: market-open|market-close`), push.
2. `execute_zapier_write_action`: selected_api `YouTubeV4CLIAPI`, action `upload_video`, tool_name `youtube_upload_video`, params:
   - `video`: `https://raw.githubusercontent.com/teerthpatel06-alt/capitol-trades-watch-videos/main/videos/<file>`
   - `thumbnail`: raw URL of the png in `thumbnails/`
   - `title`: e.g. "Stock Market Open Dec 1: Nasdaq +0.8%, NVDA Jumps #Shorts" / "Stock Market Close Dec 1: S&P 500 −0.4% #Shorts" (≤100 chars)
   - `description`: 3–5 bullet lines with the numbers, sources line ("Prices: Yahoo Finance via day-trader-skill. News: <outlets>."), the disclaimer, hashtags `#stockmarket #stocks #daytrading #SP500 #Shorts`
   - `tags`: 8–10 (stock market today, stock market open/close, sp500, nasdaq, dow jones, tickers of the movers…)
   - `privacy_status: "public"`, `made_for_kids: false`, `notify_subscribers: true`, `default_language: "en"`, `default_audio_language: "en"`. No `publish_at`.
3. If the upload fails, retry once after 90 s. Record the returned `id` in `posted.json` immediately and push.
4. **Fridays, close task only:** if `posted.json` has an entry with `date: "queued"` and no youtube_id, also upload the first one (title/description/tags in `UPLOAD_GUIDE.md`), then record it.
5. Send the owner one short message: title + YouTube link, or plainly what failed.
