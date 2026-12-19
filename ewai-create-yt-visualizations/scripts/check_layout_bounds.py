#!/usr/bin/env python3
"""Check that every visual's content stays inside the area its layout shows.

Usage: python3 check_layout_bounds.py <yt_video_vizualizations_vN folder or .html file> [...]

Each file declares its layout in <meta name="eai-layout" content="...">. Layouts that show
the whole canvas (viz-full, viz-bubble, split-right, split-left) only need the content inside
the 1920x1080 canvas. split-half is cropped by Tella to the centre column (x 480-1440, measured
2026-12-19), so every foreground element must sit inside it, with 48 px of padding.

The page is loaded at 1920x1080, every animation is jumped to its end, and the bounding box
of each visible foreground element is measured. Background dots and the corner logo are
ignored (the logo is allowed to be cropped). Exits 1 on any error.
"""

from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright

# Visible area in artboard px for each layout: (left, right). Tella shows the full height.
VISIBLE = {
    "viz-full": (0, 1920),
    "viz-bubble": (0, 1920),
    "split-right": (0, 1920),
    "split-left": (0, 1920),
    "split-half": (480, 1440),
}
PADDING = {"split-half": 48}

MEASURE = """
() => {
  document.getAnimations().forEach(a => { try { a.finish(); } catch (e) { a.currentTime = 1e9; } });
  const skip = el => el.closest('.ambient, .eai-brand, [data-eai-background], footer');
  const out = [];
  for (const el of document.querySelectorAll('.scene-content *, .scene-content')) {
    if (skip(el)) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const drawsBox = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(cs.borderTopWidth) > 0
      || cs.boxShadow !== 'none';
    const isGraphic = ['svg', 'img'].includes(el.tagName.toLowerCase());
    let r;
    if (drawsBox || isGraphic) {
      r = el.getBoundingClientRect();
    } else if (hasText) {
      // Measure the words themselves, not the (possibly wider) text block.
      const range = document.createRange();
      let L = Infinity, R = -Infinity, T = Infinity, B = -Infinity;
      for (const n of el.childNodes) {
        if (n.nodeType !== 3 || !n.textContent.trim()) continue;
        range.selectNodeContents(n);
        for (const q of range.getClientRects()) {
          L = Math.min(L, q.left); R = Math.max(R, q.right); T = Math.min(T, q.top); B = Math.max(B, q.bottom);
        }
      }
      r = {left: L, right: R, top: T, bottom: B, width: R - L, height: B - T};
    } else continue;
    if (!(r.width >= 1 && r.height >= 1)) continue;
    const label = (typeof el.className === 'string' && el.className ? el.className : el.tagName)
      + (hasText ? ': ' + el.textContent.trim().slice(0, 40) : '');
    out.push({label: String(label), left: r.left, right: r.right, top: r.top, bottom: r.bottom});
  }
  return out;
}
"""


async def check(page, path: Path) -> list[str]:
    html = path.read_text(encoding="utf-8")
    match = re.search(r'<meta\s+name="eai-layout"\s+content="([^"]+)"', html, flags=re.I)
    layout = match.group(1).strip().lower() if match else "viz-full"
    if layout not in VISIBLE:
        return [f"{path.name}: unknown eai-layout {layout!r}"]
    left, right = VISIBLE[layout]
    pad = PADDING.get(layout, 0)
    await page.goto(path.as_uri())
    await page.wait_for_timeout(200)
    boxes = await page.evaluate(MEASURE)
    errors = []
    for box in boxes:
        if box["left"] < left + pad - 0.5 or box["right"] > right - pad + 0.5 or box["top"] < -0.5 or box["bottom"] > 1080.5:
            errors.append(
                f"{path.name} ({layout}): '{box['label']}' spans x {box['left']:.0f}-{box['right']:.0f}, "
                f"y {box['top']:.0f}-{box['bottom']:.0f}; it must stay inside x {left + pad}-{right - pad}, y 0-1080"
            )
    return errors


async def main(paths: list[Path]) -> int:
    files: list[Path] = []
    for p in paths:
        files += sorted(p.glob("[0-9][0-9]_*.html")) if p.is_dir() else [p]
    if not files:
        print("ERROR: no visualization HTML files found")
        return 1
    errors: list[str] = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        for f in files:
            errors += await check(page, f)
        await browser.close()
    for e in errors:
        print(f"ERROR: {e}")
    print(f"{'FAIL' if errors else 'PASS'}: {len(files)} file(s) checked, {len(errors)} element(s) outside their layout's visible area")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main([Path(a).resolve() for a in sys.argv[1:]])))
