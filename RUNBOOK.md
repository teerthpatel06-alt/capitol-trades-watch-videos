# Daily Short runbook (for the scheduled task)

Goal: publish ONE new YouTube Short on **Capitol Trades Watch** every day around **6:30 PM New York time**, with no work from the owner.

## 0. Setup
- Repo: `teerthpatel06-alt/capitol-trades-watch-videos` (attach with push access, clone `--depth 1`).
- Render code: `render/ctw.py` (drawing + rendering library) and `render/videos.py` (scene lists). Run from `render/`. Needs Python 3, Pillow, numpy, scipy, ffmpeg and the Inter fonts at `/usr/share/fonts/opentype/inter/`; install anything missing.
- `posted.json` lists every video already posted (date, file, title, topic, YouTube id). Read it first and never repeat a topic within 14 days.

## 1. Pick today's topic, in this order
1. **Congress trades.** New Periodic Transaction Reports filed since the last Congress Short. Use WebSearch/WebFetch: House Clerk (disclosures-clerk.house.gov), Senate eFD, then trackers only to find filings. Prefer big amounts, well-known members (Pelosi etc.) and well-known stocks. Need at least 3 notable trades.
2. **Earnings.** A large, well-known company (top-50 market cap or a heavily traded name) that reported in the last 2 days. Use the company's own press release / investor-relations page for every number.
3. **Trading lesson** (evergreen fallback). Rotate through topics not yet used: stop-loss placement, position sizing, opening-range breakout, bull flag, oversold bounce, support & resistance, volume, gap-and-go, risk per day limit, why most day traders lose (with a sourced study), reading an earnings report, what a 10-Q is, STOCK Act explained, how options differ from shares. Charts are labelled "EXAMPLE CHART · NOT A REAL STOCK".

## 2. Make the Short
- 1080×1920, 25–45 s, 30 fps, no voice, original music from `make_music`. Reuse the scene types in `ctw.py` (`s_hook`, `s_trade`, `s_bars`, `s_stat`, `s_bullets`, `s_breakout`, `s_2r`, `s_tentrades`, `s_sizing`, `s_outro`); add a new scene function when a lesson needs one, keeping the same look.
- Structure: hook (3–4 s, the most surprising fact) → 3–5 content scenes (5–7 s each) → outro with "Education only · Not financial advice".
- Before rendering, save stills of every scene with `still()` and LOOK at them: no overlapping text, nothing cut off, nothing in the bottom 450 px except background.
- Render to `videos/YYYY-MM-DD_<slug>.mp4` (must be under 100 MB) and make a 1280×720 thumbnail in `thumbnails/`.

## 3. Facts rules (never break)
- Every number comes from an official source (filing, press release, SEC). Two sources must agree when using a tracker.
- Congress amounts are ranges ("$1K–$15K"), never exact. Say who owned it (self / spouse / joint). Show trade date and filing date.
- Never say or imply a member had inside information, never claim copying them makes money, no buy/sell calls, no price targets.
- If facts can't be verified today, fall back to a trading lesson.

## 4. Publish (through Zapier, free plan: keep Zapier calls to the minimum)
1. Commit the video + thumbnail, update `posted.json`, push to `main`.
2. Upload with the Zapier connector: `execute_zapier_write_action`, selected_api `YouTubeV4CLIAPI`, action `upload_video`, tool_name `youtube_upload_video`, params:
   - `video`: `https://raw.githubusercontent.com/teerthpatel06-alt/capitol-trades-watch-videos/main/videos/<file>`
   - `thumbnail`: the raw URL of the 1280×720 thumbnail in `thumbnails/`
   - `title` (≤100 chars; Shorts end with `#Shorts`), `description` (summary bullets, sources, the not-financial-advice line, 4–6 hashtags), `tags` (8–10)
   - `privacy_status: "public"`, `made_for_kids: false`, `notify_subscribers: true`, `default_language: "en"`, `default_audio_language: "en"`
   - Do NOT set `publish_at` (scheduling needs a YouTube Partner account). The task runs shortly before 6:30 PM ET, so upload as public as soon as the video is ready.
3. Do not call any other Zapier action (no channel lookups, no inspect calls unless the upload errors on a parameter). The free plan has 100 tasks a month and each call costs 2.
4. If the upload fails, retry once after 90 s. Never upload the same video twice: record the returned `id` in `posted.json` right away and push.
5. Tell the owner in one short message: the title, the topic, the YouTube link (`https://www.youtube.com/watch?v=<id>`), or plainly what failed and that the video is ready in the repo.

## Business-growth B-roll (Dec 7, 2026)
Every Short and long video includes original business-growth motion clips from `render/broll.py` (`s_broll`). See MARKET_RUNBOOK.md "Business-growth B-roll clips".
