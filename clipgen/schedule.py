"""cut timeline: constant-length cuts over shuffled photos. deterministic by seed."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List


@dataclass
class Cut:
    img: int
    start: int
    n: int


def build(
    total_frames: int, n_images: int, seed: int, hold: int, ordered: bool = False
) -> List[Cut]:
    rng = random.Random(seed)
    hold = max(1, hold)
    order = list(range(n_images))
    if not ordered:
        rng.shuffle(order)

    cuts: List[Cut] = []
    pos = 0
    i = 0
    while pos < total_frames:
        img = order[i % len(order)]
        i += 1
        n = min(hold, total_frames - pos)
        cuts.append(Cut(img=img, start=pos, n=n))
        pos += n
    return cuts


def used_images(cuts: List[Cut]) -> List[int]:
    return sorted({c.img for c in cuts})
