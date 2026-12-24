#!/usr/bin/env python3
"""make_background.py <out.mp4>: render the "Soft drift" Tella background (approved by Sam on 2026-12-23).

A 16 s seamless 1920x1080 loop: pale blue, teal, peach and lavender drifting slowly, with fine grain
against banding. Only needed if the saved mp4 is lost or the colours change. Needs numpy, Pillow, ffmpeg.
"""
import subprocess
import sys

import numpy as np
from PIL import Image

W, H, w, h, FPS, SECONDS = 1920, 1080, 240, 135, 30, 16
BASE = ("#9fc0f7", "#b9d3f8")
# colour, centre x (0..1.78), centre y (0..1), radius, drift x, drift y, phase, strength
BLOBS = [
    ("#7fdccb", .35, 1.0, .55, .22, .08, 0, .95),
    ("#ffc48f", 1.6, .12, .5, .14, .16, 2, .95),
    ("#c3b2fb", 1.05, .95, .45, .25, .08, 4, .85),
    ("#6fa3f5", .2, .1, .5, .12, .12, 1, .8),
]


def rgb(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)


def main(out):
    yy, xx = np.mgrid[0:h, 0:w]
    x, y = xx / (w - 1) * 16 / 9, yy / (h - 1)
    t = np.clip((x / 1.78 + y) / 2, 0, 1)[..., None]
    base = rgb(BASE[0]) * (1 - t) + rgb(BASE[1]) * t
    grain = np.random.default_rng(4).normal(0, 1.1, (H, W, 1))
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    frames = FPS * SECONDS
    for f in range(frames):
        a, im = 2 * np.pi * f / frames, base.copy()
        for c, cx, cy, r, dx, dy, ph, strength in BLOBS:
            d2 = (x - cx - dx * np.sin(a + ph)) ** 2 + (y - cy - dy * np.cos(a + ph)) ** 2
            m = (strength * np.exp(-d2 / (r * r)))[..., None]
            im = im * (1 - m) + rgb(c) * m
        big = np.stack([np.asarray(Image.fromarray(im[..., k].astype("f4")).resize((W, H), Image.BICUBIC))
                        for k in range(3)], -1)
        ff.stdin.write(np.clip(big + grain, 0, 255).astype("u1").tobytes())
    ff.stdin.close()
    return ff.wait()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
