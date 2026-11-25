"""Environment diagnostics and tool installation helpers for Viral ASAP."""

from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from typing import List


@dataclass
class ToolStatus:
    name: str
    found: bool
    path: str | None
    required_for: str
    install_hint: str


def _which(cmd: str) -> str | None:
    return shutil.which(cmd)


def _python_module_exists(module_name: str) -> bool:
    try:
        __import__(module_name)
        return True
    except ImportError:
        return False


def check_environment() -> List[ToolStatus]:
    """Inspect local binaries and optional packages required by Viral ASAP."""
    checks: List[ToolStatus] = []

    yt_dlp_path = _which("yt-dlp")
    checks.append(
        ToolStatus(
            name="yt-dlp",
            found=yt_dlp_path is not None or _python_module_exists("yt_dlp"),
            path=yt_dlp_path or ("python-module:yt_dlp" if _python_module_exists("yt_dlp") else None),
            required_for="YouTube discovery & video/subtitle downloads",
            install_hint="brew install yt-dlp  # or: pip install yt-dlp",
        )
    )

    ffmpeg_path = _which("ffmpeg")
    checks.append(
        ToolStatus(
            name="ffmpeg",
            found=ffmpeg_path is not None,
            path=ffmpeg_path,
            required_for="Video cutting, 9:16 reframing, audio mixing & loudness",
            install_hint="brew install ffmpeg  # or apt install ffmpeg",
        )
    )

    node_path = _which("node")
    checks.append(
        ToolStatus(
            name="node",
            found=node_path is not None,
            path=node_path,
            required_for="HyperFrames & Remotion video rendering engines",
            install_hint="brew install node  # Node.js >= 22 recommended",
        )
    )

    npx_path = _which("npx")
    checks.append(
        ToolStatus(
            name="npx",
            found=npx_path is not None,
            path=npx_path,
            required_for="Running npx hyperframes / npx remotion",
            install_hint="Included with Node.js / npm",
        )
    )

    vs_path = _which("voicestudio")
    checks.append(
        ToolStatus(
            name="voicestudio",
            found=vs_path is not None,
            path=vs_path,
            required_for="Local VoiceStudio voice cloning & TTS narration",
            install_hint="pip install voicestudio-cli  # or: uvx voicestudio-mcp",
        )
    )

    fw_ok = _python_module_exists("faster_whisper")
    checks.append(
        ToolStatus(
            name="faster-whisper",
            found=fw_ok,
            path="python-module:faster_whisper" if fw_ok else None,
            required_for="Local speech-to-text when source video lacks captions",
            install_hint="pip install faster-whisper",
        )
    )

    return checks


def ensure_yt_dlp(auto_install: bool = False) -> str:
    """Return executable or module invocation for yt-dlp, installing if requested."""
    if _which("yt-dlp"):
        return "yt-dlp"
    if _python_module_exists("yt_dlp"):
        return f"{sys.executable} -m yt_dlp"
    if not auto_install:
        raise RuntimeError(
            "yt-dlp is not installed. Run `brew install yt-dlp` or `pip install yt-dlp`, "
            "or pass `--auto-install` to install yt-dlp into the active Python environment."
        )
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp"], check=True)
    return f"{sys.executable} -m yt_dlp"


def format_report(statuses: List[ToolStatus], show_hints: bool = True) -> dict:
    """Return structured JSON-serializable environment report."""
    return {
        "ready_core": all(s.found for s in statuses if s.name in {"yt-dlp", "ffmpeg"}),
        "ready_engines": all(s.found for s in statuses if s.name in {"node", "npx", "ffmpeg"}),
        "tools": [
            asdict(s) if show_hints else {k: v for k, v in asdict(s).items() if k != "install_hint"}
            for s in statuses
        ],
    }
