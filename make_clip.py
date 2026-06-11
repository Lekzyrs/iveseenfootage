#!/usr/bin/env python3
"""cli for the i've seen footage clip generator."""
from __future__ import annotations

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from clipgen import assemble, prepare, probe, render, schedule

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff")
DEFAULT_AUDIO = "06. Death Grips - I've Seen Footage (Explicit).mp3"


def parse_size(value: str):
    w, h = str(value).lower().split("x")
    return int(w), int(h)


def find_images(images_dir: str):
    return [
        os.path.join(images_dir, name)
        for name in sorted(os.listdir(images_dir))
        if name.lower().endswith(IMAGE_EXTS)
    ]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="build a short montage from your photos in the "
                    "death grips - i've seen footage style.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--images", default="images", help="folder of photos")
    p.add_argument("--audio", default=DEFAULT_AUDIO, help="audio track")
    p.add_argument("--start", default="24", help="segment start (ss or m:ss)")
    p.add_argument("--duration", type=float, default=20.0, help="teaser length in seconds")
    p.add_argument("--fps", type=int, default=24, help="frames per second")
    p.add_argument("--size", type=parse_size, default="1440x1080",
                   help="frame size wxh (1080x1920 vertical, 1080x1080 square)")
    p.add_argument("--seed", type=int, default=1312, help="shuffle seed for photo order (reproducible)")
    p.add_argument("--ordered", action="store_true",
                   help="photos in filename order, no shuffle (--seed ignored)")
    p.add_argument("--hold", type=int, default=2,
                   help="frames per image; lower = faster cuts (cut rate = fps / hold; "
                        "at fps=24, hold=2 = 12 cuts/sec)")
    p.add_argument("--cache-dir", default="cache", help="cache of scaled/cropped frames")
    p.add_argument("--frames-dir", default="frames", help="frame symlink directory")
    p.add_argument("--out", default="out/iveseenfootage_teaser.mp4", help="output file")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    w, h = args.size
    fps = args.fps
    hold = max(1, args.hold)
    t0 = time.time()

    if not os.path.isdir(args.images):
        print(f"[!] no images folder: {args.images}", file=sys.stderr)
        return 2
    images = find_images(args.images)
    if not images:
        print(f"[!] no images in {args.images} ({', '.join(IMAGE_EXTS)})", file=sys.stderr)
        return 2
    if not os.path.isfile(args.audio):
        print(f"[!] no audio file: {args.audio}", file=sys.stderr)
        return 2

    start = probe.parse_time(args.start)
    total = probe.audio_duration(args.audio)
    if start >= total:
        print(f"[!] start={start}s is past the track length {total:.1f}s", file=sys.stderr)
        return 2
    duration = min(args.duration, total - start)
    total_frames = max(1, round(duration * fps))

    print(f"[probe] {len(images)} images | track {total:.1f}s | "
          f"segment {start:.1f}–{start + duration:.1f}s | {total_frames} frames @ {fps}fps")

    cuts = schedule.build(total_frames, len(images), args.seed, hold, ordered=args.ordered)
    used = schedule.used_images(cuts)
    order_note = "ordered" if args.ordered else f"shuffled seed={args.seed}"
    print(f"[schedule] cuts: {len(cuts)} of {hold} frames (~{fps / hold:.0f} cuts/sec) | "
          f"images: {len(used)} | {order_note}")

    rendered = prepare.build_cache(images, used, w, h, args.cache_dir)
    print(f"[prepare] new frames scaled: {rendered} (cache: {args.cache_dir})")

    assemble.build_frames(total_frames, cuts, images, w, h, args.cache_dir, args.frames_dir)
    print(f"[assemble] frame symlinks laid out: {total_frames}")

    print(f"[render] encoding -> {args.out}")
    render.render(args.frames_dir, fps, args.audio, start, duration, args.out)

    print(f"[ok] done in {time.time() - t0:.1f}s")
    print("[verify] " + render.probe_output(args.out).replace("\n", " | "))
    print("[!] fast cuts — may trigger a photosensitive reaction. "
          "slower: --hold 4 (or more).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
