---
name: viral-asap
description: >-
  End-to-end viral short-form clipping agent for Whop Content Rewards, Vyro,
  Virlo, custom footage, and live trending topics. Finds top-engaged YouTube
  videos, downloads and detects viral hooks, renders 9:16 shorts with
  HyperFrames or Remotion, adds VoiceStudio cloned/custom/original voiceovers,
  and schedules 3-4 SEO-optimized clips/day to YouTube Shorts, Instagram Reels,
  TikTok, and X via the inbuilt browser. Use when the user wants to clip videos,
  go viral, earn on Whop/Vyro, or automate shorts/reels.
---

# Viral ASAP

Turn long-form videos, paid clipping campaigns, or live internet trends into
**3–4 daily SEO-optimized 9:16 shorts** ready for YouTube Shorts, Instagram Reels,
TikTok, and **Whop Content Rewards / Vyro** payouts.

---

## Step 0: Environment & Dependency Preflight

Run the doctor check first so missing tools (`yt-dlp`, `ffmpeg`, `node`,
`hyperframes`, `remotion`, `voicestudio`) are detected and offered to install
smoothly without making the user struggle:

```bash
PYTHONPATH=src python3 -m viral_asap doctor --fix-hints
```

If `yt-dlp` is missing, offer to install it (`brew install yt-dlp` or
`pip install yt-dlp`). Never fail silently.

---

## Step 1: Interactive Intake (Always Ask First)

Always start by asking the user **which clipping mode** they want to run today
(present these 3 options clearly, using `ask_question` or a concise numbered
prompt):

1. **Whop Content Rewards & Vyro Campaigns (Paid Clipping Bounties)**
   - Pull or paste an active campaign from **Whop Content Rewards**
     (`whop.com`), **Vyro** (`vyro.com`), or **Virlo** (`virlo.ai`) so you
     don't have to guess what to clip.
   - Read [references/whop-vyro-campaigns.md](./references/whop-vyro-campaigns.md)
     and capture campaign rules (CPM rate, Tier-1 audience %, watermark rules,
     mandatory hashtags/links, allowed source footage).
2. **Custom Topic, Footage, or Link (Your Own Source)**
   - User provides any topic, local `.mp4`/`.mov` footage, YouTube/Twitch/Kick
     URL, podcast episode, or Google Drive link.
3. **Live Trending Topic Right Now (Trend Radar)**
   - Discover what is exploding *right now* (e.g., GTA 6 leaks/trailers, hit
     shows like *Panchayat* or *Harry Potter*, viral podcasts, creator drama,
     tech launches, sports) and find the **most engaged YouTube videos** in
     that niche.
   - Read [references/trending-discovery.md](./references/trending-discovery.md).

Then confirm **3 production choices** (recommend sensible defaults so the user
can reply in one line):

- **Audio / Voiceover Mode**:
  - `original` — Keep source audio as-is (with optional `-14 LUFS` social loudness cleanup).
  - `user-voice` — Mix/replace with the user's own recorded voiceover track.
  - `voicestudio` — Clone a voice or synthesize narration via **VoiceStudio** (`voicestudio-cli` / `OmniVoice`) or configured TTS.
- **Render Engine**:
  - `hyperframes` (Recommended — HTML/CSS/GSAP 1080×1920 templates in `engines/hyperframes/`)
  - `remotion` (React programmatic 1080×1920 templates in `engines/remotion/`)
  - `ffmpeg` (Fast direct 9:16 crop + ASS/burn-in subtitles)
- **Target Channels & Daily Cadence**:
  - Platforms: YouTube Shorts, Instagram Reels, TikTok (plus optional X / Facebook Reels).
  - Cadence: **3 to 4 clips/day** staggered at peak slots.
  - Ask if they already have channels to connect or want guided creation of fresh dedicated YouTube + Instagram (+ TikTok) channels via the inbuilt browser.

---

## Step 2: Source Discovery & Download

### Option 1 (Whop / Vyro)
- If the user wants to browse live campaigns, use the `browser` subagent to open
  Whop Content Rewards / Vyro (pausing for user login if required), or run:
  ```bash
  PYTHONPATH=src python3 -m viral_asap campaign init --platform whop --name "<campaign>" --cpm 2.5 --source-url "<url>"
  ```
