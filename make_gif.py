"""Turn a screen recording of a video post on X into a clean, looping GIF."""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

# Tried in order until the GIF fits: frames per second, colors, picture scale.
# Motion and colors are reduced first. The picture only shrinks as a last resort.
STEPS = [
    (25, 256, 1), (20, 256, 1), (15, 256, 1), (15, 128, 1), (12, 128, 1),
    (12, 128, 0.8), (12, 96, 0.65), (10, 64, 0.5),
]
LIT = 30      # a pixel counts as lit if it is ever brighter than this (0 to 255)
FILLED = 0.3  # a row or column is part of the picture if this share of it is lit


def video_size(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(path),
    ], text=True)
    width, height = out.strip().strip("x").split("x")[:2]
    return int(width), int(height)


def longest_run(shares):
    """Start and end of the longest stretch of rows or columns that are filled."""
    best, start = (0, 0), None
    for i, filled in enumerate(list(shares > FILLED) + [False]):
        if filled and start is None:
            start = i
        elif not filled and start is not None:
            if i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    return best


def find_crop(path, inset):
    """Find the video inside the recording and return an ffmpeg crop filter."""
    width, height = video_size(path)
    frames = subprocess.Popen([
        "ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps=5,scale={width}:{height}",
        "-f", "rawvideo", "-pix_fmt", "gray", "-",
    ], stdout=subprocess.PIPE)
    # Keep the brightest value each pixel ever reaches, so one dark scene
    # isn't mistaken for a border.
    brightest = np.zeros((height, width), np.uint8)
    while len(data := frames.stdout.read(width * height)) == width * height:
        brightest = np.maximum(brightest, np.frombuffer(data, np.uint8).reshape(height, width))
    frames.wait()

    # Thin controls and text on black light up too little of a row to count.
    lit = brightest > LIT
    top, bottom = longest_run(lit.mean(axis=1))
    if bottom == top:
        sys.exit("Couldn't find the picture. Set it yourself with --crop W:H:X:Y.")
    left, right = longest_run(lit[top:bottom].mean(axis=0))
    if (left, top, right, bottom) == (0, 0, width, height):
        return "null"  # no border, so nothing to crop

    # Go in a little further to lose the rounded corners.
    left, top, right, bottom = left + inset, top + inset, right - inset, bottom - inset
    if right - left < 16 or bottom - top < 16:
        sys.exit("Couldn't find the picture. Set it yourself with --crop W:H:X:Y.")
    return f"crop={right - left}:{bottom - top}:{left}:{top}"


def write_gif(source, target, crop, start, end, fps, colors, scale):
    trim = ""
    if start is not None or end is not None:
        trim = f"trim=start={start or 0}" + (f":end={end}" if end is not None else "")
        trim += ",setpts=PTS-STARTPTS,"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(source), "-filter_complex",
        f"[0:v]{trim}{crop},fps={fps},{scale},split[a][b];"
        f"[a]palettegen=max_colors={colors}:stats_mode=diff[p];"
        "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
        "-loop", "0", str(target),
    ], check=True)
    return target.stat().st_size / 1_000_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="default: the recording's name, as .gif")
    parser.add_argument("--start", type=float, help="start time in seconds")
    parser.add_argument("--end", type=float, help="end time in seconds")
    parser.add_argument("--max-mb", type=float, default=50, help="size limit (default: 50)")
    parser.add_argument("--small", action="store_true", help="longest side 400 px, for chat apps")
    parser.add_argument("--crop", help="set the crop yourself, as W:H:X:Y, or 'none'")
    parser.add_argument("--inset", type=int, default=6, help="extra pixels to trim per side (default: 6)")
    args = parser.parse_args()

    if not args.recording.is_file():
        sys.exit(f"Can't find {args.recording}")
    target = args.output or args.recording.with_suffix(".gif")
    if target.resolve() == args.recording.resolve():
        sys.exit("The GIF would replace the recording. Choose another name with -o.")

    if args.crop:
        crop = "null" if args.crop == "none" else f"crop={args.crop}"
    else:
        crop = find_crop(args.recording, args.inset)
    print("Crop:", "none needed" if crop == "null" else crop.removeprefix("crop="))

    for fps, colors, scale in STEPS:
        if args.small:
            fps, colors = min(fps, 15), min(colors, 128)
            limit = int(400 * scale)
            resize = (f"scale='if(gt(iw,ih),min({limit},iw),-2)':"
                      f"'if(gt(iw,ih),-2,min({limit},ih))':flags=lanczos")
        else:
            resize = f"scale='trunc(iw*{scale}/2)*2':-2:flags=lanczos"
        size = write_gif(args.recording, target, crop, args.start, args.end, fps, colors, resize)
        print(f"{fps} fps, {colors} colors, {scale:.0%} size: {size:.1f} MB")
        if size <= args.max_mb:
            print("Saved", target)
            return
    print(f"Saved {target}, but it's still over {args.max_mb:g} MB. Try a shorter clip.")


if __name__ == "__main__":
    main()
