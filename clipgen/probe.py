"""audio duration and time parsing."""
from __future__ import annotations

import subprocess


def parse_time(value) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    value = str(value).strip()
    if ":" in value:
        parts = value.split(":")
        if len(parts) == 2:
            m, s = parts
            return int(m) * 60 + float(s)
        if len(parts) == 3:
            h, m, s = parts
            return int(h) * 3600 + int(m) * 60 + float(s)
        raise ValueError(f"bad time format: {value!r}")
    return float(value)


def audio_duration(audio_path: str) -> float:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path,
        ],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return float(out)
