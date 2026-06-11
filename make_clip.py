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
        description="клип в эстетике death grips — i've seen footage из своих фото.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--images", default="images", help="папка с изображениями")
    p.add_argument("--audio", default=DEFAULT_AUDIO, help="аудиофайл трека")
    p.add_argument("--start", default="24", help="старт сегмента (сс или м:сс)")
    p.add_argument("--duration", type=float, default=20.0, help="длина тизера, сек")
    p.add_argument("--fps", type=int, default=24, help="кадров в секунду")
    p.add_argument("--size", type=parse_size, default="1440x1080", help="шxв")
    p.add_argument("--seed", type=int, default=1312, help="сид раскладки (воспроизводимо)")
    p.add_argument("--ordered", action="store_true",
                   help="фото по порядку имён файлов, без перетасовки (--seed игнорируется)")
    p.add_argument("--hold", type=int, default=2,
                   help="кадров на картинку (ровный шаг; при fps=24 hold=2 = 12 смен/сек)")
    p.add_argument("--cache-dir", default="cache", help="кэш обработанных кадров")
    p.add_argument("--frames-dir", default="frames", help="каталог симлинков кадров")
    p.add_argument("--out", default="out/iveseenfootage_teaser.mp4", help="выходной файл")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    w, h = args.size
    fps = args.fps
    hold = max(1, args.hold)
    t0 = time.time()

    if not os.path.isdir(args.images):
        print(f"[!] нет папки с картинками: {args.images}", file=sys.stderr)
        return 2
    images = find_images(args.images)
    if not images:
        print(f"[!] в {args.images} нет изображений ({', '.join(IMAGE_EXTS)})", file=sys.stderr)
        return 2
    if not os.path.isfile(args.audio):
        print(f"[!] нет аудиофайла: {args.audio}", file=sys.stderr)
        return 2

    start = probe.parse_time(args.start)
    total = probe.audio_duration(args.audio)
    if start >= total:
        print(f"[!] start={start}s выходит за длину трека {total:.1f}s", file=sys.stderr)
        return 2
    duration = min(args.duration, total - start)
    total_frames = max(1, round(duration * fps))

    print(f"[probe] {len(images)} картинок | трек {total:.1f}s | "
          f"сегмент {start:.1f}–{start + duration:.1f}s | {total_frames} кадров @ {fps}fps")

    cuts = schedule.build(total_frames, len(images), args.seed, hold, ordered=args.ordered)
    used = schedule.used_images(cuts)
    order_note = "по порядку" if args.ordered else f"перетасовка seed={args.seed}"
    print(f"[schedule] нарезок: {len(cuts)} по {hold} кадра (~{fps / hold:.0f} смен/сек) | "
          f"картинок: {len(used)} | {order_note}")

    rendered = prepare.build_cache(images, used, w, h, args.cache_dir)
    print(f"[prepare] масштабировано новых кадров: {rendered} (кэш: {args.cache_dir})")

    assemble.build_frames(total_frames, cuts, images, w, h, args.cache_dir, args.frames_dir)
    print(f"[assemble] разложено кадров-симлинков: {total_frames}")

    print(f"[render] кодирую -> {args.out}")
    render.render(args.frames_dir, fps, args.audio, start, duration, args.out)

    print(f"[ok] готово за {time.time() - t0:.1f}s")
    print("[verify] " + render.probe_output(args.out).replace("\n", " | "))
    print("[!] быстрые смены кадров — возможна фоточувствительная реакция. "
          "реже: --hold 4 (или больше).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
