# FactsFromPedro – daily Short pipeline

One run = one YouTube Short (English, vertical 1080x1920, 20–45 s), published through Metricool.
Two runs per day (two scheduled tasks): **slot A** goes live late morning / midday (10:00–14:00), **slot B** in the evening (18:30–21:00).
Read `STRATEGY.md` and `log.json` first. Update both at the end of the run and push.

## Usage economy (owner's request 2026-12-16: save Claude usage)
- Stats (§1) are read by the **slot A run only**. Slot B skips §1 entirely and just reads log.json.
- Fact check: stop searching once two reliable sources agree; no more than ~4 searches per video.
- Read only the parts of `tools/animation-studio` references you need for this video (SKILL.md first, then one
  or two reference files at most); reuse helper code from the previous videos' approach in log.json notes.
- Review: one contact sheet (`render.js sheet` with `--draft`), one round of fixes, then the full render once.
  Re-render the full video only if something is actually broken.
- Keep the final report to the owner short (5 lines max).

## 0. Setup (fresh workspace)
- Clone this repo if it is not already in the workspace (attach `hollowdevteam-bot/pedro-videos` with push access if needed).
- `bash tools/setup.sh` (installs kokoro-onnx, soundfile, cairocffi; downloads the voice model to /tmp/kokoro).
- Metricool brand: `blogId` / `brandId` = **8925747**, timezone **Europe/Brussels**, YouTube channel FactsFromPedro.

## 1. Read the stats and update the log (every run)
- `getAnalyticsDataByMetrics` brandId 8925747, last 30 days, metrics:
  YTVP02 (date), YTVP17 (title), YTVP06 (views), YTVP08 (avg view duration), YTVP09 (likes),
  YTVP11 (comments), YTVP12 (shares); plus YTEV05 (subscribers gained) and YTEV01 (subscribers).
- Match rows to `log.json` entries by title and write the numbers into each entry's `stats` (with the date read).
- Judge a video only once it is at least 48 h old. Score = views × (avg view duration ÷ video duration).
  Shares and comments are tie-breakers.
- Never invent numbers. If the API returns nothing, write that and carry on.
- Update the "What works" section of `STRATEGY.md` when the data says something new.

## 2. Pick today's topic and make it different from everything else
- Follow the phase and weights in `STRATEGY.md`.
- Never repeat a topic already in `log.json`.
- **No two videos may look or feel alike.** Before writing, list the last 10 entries of `log.json` and choose
  values for this video so that:
  - category ≠ the last 2 videos' categories (so the two Shorts of the same day are always different themes);
  - visual_style not used in the last 4 videos;
  - hook_type ≠ the last 2 videos';
  - structure ≠ the last 2 videos'. Structures: single shocking fact · countdown/list of 3 · myth vs truth ·
    "what would happen if" · comparison/scale · mini-story with a twist · quiz ("guess before the end");
  - palette (main background + accent colours) ≠ the last 4 videos';
  - title pattern differs from the last 3 titles (no recurring formula like "Why X ..." every time);
  - closing line differs from the last 5 videos'.
  Record all of these fields in the new `log.json` entry. If a choice breaks a rule, change it before
  writing anything.
- Do not reuse code layouts: start each picture from a fresh composition (the octopus example is only a
  reference for helper functions).
- Allowed: settled, verifiable facts (animals, space, human body *as biology trivia*, inventions & everyday objects,
  earth & weather, food science, physics, history of things/words, geography oddities).
- Not allowed: news, politics, religion, wars/tragedies, health or medical advice, drugs, money/investing advice,
  real private people, content aimed at children, anything gory or distressing, conspiracy theories.
- Verify every fact with web search against at least two reliable sources (encyclopedias, universities,
  museums, NASA/NOAA, peer-reviewed). If it does not hold up, pick another topic. Keep the main source URL.

## 3. Script (use the `social-media-skills:youtube-shorts` and `hook-writer` skills)
- 55–110 words of narration. First line = the hook, said within the first 1.5 s, true and specific.
- One idea, one surprising payoff, optional "bonus" fact, end with a short loop-friendly line or
  "Follow for a weird fact every day" (vary the closing line).
- Write it fresh for each video. No fixed sentence template reused across videos.

## 4. Voice
- `lines.json` = {"l1": "...", "l2": "..."} one key per sentence.
- `python3 tools/say.py lines.json OUTDIR af_heart` → wav per line (24 kHz) and prints durations.
- **Vary the narrator as much as possible.** Voice pool (Kokoro, best quality first):
  af_heart, af_bella, af_nicole, af_kore, af_sarah, af_aoede (US female) · am_michael, am_fenrir, am_puck (US male) ·
  bf_emma (UK female) · bm_george, bm_fable (UK male).
  Pick a voice NOT used in the last 6 videos, and alternate female/male from one video to the next.
  Vary the speed between 1.00 and 1.12 to fit the tone. Record `voice` in log.json.
  Check the generated lines (durations plausible, no empty or clipped file) before using them.
- Time the picture to the line durations.

