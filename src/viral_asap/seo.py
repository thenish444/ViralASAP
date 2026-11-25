"""Platform-specific SEO metadata generator for Shorts, Reels, TikTok, and X."""

from __future__ import annotations

import re
from typing import Any, Dict, List


def _clean_tags(raw_tags: List[str]) -> List[str]:
    seen = set()
    cleaned: List[str] = []
    for tag in raw_tags:
        slug = re.sub(r"[^a-zA-Z0-9_]", "", tag.lstrip("#").replace(" ", ""))
        if not slug:
            continue
        lower = slug.lower()
        if lower in seen:
            continue
        seen.add(lower)
        cleaned.append(f"#{slug}")
    return cleaned


def _keyword_tokens(topic: str) -> List[str]:
    words = [w for w in re.split(r"[^a-zA-Z0-9]+", topic) if len(w) >= 3]
    joined = "".join(w.capitalize() for w in words[:3])
    tokens = [joined] if joined else []
    tokens.extend(w.lower() for w in words[:4])
    return tokens


def generate_seo_package(
    topic: str,
    hook_line: str,
    platforms: List[str] | None = None,
    required_hashtags: List[str] | None = None,
    required_mentions: List[str] | None = None,
    cta: str = "Would you do the same? Drop your take below.",
) -> Dict[str, Any]:
    """Generate platform-tuned titles, captions, hashtags, cover hooks, and pinned comments."""
    platforms = [p.lower() for p in (platforms or ["youtube", "instagram", "tiktok"])]
    req_tags = _clean_tags(required_hashtags or [])
    req_mentions = [m if m.startswith("@") else f"@{m}" for m in (required_mentions or [])]
    topic_tags = _keyword_tokens(topic)

    hook_clean = hook_line.strip().rstrip(".") or topic.strip()
    yt_title_base = f"{hook_clean[:48]} ({topic.strip()[:16]})" if len(hook_clean) < 42 else hook_clean[:52]
    yt_title = f"{yt_title_base} #Shorts"[:100]

    cover_words = " ".join(hook_clean.upper().split()[:5])
    mentions_str = (" " + " ".join(req_mentions)) if req_mentions else ""

    package: Dict[str, Any] = {
        "topic": topic,
        "hook_line": hook_clean,
        "cover_hook_text": cover_words,
        "platforms": {},
    }

    if "youtube" in platforms:
        yt_tags = _clean_tags(["Shorts", "Viral", *topic_tags, *req_tags])[:7]
        package["platforms"]["youtube_shorts"] = {
            "title": yt_title,
            "description": (
                f"{hook_clean}\n\n"
                f"Topic: {topic}{mentions_str}\n"
                f"{cta}\n\n"
                f"{' '.join(yt_tags)}"
            ),
            "tags": [t.lstrip("#") for t in yt_tags],
            "pinned_comment": cta,
            "made_for_kids": False,
        }

    if "instagram" in platforms:
        ig_tags = _clean_tags([*req_tags, *topic_tags, "Reels", "ViralReels", "Explore", "Trending"])[:10]
        package["platforms"]["instagram_reels"] = {
            "cover_text": cover_words,
            "caption": (
                f"{hook_clean}{mentions_str}\n\n"
                f"Save this & send to a friend who needs to see it.\n"
                f"{cta}\n\n"
                f"{' '.join(ig_tags)}"
            ),
            "hashtags": ig_tags,
            "share_to_feed": True,
        }

    if "tiktok" in platforms:
        tt_tags = _clean_tags([*req_tags, *topic_tags, "fyp", "viral", "foryou"])[:6]
        package["platforms"]["tiktok"] = {
            "cover_text": cover_words,
            "caption": f"{topic}: {hook_clean[:85]}{mentions_str} {' '.join(tt_tags)}".strip(),
            "hashtags": tt_tags,
            "allow_duet": True,
            "allow_stitch": True,
        }

    if "x" in platforms or "twitter" in platforms:
        x_tags = _clean_tags([*req_tags, *topic_tags[:2]])[:3]
        package["platforms"]["x"] = {
            "post_text": f"{hook_clean[:180]}{mentions_str}\n\n{cta} {' '.join(x_tags)}".strip()[:280],
        }

    if "facebook" in platforms:
        fb_tags = _clean_tags([*req_tags, *topic_tags, "Reels", "Viral"])[:6]
        package["platforms"]["facebook_reels"] = {
            "description": f"{hook_clean}{mentions_str}\n\n{cta}\n{' '.join(fb_tags)}",
        }

    return package
