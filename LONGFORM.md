# Long video – every Wednesday and Sunday

Goal: watch hours (the other path to the YouTube Partner Program) and much higher ad revenue per view than Shorts.

## Format
- Horizontal 1920x1080, 30 fps, **8 to 11 minutes**, English.
- Theme: the best-scoring category of the last weeks (see log.json stats / STRATEGY.md), e.g. "21 Ocean Facts That
  Sound Fake (But Are True)". Early on, when there is no data yet, pick the category with the most published Shorts.
- 18–25 facts, grouped into 4–6 chapters. Reuse at most a third of the facts from our own Shorts and **write all
  narration fresh** with more depth (why it happens, how we know); the rest are new, verified facts.
  This must be a real long-form video with added value, not Shorts glued together.
- Each fact gets its own original illustration drawn for 16:9 (not the vertical Short frames stretched).
  Vary the visual style per chapter; chapter title cards between chapters.
- Narration: one narrator for the whole video (pick from the pool in PIPELINE.md §4, record it), speed 1.0–1.05.
  Soft original music ducked under the voice.
- Retention: strong 15-second cold open (the most surprising fact, teased), a "stay until the end for the
  strangest one" promise that the ending really pays off, no long intro, no filler.

## Thumbnail (required for long videos)
- 1280x720 JPG, one big focal image + 2–4 words max, high contrast, readable on a phone. Save next to the video;
  pass its raw GitHub URL as `videoThumbnailUrl` (custom thumbnails need a verified channel; if Metricool rejects
  the thumbnail, publish without it and tell the owner to verify the channel at youtube.com/verify).

## Usage economy
- Same rules as PIPELINE.md "Usage economy". Reuse illustrations and code patterns smartly: one scene template
  per chapter, varied per fact, rather than 20 hand-built scenes. Fact checking: one strong source per fact,
  two only when a claim is surprising. Aim to finish well under 2 hours.

## Rendering on 2 CPU cores
- Prefer animation-studio in 16:9 (PIPELINE.md §5); render with `--draft` for reviews, full resolution once.
- Draw each fact scene once per frame with cairo but keep static layers cached; render scenes to separate mp4 files
  with identical settings and join them with the concat demuxer (`-c copy`). Check stills before the full render.

## Publish
- Same day (Wednesday or Sunday), at the best hour from `getBestTimeToPostByNetwork` (youtube) between 13:30 and
  15:30, and **at least 3 hours from any other public video** (PIPELINE.md §7 spacing rule; check
  `getScheduledPosts`, published posts included). On these days Short A goes out 10:00–10:30 and Short B 18:30–21:00.
  If the render finishes too late, publish at the first time that keeps 3 hours from every other video.
- Never repeat the theme of the previous long video; alternate categories between Wednesday and Sunday. youtubeData: type "video", privacy from STRATEGY.md, category EDUCATION, madeForKids false,
  isAiGeneratedContent false (unless realistic AI footage), 8–12 tags.
- Description: 2-3 sentence summary, **chapters with timestamps** (first one 0:00), sources list (one line per fact
  group), 3 hashtags.
- Log it in `log.json` with `"format": "long"`. Keep the video file for 7 days, then delete it like the Shorts.
- If the file is over 95 MB, re-encode at a higher CRF (GitHub's file limit is 100 MB).
