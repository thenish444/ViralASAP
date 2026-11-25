"""Video download, local file import, and transcript/caption extraction."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List


_TIMESTAMP_RE = re.compile(
    r"(?P<start>(?:\d{2}:)?\d{2}:\d{2}[.,]\d{3})\s*-->\s*(?P<end>(?:\d{2}:)?\d{2}:\d{2}[.,]\d{3})"
)
_TAG_RE = re.compile(r"<[^>]+>")


def _to_seconds(ts: str) -> float:
    ts = ts.replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 2:
        hours = 0.0
        mins, secs = float(parts[0]), float(parts[1])
    else:
        hours, mins, secs = float(parts[0]), float(parts[1]), float(parts[2])
    return round(hours * 3600.0 + mins * 60.0 + secs, 3)


def parse_subtitle_file(sub_path: Path) -> List[Dict[str, Any]]:
    """Parse .vtt or .srt subtitle files into deduplicated {start, end, text} segments."""
    raw = sub_path.read_text(encoding="utf-8", errors="ignore")
    segments: List[Dict[str, Any]] = []
    lines = raw.splitlines()
    i = 0
    while i < len(lines):
        match = _TIMESTAMP_RE.search(lines[i])
        if not match:
            i += 1
            continue
        start_sec = _to_seconds(match.group("start"))
        end_sec = _to_seconds(match.group("end"))
        i += 1
        text_lines: List[str] = []
        while i < len(lines) and lines[i].strip():
            cleaned = _TAG_RE.sub("", lines[i]).strip()
            if cleaned and not cleaned.isdigit():
                text_lines.append(cleaned)
            i += 1
        text = re.sub(r"\s+", " ", " ".join(text_lines)).strip()
        if not text:
            continue
        # YouTube auto-VTT often repeats rolling lines; deduplicate consecutive overlaps.
        if segments and segments[-1]["text"] == text:
            segments[-1]["end"] = max(segments[-1]["end"], end_sec)
            continue
        if segments and text.startswith(segments[-1]["text"]) and len(text) > len(segments[-1]["text"]):
            segments[-1]["text"] = text
            segments[-1]["end"] = max(segments[-1]["end"], end_sec)
            continue
        segments.append({"start": start_sec, "end": end_sec, "text": text})
    return segments


def transcribe_with_faster_whisper(media_path: Path, model_size: str = "base") -> List[Dict[str, Any]]:
    """Optional local transcription via faster-whisper when subtitles are unavailable."""
    from faster_whisper import WhisperModel  # type: ignore

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    raw_segments, _ = model.transcribe(str(media_path), word_timestamps=True)
    segments: List[Dict[str, Any]] = []
    for seg in raw_segments:
        words = [
            {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for w in (seg.words or [])
            if w.word.strip()
        ]
        segments.append(
            {
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text.strip(),
                "words": words,
            }
        )
    return segments


def ingest_source(
    source: str,
    workspace: Path,
    max_height: int = 1080,
    use_whisper_fallback: bool = True,
) -> Dict[str, Any]:
    """Download a URL with yt-dlp (or import a local video) and extract transcript JSON."""
    downloads_dir = workspace / "downloads"
    downloads_dir.mkdir(parents=True, exist_ok=True)

    candidate_local = Path(source)
    if candidate_local.exists():
        stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", candidate_local.stem)
        target_dir = downloads_dir / stem
        target_dir.mkdir(parents=True, exist_ok=True)
        dest_video = target_dir / candidate_local.name
        if candidate_local.resolve() != dest_video.resolve():
            shutil.copy2(candidate_local, dest_video)

        segments: List[Dict[str, Any]] = []
        for ext in (".vtt", ".srt"):
            sidecar = candidate_local.with_suffix(ext)
            if sidecar.exists():
                segments = parse_subtitle_file(sidecar)
                break
        if not segments and use_whisper_fallback:
            try:
                segments = transcribe_with_faster_whisper(dest_video)
            except ImportError:
                segments = []

        transcript_path = target_dir / "transcript.json"
        transcript_path.write_text(json.dumps(segments, indent=2), encoding="utf-8")
        meta = {
            "id": stem,
            "title": candidate_local.stem,
            "source": str(candidate_local.resolve()),
            "video_path": str(dest_video.resolve()),
            "transcript_path": str(transcript_path.resolve()),
            "segment_count": len(segments),
        }
        meta_path = target_dir / "metadata.json"
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return meta

    # Remote URL via yt-dlp
    probe_cmd = ["yt-dlp", "--dump-single-json", "--skip-download", "--no-warnings", source]
    probe = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    info = json.loads(probe.stdout)
    video_id = str(info.get("id") or "video")
    target_dir = downloads_dir / video_id
    target_dir.mkdir(parents=True, exist_ok=True)

    out_template = str(target_dir / "%(id)s.%(ext)s")
    dl_cmd = [
        "yt-dlp",
        "-f",
        f"bv*[height<={max_height}][ext=mp4]+ba[ext=m4a]/b[height<={max_height}]/b",
        "--merge-output-format",
        "mp4",
        "--write-subs",
        "--write-auto-subs",
        "--sub-langs",
        "en.*,en",
        "--sub-format",
        "vtt/srt/best",
        "-o",
        out_template,
        source,
    ]
    subprocess.run(dl_cmd, check=True)

    video_files = sorted(target_dir.glob(f"{video_id}*.mp4")) or sorted(target_dir.glob("*.mp4"))
    if not video_files:
        raise FileNotFoundError(f"Download finished but no MP4 found in {target_dir}")
    video_path = video_files[0]

    sub_files = sorted(target_dir.glob("*.vtt")) + sorted(target_dir.glob("*.srt"))
    segments = parse_subtitle_file(sub_files[0]) if sub_files else []
    if not segments and use_whisper_fallback:
        try:
            segments = transcribe_with_faster_whisper(video_path)
        except ImportError:
            segments = []

    transcript_path = target_dir / "transcript.json"
    transcript_path.write_text(json.dumps(segments, indent=2), encoding="utf-8")

    meta = {
        "id": video_id,
        "title": info.get("title", video_id),
        "channel": info.get("channel") or info.get("uploader"),
        "duration": info.get("duration"),
        "view_count": info.get("view_count"),
        "source": source,
        "video_path": str(video_path.resolve()),
        "transcript_path": str(transcript_path.resolve()),
        "segment_count": len(segments),
    }
    meta_path = target_dir / "metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta
