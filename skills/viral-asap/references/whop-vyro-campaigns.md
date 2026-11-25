# Whop Content Rewards, Vyro & Virlo Campaign Playbook

When the user selects **Option 1 (Paid Clipping Campaigns)**, help them pick high-CPM, active-budget campaigns and enforce every brief rule before rendering so clips are never rejected.

## Supported Platforms

1. **Whop Content Rewards** (`https://whop.com` -> Content Rewards / Clipping communities)
   - Creators, podcasts, SaaS founders, and courses fund prize pools paying **$1–$5+ per 1,000 views (CPM)** or flat view milestones.
2. **Vyro** (`https://vyro.com`)
   - Dedicated creator-to-clipper network (entertainment, major YouTubers, streamers, brands) with payouts often settled via Whop.
3. **Virlo** (`https://virlo.ai`)
   - Trend & niche intelligence for finding high-velocity formats and viral hooks.

## Mandatory Campaign Brief Checklist

Before cutting a single clip for a campaign, collect and store these fields via `viral_asap campaign init`:

- **Campaign Name & Platform**: (`whop` / `vyro` / `virlo`)
- **CPM / Payout Cap**: e.g. `$2.00 / 1k views`, minimum view threshold (e.g. `1,000` or `5,000` views), max payout per clip.
- **Allowed Source Material**: Official Google Drive / YouTube channel / raw VODs only (never clip prohibited creators).
- **Tier-1 Traffic Requirement**: Many campaigns require e.g. `>= 50% US/UK/CA/AU` views. Set schedule timezone to `America/New_York` or `Europe/London` and use English hooks/captions when Tier-1 is required.
- **Visual & Branding Rules**:
  - Required logo/watermark or strictly NO third-party watermarks (e.g. never post TikTok-watermarked downloads to Reels/Shorts).
  - Required caption style, min/max duration (typically `15s–58s`).
- **Required Tags / Bio Links**: Mandatory `#campaign` hashtags, creator `@mention`, or affiliate/bio link.

## Workflow with Inbuilt Browser

1. Ask user permission to open `whop.com` or `vyro.com` in the `browser` subagent.
2. Let the user sign in directly if prompted.
3. Extract active campaign briefs, source links, and payout rates into `workspace/campaigns/<slug>.json`.
4. After clips are scheduled/published, record each live URL in `workspace/schedule/submissions.json` so the user can submit links back to Whop / Vyro for view tracking.
