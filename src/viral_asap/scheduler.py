"""Staggered 3-4 clips/day publishing scheduler and Whop/Vyro submission tracker."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List
from zoneinfo import ZoneInfo


PEAK_SLOTS = {
    3: [(10, 0), (16, 30), (20, 45)],
    4: [(9, 15), (13, 0), (18, 15), (21, 30)],
}


def build_schedule(
    clip_paths: List[Path],
    per_day: int = 4,
    start_date: datetime | None = None,
    timezone_name: str = "UTC",
    platforms: List[str] | None = None,
    campaign_slug: str = "",
) -> List[Dict[str, Any]]:
    """Assign clips across staggered peak daily slots (3 or 4 clips/day)."""
    if per_day not in (3, 4):
        raise ValueError("`per_day` must be 3 or 4 to follow Viral ASAP optimal daily cadence.")
    if not clip_paths:
        return []

    tz = ZoneInfo(timezone_name)
    now_local = start_date.astimezone(tz) if start_date else datetime.now(tz)
    base_day = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
    slots = PEAK_SLOTS[per_day]
    target_platforms = platforms or ["youtube_shorts", "instagram_reels", "tiktok"]

    entries: List[Dict[str, Any]] = []
    slot_idx = 0
    day_offset = 0

    for idx, clip_path in enumerate(clip_paths, start=1):
        # Advance to next future slot
        while True:
            hour, minute = slots[slot_idx]
            candidate_dt = base_day + timedelta(days=day_offset, hours=hour, minutes=minute)
            slot_idx += 1
            if slot_idx >= len(slots):
                slot_idx = 0
                day_offset += 1
            if candidate_dt > now_local + timedelta(minutes=10):
                break

        entries.append(
            {
                "index": idx,
                "clip_id": clip_path.stem,
                "file_path": str(clip_path.resolve()),
                "scheduled_at": candidate_dt.isoformat(),
                "timezone": timezone_name,
                "platforms": target_platforms,
                "campaign_slug": campaign_slug or None,
                "status": "queued",
                "published_urls": {},
                "submitted_to_bounty": False,
            }
        )

    return entries


def save_schedule(entries: List[Dict[str, Any]], out_dir: Path) -> Dict[str, Path]:
    """Write schedule.json, schedule.md, and initialize submissions.json."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "schedule.json"
    md_path = out_dir / "schedule.md"
    submissions_path = out_dir / "submissions.json"

    json_path.write_text(json.dumps(entries, indent=2), encoding="utf-8")

    lines = [
        "# Viral ASAP Publishing Schedule (3–4 Clips/Day)",
        "",
        "| # | Clip | Scheduled Time | Platforms | Campaign | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for e in entries:
        plats = ", ".join(e["platforms"])
        camp = e.get("campaign_slug") or "-"
        lines.append(
            f"| {e['index']} | `{e['clip_id']}` | `{e['scheduled_at']}` | {plats} | {camp} | {e['status']} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if not submissions_path.exists():
        submissions = [
            {
                "clip_id": e["clip_id"],
                "campaign_slug": e.get("campaign_slug"),
                "published_urls": {},
                "submitted_to_whop_or_vyro": False,
            }
            for e in entries
        ]
        submissions_path.write_text(json.dumps(submissions, indent=2), encoding="utf-8")

    return {
        "schedule_json": json_path,
        "schedule_md": md_path,
        "submissions_json": submissions_path,
    }
