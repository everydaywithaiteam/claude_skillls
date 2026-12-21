#!/usr/bin/env python3
"""tella_upload.py: upload local recordings and assets to Tella through its public REST API.

One command does what used to take the model 8-10 Tella tool calls per file. The file bytes go
straight from the Mac to Tella's S3 upload URL with curl, and the model only reads a short summary.

Usage:
  tella_upload.py shorts   "<…/yt_shorts>" [--only 1,3] [--redo] [--no-wait] [--dry-run]
      One Tella video per raw OBS take (`vNN K - *.mp4` in the folder, not `-export`, not in
      originals/), named "vNN Short K – <package title>", 1080×1920, hard cuts, full-bleed,
      4K landscape takes cropped to vertical on Sam's usual spot, caption y 0.77 (0.70 for
      native-vertical takes). Writes yt_shorts/tella_uploads.json.
  tella_upload.py longform <take.mp4> [<take2.mp4> …] --name "Video 18 – <title>" [--no-wait] [--dry-run]
      One 1920×1080 Tella video with each file as a clip, in the order given.
      Writes tella_uploads.json beside the first file.
  tella_upload.py assets   <file-or-folder> … [--redo] [--no-wait] [--dry-run]
      Upload viz clips, B-roll, screen recordings (.mp4/.mov) and images (.png/.jpg) as Tella
      sources only, for placing with the MCP tools. Writes tella_sources.json in each file's folder.
  tella_upload.py check
      Confirm the API key works.

Files already in a manifest are skipped (same name and size) unless --redo. A long-form re-run
with an extra take adds it to the same Tella video.
API key: $TELLA_API_KEY, else TELLA_API_KEY=<key> in ~/.config/tella/.env, else the macOS
Keychain item `tella-api-key` (create the key at https://www.tella.com/settings/api-keys).
Exit codes: 0 ok, 1 an upload or API call failed, 2 bad arguments or setup.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

API = "https://api.tella.com/v1"
VIDEO_EXT = {".mp4", ".mov", ".m4v"}
IMAGE_EXT = {".png", ".jpg", ".jpeg"}
PART_LIMIT = 5 * 1024 ** 3  # Tella wants multipart uploads above 5 GB

# 4K landscape OBS take → vertical: keep x 1230..2745 of 3840 (1380..2595 visible), which puts Sam's face at the
# horizontal centre (set from v19 short 1 after Sam corrected it; 1100/1225 left him right of centre).
SHORTS_CROP_4K = {"top": 0, "bottom": 0, "left": 1230, "right": 1095}
CAPTION_Y_CROPPED = 0.77
CAPTION_Y_NATIVE = 0.70


def die(msg, code=2):
    print("error: " + msg, file=sys.stderr)
    sys.exit(code)


# ---------- API ----------

def api_key():
    key = os.environ.get("TELLA_API_KEY", "").strip()
    if key:
        return key
    env = os.path.expanduser("~/.config/tella/.env")
    if os.path.isfile(env):
        with open(env) as f:
            for line in f:
                line = line.strip()
                if line.startswith("export "):
                    line = line[7:].strip()
                if line.startswith("TELLA_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip("'\"")
                    if key:
                        return key
    try:
        key = subprocess.run(
            ["security", "find-generic-password", "-s", "tella-api-key", "-w"],
            capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        key = ""
    if not key:
        die("no Tella API key. Create one at https://www.tella.com/settings/api-keys and put\n"
            "  TELLA_API_KEY=<key>  in ~/.config/tella/.env")
    return key


class Tella:
    def __init__(self, key):
        self.key = key

    def call(self, method, path, body=None, ok_missing=False):
        data = json.dumps(body).encode() if body is not None else None
        for attempt in range(6):
            req = urllib.request.Request(API + path, data=data, method=method, headers={
                "Authorization": "Bearer " + self.key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            })
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    raw = r.read()
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as e:
                text = e.read().decode(errors="replace")[:600]
                if e.code == 429 or e.code >= 500:
                    wait = int(e.headers.get("Retry-After") or 0) or 2 ** attempt
                    time.sleep(min(wait, 60))
                    continue
                if ok_missing and e.code in (404, 409, 425):
                    return None
                raise RuntimeError("%s %s → HTTP %d: %s" % (method, path, e.code, text))
            except urllib.error.URLError as e:
                if attempt == 5:
                    raise RuntimeError("%s %s → %s" % (method, path, e.reason))
                time.sleep(2 ** attempt)
        raise RuntimeError("%s %s → still rate-limited after retries" % (method, path))


# ---------- files ----------

def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a",
                          "-show_entries", "stream=index", "-of", "csv=p=0", path],
                         capture_output=True, text=True)
    return bool(out.stdout.strip())


def probe(path):
    """width, height, duration (s) for a video; width, height for an image."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:format=duration", "-of", "json", path],
        capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError("ffprobe failed on %s: %s" % (path, out.stderr.strip()[:300]))
    j = json.loads(out.stdout)
    s = (j.get("streams") or [{}])[0]
    dur = float((j.get("format") or {}).get("duration") or 0)
    return int(s.get("width") or 0), int(s.get("height") or 0), dur


