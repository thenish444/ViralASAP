"""Viral hook & high-retention moment detection plus 9:16 ffmpeg subclipping."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List


HOOK_PATTERNS = [
    re.compile(r"\?$", re.IGNORECASE),
    re.compile(r"\b(nobody|never|secret|truth|mistake|stop|why|how|wait|insane|craziest|actually)\b", re.I),
    re.compile(r"\b(\d+%|\$\d+|\d+x|million|billion|first time|day \d+)\b", re.I),
    re.compile(r"\b(unpopular opinion|here is why|let me tell you|the problem with|this is why)\b", re.I),
]

WEAK_OPENER_RE = re.compile(
    r"^(hey guys|welcome back|hello everyone|what is up|so yeah|um+|uh+)\b", re.IGNORECASE
)


@dataclass
class MomentCandidate:
    clip_id: str
    start: float
    end: float
    duration: float
    hook_line: str
    score: float
    word_count: int
    captions: List[Dict[str, Any]]


def score_hook_text(text: str, duration: float, word_count: int) -> float:
    """Heuristically rank a candidate window on opening hook strength and pacing."""
    if duration <= 0:
        return 0.0
    score = 20.0
    first_sentence = re.split(r"[.!?]", text.strip())[0]
    for pattern in HOOK_PATTERNS:
        if pattern.search(first_sentence):
            score += 14.0
        elif pattern.search(text):
            score += 6.0

    if WEAK_OPENER_RE.search(first_sentence.strip()):
        score -= 18.0

    # Ideal spoken pace for shorts: ~2.3 to 3.6 words/sec
    wps = word_count / duration
    if 2.2 <= wps <= 3.8:
        score += 15.0
    elif 1.5 <= wps < 2.2:
        score += 6.0

    # Sweet-spot duration: 24s to 48s
    if 24.0 <= duration <= 48.0:
        score += 12.0
    elif 18.0 <= duration <= 58.0:
        score += 5.0

    return round(max(0.0, score), 2)


def find_viral_moments(
    segments: List[Dict[str, Any]],
    video_id: str = "clip",
    min_sec: float = 20.0,
    max_sec: float = 55.0,
    top_n: int = 4,
) -> List[MomentCandidate]:
    """Build non-overlapping high-retention candidate windows from transcript segments."""
    if not segments:
        return []

    raw_candidates: List[MomentCandidate] = []
    n = len(segments)
    for i in range(n):
        start = float(segments[i]["start"])
        window_segs: List[Dict[str, Any]] = []
        for j in range(i, n):
            end = float(segments[j]["end"])
            dur = end - start
            if dur > max_sec:
                break
            window_segs.append(segments[j])
            if dur >= min_sec:
                full_text = " ".join(s["text"] for s in window_segs).strip()
                word_count = len(full_text.split())
                score = score_hook_text(full_text, dur, word_count)
                rel_captions = [
                    {
                        "start": round(float(s["start"]) - start, 3),
                        "end": round(float(s["end"]) - start, 3),
                        "text": s["text"],
                    }
                    for s in window_segs
                ]
                hook_line = window_segs[0]["text"][:80].strip()
                raw_candidates.append(
                    MomentCandidate(
                        clip_id=f"{video_id}_clip",
                        start=round(start, 3),
                        end=round(end, 3),
                        duration=round(dur, 3),
                        hook_line=hook_line,
                        score=score,
                        word_count=word_count,
                        captions=rel_captions,
                    )
                )

    # Fallback if total video is shorter than min_sec
    if not raw_candidates:
        start = float(segments[0]["start"])
        end = float(segments[-1]["end"])
        dur = max(1.0, end - start)
        full_text = " ".join(s["text"] for s in segments).strip()
        rel_captions = [
            {
                "start": round(float(s["start"]) - start, 3),
                "end": round(float(s["end"]) - start, 3),
                "text": s["text"],
            }
            for s in segments
        ]
        raw_candidates.append(
            MomentCandidate(
                clip_id=f"{video_id}_clip_01",
                start=round(start, 3),
                end=round(end, 3),
                duration=round(dur, 3),
                hook_line=segments[0]["text"][:80].strip(),
                score=score_hook_text(full_text, dur, len(full_text.split())),
                word_count=len(full_text.split()),
                captions=rel_captions,
            )
        )
        return raw_candidates[:1]

    # Greedy non-overlapping selection (allow at most 20% overlap)
    raw_candidates.sort(key=lambda c: c.score, reverse=True)
    selected: List[MomentCandidate] = []
    for cand in raw_candidates:
        overlaps = any(
            max(0.0, min(cand.end, s.end) - max(cand.start, s.start)) > 0.2 * cand.duration
            for s in selected
        )
        if overlaps:
            continue
        idx = len(selected) + 1
        cand.clip_id = f"{video_id}_clip_{idx:02d}"
        selected.append(cand)
        if len(selected) >= top_n:
            break

    return selected


def cut_vertical_subclip(
    video_path: Path,
    start: float,
    end: float,
    output_path: Path,
    layout: str = "blur-pad",
) -> Path:
    """Cut [start, end] from source video and format cleanly to 1080x1920 MP4."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    duration = max(0.5, end - start)

    if layout == "center-crop":
        vf = "crop=ih*9/16:ih,scale=1080:1920,setsar=1"
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-t",
            f"{duration:.3f}",
            "-i",
            str(video_path),
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(output_path),
        ]
    else:
        # Blurred 9:16 ambient background + crisp centered foreground (works on both 16:9 and 9:16)
        filter_complex = (
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,boxblur=24:6[bg];"
            "[0:v]scale=1080:-2:force_original_aspect_ratio=decrease[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-t",
            f"{duration:.3f}",
            "-i",
            str(video_path),
            "-filter_complex",
            filter_complex,
            "-map",
            "[v]",
            "-map",
            "0:a?",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(output_path),
        ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def export_clip_specs(
    metadata_path: Path,
    workspace: Path,
    min_sec: float = 20.0,
    max_sec: float = 55.0,
    top_n: int = 4,
    cut_clips: bool = True,
) -> List[Dict[str, Any]]:
    """Detect moments from metadata.json + transcript.json and write per-clip spec.json files."""
    meta = json.loads(metadata_path.read_text(encoding="utf-8"))
    transcript_path = Path(meta["transcript_path"])
    video_path = Path(meta["video_path"])
    segments = json.loads(transcript_path.read_text(encoding="utf-8"))

    moments = find_viral_moments(
        segments=segments,
        video_id=str(meta["id"]),
        min_sec=min_sec,
        max_sec=max_sec,
        top_n=top_n,
    )

    specs: List[Dict[str, Any]] = []
    for moment in moments:
        clip_dir = workspace / "clips" / moment.clip_id
        clip_dir.mkdir(parents=True, exist_ok=True)
        raw_clip_path = clip_dir / "raw_vertical.mp4"
        if cut_clips and video_path.exists():
            cut_vertical_subclip(video_path, moment.start, moment.end, raw_clip_path)

        spec = {
            **asdict(moment),
            "source_video": str(video_path),
            "raw_vertical_video": str(raw_clip_path),
            "title": meta.get("title", moment.clip_id),
            "audio_mode": "original",
            "handle": "@ViralASAP",
        }
        spec_path = clip_dir / "spec.json"
        spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
        specs.append({"spec_path": str(spec_path), **spec})
    return specs
