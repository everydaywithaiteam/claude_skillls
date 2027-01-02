#!/usr/bin/env python3
"""Write the Elgato prompter files from a Shorts Markdown package.

  build_prompter.py --markdown yt_shorts/youtube-shorts-package-v1.md [--library-name "v22 shorts"]

Writes elgato-prompter-shorts-vN.txt beside the package (never over an existing one) and, with
--library-name, the same text as a new script in Elgato Studio's Scripts library.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_shorts import parse_markdown, render_prompter  # noqa: E402

LIBRARY = Path.home() / "Documents/Elgato Studio/Scripts"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--markdown", required=True, type=Path)
    parser.add_argument("--library-name", help='script name in Elgato Studio, e.g. "v22 shorts"')
    args = parser.parse_args()

    version = re.search(r"-v(\d+)\.md$", args.markdown.name)
    if not version:
        print("ERROR: the package must be named youtube-shorts-package-vN.md", file=sys.stderr)
        return 1
    try:
        text = render_prompter([(s.number, s.script) for s in parse_markdown(args.markdown)])
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    txt = args.markdown.with_name(f"elgato-prompter-shorts-v{version.group(1)}.txt")
    if not txt.exists():
        txt.write_text(text, encoding="utf-8")
        print(f"Wrote {txt}")
    elif txt.read_text(encoding="utf-8") == text:
        print(f"Already up to date: {txt}")
    else:
        print(f"ERROR: {txt} exists with different text; use the next version number.", file=sys.stderr)
        return 1

    if args.library_name:
        if not LIBRARY.is_dir():
            print(f"Skipped Elgato Studio: {LIBRARY} doesn't exist.")
            return 0
        target, n = LIBRARY / f"{args.library_name}.md", 2
        while target.exists():
            target, n = LIBRARY / f"{args.library_name} v{n}.md", n + 1
        target.write_text(text, encoding="utf-8")
        print(f"Wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