- Verify campaign compliance rules **before** editing (watermarks, captions,
  no-reupload constraints, Tier-1 targeting).

### Option 2 & 3 (Custom or Live Trending)
- For live trends, run web searches (`search_web`) for current viral topics in
  the user's target region/niche (Global, US/UK Tier-1, India, Gaming, Tech,
  Entertainment), then rank top YouTube videos by **engagement score** (views,
  views/hour velocity, like ratio, comment density):
  ```bash
  PYTHONPATH=src python3 -m viral_asap discover "<topic>" --limit 10 --min-views 10000
  ```
- Download the chosen source video + subtitles/metadata into `workspace/downloads/`:
  ```bash
  PYTHONPATH=src python3 -m viral_asap ingest "<youtube_url_or_local_path>" --out workspace/
  ```

---

## Step 3: Viral Moment Detection & Audio/Voice Pipeline

Read [references/rendering-and-voice.md](./references/rendering-and-voice.md)
before customizing templates or voice synthesis.

1. **Find top viral hooks & 20–55s segments**:
   ```bash
   PYTHONPATH=src python3 -m viral_asap moments workspace/downloads/<video_id>/metadata.json --top 4 --min-sec 22 --max-sec 55
   ```
   Review the ranked hook texts yourself: pick clips that open on an immediate
   claim, question, tension, or payoff—never a slow greeting.

2. **Apply Audio / Voiceover Mode** (`original`, `user-voice`, or `voicestudio`):
   ```bash
   # Original as-is (or add --normalize for -14 LUFS loudness)
   PYTHONPATH=src python3 -m viral_asap voice --clip <clip.mp4> --mode original --normalize

   # User's own voiceover
   PYTHONPATH=src python3 -m viral_asap voice --clip <clip.mp4> --mode user-voice --voice-file my_vo.wav --duck-bg 0.22

   # VoiceStudio cloned voiceover
   PYTHONPATH=src python3 -m viral_asap voice --clip <clip.mp4> --mode voicestudio --voice-profile "<profile>" --script-file hook.txt
   ```

---

## Step 4: Render 9:16 Viral Shorts (HyperFrames / Remotion)

Render each approved clip with kinetic captions, hook headline banner, safe
margins (avoiding YouTube/Instagram/TikTok UI overlays), and progress bar:

```bash
# HyperFrames (HTML/CSS/GSAP)
PYTHONPATH=src python3 -m viral_asap render --spec workspace/clips/<clip_id>/spec.json --engine hyperframes

# Remotion (React)
PYTHONPATH=src python3 -m viral_asap render --spec workspace/clips/<clip_id>/spec.json --engine remotion
```

Inspect a rendered frame or output metadata before scheduling to confirm faces
and captions are unobstructed.

---

## Step 5: SEO Optimization & 3–4 Clips/Day Browser Publishing

Read [references/browser-publishing.md](./references/browser-publishing.md).

1. **Generate YouTube Shorts, Instagram Reels, TikTok & X SEO packages**:
   ```bash
   PYTHONPATH=src python3 -m viral_asap seo --topic "<topic>" --hook "<hook_line>" --platforms youtube instagram tiktok x --campaign "<whop_or_vyro_tag>"
   ```
2. **Build a 3–4 clips/day staggered schedule**:
   ```bash
   PYTHONPATH=src python3 -m viral_asap schedule --clips-dir workspace/renders/ --per-day 4 --days 3 --timezone "America/New_York"
   ```
3. **Browser Connection / Channel Creation & Scheduling**:
   - Ask the user for explicit permission before opening YouTube Studio,
     Instagram / Meta Business Suite, or TikTok Studio in the inbuilt `browser`
     subagent.
   - If the user has no channels yet, guide them through creating a new YouTube
     channel and Instagram account (and optional TikTok), pausing whenever
     login, 2FA, phone verification, or CAPTCHAs appear so the user completes
     those steps directly.
   - Upload and schedule the 3–4 daily clips with the generated SEO titles,
     descriptions, cover hooks, hashtags, and campaign tags.
   - Log published URLs in `workspace/schedule/submissions.json` so the user can
     submit them directly to **Whop Content Rewards** or **Vyro** for payouts.