def content_type(path):
    ext = os.path.splitext(path)[1].lower()
    return {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".mov": "video/quicktime"}.get(ext, "video/mp4")


def upload_source(t, path, dry):
    """Create a source and PUT the bytes. Returns (sourceId, info dict)."""
    ext = os.path.splitext(path)[1].lower()
    w, h, dur = probe(path)
    size = os.path.getsize(path)
    info = {"width": w, "height": h, "bytes": size}
    if ext in IMAGE_EXT:
        body = {"kind": "image", "width": w, "height": h}
    else:
        body = {"kind": "video", "width": w, "height": h, "duration": round(dur, 3)}
        info["duration"] = round(dur, 2)
        info["audio"] = has_audio(path)
        if size > PART_LIMIT:
            body["byteSize"] = size
    if dry:
        return "(dry-run)", info
    src = t.call("POST", "/sources", body)
    sid = src["sourceId"]
    started = time.time()
    if src.get("parts"):
        put_parts(path, src["parts"], src["partSize"], content_type(path))
        t.call("POST", "/sources/%s/complete" % sid, {})
    else:
        put_file(path, src["uploadUrl"], content_type(path))
    secs = time.time() - started
    info["upload_s"] = round(secs, 1)
    return sid, info


def put_file(path, url, ctype):
    out = subprocess.run(
        ["curl", "-sS", "--retry", "3", "-o", "/dev/null", "-w", "%{http_code}",
         "-X", "PUT", "-H", "Content-Type: " + ctype, "--upload-file", path, url],
        capture_output=True, text=True)
    if out.stdout.strip() != "200":
        raise RuntimeError("upload of %s failed: HTTP %s %s"
                           % (os.path.basename(path), out.stdout.strip(), out.stderr.strip()[:300]))


def put_parts(path, parts, part_size, ctype):
    with open(path, "rb") as f:
        for p in sorted(parts, key=lambda x: x["partNumber"]):
            f.seek((p["partNumber"] - 1) * part_size)
            chunk = f.read(part_size)
            req = urllib.request.Request(p["uploadUrl"], data=chunk, method="PUT",
                                         headers={"Content-Type": ctype})
            with urllib.request.urlopen(req, timeout=1800) as r:
                if r.status != 200:
                    raise RuntimeError("part %d of %s failed: HTTP %d"
                                       % (p["partNumber"], os.path.basename(path), r.status))


def wait_ready(t, sid, timeout=1200):
    end = time.time() + timeout
    while time.time() < end:
        st = (t.call("GET", "/sources/%s" % sid, ok_missing=True) or {}).get("status")
        if st == "ready":
            return "ready"
        if st == "failed":
            return "failed"
        time.sleep(5)
    return "timeout"


def wait_transcript(t, vid, cid, timeout=600):
    end = time.time() + timeout
    while time.time() < end:
        tr = t.call("GET", "/videos/%s/clips/%s/transcript" % (vid, cid), ok_missing=True)
        if tr and (tr.get("words") or tr.get("sentences") or tr.get("text")):
            return True
        time.sleep(5)
    return False


# ---------- manifests ----------

