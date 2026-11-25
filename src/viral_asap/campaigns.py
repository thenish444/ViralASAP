"""Campaign manager for Whop Content Rewards, Vyro, and Virlo clipping bounties."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List


def slugify(text: str) -> str:
    """Create a filesystem-safe lowercase slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return cleaned or "campaign"


@dataclass
class CampaignBrief:
    name: str
    slug: str
    platform: str  # "whop" | "vyro" | "virlo" | "custom"
    cpm_usd: float = 0.0
    min_views_payout: int = 1000
    tier1_required_pct: int = 0
    no_watermarks: bool = True
    required_hashtags: List[str] = field(default_factory=list)
    required_mentions: List[str] = field(default_factory=list)
    source_urls: List[str] = field(default_factory=list)
    notes: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def save_campaign(brief: CampaignBrief, workspace: Path) -> Path:
    """Persist campaign brief JSON to workspace/campaigns/<slug>.json."""
    campaigns_dir = workspace / "campaigns"
    campaigns_dir.mkdir(parents=True, exist_ok=True)
    out_path = campaigns_dir / f"{brief.slug}.json"
    out_path.write_text(json.dumps(asdict(brief), indent=2), encoding="utf-8")
    return out_path


def list_campaigns(workspace: Path) -> List[CampaignBrief]:
    """Load all saved campaign briefs from workspace/campaigns/."""
    campaigns_dir = workspace / "campaigns"
    if not campaigns_dir.exists():
        return []
    results: List[CampaignBrief] = []
    for path in sorted(campaigns_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        results.append(CampaignBrief(**data))
    return results


def validate_clip_for_campaign(
    brief: CampaignBrief,
    duration_sec: float,
    caption_text: str,
    has_third_party_watermark: bool = False,
) -> List[str]:
    """Return compliance warnings for a candidate clip against a campaign brief."""
    issues: List[str] = []
    if brief.no_watermarks and has_third_party_watermark:
        issues.append("Campaign forbids third-party watermarks (e.g. TikTok/CapCut logos).")
    if duration_sec < 15.0:
        issues.append(f"Clip duration ({duration_sec:.1f}s) is below typical 15s campaign minimum.")
    if duration_sec > 59.0:
        issues.append(f"Clip duration ({duration_sec:.1f}s) exceeds 59s Shorts/Reels limit.")
    lower_caption = caption_text.lower()
    for tag in brief.required_hashtags:
        normalized = tag if tag.startswith("#") else f"#{tag}"
        if normalized.lower() not in lower_caption:
            issues.append(f"Missing required campaign hashtag: {normalized}")
    for mention in brief.required_mentions:
        normalized = mention if mention.startswith("@") else f"@{mention}"
        if normalized.lower() not in lower_caption:
            issues.append(f"Missing required campaign mention: {normalized}")
    return issues
