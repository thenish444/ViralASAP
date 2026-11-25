"""Audio & voiceover pipeline: original audio, user voiceover, and VoiceStudio cloning."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path


def _mix_audio_track(
    video_path: Path,
    voice_path: Path,
    output_path: Path,
    duck_bg: float = 0.2,
    normalize: bool = True,
) -> Path:
    """Mux or mix a voiceover track into video_path, optionally ducking original audio."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    has_bg_audio = bool(probe.stdout.strip())

    if has_bg_audio and duck_bg > 0.0:
        loudnorm = ",loudnorm=I=-14:TP=-1.5:LRA=11" if normalize else ""
        filter_complex = (
            f"[0:a]volume={duck_bg:.2f}[bg];"
            f"[1:a]volume=1.0[vo];"
            f"[bg][vo]amix=inputs=2:duration=first:dropout_transition=2{loudnorm}[aout]"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(voice_path),
            "-filter_complex",
            filter_complex,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(output_path),
        ]
    else:
        af = ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11"] if normalize else []
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(voice_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            *af,
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(output_path),
        ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def _find_voicestudio() -> str | None:
    found = shutil.which("voicestudio")
    if found:
        return found
    local_bin = Path.home() / ".local" / "bin" / "voicestudio"
    return str(local_bin) if local_bin.exists() else None


def synthesize_voicestudio(
    script_text: str,
    output_audio: Path,
    voice_profile: str = "Narrator",
    clone_sample: Path | None = None,
) -> Path:
    """Synthesize speech using local VoiceStudio CLI (or ElevenLabs fallback if configured)."""
    output_audio.parent.mkdir(parents=True, exist_ok=True)
    vs_bin = _find_voicestudio()
    if vs_bin:
        if clone_sample is not None:
            if not clone_sample.exists():
                raise FileNotFoundError(f"Clone sample audio not found: {clone_sample}")
            subprocess.run(
                [vs_bin, "voices", "clone", "--name", voice_profile, "--audio", str(clone_sample)],
                check=False,
                capture_output=True,
            )
        cmd = [
            vs_bin,
            "speak",
            script_text,
            "--voice",
            voice_profile,
            "-o",
            str(output_audio),
            "--overwrite",
        ]
        subprocess.run(cmd, check=True)
        return output_audio

    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if api_key:
        voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        payload = json.dumps(
            {
                "text": script_text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {"stability": 0.45, "similarity_boost": 0.78},
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            output_audio.write_bytes(resp.read())
        return output_audio

    raise RuntimeError(
        "VoiceStudio CLI (`voicestudio`) is not installed and ELEVENLABS_API_KEY is not set. "
        "Install local VoiceStudio with `pip install voicestudio-cli` (or `uvx voicestudio-mcp`), "
        "or switch to `--mode user-voice` / `--mode original`."
    )


def apply_voice_mode(
    clip_path: Path,
    output_path: Path,
    mode: str = "original",
    normalize: bool = True,
    voice_file: Path | None = None,
    script_text: str | None = None,
    voice_profile: str = "Narrator",
    clone_sample: Path | None = None,
    duck_bg: float = 0.2,
) -> Path:
    """Apply one of three audio modes: original, user-voice, or voicestudio."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    mode = mode.lower().strip()

    if mode == "original":
        if not normalize:
            shutil.copy2(clip_path, output_path)
            return output_path
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(clip_path),
            "-c:v",
            "copy",
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(output_path),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return output_path

    if mode == "user-voice":
        if voice_file is None or not voice_file.exists():
            raise FileNotFoundError("`--voice-file` must point to an existing audio file for `user-voice` mode.")
        return _mix_audio_track(clip_path, voice_file, output_path, duck_bg=duck_bg, normalize=normalize)

    if mode == "voicestudio":
        if not script_text or not script_text.strip():
            raise ValueError("`--script` or `--script-file` is required for `voicestudio` mode.")
        synth_audio = output_path.parent / f"{output_path.stem}_voicestudio.wav"
        synthesize_voicestudio(
            script_text=script_text.strip(),
            output_audio=synth_audio,
            voice_profile=voice_profile,
            clone_sample=clone_sample,
        )
        return _mix_audio_track(clip_path, synth_audio, output_path, duck_bg=duck_bg, normalize=normalize)

    raise ValueError(f"Unsupported audio mode '{mode}'. Choose: original, user-voice, or voicestudio.")
