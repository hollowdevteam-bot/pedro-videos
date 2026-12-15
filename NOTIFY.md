# Discord notifications (watcher task, runs every hour)

State lives in `milestones.json` (no secrets in it). The webhook URL is given in the task prompt only:
pass it as the DISCORD_WEBHOOK environment variable to `tools/notify.py`. Never write it to the repo.

Each run:
1. **New posts.** `getScheduledPosts` (brandId 8925747, Europe/Brussels, from 3 days ago to now, extendedRange true).
   For every YouTube provider with status PUBLISHED whose video id is not in `published_notified`
   (and whose privacy is public):
   send `🎬 Nouvelle vidéo en ligne : <title>\n<publicUrl>` and add the id to `published_notified`.
   If a provider shows an ERROR/FAILED status, send `⚠️ Échec de publication : <title> — <detailedStatus>` once
   (store the post uuid in `published_notified` with a `failed:` prefix).
2. **Per-video milestones.** `getAnalyticsDataByMetrics` brandId 8925747, from the channel's first video
   (2026-12-15) to now, metrics YTVV04 (video id), YTVV17 (title), YTVV05 (url), YTVV06 (views), YTVV09 (likes).
   For each video and each threshold in `thresholds.views` / `thresholds.likes` that the current number has
   reached and that is not yet stored under `views[<id>]` / `likes[<id>]`: send ONE message per video with the
   highest newly reached threshold, e.g. `🔥 <title> vient de passer 10 000 vues ! (<url>)` or
   `❤️ <title> : 1 000 likes !`, then store every reached threshold so lower ones are never sent later.
3. **Subscriber milestones.** metric YTEV01 (subscribers, last value). Same rule with `thresholds.subscribers`:
   `🎉 La chaîne FactsFromPedro passe le cap des 1 000 abonnés !`
4. Commit and push `milestones.json` only if it changed (pull --rebase first).
5. Numbers come only from Metricool. Never send an estimate. If the data is missing, send nothing.
6. If sending fails, do not retry more than once; mention it in the run's final message.

## Monetisation watch (every run, after the milestones)
Metricool has no "monetised yes/no" flag, so watch the money signals instead:
- Daily series of YTEV03 (revenue) and YTEV02 (video views) for the last 10 days, and YTVV16 (monetized playbacks).
- **First revenue**: the first time any revenue > 0 appears, set `monetisation.seen = true` in milestones.json and send
  `💰 Première monétisation détectée : la chaîne génère des revenus !`
- **Possible loss**: only when `monetisation.seen` is true. If the last 3 complete days (Metricool data often lags
  2–3 days, so ignore the most recent 2 days) all show revenue = 0 while views were ≥ 1 000 on each of those days,
  send ONCE `🚨 ALERTE monétisation : 0 revenu depuis 3 jours alors que la chaîne fait des vues. Vérifiez YouTube
  Studio > Monétisation et vos e-mails YouTube.` and set `monetisation.alert_sent` to the date. Send it again
  only after revenue has come back (> 0) and then disappeared again.
- **Recovery**: if revenue comes back after an alert, send `✅ Les revenus sont revenus.` and clear `alert_sent`.
- Never claim the channel IS demonetised: say what the numbers show and point to YouTube Studio.