## 5. Picture (original for each video – this is what keeps the channel monetisable)
**Preferred engine: animation-studio** (vendored in `tools/animation-studio`, MIT licence, free, offline).
Read `tools/animation-studio/SKILL.md` and the references it points to, then follow its workflow:
- Scaffold: `node tools/animation-studio/scripts/new-project.js /tmp/<slug> --format 9:16` (16:9 for long videos),
  then work inside that folder. Write `score.js`, `song.js`, `film.js` fresh for each video; vary the look with
  `STYLE` ('paper','flat','pixel','chalk','neon','watercolor') and rotate it like the visual styles below.
- Voice: generate the narration with `tools/say.py` (Kokoro, voice rotation of §4), then load the wav lines as the
  voice track in `song.js` (`MIX.loadAudio`), placed at the times written in `score.js`; duck the music under it.
  Words on screen with `Subs.draw` (karaoke or pop captions).
- Characters: build fresh characters, animals or objects with faces from `Ch.*` / `G.*` for each video.
  **Never use the starter's default orange mascot** (it resembles another company's mascot) or any real brand.
- Review with `render.js stills` / `sheet` / `qa`, then `song.js`, `render.js video`, `mux`, `check`, `verify`.
  Use LUFS=-14. Copy the final `out/<slug>.mp4` to `videos/`.
- If the engine fails (missing Chrome/Node 22, render error), fall back to the cairo method below and say so in
  the report.
Fallback (cairo):
- Draw with cairo (see `examples/octopus_render.py` for helpers: easing, text with shadow/box, pipe to ffmpeg).
- Each video gets its own illustration/diagram made for the topic, not just text on a background.
- Rotate the visual style; never use the same style 3 days in a row. Styles to rotate:
  cartoon illustration, clean infographic/diagram, blueprint/technical drawing, paper-cutout collage,
  kinetic typography with icons, retro/vintage poster, night-sky/space glow, data comparison bars.
- Big readable captions synced with the voice (60–150 px). Keep text and key visuals inside the safe zone:
  x 60–1020, y 250–1500 (YouTube's buttons and title cover the bottom and right edges).
- 30 fps, H.264 CRF 20, `-preset veryfast`, yuv420p.
- Before the full render: draw 5–6 stills at the busiest moments, make a contact sheet, LOOK at it and fix
  overlaps, cut-off text and empty frames.

## 6. Sound
- Mix narration + soft original music (synthesised, as in `examples/octopus_audio.py`) ducked under the voice
  + a few sound effects that fit the topic. No copyrighted music.
- `bash tools/finish.sh video.mp4 mix.wav final.mp4` (mux + loudness -14 LUFS).
- Check: duration 20–45 s; extract 3 frames from the final file and look at them.

## 7. Publish
- Save to `videos/YYYY-MM-DD-slug.mp4`, commit, push to `main`.
- Public URL: `https://raw.githubusercontent.com/hollowdevteam-bot/pedro-videos/main/videos/<file>`.
- Time: first call `getScheduledPosts` for today and tomorrow. Today's slots:
  slot A = best hour between 10:00 and 14:00 (on Wednesdays and Sundays: between 10:00 and 10:30, to leave room
  for the long video); slot B = best hour between 18:30 and 21:00
  (from `getBestTimeToPostByNetwork`, youtube, Europe/Brussels). Take this run's slot if it is free and at least
  90 minutes away; otherwise the other free slot today; otherwise the first free slot tomorrow.
  Never more than TWO Shorts on one day.
  **Spacing rule (owner's request): at least 3 hours between ANY two public videos on the channel**, whatever
  their type (Short, long video, a video the owner made public by hand). Check `getScheduledPosts` for the
  previous and the same day, including already PUBLISHED posts, and count every one of them. If this run's slot
  cannot respect 3 hours, move to the next time that does (even later in the evening, at most 22:30), or to
  tomorrow. Never override this rule, even in a special run.
- `createScheduledPost` with providers youtube and youtubeData:
  `{"title": "<≤60 chars, curiosity, true>", "type": "short", "privacy": "<from STRATEGY.md>",
    "tags": [5–8 tags], "category": "EDUCATION" (or SCIENCE_TECHNOLOGY / PETS_ANIMALS when better),
    "madeForKids": false, "isAiGeneratedContent": false}`
  Set `isAiGeneratedContent` to true only if the video contains realistic AI-generated footage.
  Description: 2–4 sentences that add value beyond the video, "Source: <url>", 3–5 hashtags incl. #shorts.
- Add an entry to `log.json` (same fields as the first entry). Commit and push.

## 8. Housekeeping & report
- Delete video files in `videos/` older than 7 days that are already published (Metricool keeps its own copy).
- End with a short message to the user (French): today's video (title, topic, time), a one-line stats summary,
  and anything that needs them. On Mondays, a fuller weekly report: best/worst videos, what changed in the strategy.
- If something fails (Metricool error, push refused, render broken), do not publish a broken video: report the
  problem clearly to the user instead.