def load_manifest(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_manifest(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def already(manifest, path):
    e = manifest.get(os.path.basename(path))
    return bool(e) and e.get("bytes") == os.path.getsize(path) and bool(e.get("sourceId"))


def edit_url(vid):
    return "https://www.tella.tv/video/%s/edit" % vid


def base_layout(t, vid, cid):
    layouts = t.call("GET", "/videos/%s/clips/%s/layouts" % (vid, cid)).get("layouts", [])
    for l in layouts:
        if l.get("startTimeMs") is None and l.get("durationMs") is None:
            return l["id"]
    return "base"


# ---------- commands ----------

def package_titles(folder):
    pkgs = sorted((f for f in os.listdir(folder) if re.match(r"youtube-shorts-package-v\d+\.md$", f)),
                  key=lambda f: int(re.search(r"v(\d+)", f).group(1)))
    if not pkgs:
        parent = os.path.dirname(folder)
        if os.path.basename(folder) == "originals" and parent != folder:
            return package_titles(parent)
        return {}
    text = open(os.path.join(folder, pkgs[-1]), encoding="utf-8").read()
    titles = {}
    for m in re.finditer(r"^## Short (\d+)\s*$(.*?)(?=^## Short \d+\s*$|\Z)", text, re.M | re.S):
        tm = re.search(r"^### Title\s*\n+\s*(.+)$", m.group(2), re.M)
        if tm:
            titles[int(m.group(1))] = tm.group(1).strip()
    return titles


def cmd_shorts(t, a):
    folder = os.path.abspath(a.folder)
    if not os.path.isdir(folder):
        die("no such folder: " + folder)
    only = {int(x) for x in a.only.split(",")} if a.only else None
    takes = []
    for f in os.listdir(folder):
        m = re.match(r"v(\d+) (\d+) - .+\.(mp4|mov)$", f, re.I)
        if m and not re.search(r"-export\.(mp4|mov)$", f, re.I):
            takes.append((int(m.group(2)), int(m.group(1)), f))
    takes.sort()
    if only:
        takes = [x for x in takes if x[0] in only]
    if not takes:
        die("no raw takes (`vNN K - *.mp4`) in " + folder)
    titles = package_titles(folder)
    man_path = os.path.join(folder, "tella_uploads.json")
    man = load_manifest(man_path)
    done = []
    for k, vnum, f in takes:
        path = os.path.join(folder, f)
        if not a.redo and (already(man, path) or os.path.exists(re.sub(r"\.(mp4|mov)$", "-export.mp4", path, flags=re.I))):
            print("skip  short %d  %s (already uploaded or exported)" % (k, f))
            continue
        title = titles.get(k, "")
        name = ("v%d Short %d – %s" % (vnum, k, title) if title else "v%d Short %d" % (vnum, k))[:255]
        sid, info = upload_source(t, path, a.dry_run)
        landscape = info["width"] > info["height"]
        cap_y = CAPTION_Y_CROPPED if landscape else CAPTION_Y_NATIVE
        crop = None
        if landscape:
            if (info["width"], info["height"]) == (3840, 2160):
                crop = dict(SHORTS_CROP_4K)
            else:  # scale the 4K crop to this frame size
                s = info["width"] / 3840.0
                crop = {"top": 0, "bottom": 0, "left": round(SHORTS_CROP_4K["left"] * s), "right": round(SHORTS_CROP_4K["right"] * s)}
        entry = dict(info, short=k, name=name, sourceId=sid, crop=crop, captionY=cap_y)
        if a.dry_run:
            print("dry   short %d  %dx%d %.0fs → %s  crop=%s" % (k, info["width"], info["height"], info.get("duration", 0), name, crop))
            continue
        v = t.call("POST", "/videos", {
            "name": name, "sourceId": sid,
            "dimensions": {"width": 1080, "height": 1920},
            "defaultClipTransition": "hard_cut",
            "captionPosition": {"x": 0.5, "y": cap_y},
        })["video"]
        vid = v["id"]
        cid = (v.get("clipIds") or [None])[0] or t.call("GET", "/videos/%s/clips" % vid)["clips"][0]["id"]
        t.call("PATCH", "/videos/%s/clips/%s" % (vid, cid), {"corners": "none", "borderStyle": "none"})
        layout = {"layout": {"kind": "fullscreen"}}
        if crop:
            layout["crop"] = crop
        t.call("PATCH", "/videos/%s/clips/%s/layouts/%s" % (vid, cid, base_layout(t, vid, cid)), layout)
        entry.update(videoId=vid, clipId=cid, editUrl=edit_url(vid))
        man[f] = entry
        save_manifest(man_path, man)
        done.append((f, entry))
        print("ok    short %d  %s  video=%s clip=%s  (%ss upload)" % (k, name, vid, cid, info["upload_s"]))
    finish(t, done, man, man_path, a.no_wait, transcript=True)


def cmd_longform(t, a):
    files = [os.path.abspath(f) for f in a.files]
    for f in files:
        if not os.path.isfile(f):
            die("no such file: " + f)
    man_path = os.path.join(os.path.dirname(files[0]), "tella_uploads.json")
    man = load_manifest(man_path)
    vid = None
    if not a.redo:
        prior = [man[os.path.basename(p)] for p in files if already(man, p) and man[os.path.basename(p)].get("videoId")]
        if prior:
            vid = prior[0]["videoId"]
    done = []
    for i, path in enumerate(files):
        f = os.path.basename(path)
        if not a.redo and already(man, path):
            print("skip  take %d  %s  video=%s (already uploaded)" % (i + 1, f, man[f].get("videoId")))
            continue
        sid, info = upload_source(t, path, a.dry_run)
        if a.dry_run:
            print("dry   take %d  %s  %dx%d %.0fs" % (i + 1, f, info["width"], info["height"], info.get("duration", 0)))
            continue
        if vid is None:
            v = t.call("POST", "/videos", {
                "name": a.name[:255], "sourceId": sid,
                "dimensions": {"width": 1920, "height": 1080},
            })["video"]
            vid = v["id"]
            cid = (v.get("clipIds") or [None])[0] or t.call("GET", "/videos/%s/clips" % vid)["clips"][0]["id"]
        else:
            cid = t.call("POST", "/videos/%s/clips" % vid, {"sourceId": sid, "name": os.path.splitext(f)[0][:255]})["clip"]["id"]
        entry = dict(info, take=i + 1, sourceId=sid, videoId=vid, clipId=cid, editUrl=edit_url(vid), name=a.name)
        man[f] = entry
        save_manifest(man_path, man)
        done.append((f, entry))
        print("ok    take %d  %s  video=%s clip=%s  (%ss upload)" % (i + 1, f, vid, cid, info["upload_s"]))
    finish(t, done, man, man_path, a.no_wait, transcript=True)


def cmd_assets(t, a):
    paths = []
    for p in a.paths:
        p = os.path.abspath(p)
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if os.path.splitext(f)[1].lower() in VIDEO_EXT | IMAGE_EXT and not f.startswith("."):
                    paths.append(os.path.join(p, f))
        elif os.path.isfile(p):
            paths.append(p)
        else:
            die("no such file or folder: " + p)
    if not paths:
        die("no .mp4/.mov/.png/.jpg files found")
    by_dir = {}
    for p in paths:
        by_dir.setdefault(os.path.dirname(p), []).append(p)
    for d, files in by_dir.items():
        man_path = os.path.join(d, "tella_sources.json")
        man = load_manifest(man_path)
        done = []
        for path in files:
            f = os.path.basename(path)
            if not a.redo and already(man, path):
                print("skip  %s  source=%s" % (f, man[f]["sourceId"]))
                continue
            sid, info = upload_source(t, path, a.dry_run)
            if a.dry_run:
                print("dry   %s  %dx%d" % (f, info["width"], info["height"]))
                continue
            man[f] = dict(info, sourceId=sid)
            save_manifest(man_path, man)
            done.append((f, man[f]))
            print("ok    %s  source=%s  (%ss upload)" % (f, sid, info["upload_s"]))
        finish(t, done, man, man_path, a.no_wait, transcript=False)


def finish(t, done, man, man_path, no_wait, transcript):
    if not done:
        return
    if no_wait:
        print("manifest: " + man_path)
        return
    failed = False
    for f, e in done:
        st = wait_ready(t, e["sourceId"])
        e["status"] = st
        if transcript and st == "ready" and e.get("videoId"):
            if e.get("audio") is False:
                e["transcript"] = "no audio"
            else:
                e["transcript"] = wait_transcript(t, e["videoId"], e["clipId"])
        failed |= st != "ready"
        man[f] = e
        print("%-5s %s%s" % (st, f, "" if not transcript else "  transcript=%s" % e.get("transcript")))
    save_manifest(man_path, man)
    vids = sorted({e["editUrl"] for _, e in done if e.get("editUrl")})
    for u in vids:
        print("edit: " + u)
    print("manifest: " + man_path)
    if failed:
        sys.exit(1)


def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("shorts")
    s.add_argument("folder")
    s.add_argument("--only", help="comma-separated short numbers, e.g. 1,3")
    l = sub.add_parser("longform")
    l.add_argument("files", nargs="+")
    l.add_argument("--name", required=True)
    x = sub.add_parser("assets")
    x.add_argument("paths", nargs="+")
    sub.add_parser("check")
    for p in (s, l, x):
        p.add_argument("--no-wait", action="store_true", help="don't wait for Tella to finish processing")
        p.add_argument("--dry-run", action="store_true", help="probe files and show the plan; upload nothing")
    for p in (s, l, x):
        p.add_argument("--redo", action="store_true", help="upload again even if already in the manifest")
    a = ap.parse_args()
    if not a.cmd:
        ap.print_help()
        sys.exit(2)
    t = Tella("") if getattr(a, "dry_run", False) else Tella(api_key())
    try:
        if a.cmd == "check":
            n = len(t.call("GET", "/videos").get("videos", []))
            print("ok    API key works (%d videos on the first page)" % n)
        elif a.cmd == "shorts":
            cmd_shorts(t, a)
        elif a.cmd == "longform":
            cmd_longform(t, a)
        else:
            cmd_assets(t, a)
    except RuntimeError as e:
        die(str(e), 1)


if __name__ == "__main__":
    main()
