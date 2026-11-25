"""YouTube engagement & viral outlier discovery using yt-dlp metadata."""

from __future__ import annotations

import json
import math
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List


@dataclass
class RankedVideo:
    video_id: str
    title: str
    url: str
    channel: str
    duration_sec: int
    view_count: int
    like_count: int
    comment_count: int
    channel_follower_count: int
    upload_date: str
    engagement_score: float
    views_per_day: float
    outlier_ratio: float


def _parse_upload_age_days(upload_date: str | None, now: datetime | None = None) -> float:
    """Convert YYYYMMDD string to age in days (clamped >= 1.0)."""
    if not upload_date or len(upload_date) != 8:
        return 30.0
    try:
        dt = datetime.strptime(upload_date, "%Y%m%d").replace(tzinfo=timezone.utc)
        ref = now or datetime.now(timezone.utc)
        return max(1.0, (ref - dt).total_seconds() / 86400.0)
    except ValueError:
        return 30.0


def score_video_metadata(entry: Dict[str, Any], now: datetime | None = None) -> RankedVideo:
    """Compute a transparent engagement & outlier composite score for a YouTube video."""
    views = int(entry.get("view_count") or 0)
    likes = int(entry.get("like_count") or 0)
    comments = int(entry.get("comment_count") or 0)
    followers = int(entry.get("channel_follower_count") or 0)
    duration = int(entry.get("duration") or 0)
    upload_date = str(entry.get("upload_date") or "")

    age_days = _parse_upload_age_days(upload_date, now=now)
    views_per_day = views / age_days
    outlier_ratio = views / max(followers, 1000)

    # Like/comment counts may be omitted on flat playlist searches; handle gracefully.
    interaction_rate = ((likes + comments * 5) / max(views, 1)) if (likes or comments) else 0.02

    # Log-scaled velocity + outlier lift + interaction density + long-form clippability bonus
    velocity_term = math.log10(max(views_per_day, 1.0)) * 18.0
    outlier_term = min(math.log10(max(outlier_ratio, 0.1) + 1.0) * 22.0, 40.0)
    interaction_term = min(interaction_rate * 400.0, 25.0)
    duration_bonus = 12.0 if 240 <= duration <= 3600 else (4.0 if duration >= 90 else -20.0)

    score = round(max(0.0, velocity_term + outlier_term + interaction_term + duration_bonus), 2)

    video_id = str(entry.get("id") or "")
    url = str(entry.get("webpage_url") or (f"https://www.youtube.com/watch?v={video_id}" if video_id else ""))
    return RankedVideo(
        video_id=video_id,
        title=str(entry.get("title") or "Untitled"),
        url=url,
        channel=str(entry.get("channel") or entry.get("uploader") or "Unknown"),
        duration_sec=duration,
        view_count=views,
        like_count=likes,
        comment_count=comments,
        channel_follower_count=followers,
        upload_date=upload_date,
        engagement_score=score,
        views_per_day=round(views_per_day, 1),
        outlier_ratio=round(outlier_ratio, 2),
    )


def discover_youtube_videos(
    query: str,
    search_pool: int = 12,
    top_n: int = 6,
    min_views: int = 1000,
    min_duration_sec: int = 90,
) -> List[Dict[str, Any]]:
    """Search YouTube via yt-dlp and rank videos by engagement velocity and outlier lift."""
    cmd = [
        "yt-dlp",
        f"ytsearch{search_pool}:{query}",
        "--dump-json",
        "--skip-download",
        "--no-warnings",
        "--ignore-errors",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    candidates: List[RankedVideo] = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        ranked = score_video_metadata(entry)
        if ranked.view_count < min_views:
            continue
        if ranked.duration_sec and ranked.duration_sec < min_duration_sec:
            continue
        candidates.append(ranked)

    candidates.sort(key=lambda item: item.engagement_score, reverse=True)
    return [asdict(item) for item in candidates[:top_n]]
