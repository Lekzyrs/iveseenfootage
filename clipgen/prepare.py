"""scale and crop each used image to the target size, cached as jpg."""
from __future__ import annotations

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List


def scaled_path(cache_dir: str, image_path: str, w: int, h: int) -> str:
    stem = os.path.splitext(os.path.basename(image_path))[0]
    return os.path.join(cache_dir, f"{stem}__{w}x{h}.jpg")


def _cover(w: int, h: int) -> str:
    return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"


def _render_one(image_path: str, dst: str, w: int, h: int) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", image_path,
            "-vf", _cover(w, h),
            "-frames:v", "1", "-q:v", "3",
            dst,
        ],
        check=True, capture_output=True,
    )


def build_cache(
    images: List[str],
    img_indices: List[int],
    w: int,
    h: int,
    cache_dir: str,
    workers: int = 0,
) -> int:
    os.makedirs(cache_dir, exist_ok=True)

    jobs = []
    for idx in img_indices:
        image_path = images[idx]
        dst = scaled_path(cache_dir, image_path, w, h)
        if not os.path.exists(dst):
            jobs.append((image_path, dst))

    workers = workers or max(2, (os.cpu_count() or 4))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_render_one, ip, dst, w, h) for ip, dst in jobs]
        for f in as_completed(futs):
            f.result()
    return len(jobs)
