"""lay out the numbered frame sequence as symlinks into the cache."""
from __future__ import annotations

import os
import shutil
from typing import List

from . import prepare
from .schedule import Cut


def build_frames(
    total_frames: int,
    cuts: List[Cut],
    images: List[str],
    w: int,
    h: int,
    cache_dir: str,
    frames_dir: str,
) -> None:
    src: List[str] = [None] * total_frames
    for c in cuts:
        path = prepare.scaled_path(cache_dir, images[c.img], w, h)
        for f in range(c.start, min(c.start + c.n, total_frames)):
            src[f] = path

    last = None
    for f in range(total_frames):
        if src[f] is None:
            src[f] = last
        last = src[f]

    if os.path.isdir(frames_dir):
        shutil.rmtree(frames_dir)
    os.makedirs(frames_dir, exist_ok=True)

    for f in range(total_frames):
        link = os.path.join(frames_dir, f"{f:05d}.jpg")
        os.symlink(os.path.abspath(src[f]), link)
