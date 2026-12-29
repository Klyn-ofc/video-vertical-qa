"""Video file checks via ffprobe: size, fps, bitrate, duration, audio."""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass


@dataclass
class VideoInfo:
    width: int
    height: int
    fps: float
    duration: float
    bitrate_mbps: float
    has_audio: bool


def probe(path: str) -> VideoInfo:
    out = subprocess.run(
        [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", path,
        ],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(out.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    fmt = data.get("format", {})

    fps = 0.0
    rate = video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1"
    try:
        num, den = rate.split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0

    bitrate = float(fmt.get("bit_rate") or video.get("bit_rate") or 0)
    return VideoInfo(
        width=int(video.get("width") or 0),
        height=int(video.get("height") or 0),
        fps=fps,
        duration=float(fmt.get("duration") or video.get("duration") or 0),
        bitrate_mbps=bitrate / 1_000_000,
        has_audio=any(s.get("codec_type") == "audio" for s in streams),
    )


def check_video(
    info: VideoInfo,
    width: int = 1080,
    height: int = 1920,
    min_bitrate_mbps: float = 5.0,
    max_duration: float = 180.0,
) -> list[str]:
    problems: list[str] = []
    if (info.width, info.height) != (width, height):
        problems.append(
            f"resolution {info.width}x{info.height}, expected {width}x{height} (9:16)"
        )
    if info.bitrate_mbps < min_bitrate_mbps:
        problems.append(
            f"bitrate {info.bitrate_mbps:.2f} Mbps < {min_bitrate_mbps} Mbps "
            "(platforms will recompress and it may look blurry)"
        )
    if info.duration <= 0:
        problems.append("could not read duration")
    elif info.duration > max_duration:
        problems.append(f"duration {info.duration:.1f}s > {max_duration}s")
    if not info.has_audio:
        problems.append("no audio track found")
    if info.fps and info.fps < 24:
        problems.append(f"frame rate {info.fps:.1f} fps < 24 fps")
    return problems
