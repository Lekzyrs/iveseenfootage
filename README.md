# i've seen footage

builds a short montage from a folder of photos and an audio track, in the style of the
death grips - i've seen footage video

## requirements

- ffmpeg and ffprobe on path (tested with ffmpeg 8.1)
- python 3.9+ (tested with 3.14), standard library only, no pip packages
- see footage

## usage

```
cd /Users/lekzyrs/Documents/iveseenfootage
python3 make_clip.py
```

this writes `out/iveseenfootage_teaser.mp4`, a 20-second 4:3 teaser.

### options

| goal                        | command                                           |
| --------------------------- | ------------------------------------------------- |
| faster / slower cuts        | `--hold 1` (faster) / `--hold 4` (slower)         |
| different part of the track | `--start 0:48 --duration 18`                      |
| different photo order       | `--seed 7`                                        |
| photos in filename order    | `--ordered`                                       |
| vertical for reels/tiktok   | `--size 1080x1920`                                |
| square for instagram        | `--size 1080x1080`                                |
| your own folder and track   | `--images path/to/pics --audio path/to/track.mp3` |

the cut rate is the framerate divided by `--hold`. the defaults (`--fps 24 --hold 2`)
give 12 changes per second.

run `python3 make_clip.py --help` for the full list.

## how it works

five stages in `clipgen/`:

1. `probe` - track duration and segment timing.
2. `schedule` - cut timeline: one fixed cut length over a shuffled photo order.
   deterministic by `--seed`.
3. `prepare` - scale and crop each used photo to the target size, cached as jpg. each
   photo is processed once.
4. `assemble` - numbered sequence of frame symlinks, almost no disk use.
5. `render` - one ffmpeg pass: frames at 24 fps plus the audio segment to h.264/aac.

`cache/`, `frames/` and `out/` are gitignored. the cache is reused between runs, so
re-rendering with a different segment or order is fast.

## notes

- photos only. video sources are not supported.
- the input photos and the audio track are gitignored; add your own before running.
- stay noided
