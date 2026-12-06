#!/usr/bin/env python3
"""Render Paper Studio on-camera overlays to transparent PNGs plus a placement manifest.

Usage: render_overlays.py <overlays-spec.json> <output-dir>

The spec is a JSON list built from the Tella edit map's `#### Overlays` tables:
  [{"id": "OV01", "type": "topic", "content": "02 / Write a real brief / 5"},
   {"id": "OV02", "type": "card",  "content": "Say what Claude can't see / Who the client is / What they care about"},
   {"id": "OV03", "type": "stat",  "content": "1.33M -> 330K / tokens, same build"},
   {"id": "OV04", "type": "pop",   "content": "it can't read *your head*"}]

Writes <output-dir>/OVnn_<type>.png (2x, transparent) and <output-dir>/overlays.json with each
overlay's Tella placement on the 1920x1080 artboard: point {xPct, yPct}, dimensions {width, height}.
Requires Python Playwright with Chromium.
"""
from __future__ import annotations

import asyncio
import html
import json
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright

W, H = 1920, 1080
PAD = 40  # transparent margin around each element so soft shadows are not clipped
RIGHT_X = 1304  # left edge of the right-hand card column (card width 560, 56px from the edge)
TYPES = ("topic", "card", "stat", "pop")

CSS = """
*{box-sizing:border-box}html,body{margin:0;background:transparent;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;color:#20252b}
.wrap{display:inline-block;padding:__PAD__px}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.topic{display:flex;align-items:center;justify-content:space-between;width:__TOPICW__px}
.pill{display:flex;align-items:center;gap:16px;background:rgba(255,255,255,.95);border:1px solid #dfe4e8;border-radius:999px;padding:14px 30px 14px 16px;box-shadow:0 14px 36px rgba(0,0,0,.18)}
.pill .n{font:600 20px ui-monospace,SFMono-Regular,Menlo,monospace;color:#fff;background:#2868d8;border-radius:999px;padding:6px 14px}
.pill .t{font-size:28px;font-weight:650;letter-spacing:-.01em}
.prog{display:flex;gap:10px;padding:10px}.prog i{width:48px;height:10px;border-radius:10px;background:rgba(255,255,255,.4);box-shadow:0 2px 8px rgba(0,0,0,.15)}.prog i.done{background:#fff}.prog i.on{background:#2868d8;box-shadow:0 0 0 3px #fff,0 2px 8px rgba(0,0,0,.2)}
.card{width:560px;background:#fff;border-radius:24px;box-shadow:0 22px 56px rgba(0,0,0,.24);padding:34px 38px;display:grid;gap:20px}
.label{font:600 18px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.14em;text-transform:uppercase;color:#2868d8}
.item{display:flex;gap:16px;align-items:center;font-size:28px;font-weight:600;letter-spacing:-.01em;line-height:1.2}.item b{flex:0 0 14px;height:14px;border-radius:50%;background:#138b82}
.stat{width:560px;display:flex;align-items:center;gap:22px;background:#fff0df;border:2px solid #d47727;border-radius:22px;padding:22px 30px;box-shadow:0 18px 44px rgba(0,0,0,.2)}
.stat .v{font-size:56px;font-weight:850;letter-spacing:-.04em;color:#b4601c;white-space:nowrap}.stat .v s{font-size:36px;color:#9a7a5c;text-decoration-thickness:3px;margin-right:6px}.stat .v .to{font-size:34px;color:#9a7a5c;margin:0 8px}.stat .v .a{color:#138b82}
.stat .c{font-size:24px;line-height:1.3;color:#5b3a1c}
.pop{background:rgba(32,37,43,.88);color:#fff;border-radius:20px;padding:18px 34px;font-size:44px;font-weight:750;letter-spacing:-.015em;white-space:nowrap;box-shadow:0 14px 36px rgba(0,0,0,.22)}
.pop em{font-style:normal;background:#2868d8;border-radius:10px;padding:0 12px}
""".replace("__PAD__", str(PAD)).replace("__TOPICW__", str(W - 2 * 56))


def parts(content: str) -> list[str]:
    return [p.strip() for p in re.split(r"\s+/\s+", content) if p.strip()]


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def topic(content: str) -> str:
    p = parts(content)
    if len(p) != 3 or not p[0].isdigit() or not p[2].isdigit():
        raise ValueError(f"topic needs 'NN / Title / total', got {content!r}")
    n, title, total = int(p[0]), p[1], int(p[2])
    segs = "".join(
        f'<i class="{"done" if i < n else "on" if i == n else ""}"></i>' for i in range(1, total + 1)
    )
    return (f'<div class="topic"><div class="pill"><span class="n">{n:02d}</span><span class="t">{esc(title)}</span></div>'
            f'<div class="prog" aria-label="Item {n} of {total}">{segs}</div></div>')


def card(content: str) -> str:
    p = parts(content)
    if not 2 <= len(p) <= 4:
        raise ValueError(f"card needs 'Label / item / item [/ item]', got {content!r}")
    items = "".join(f'<div class="item"><b></b>{esc(i)}</div>' for i in p[1:])
    return f'<div class="card"><div class="label">{esc(p[0])}</div>{items}</div>'


def stat(content: str) -> str:
    p = parts(content)
    if len(p) != 2:
        raise ValueError(f"stat needs 'value / caption', got {content!r}")
    value = p[0]
    m = re.fullmatch(r"(.+?)\s*(?:->|→)\s*(.+)", value)
    if m:
        v = f'<s>{esc(m[1])}</s><span class="to">→</span><span class="a">{esc(m[2])}</span>'
    else:
        v = esc(value)
    return f'<div class="stat"><div class="v">{v}</div><div class="c">{esc(p[1])}</div></div>'


def pop(content: str) -> str:
    text = esc(content.strip())
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    return f'<div class="pop">{text}</div>'


BUILDERS = {"topic": topic, "card": card, "stat": stat, "pop": pop}


def placement(kind: str, w: float, h: float) -> dict:
    """Top-left of the padded PNG on the 1920x1080 artboard."""
    if kind == "topic":
        x, y = 56 - PAD, 44 - PAD
    elif kind in ("card", "stat"):
        x, y = RIGHT_X - PAD, 200 - PAD  # edit-video stacks a stat under a card that shares its time range
    else:  # pop: centred, bottom band
        x, y = (W - w) / 2, 1010 - h + PAD
    return {"point": {"xPct": round(x / W * 100, 3), "yPct": round(y / H * 100, 3)},
            "dimensions": {"width": round(w), "height": round(h)}}


async def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for entry in spec:
            kind = entry["type"]
            if kind not in TYPES:
                raise ValueError(f"{entry['id']}: unknown overlay type {kind!r}")
            body = BUILDERS[kind](entry["content"])
            await page.set_content(f"<html><head><style>{CSS}</style></head><body><div class='wrap'>{body}</div></body></html>")
            el = await page.query_selector(".wrap")
            box = await el.bounding_box()
            name = f"{entry['id']}_{kind}.png"
            await el.screenshot(path=str(out / name), omit_background=True)
            manifest.append({"id": entry["id"], "type": kind, "content": entry["content"], "file": name,
                             **placement(kind, box["width"], box["height"])})
            print("rendered", name, flush=True)
        await browser.close()
    (out / "overlays.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
