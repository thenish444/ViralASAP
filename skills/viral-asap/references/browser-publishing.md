# Multi-Platform Browser Publishing & 3–4 Clips/Day Scheduling

## Golden Rules for Browser Automation

1. **Always ask user permission** before opening external creator studios or connecting accounts in the `browser` subagent.
2. **Never bypass security gates**: If a platform asks for login, 2FA, phone/SMS verification, email OTP, or a CAPTCHA, stop immediately and ask the user to complete that step in the browser pane, then resume.
3. **Never cross-post watermarked videos**: Always upload clean, freshly rendered 1080×1920 MP4 files from `workspace/renders/`.

## Channel Onboarding (Existing vs. Brand-New Accounts)

### Case A: User Already Has Channels
1. Open **YouTube Studio** (`studio.youtube.com`), **Instagram / Meta Business Suite** (`business.facebook.com` or `instagram.com`), and optionally **TikTok Studio** (`tiktok.com/tiktokstudio`).
2. Confirm the user is logged into the right brand/clipping account before uploading.

### Case B: Create Fresh Channels Together
If the user has no channels yet, guide them step-by-step in the browser:
1. **YouTube**: `youtube.com/account` -> *Create a new channel* -> pick a niche-aligned handle (e.g., `@TrendClipsDaily`), upload avatar/banner, verify phone number for custom thumbnails & higher daily upload limits.
2. **Instagram**: Create/switch to a **Professional -> Creator** account (unlocks Reels insights + scheduling via Meta Business Suite / native IG scheduling).
3. **TikTok (Optional)**: Create a dedicated niche account, switch to Creator/Business tools for TikTok Studio scheduling.

## Peak 3–4 Clips/Day Schedule Strategy

Run `viral_asap schedule` to spread **3 or 4 clips/day** across high-engagement windows (default slots in target audience timezone, e.g., `America/New_York` for Tier-1 Whop/Vyro campaigns, or `Asia/Kolkata` for Indian trends):

- **4 Clips/Day Slots**: `09:15`, `13:00`, `18:15`, `21:30`
- **3 Clips/Day Slots**: `10:00`, `16:30`, `20:45`

Staggering prevents self-cannibalization and feeds each platform's test batch throughout the day.

## Platform-Specific Optimization Checklist

- **YouTube Shorts**:
  - Title <= 60 chars, curiosity/contrarian hook first + `#Shorts`.
  - Description: 2-line context + keywords + pinned comment question to drive comment velocity.
  - Visibility: **Schedule** -> exact date/time from `schedule.json`.
- **Instagram Reels**:
  - Upload 9:16 MP4, select crisp cover frame with readable 3–5 word hook inside center safe zone.
  - Caption: 1-line hook + value/context + CTA ("Save this for later" / "Agree or disagree?") + 5–7 niche hashtags.
  - Enable **High-quality uploads** and **Share to Feed**.
- **TikTok**:
  - Search-first caption (put the exact trending phrase in the first 5 words), 4–5 targeted hashtags, clear cover text.
- **X (Twitter) / Facebook Reels**:
  - Native video upload with 1–2 punchy sentences (no external link in main post to avoid reach suppression; put campaign/CTA link in reply if allowed).

## Whop / Vyro Submission Tracking

After each clip is scheduled or goes live, log the published URL in `workspace/schedule/submissions.json` so the user can paste links into Whop Content Rewards or Vyro and track views toward CPM payouts.
