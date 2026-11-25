# Live Trending Discovery & YouTube Engagement Ranking

When the user selects **Option 3 (Live Trending Topic)** or **Option 2 (Custom Topic)**, don't just grab the first search result. Find the **most engaged** and **highest-velocity** videos so your clips inherit proven hook retention.

## Step 1: Discover What's Trending Right Now

Use `search_web` (and optionally the `browser` subagent for YouTube Trending / Google Trends / TikTok Creative Center) to surface 5–8 breakout topics across categories:
- **Gaming & Releases**: e.g., *GTA 6*, *Minecraft*, *Valorant*, viral speedruns
- **Shows, Movies & Pop Culture**: e.g., *Panchayat*, *Harry Potter* series, anime drops, award moments
- **Podcasts & Creator Interviews**: high-debate clips, hot takes, emotional stories
- **Tech, AI & Business**: product launches, founder breakdowns, viral demos
- **Sports & Live Events**: post-match reactions, clutch highlights, mic'd-up moments

Present the top 3–5 live trending picks (with regional context—e.g. India, US/UK Tier-1, or Global) and let the user pick or refine.

## Step 2: Engagement-Ranked YouTube Search (`viral_asap discover`)

Run `viral_asap discover "<query>"` which fetches candidate YouTube videos via `yt-dlp` (`ytsearch20:<query>`) and scores them using an engagement composite:

- **View Velocity**: Views per day since upload (favors breakout fresh videos)
- **Engagement Ratio**: `(likes + comments * 5) / views` (when metadata includes counts)
- **Outlier Score**: `views / max(channel_follower_count, 1000)` (finds viral outliers even from smaller channels!)
- **Sweet-Spot Duration**: Favors 5–45 minute long-form videos/podcasts/commentaries rich with clippable moments (excludes already-short <60s clips unless requested).

## Step 3: Download Only Approved High-Engagement Sources

Always show the top 5 ranked YouTube videos (Title, Channel, Duration, Views, Engagement Score, URL) and confirm or auto-select the top 1–3 before running `viral_asap ingest`.
