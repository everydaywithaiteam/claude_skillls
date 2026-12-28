#!/usr/bin/env python3
"""Draw yellow highlighter marks on a screen recording, timed to the narration.

  highlight_clip.py <clip.mp4> <marks.json> <out.mp4>

marks.json: {"frame_width": 1600, "marks": [
  {"start": 7.4, "end": 9.9, "boxes": [[x1, y1, x2, y2], ...]}]}
Times are seconds in the clip. Boxes are one per text line, in reading order,
in pixels of a frame scaled to frame_width. The colour multiplies the picture,
so the text stays black, and it wipes on left to right. Use it only where the
page doesn't scroll while a mark is up. Needs numpy, Pillow, ffmpeg.
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

COLOR = np.array([255, 226, 122], np.uint16)  # #ffe27a, same as the reading views
WIPE = 0.5

src, marks_file, out = sys.argv[1:4]
p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                    "stream=width,height,r_frame_rate", "-of", "json", src],
                   capture_output=True, text=True, check=True)
s = json.loads(p.stdout)["streams"][0]
W, H = s["width"], s["height"]
n, d = map(int, s["r_frame_rate"].split("/")); fps = n / d
cfg = json.load(open(marks_file)); k = W / cfg["frame_width"]

marks = []
for m in cfg["marks"]:
    boxes = [[round(v * k) for v in b] for b in m["boxes"]]
    masks = []
    for x1, y1, x2, y2 in boxes:
        im = Image.new("L", (x2 - x1, y2 - y1), 0)
        ImageDraw.Draw(im).rounded_rectangle([0, 0, x2 - x1 - 1, y2 - y1 - 1], round(W / 480), fill=255)
        masks.append(np.array(im) > 127)
    marks.append((m["start"], m["end"], boxes, masks, sum(b[2] - b[0] for b in boxes)))

rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                      stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", s["r_frame_rate"], "-i", "-", "-an", "-c:v", "libx264", "-crf", "16", "-preset",
                       "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
i = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = i / fps; i += 1
    on = [m for m in marks if m[0] <= t < m[1]]
    if on:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        for start, _, boxes, masks, total in on:
            left = round(total * min(1, (t - start) / WIPE))
            for (x1, y1, x2, y2), mask in zip(boxes, masks):
                w = min(left, x2 - x1); left -= w
                if w <= 0:
                    break
                r = f[y1:y2, x1:x1 + w]; q = mask[:, :w]
                r[q] = (r[q].astype(np.uint16) * COLOR // 255).astype(np.uint8)
        buf = f.tobytes()
    wr.stdin.write(buf)
wr.stdin.close()
if wr.wait() or rd.wait():
    sys.exit("ffmpeg failed")
print(f"{out}: {i} frames, {len(marks)} marks")
