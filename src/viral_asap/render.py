"""Video rendering orchestrator for HyperFrames, Remotion, and fast FFmpeg."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List


REPO_ROOT = Path(__file__).resolve().parents[2]
HYPERFRAMES_DIR = REPO_ROOT / "engines" / "hyperframes"
REMOTION_DIR = REPO_ROOT / "engines" / "remotion"


def _format_ass_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        cs = 99
    return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"


def write_ass_subtitles(captions: List[Dict[str, Any]], out_ass: Path, hook_line: str = "") -> Path:
    """Generate clean 1080x1920 styled ASS subtitles for FFmpeg burn-in."""
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Caption,Arial,64,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,380,1\n"
        "Style: Hook,Arial,54,&H0000E5FF,&H00FFFFFF,&H00000000,&H99000000,-1,0,0,0,100,100,0,0,3,4,0,8,90,90,180,1\n"
        "\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events: List[str] = []
    if hook_line.strip():
        safe_hook = hook_line.replace("\n", " ").strip()[:72]
        events.append(f"Dialogue: 1,0:00:00.00,0:00:04.00,Hook,,0,0,0,,{safe_hook}")
    for cap in captions:
        start = _format_ass_time(float(cap["start"]))
        end = _format_ass_time(float(cap["end"]))
        text = str(cap["text"]).replace("\n", " ").strip()
        if text:
            events.append(f"Dialogue: 0,{start},{end},Caption,,0,0,0,,{text}")

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def _format_srt_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    ms = int(round((seconds - int(seconds)) * 1000))
    if ms >= 1000:
        ms = 999
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def write_srt_subtitles(captions: List[Dict[str, Any]], out_srt: Path) -> Path:
    """Generate clean SRT subtitles as a portable subtitle sidecar or mov_text track."""
    blocks: List[str] = []
    for idx, cap in enumerate(captions, start=1):
        start = _format_srt_time(float(cap["start"]))
        end = _format_srt_time(float(cap["end"]))
        text = str(cap["text"]).replace("\n", " ").strip()
        if text:
            blocks.append(f"{idx}\n{start} --> {end}\n{text}\n")
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def _ffmpeg_has_ass_filter() -> bool:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, check=False)
    return any(" ass " in line for line in proc.stdout.splitlines())


def render_clip(
    spec_path: Path,
    output_path: Path,
    engine: str = "hyperframes",
) -> Path:
    """Render a clip spec.json using HyperFrames, Remotion, or FFmpeg fallback."""
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    video_input = Path(spec.get("voiced_video") or spec.get("raw_vertical_video") or spec["source_video"])
    if not video_input.exists():
        raise FileNotFoundError(f"Input video for render not found: {video_input}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    engine = engine.lower().strip()

    if engine == "hyperframes":
        work_dir = spec_path.parent / "hyperframes_build"
        if work_dir.exists():
            shutil.rmtree(work_dir)
        shutil.copytree(HYPERFRAMES_DIR, work_dir)
        staged_video = work_dir / "media.mp4"
        shutil.copy2(video_input, staged_video)
        staged_spec = {**spec, "mediaFile": "media.mp4"}
        (work_dir / "clip-spec.json").write_text(json.dumps(staged_spec, indent=2), encoding="utf-8")

        cmd = [
            "npx",
            "--yes",
            "hyperframes",
            "render",
            "-c",
            str(work_dir / "index.html"),
            "-o",
            str(output_path),
        ]
        subprocess.run(cmd, cwd=work_dir, check=True)
        return output_path

    if engine == "remotion":
        if not (REMOTION_DIR / "node_modules").exists():
            subprocess.run(["npm", "install"], cwd=REMOTION_DIR, check=True)
        staged_public = REMOTION_DIR / "public"
        staged_public.mkdir(parents=True, exist_ok=True)
        media_name = f"{spec['clip_id']}.mp4"
        shutil.copy2(video_input, staged_public / media_name)

        props_path = spec_path.parent / "remotion-props.json"
        props = {
            "mediaFile": media_name,
            "hookLine": spec.get("hook_line", ""),
            "handle": spec.get("handle", "@ViralASAP"),
            "durationInSec": float(spec.get("duration", 30.0)),
            "captions": spec.get("captions", []),
        }
        props_path.write_text(json.dumps(props, indent=2), encoding="utf-8")

        cmd = [
            "npx",
            "remotion",
            "render",
            "src/index.ts",
            "ViralShort",
            str(output_path),
            f"--props={props_path}",
        ]
        subprocess.run(cmd, cwd=REMOTION_DIR, check=True)
        return output_path

    if engine == "ffmpeg":
        ass_path = spec_path.parent / "captions.ass"
        srt_path = spec_path.parent / "captions.srt"
        captions = spec.get("captions", [])
        write_ass_subtitles(captions, ass_path, hook_line=spec.get("hook_line", ""))
        write_srt_subtitles(captions, srt_path)

        scale_pad = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
        if _ffmpeg_has_ass_filter():
            escaped_ass = str(ass_path).replace("\\", "/").replace(":", "\\:")
            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                str(video_input),
                "-vf",
                f"{scale_pad},ass='{escaped_ass}'",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "19",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(output_path),
            ]
        elif captions:
            # Embed clean mov_text subtitle stream when FFmpeg is built without libass
            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                str(video_input),
                "-i",
                str(srt_path),
                "-vf",
                scale_pad,
                "-map",
                "0:v:0",
                "-map",
                "0:a?",
                "-map",
                "1:s:0",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "19",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-c:s",
                "mov_text",
                str(output_path),
            ]
        else:
            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                str(video_input),
                "-vf",
                scale_pad,
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "19",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(output_path),
            ]
        subprocess.run(cmd, check=True, capture_output=True)
        return output_path

    raise ValueError(f"Unknown render engine '{engine}'. Choose: hyperframes, remotion, or ffmpeg.")
