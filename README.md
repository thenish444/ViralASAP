# Viral ASAP — AI Viral Clipping Agent for Whop, Vyro, YouTube Shorts, Instagram Reels & TikTok

**Turn long videos into short clips for YouTube Shorts, Reels and TikTok.**

For creators and small content teams. It finds the strongest moments in a long video, cuts them to vertical 9:16, adds captions and helps you plan a daily posting schedule. It runs on your own machine.

**Start simple:** use your own video file or a link first. Campaign and payout features are optional.

By [Mohd Danish](https://ansaridanish.com), Head of Performance Marketing. Free and open source, MIT licence.


[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Node.js 22+](https://img.shields.io/badge/Node.js-22%2B-green.svg)](https://nodejs.org/)
[![Engines: HyperFrames & Remotion](https://img.shields.io/badge/Engines-HyperFrames%20%7C%20Remotion%20%7C%20FFmpeg-ff3b5c.svg)](#-video-rendering--voice-studio)

**Viral ASAP** is an open-source **AI agent skill + local automation toolkit** that turns long-form videos, paid clipping bounties, and live internet trends into **3–4 daily SEO-optimized 9:16 shorts** for **YouTube Shorts, Instagram Reels, TikTok, and X** — built to help creators and clippers scale reach and monetize on **Whop Content Rewards**, **Vyro**, and **Virlo**.

---

## Why Viral ASAP?

Most clipping tools lock you into expensive monthly SaaS subscriptions or generic crops. **Viral ASAP** runs locally on your machine and lets your AI agent (Antigravity, Claude Code, Cursor, Codex) or CLI orchestrate the full creator workflow:

1. **Interactive 3-Mode Source Intake**
   - **Mode 1 — Whop Content Rewards & Vyro Campaigns**: Clip from active CPM/bounty campaigns (`whop.com`, `vyro.com`, `virlo.ai`) while automatically tracking campaign rules (Tier-1 traffic %, watermark rules, required hashtags/mentions, payout thresholds).
   - **Mode 2 — Custom Source**: Drop any topic, local `.mp4`/`.mov` footage, YouTube/Twitch/Kick link, or podcast episode.
   - **Mode 3 — Live Trending Radar**: Discover breakout topics *right now* (e.g., *GTA 6*, *Panchayat*, *Harry Potter* series, gaming drops, viral podcasts) and find the **most engaged YouTube videos** ranked by view velocity, interaction ratio, and viral outlier score.
2. **Automated Download & Viral Hook Detection**
   - Uses `yt-dlp` + subtitle parsing (and optional `faster-whisper`) to find 20–55s high-retention hook windows and reframe cleanly to **1080×1920**.
3. **HyperFrames + Remotion + VoiceStudio**
   - Render with **HyperFrames** (HTML/CSS/GSAP), **Remotion** (React/TypeScript), or fast **FFmpeg**.
   - Choose **Original Audio (as-is / `-14 LUFS` normalized)**, **Your Own Voiceover**, or **VoiceStudio Cloned Voiceover** (`voicestudio-cli` / local `OmniVoice`).
4. **Inbuilt Browser Onboarding & 3–4 Clips/Day SEO Scheduler**
   - Connect your existing **YouTube, Instagram, and TikTok** channels — or follow guided browser setup to create fresh dedicated channels — and schedule **3–4 SEO-optimized clips per day** at peak audience windows with a submission tracker for Whop & Vyro payouts.

---

## Pipeline Architecture

```mermaid
flowchart LR
    A["1. Intake Mode<br/>Whop/Vyro | Custom | Trending"] --> B["2. Engagement Ranker<br/>& yt-dlp Download"]
    B --> C["3. Hook & Moment Finder<br/>Transcript + 9:16 Cut"]
    C --> D["4. Voice Pipeline<br/>Original | User VO | VoiceStudio"]
    D --> E["5. Render Engine<br/>HyperFrames | Remotion | FFmpeg"]
    E --> F["6. SEO + 3-4/Day Scheduler<br/>Shorts | Reels | TikTok | X"]
    F --> G["7. Whop / Vyro<br/>Payout Tracker"]
```

---

## Quickstart

### 1. Prerequisites
- **Python 3.10+**
- **FFmpeg** (`brew install ffmpeg` on macOS, `sudo apt install ffmpeg` on Ubuntu/Debian)
- **yt-dlp** (`brew install yt-dlp` or `pip install yt-dlp`)
- **Node.js 22+** (for HyperFrames & Remotion rendering)
- **Optional**: [`voicestudio-cli`](https://github.com/debpalash/VoiceStudio) (`pip install voicestudio-cli`) for local voice cloning, `faster-whisper` (`pip install faster-whisper`) for offline transcription.

### 2. Install & Verify

```bash
git clone https://github.com/thenish444/ViralASAP.git
cd ViralASAP

python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Check all local tools & install hints
viral-asap doctor --fix-hints
```

### 3. Use as an AI Agent Skill (Antigravity / Claude Code / Cursor / Codex)

Open this repository in **Antigravity** (auto-discovered via `.agents/skills.json` and `plugin.json`), or install the skill directly:

```bash
npx skills add thenish444/ViralASAP
```

Then ask your agent:
> *"Start Viral ASAP — show me my 3 options (Whop/Vyro campaigns, custom source, or today's trending topics)."*

---

## CLI Workflow Examples

### Find the Most Engaged YouTube Videos for a Trending Topic
```bash
viral-asap discover "GTA 6 trailer breakdown" --limit 5 --min-views 25000
```

### Download Video & Detect Top Viral Hooks
```bash
viral-asap ingest "https://www.youtube.com/watch?v=VIDEO_ID" --out workspace
viral-asap moments workspace/downloads/VIDEO_ID/metadata.json --top 4 --min-sec 22 --max-sec 52
```

### Choose Your Audio Mode (Original, Your Voice, or VoiceStudio Clone)
```bash
# 1) Keep original audio (with -14 LUFS social normalization)
viral-asap voice --clip workspace/clips/VIDEO_ID_clip_01/raw_vertical.mp4 --mode original --normalize

# 2) Mix your own recorded voiceover
viral-asap voice --clip workspace/clips/VIDEO_ID_clip_01/raw_vertical.mp4 --mode user-voice --voice-file my_voice.wav --duck-bg 0.2

# 3) Clone & synthesize narration with local VoiceStudio
viral-asap voice --clip workspace/clips/VIDEO_ID_clip_01/raw_vertical.mp4 --mode voicestudio --clone-sample my_sample.wav --voice-profile MyClone --script "Nobody noticed this hidden detail..."
```

### Render 9:16 Shorts (HyperFrames, Remotion, or FFmpeg)
```bash
# Render via HyperFrames (HTML/CSS/GSAP)
viral-asap render --spec workspace/clips/VIDEO_ID_clip_01/spec.json --engine hyperframes

# Render via Remotion (React)
viral-asap render --spec workspace/clips/VIDEO_ID_clip_01/spec.json --engine remotion

# Render via fast FFmpeg ASS subtitles
viral-asap render --spec workspace/clips/VIDEO_ID_clip_01/spec.json --engine ffmpeg
```

### Generate Platform SEO & Schedule 3–4 Clips/Day
```bash
viral-asap seo --topic "GTA 6" --hook "Nobody noticed this hidden detail" --platforms youtube instagram tiktok x
viral-asap schedule --clips-dir workspace/renders --per-day 4 --timezone "America/New_York" --campaign my-whop-campaign
```

---

## Repository Structure

- [`plugin.json`](./plugin.json) & [`skills/viral-asap/`](./skills/viral-asap/SKILL.md) — Agent skill + campaign, trending, rendering, and browser-publishing runbooks.
- [`src/viral_asap/`](./src/viral_asap/) — Core Python CLI (`doctor`, `campaign`, `discover`, `ingest`, `moments`, `voice`, `render`, `seo`, `schedule`).
- [`engines/hyperframes/`](./engines/hyperframes/) — 1080×1920 HyperFrames HTML/CSS/GSAP composition template.
- [`engines/remotion/`](./engines/remotion/) — 1080×1920 Remotion React/TypeScript composition template.
- [`docs/GITHUB_SEO.md`](./docs/GITHUB_SEO.md) — GitHub About description, 20 search topics, and launch checklist.

---

## Responsible Use & Platform Compliance

- **No CAPTCHA / Auth Bypass**: Browser workflows always pause for you to sign in, pass 2FA/CAPTCHAs, and approve uploads/permissions directly.
- **Rights & Campaign Rules**: Only clip footage you own, have permission to repurpose, or that is explicitly authorized in an active **Whop Content Rewards** or **Vyro** campaign brief.

---

## Contributing & License

Contributions are welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md) and [SECURITY.md](./SECURITY.md). Released under the [MIT License](./LICENSE).
