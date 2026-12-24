#!/usr/bin/env python3
"""Everyday With AI thumbnail tool. Run `thumbs.py <command> --help` for options.

  new         create the next yt_thumbnails_vN/ working folder for a video
  photos      list headshots newest session first, flagging recently used ones
  person      cut Sam out of a photo and add edge light matched to the scene (face pixels kept)
  background  generate backgrounds through the signed-in Codex app (text prompts only, no photos)
  laptop      turn a green laptop screen into a see-through hole and report where it is
  render      render 1.html, 2.html, 3.html to 3840x2160 PNGs plus a preview sheet, then check them
  canvas      write the Claude Design files from the same HTML
  finish      copy finals into the newest package folder and record what was used
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SKILL = Path(__file__).resolve().parent.parent
HISTORY = SKILL / "history.json"
CHANNEL = Path("/Users/sam/Desktop/Everyday With AI")
HEADSHOTS = CHANNEL / "thumbnails_headshots_repo"
CACHE = Path.home() / "Library/Caches/ewai-thumbnails"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CODEX = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@800;900'
         '&amp;family=JetBrains+Mono:wght@500;700;800&amp;display=swap">')
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic"}
RECENT = 5  # videos before a photo may repeat


def die(msg):
    sys.exit(f"ERROR: {msg}")


def history():
    return json.loads(HISTORY.read_text()) if HISTORY.exists() else []


def session_date(name):
    """'121926' -> 2026-12-19. None when the folder is not a MMDDYY date."""
    try:
        return datetime.strptime(name, "%m%d%y").date() if re.fullmatch(r"\d{6}", name) else None
    except ValueError:
        return None


def photos():
    if not HEADSHOTS.is_dir():
        die(f"headshot folder not found: {HEADSHOTS}")
    rows = []
    for p in HEADSHOTS.rglob("*"):
        if p.suffix.lower() in PHOTO_EXT and not p.name.startswith("."):
            rows.append((session_date(p.relative_to(HEADSHOTS).parts[0]) or date.min, p))
    return sorted(rows, key=lambda r: (-r[0].toordinal(), r[1].name.lower()))


def cmd_new(a):
    video = Path(a.video).expanduser().resolve()
    if not video.is_dir():
        die(f"no such video folder: {video}")
    used = [int(m[1]) for d in video.iterdir() if (m := re.fullmatch(r"yt_thumbnails_v(\d+)", d.name))]
    out = video / f"yt_thumbnails_v{max(used, default=0) + 1}"
    out.mkdir()
    (out / ".gitignore").write_text("# large working images; finals live in the package folder\n*.png\n*.jpg\n")
    for logo in (SKILL / "assets/logos").glob("*.png"):
        shutil.copy(logo, out / f"logo_{logo.name}")
    print(out)


def cmd_photos(a):
    recent = {}
    for ago, h in enumerate(reversed([h for h in history() if h["video"] != a.video][-RECENT:]), 1):
        for t in h["thumbnails"]:
            recent.setdefault(t["photo"], f"{h['video']} ({ago} video{'s' * (ago > 1)} ago)")
    rows = photos()
    tiles = []
    for i, (d, p) in enumerate(rows, 1):
        rel = str(p.relative_to(HEADSHOTS))
        when = d.isoformat() if d != date.min else "no date"
        print(f"{i:>3}  {when}  {rel}" + (f"   [USED: {recent[rel]}]" if rel in recent else ""))
        if a.sheet and i <= 32:
            im = p
            if p.suffix.lower() == ".heic":
                CACHE.mkdir(parents=True, exist_ok=True)
                im = CACHE / "heic.jpg"
                subprocess.run(["sips", "-s", "format", "jpeg", str(p), "--out", str(im)], check=True, capture_output=True)
            t = ImageOps.pad(ImageOps.exif_transpose(Image.open(im)).convert("RGB"), (300, 400))
            ImageDraw.Draw(t).text((8, 6), f"{i}{'  USED' if rel in recent else ''}", fill="red", font_size=34)
            tiles.append(t)
    if tiles:
        sheet = Image.new("RGB", (300 * min(8, len(tiles)), 400 * ((len(tiles) + 7) // 8)))
        for i, t in enumerate(tiles):
            sheet.paste(t, (i % 8 * 300, i // 8 * 400))
        sheet.save(a.sheet)
        print("sheet:", a.sheet)


def cutout(photo):
    """Cached full-frame cutout with the light fringe shaved off."""
    CACHE.mkdir(parents=True, exist_ok=True)
    src = SKILL / "scripts/cutout.swift"
    tool = CACHE / f"cutout-{int(src.stat().st_mtime)}"
    if not tool.exists():
        r = subprocess.run(["swiftc", "-O", str(src), "-o", str(tool)], capture_output=True, text=True)
        if r.returncode:
            die("could not build the cutout tool:\n" + r.stderr)
    key = re.sub(r"\W+", "_", str(photo.relative_to(HEADSHOTS) if HEADSHOTS in photo.parents else photo))
    out = CACHE / f"{key}-{int(photo.stat().st_mtime)}.png"
    if not out.exists():
        r = subprocess.run([str(tool), str(photo), str(out)], capture_output=True, text=True)
        if r.returncode:
            die(r.stderr.strip())
    return Image.open(out).convert("RGBA")


def rgb(h):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", h):
        die(f"colour must look like #ffb055, got {h}")
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def cmd_person(a):
    photo = Path(a.photo).expanduser()
    if not photo.exists():
        photo = HEADSHOTS / a.photo
    if not photo.exists():
        die(f"no such photo: {a.photo}")
    im = cutout(photo.resolve())
    alpha = im.getchannel("A")
    box = alpha.point(lambda v: 255 * (v > 128)).getbbox()
    w, h = im.size
    # Where the photo cut Sam off, that side must also run off the thumbnail.
    arr = np.asarray(alpha) > 128
    span = lambda line: int(line.sum() / line.size * 100)
    cropped = {k: v for k, v in dict(left=span(arr[:, 2]), right=span(arr[:, -3]), top=span(arr[2]), bottom=span(arr[-3])).items() if v}
    # Leave room around him, or the edge filters below flatten the top of his hair.
    m = round(h * 0.012)
    box = (max(0, box[0] - m), max(0, box[1] - m), min(w, box[2] + m), min(h, box[3] + m))
    im, alpha = im.crop(box), alpha.crop(box)
    scale = 2400 / im.height
    size = (round(im.width * scale), 2400)
    im, alpha = im.resize(size, Image.LANCZOS), alpha.resize(size, Image.LANCZOS)
    # Smooth Vision's stair-stepped outline, then shave the light fringe.
    alpha = alpha.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, round((v - 128) * 3 + 128))))
    alpha = alpha.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(1.6))

    px = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    px = np.clip(px ** a.contrast * np.array([1 + a.warmth, 1, 1 - a.warmth]), 0, 1)
    for color, dx, dy, blur in ((a.right, -20, 9, 14), (a.left, 16, 7, 12)):
        pad = Image.new("L", size)
        pad.paste(alpha, (dx, dy))
        # Beyond a photo-cropped side Sam continues, so it gets no edge light.
        d = ImageDraw.Draw(pad)
        if dx < 0 and "right" in cropped:
            d.rectangle((size[0] + dx - 1, 0, size[0], size[1]), fill=255)
        if dx > 0 and "left" in cropped:
            d.rectangle((0, 0, dx, size[1]), fill=255)
        rim = 1 - np.asarray(pad.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255
        rim = rim[..., None] * rgb(color) * a.strength
        px = 1 - (1 - px) * (1 - rim)
    out = Image.fromarray((np.clip(px, 0, 1) * 255).round().astype(np.uint8)).convert("RGBA")
    out.putalpha(alpha)
    out.save(a.out)
    print(f"{a.out}  {size[0]}x{size[1]}  (width = {size[0] / size[1]:.3f} x height)")
    for side in ("left", "right", "top"):
        if side in cropped:
            print(f"  NOTE: the photo crops him on the {side} edge: run that side off the thumbnail")


def one_background(job):
    name, prompt, out = job
    with tempfile.TemporaryDirectory() as tmp:
        ask = (f"Use the built-in image_gen tool to generate exactly one image and copy it to ./{name}.png. "
               "Do not use the API/CLI fallback. 16:9 wide, photorealistic professional photography, real materials, "
               "real optical depth of field, cinematic light, simple and uncluttered, readable at tiny size. No people, "
               f"no hands, no text, no letters, no numbers, no logos, no cartoon, no illustration.\n\n{prompt}")
        t = time.time()
        try:
            r = subprocess.run([CODEX, "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", tmp, ask],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=420)
        except subprocess.TimeoutExpired:
            return name, "timed out after 7 minutes"
        made = Path(tmp) / f"{name}.png"
        if not made.exists():
            return name, "no image made. Codex said: " + (r.stdout + r.stderr)[-600:]
        im = ImageOps.fit(Image.open(made).convert("RGB"), (1920, 1080), Image.LANCZOS)
        im.save(Path(out) / f"{name}.png")
        return name, f"ok in {time.time() - t:.0f}s"


def cmd_background(a):
    if not Path(CODEX).exists():
        die("ChatGPT app not found; its Codex tool makes the backgrounds")
    jobs = []
    for spec in a.prompt:
        name, _, text = spec.partition("=")
        if not re.fullmatch(r"[a-z0-9_]+", name) or not text:
            die('each prompt must look like name="description"')
        jobs.append((name, text, a.out))
    bad = False
    with ThreadPoolExecutor(3) as pool:
        for name, msg in pool.map(one_background, jobs):
            print(f"{name}: {msg}")
            bad |= not msg.startswith("ok")
    sys.exit(bad)


def cmd_laptop(a):
    im = Image.open(a.image).convert("RGB")
    p = np.asarray(im).astype(np.float32)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    green = np.clip((g - np.maximum(r, b) - 25) / 60, 0, 1)
    solid = green > 0.9
    cols, rows = np.where(solid.mean(0) > 0.12)[0], np.where(solid.mean(1) > 0.12)[0]
    if not len(cols) or not len(rows):
        die("no green screen found in the image")
    x, y, x2, y2 = cols[0], rows[0], cols[-1] + 1, rows[-1] + 1
    fill = solid[y:y2, x:x2].mean()
    if fill < 0.93:
        die(f"the green area is not a straight rectangle ({fill:.0%} filled); regenerate with the laptop facing straight on")
    p[..., 1] = np.where(g > np.maximum(r, b), np.maximum(r, b), g)  # remove green spill
    out = Image.fromarray(p.astype(np.uint8)).convert("RGBA")
    out.putalpha(Image.fromarray(((1 - green) * 255).astype(np.uint8)))
    out.save(a.out)
    m = 4  # tuck the screen content under the bezel
    print(f"{a.out}: put the screen content BEHIND this image at "
          f"left:{x - m}px;top:{y - m}px;width:{x2 - x + 2 * m}px;height:{y2 - y + 2 * m}px")


class Checker(HTMLParser):
    VOID = {"img", "br", "hr", "input", "meta", "link", "source", "path"}

    def __init__(self):
        super().__init__()
        self.stack, self.h1, self.images, self.errors = [], 0, [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.h1 += tag == "h1"
        if tag == "img":
            self.images.append(attrs.get("src", ""))
        if tag in ("script", "style", "iframe"):
            self.errors.append(f"<{tag}> is not allowed")
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack.pop() != tag:
            self.errors.append(f"unbalanced </{tag}>")


def load(folder):
    """The numbered fragments, checked for what both Chrome and Claude Design need."""
    folder = Path(folder)
    frags = {}
    for f in sorted(folder.glob("[1-9].html")):
        text = f.read_text()
        c = Checker()
        c.feed(text)
        errs = c.errors + [f"unclosed <{t}>" for t in c.stack]
        if c.h1 != 1:
            errs.append(f"needs exactly one <h1>, has {c.h1}")
        errs += [f"missing image {s}" for s in c.images if "/" in s or not (folder / s).is_file()]
        if errs:
            die(f"{f.name}: " + "; ".join(errs))
        frags[f.stem] = (text, list(dict.fromkeys(c.images)))
    if not frags:
        die(f"no 1.html, 2.html ... in {folder}")
    return frags


def root(x):
    return ('<div style="position:relative;width:1920px;height:1080px;overflow:hidden;background:#111;'
            f"font-family:'Inter Tight',system-ui,sans-serif\">{x}</div>")


def shoot(job):
    html, png = job
    png.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as prof:
        proc = subprocess.Popen(
            [CHROME, "--headless", f"--user-data-dir={prof}", "--allow-file-access-from-files", "--hide-scrollbars",
             "--no-first-run", "--force-device-scale-factor=2", "--window-size=1920,1080", "--virtual-time-budget=15000",
             f"--screenshot={png}", html.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Chrome can linger after writing the file, so wait for the file and not for the process.
        ok, end = False, time.time() + 60
        while time.time() < end and not ok:
            time.sleep(0.4)
            try:
                with Image.open(png) as im:
                    im.load()
                    ok = True
            except (OSError, SyntaxError):
                pass
        proc.terminate()
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        time.sleep(0.5)
    return ok


MEASURE = """<script>document.fonts.ready.then(()=>{const r=document.createRange();
r.selectNodeContents(document.querySelector('h1'));const b=r.getBoundingClientRect();
document.body.dataset.h1=[b.left,b.top,b.right,b.bottom].map(Math.round).join(',')
+','+document.fonts.check("900 50px 'Inter Tight'")})</script>"""


def measure(page):
    """Headline box in thumbnail pixels, and whether the real font loaded."""
    probe = page.with_name(page.name.replace("page", "probe"))
    probe.write_text(page.read_text() + MEASURE)
    with tempfile.TemporaryDirectory() as prof, tempfile.TemporaryFile("w+") as out:
        proc = subprocess.Popen(
            [CHROME, "--headless", f"--user-data-dir={prof}", "--allow-file-access-from-files", "--no-first-run",
             "--window-size=1920,1080", "--virtual-time-budget=15000", "--dump-dom", probe.as_uri()],
            stdout=out, stderr=subprocess.DEVNULL)
        m, end = None, time.time() + 40
        while time.time() < end and not m:
            time.sleep(0.3)
            out.seek(0)
            m = re.search(r'data-h1="(-?\d+),(-?\d+),(-?\d+),(-?\d+),(\w+)"', out.read())
        proc.terminate()
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        time.sleep(0.5)
    probe.unlink()
    return ([int(v) for v in m.groups()[:4]], m[5] == "true") if m else None


def cmd_render(a):
    folder = Path(a.folder).resolve()
    jobs = []
    for n, (text, _) in load(folder).items():
        page = folder / f".page{n}.html"
        page.write_text(f"<!doctype html><meta charset=utf-8>{FONTS}<style>body{{margin:0}}</style>{root(text)}")
        jobs.append((page, folder / f"thumbnail_{n}.png"))
    with ThreadPoolExecutor(6) as pool:
        boxes = pool.map(measure, [page for page, _ in jobs])
        done = list(pool.map(shoot, jobs))
        boxes = list(boxes)
    ims, problems = [], []
    for (_, png), found in zip(jobs, boxes):
        if not found:
            problems.append(f"{png.name}: could not measure the headline; check it by eye")
            continue
        (x, y, x2, y2), font = found
        print(f"{png.name}: headline spans left {x} to right {x2}, top {y} to bottom {y2}")
        if x < 30 or x2 > 1890 or y < 0 or y2 > 1080:
            fix = f"; at left {x}, multiply its font size by {(1880 - x) / (x2 - x):.2f}" if 30 <= x < 1880 < x2 else ""
            problems.append(f"{png.name}: the headline is too close to or past the edge (keep 30..1890){fix}")
        if not font:
            problems.append(f"{png.name}: Inter Tight did not load; is the Mac online?")
    for (page, png), ok in zip(jobs, done):
        page.unlink()
        if not ok:
            die(f"Chrome did not produce {png.name}")
        im = Image.open(png).convert("RGB")
        mb = png.stat().st_size / 1e6
        if im.size != (3840, 2160) or mb > 50:
            die(f"{png.name}: {im.size}, {mb:.1f} MB")
        print(f"{png.name}: 3840x2160, {mb:.1f} MB")
        ims.append(im)
    # Large, then at the sizes people see: a phone feed and the small sidebar. The dark
    # block is where YouTube prints the video length.
    sheet = Image.new("RGB", (20 + 980 * len(ims), 1000), "#0f0f0f")
    for i, im in enumerate(ims):
        x = 20 + 980 * i
        big = im.resize((960, 540), Image.LANCZOS)
        ImageDraw.Draw(big).rounded_rectangle((866, 492, 948, 530), 8, fill="#000")
        ImageDraw.Draw(big).text((876, 496), "12:34", fill="#fff", font_size=26)
        sheet.paste(big, (x, 20))
        sheet.paste(im.resize((360, 202), Image.LANCZOS), (x, 590))
        sheet.paste(im.resize((168, 94), Image.LANCZOS), (x + 400, 590))
    sheet.save(folder / "preview.jpg", quality=92)
    print("preview:", folder / "preview.jpg")
    if problems:
        die("\n  ".join(["fix these and render again:", *problems]))


def cmd_canvas(a):
    folder = Path(a.folder).resolve()
    frags = load(folder)
    need = list(dict.fromkeys(s for _, ims in frags.values() for s in ims))
    if not a.urls:
        print("Upload these with upload_asset, save {file name: url} as JSON, then rerun with --urls:")
        print("\n".join(str(folder / s) for s in need))
        return
    urls = json.loads(Path(a.urls).read_text())
    if missing := [s for s in need if not str(urls.get(s, "")).startswith("/_blob/")]:
        die(f"no /_blob/ url for {missing}")
    out = folder / "canvas/project"
    out.mkdir(parents=True, exist_ok=True)
    boards = {}
    for i, (n, (text, _)) in enumerate(frags.items()):
        for s, u in urls.items():
            text = text.replace(f'src="{s}"', f'src="{u}"')
        name = "Main.dc.html" if i == 0 else f"Thumbnail-{n}.dc.html"
        (out / name).write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Thumbnail {n}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>body{{margin:0}}</style>
</helmet>
{root(text)}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1920,"height":1080}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
""")
        boards[name] = dict(x=i * 2000, y=0, w=1920, h=1080, title=f"Thumbnail {n}")
    index = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
             "title": a.title, "launch": {"view": "canvas"}, "pages": [], "boards": boards, "order": list(boards),
             "notes": {}, "designSystems": []}
    (out / "canvas.json").write_text(json.dumps(index, indent=1))
    print("publish_files entries (as -> path):")
    for f in ["canvas.json", *boards]:
        print(f"  project/{f} -> {out / f}")


