# Viral ASAP — Agent Workspace Guide

Viral ASAP is an AI-agent skill and local automation toolkit for finding high-engagement source videos, cutting viral short-form clips (9:16), styling them with **HyperFrames** or **Remotion**, mixing **VoiceStudio** cloned voiceovers / user voiceovers / original audio, and scheduling **3–4 SEO-optimized clips/day** to YouTube Shorts, Instagram Reels, TikTok, and Whop Content Rewards / Vyro campaigns.

## Mandatory Interactive Intake

Whenever a user opens this repository or asks to create clips, ALWAYS load `skills/viral-asap/SKILL.md` first and walk the user through the interactive choices:

1. **Source Mode (3 Core Options)**:
   - **Option 1 — Whop Content Rewards & Vyro Campaigns**: Clip from active paid CPM/bounty campaigns (`whop.com`, `vyro.com`, `virlo.ai`) following exact brief rules (Tier-1 traffic, watermarks, required hashtags/links).
   - **Option 2 — Custom Source**: Clip from the user's own topic, YouTube/Twitch/Kick link, podcast URL, or local video files.
   - **Option 3 — Live Trending Topic**: Discover what is trending right now (e.g., gaming releases, hit series, viral creator moments) and find the highest-engagement YouTube videos.
2. **Audio & Voiceover Mode**:
   - **Original Audio (As-Is)** (with optional `-14 LUFS` loudness normalization)
   - **Your Own Voiceover** (upload/record your voice track with automatic ducking)
   - **VoiceStudio Cloned Voiceover** (local voice cloning via `voicestudio-cli` / `OmniVoice`, or optional cloud TTS)
3. **Rendering Engine**:
   - **HyperFrames** (`engines/hyperframes/` — HTML/CSS/GSAP deterministic 9:16 rendering)
   - **Remotion** (`engines/remotion/` — React programmatic 9:16 rendering)
   - **Fast FFmpeg** (direct high-speed 9:16 crop + burned captions)
4. **Publishing & Channel Setup**:
   - Use existing YouTube, Instagram, TikTok, or X accounts via the inbuilt browser (asking user permission for logins/approvals — never bypass CAPTCHAs or 2FA), OR guide the user step-by-step to create fresh dedicated channels, then schedule **3–4 clips/day** with platform-specific SEO.

## Guardrails

- Never bypass CAPTCHAs, 2FA, login gates, or platform terms.
- Never publish or submit to external platforms without explicit user confirmation on the final schedule/copy.
- Keep downloaded media, rendered outputs, and credentials inside `workspace/` (gitignored) — never commit personal media or API keys.
