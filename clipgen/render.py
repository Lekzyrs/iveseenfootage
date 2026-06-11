"""final ffmpeg pass: frame sequence plus audio segment to mp4."""
from __future__ import annotations

import os
import subprocess


def render(
    frames_dir: str,
    fps: int,
    audio_path: str,
    start: float,
    duration: float,
    out_path: str,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-stats",
        "-framerate", str(fps),
        "-start_number", "0",
        "-i", os.path.join(frames_dir, "%05d.jpg"),
        "-ss", f"{start}", "-t", f"{duration}",
        "-i", audio_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-r", str(fps),
        "-shortest",
        out_path,
    ]
    subprocess.run(cmd, check=True)


def probe_output(out_path: str) -> str:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-show_entries", "stream=codec_type,codec_name,width,height",
            "-of", "default=noprint_wrappers=1",
            out_path,
        ],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return out
