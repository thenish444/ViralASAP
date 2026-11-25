"""Unified CLI for Viral ASAP."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from . import campaigns, doctor, ingest, moments, render, scheduler, seo, trends, voice


def _cmd_doctor(args: argparse.Namespace) -> int:
    statuses = doctor.check_environment()
    report = doctor.format_report(statuses, show_hints=args.fix_hints)
    print(json.dumps(report, indent=2))
    return 0


def _cmd_campaign(args: argparse.Namespace) -> int:
    ws = Path(args.workspace)
    if args.campaign_action == "init":
        brief = campaigns.CampaignBrief(
            name=args.name,
            slug=campaigns.slugify(args.name),
            platform=args.platform,
            cpm_usd=args.cpm,
            min_views_payout=args.min_views,
            tier1_required_pct=args.tier1_pct,
            no_watermarks=not args.allow_watermarks,
            required_hashtags=args.hashtag or [],
            required_mentions=args.mention or [],
            source_urls=args.source_url or [],
            notes=args.notes or "",
        )
        out = campaigns.save_campaign(brief, ws)
        print(json.dumps({"saved": str(out), "slug": brief.slug}, indent=2))
        return 0

    if args.campaign_action == "list":
        items = [vars(c) for c in campaigns.list_campaigns(ws)]
        print(json.dumps(items, indent=2))
        return 0

    return 1


def _cmd_discover(args: argparse.Namespace) -> int:
    doctor.ensure_yt_dlp(auto_install=args.auto_install)
    results = trends.discover_youtube_videos(
        query=args.query,
        search_pool=args.pool,
        top_n=args.limit,
        min_views=args.min_views,
        min_duration_sec=args.min_duration,
    )
    print(json.dumps(results, indent=2))
    return 0


def _cmd_ingest(args: argparse.Namespace) -> int:
    if not Path(args.source).exists():
        doctor.ensure_yt_dlp(auto_install=args.auto_install)
    meta = ingest.ingest_source(
        source=args.source,
        workspace=Path(args.out),
        max_height=args.max_height,
        use_whisper_fallback=not args.no_whisper,
    )
    print(json.dumps(meta, indent=2))
    return 0


def _cmd_moments(args: argparse.Namespace) -> int:
    specs = moments.export_clip_specs(
        metadata_path=Path(args.metadata),
        workspace=Path(args.workspace),
        min_sec=args.min_sec,
        max_sec=args.max_sec,
        top_n=args.top,
        cut_clips=not args.no_cut,
    )
    print(json.dumps(specs, indent=2))
    return 0


def _cmd_voice(args: argparse.Namespace) -> int:
    clip = Path(args.clip)
    out = Path(args.out) if args.out else clip.with_name(f"{clip.stem}_voiced.mp4")
    script_text = args.script
    if args.script_file:
        script_text = Path(args.script_file).read_text(encoding="utf-8")

    result = voice.apply_voice_mode(
        clip_path=clip,
        output_path=out,
        mode=args.mode,
        normalize=args.normalize,
        voice_file=Path(args.voice_file) if args.voice_file else None,
        script_text=script_text,
        voice_profile=args.voice_profile,
        clone_sample=Path(args.clone_sample) if args.clone_sample else None,
        duck_bg=args.duck_bg,
    )
    print(json.dumps({"voiced_video": str(result), "mode": args.mode}, indent=2))
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    spec_path = Path(args.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out = (
        Path(args.out)
        if args.out
        else Path(args.workspace) / "renders" / f"{spec['clip_id']}_{args.engine}.mp4"
    )
    rendered = render.render_clip(spec_path=spec_path, output_path=out, engine=args.engine)
    print(json.dumps({"rendered_video": str(rendered), "engine": args.engine}, indent=2))
    return 0


def _cmd_seo(args: argparse.Namespace) -> int:
    pkg = seo.generate_seo_package(
        topic=args.topic,
        hook_line=args.hook,
        platforms=args.platforms,
        required_hashtags=args.hashtag,
        required_mentions=args.mention,
        cta=args.cta,
    )
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(pkg, indent=2), encoding="utf-8")
    print(json.dumps(pkg, indent=2))
    return 0


def _cmd_schedule(args: argparse.Namespace) -> int:
    clips_dir = Path(args.clips_dir)
    clip_paths = sorted(clips_dir.glob("*.mp4"))
    entries = scheduler.build_schedule(
        clip_paths=clip_paths,
        per_day=args.per_day,
        timezone_name=args.timezone,
        platforms=args.platforms,
        campaign_slug=args.campaign or "",
    )
    paths = scheduler.save_schedule(entries, Path(args.out_dir))
    print(
        json.dumps(
            {
                "scheduled_count": len(entries),
                "files": {k: str(v) for k, v in paths.items()},
            },
            indent=2,
        )
    )
    return 0


def _cmd_wizard(_: argparse.Namespace) -> int:
    """Interactive terminal prompt covering the 3 source modes and pipeline choices."""
    print("\n=== Viral ASAP Interactive Intake ===")
    print("Choose your clipping mode:")
    print("  1. Whop Content Rewards / Vyro Campaigns (Paid Clipping Bounties)")
    print("  2. Custom Topic, Footage, or YouTube Link")
    print("  3. Live Trending Topic Right Now (e.g. GTA 6, Panchayat, Harry Potter)")
    mode = input("Select [1/2/3]: ").strip() or "3"
    print("\nAudio / Voiceover Options:")
    print("  a) Original audio as-is")
    print("  b) Your own voiceover track")
    print("  c) VoiceStudio cloned voiceover")
    audio = input("Select [a/b/c]: ").strip().lower() or "a"
    engine = input("Render engine [hyperframes / remotion / ffmpeg] (default: hyperframes): ").strip() or "hyperframes"
    per_day = input("Clips per day to schedule [3 or 4] (default: 4): ").strip() or "4"
    print(
        json.dumps(
            {
                "source_mode": {"1": "whop_vyro", "2": "custom", "3": "trending"}.get(mode, "trending"),
                "audio_mode": {"a": "original", "b": "user-voice", "c": "voicestudio"}.get(audio, "original"),
                "render_engine": engine,
                "clips_per_day": int(per_day) if per_day in ("3", "4") else 4,
            },
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="viral-asap",
        description="Viral ASAP — Whop/Vyro, Custom & Trending Viral Clipping Toolkit",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check local dependencies (yt-dlp, ffmpeg, node, VoiceStudio)")
    p_doc.add_argument("--fix-hints", action="store_true", help="Include install hints")
    p_doc.set_defaults(func=_cmd_doctor)

    p_camp = sub.add_parser("campaign", help="Manage Whop / Vyro / Virlo campaign briefs")
    camp_sub = p_camp.add_subparsers(dest="campaign_action", required=True)
    p_camp_init = camp_sub.add_parser("init", help="Save a new campaign brief")
    p_camp_init.add_argument("--workspace", default="workspace")
    p_camp_init.add_argument("--platform", choices=["whop", "vyro", "virlo", "custom"], default="whop")
    p_camp_init.add_argument("--name", required=True)
    p_camp_init.add_argument("--cpm", type=float, default=2.0)
    p_camp_init.add_argument("--min-views", type=int, default=1000)
    p_camp_init.add_argument("--tier1-pct", type=int, default=0)
    p_camp_init.add_argument("--allow-watermarks", action="store_true")
    p_camp_init.add_argument("--hashtag", action="append")
    p_camp_init.add_argument("--mention", action="append")
    p_camp_init.add_argument("--source-url", action="append")
    p_camp_init.add_argument("--notes", default="")
    p_camp_init.set_defaults(func=_cmd_campaign)

    p_camp_list = camp_sub.add_parser("list", help="List saved campaigns")
    p_camp_list.add_argument("--workspace", default="workspace")
    p_camp_list.set_defaults(func=_cmd_campaign)

    p_disc = sub.add_parser("discover", help="Find and rank most engaged YouTube videos for a topic")
    p_disc.add_argument("query")
    p_disc.add_argument("--pool", type=int, default=12)
    p_disc.add_argument("--limit", type=int, default=6)
    p_disc.add_argument("--min-views", type=int, default=1000)
    p_disc.add_argument("--min-duration", type=int, default=90)
    p_disc.add_argument("--auto-install", action="store_true")
    p_disc.set_defaults(func=_cmd_discover)

    p_ing = sub.add_parser("ingest", help="Download URL via yt-dlp or import local video + captions")
    p_ing.add_argument("source")
    p_ing.add_argument("--out", default="workspace")
    p_ing.add_argument("--max-height", type=int, default=1080)
    p_ing.add_argument("--no-whisper", action="store_true")
    p_ing.add_argument("--auto-install", action="store_true")
    p_ing.set_defaults(func=_cmd_ingest)

    p_mom = sub.add_parser("moments", help="Detect viral hooks and export clip specs")
    p_mom.add_argument("metadata")
    p_mom.add_argument("--workspace", default="workspace")
    p_mom.add_argument("--min-sec", type=float, default=20.0)
    p_mom.add_argument("--max-sec", type=float, default=55.0)
    p_mom.add_argument("--top", type=int, default=4)
    p_mom.add_argument("--no-cut", action="store_true")
    p_mom.set_defaults(func=_cmd_moments)

    p_voice = sub.add_parser("voice", help="Apply original, user voiceover, or VoiceStudio cloned audio")
    p_voice.add_argument("--clip", required=True)
    p_voice.add_argument("--out")
    p_voice.add_argument("--mode", choices=["original", "user-voice", "voicestudio"], default="original")
    p_voice.add_argument("--normalize", action="store_true")
    p_voice.add_argument("--voice-file")
    p_voice.add_argument("--script")
    p_voice.add_argument("--script-file")
    p_voice.add_argument("--voice-profile", default="Narrator")
    p_voice.add_argument("--clone-sample")
    p_voice.add_argument("--duck-bg", type=float, default=0.2)
    p_voice.set_defaults(func=_cmd_voice)

    p_ren = sub.add_parser("render", help="Render clip spec via HyperFrames, Remotion, or FFmpeg")
    p_ren.add_argument("--spec", required=True)
    p_ren.add_argument("--engine", choices=["hyperframes", "remotion", "ffmpeg"], default="hyperframes")
    p_ren.add_argument("--workspace", default="workspace")
    p_ren.add_argument("--out")
    p_ren.set_defaults(func=_cmd_render)

    p_seo = sub.add_parser("seo", help="Generate SEO metadata for YouTube, Instagram, TikTok, and X")
    p_seo.add_argument("--topic", required=True)
    p_seo.add_argument("--hook", required=True)
    p_seo.add_argument("--platforms", nargs="+", default=["youtube", "instagram", "tiktok"])
    p_seo.add_argument("--hashtag", action="append")
    p_seo.add_argument("--mention", action="append")
    p_seo.add_argument("--cta", default="Would you do the same? Drop your take below.")
    p_seo.add_argument("--out")
    p_seo.set_defaults(func=_cmd_seo)

    p_sched = sub.add_parser("schedule", help="Schedule 3-4 clips/day across peak windows")
    p_sched.add_argument("--clips-dir", default="workspace/renders")
    p_sched.add_argument("--out-dir", default="workspace/schedule")
    p_sched.add_argument("--per-day", type=int, choices=[3, 4], default=4)
    p_sched.add_argument("--timezone", default="UTC")
    p_sched.add_argument("--platforms", nargs="+", default=["youtube_shorts", "instagram_reels", "tiktok"])
    p_sched.add_argument("--campaign", default="")
    p_sched.set_defaults(func=_cmd_schedule)

    p_wiz = sub.add_parser("wizard", help="Interactive intake prompt")
    p_wiz.set_defaults(func=_cmd_wizard)

    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))