def cmd_finish(a):
    folder = Path(a.folder).resolve()
    video = folder.parent
    plan = json.loads((folder / "plan.json").read_text())
    for i, t in enumerate(plan["thumbnails"], 1):
        if lost := {"headline", "layout", "palette", "photo"} - t.keys():
            die(f"plan.json thumbnail {i} is missing {sorted(lost)}")
        if not (HEADSHOTS / t["photo"]).is_file():
            die(f"plan.json thumbnail {i}: photo not in the headshot folder: {t['photo']}")
        if not (folder / f"thumbnail_{i}.png").is_file():
            die(f"thumbnail_{i}.png has not been rendered")
    packages = [(int(m[1]), d) for d in video.iterdir() if (m := re.fullmatch(r"yt_production_package_v(\d+)", d.name))]
    if not packages:
        die(f"no yt_production_package_vN in {video}")
    package = max(packages)[1]
    names = [f"thumbnail_{i}.png" for i in range(1, len(plan["thumbnails"]) + 1)]
    old = [p for p in package.glob("thumbnail*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")]
    if old and not a.replace:
        die(f"{package.name} already has {[p.name for p in old]}. Ask Sam, then rerun with --replace "
            "(the old files are moved into the working folder, not deleted).")
    for p in old:
        keep = folder / "replaced"
        keep.mkdir(exist_ok=True)
        target = keep / p.name
        if target.exists():
            target = keep / f"{p.stem}-{int(time.time())}{p.suffix}"
        shutil.move(str(p), target)
    for n in names:
        shutil.copy(folder / n, package / n)
        print(package / n)
    h = [x for x in history() if x["video"] != video.name]
    h.append({"video": video.name, "date": date.today().isoformat(),
              "thumbnails": [{k: t[k] for k in ("headline", "layout", "palette", "photo")} for t in plan["thumbnails"]]})
    HISTORY.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n")
    print("recorded in", HISTORY)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new"); p.add_argument("video")
    p = sub.add_parser("photos"); p.add_argument("--sheet"); p.add_argument("--video", default="", help="folder name of the video being worked on, so its own earlier use is ignored")
    p = sub.add_parser("person")
    p.add_argument("photo"); p.add_argument("out")
    p.add_argument("--right", default="#ffb055", help="edge light colour on his right side of the picture")
    p.add_argument("--left", default="#ff9a3c", help="edge light colour on the left side of the picture")
    p.add_argument("--strength", type=float, default=0.75)
    p.add_argument("--contrast", type=float, default=1.12, help="1 = as photographed, higher = deeper")
    p.add_argument("--warmth", type=float, default=0.04, help="negative = cooler, for blue scenes")
    p = sub.add_parser("background"); p.add_argument("out"); p.add_argument("prompt", nargs="+", help='name="description"')
    p = sub.add_parser("laptop"); p.add_argument("image"); p.add_argument("out")
    p = sub.add_parser("render"); p.add_argument("folder")
    p = sub.add_parser("canvas"); p.add_argument("folder"); p.add_argument("--title", default="Thumbnails"); p.add_argument("--urls")
    p = sub.add_parser("finish"); p.add_argument("folder"); p.add_argument("--replace", action="store_true")
    a = ap.parse_args()
    globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()
