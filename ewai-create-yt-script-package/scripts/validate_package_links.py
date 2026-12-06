#!/usr/bin/env python3
"""Validate portable cross-links in an Everyday With AI video package."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


LIVE_BASE = "https://videos-c06.pages.dev"
MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)
SECTION_RE = re.compile(r"^##\s+(Section\s+\d+\s+–\s+.+?)\s*$", re.MULTILINE)
WIKILINK_RE = re.compile(r"\[\[[^\]]+\]\]")
BACK_LINK_RE = re.compile(r"^\[← Back to index\]\(([^)]+)\)\s*$")
LIVE_LINE_RE = re.compile(r"^Live:\s+\[[^\]]+\]\(([^)]+)\)\s*$", re.MULTILINE)


def heading_slug(heading: str) -> str:
    """Apply the web viewer's heading ID rule."""
    lowered = heading.strip().lower()
    no_punctuation = "".join(
        ch for ch in lowered if ch.isalnum() or ch.isspace() or ch == "-"
    )
    return "".join("-" if ch.isspace() else ch for ch in no_punctuation)


def encoded_relative_path(path: Path) -> str:
    return "/".join(quote(part, safe="-._~") for part in path.parts)


def encoded_viewer_path(path: Path) -> str:
    return quote(path.as_posix(), safe="-._~")


def find_content_root(video: Path, explicit: Path | None) -> Path | None:
    if explicit:
        return explicit.resolve()
    for candidate in (video, *video.parents):
        if candidate.name == "Everyday With AI":
            return candidate
    return None


def markdown_headings(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return {heading_slug(match.group(1)) for match in HEADING_RE.finditer(text)}


def first_nonblank_line(text: str) -> str:
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_project", type=Path)
    parser.add_argument("--content-root", type=Path)
    parser.add_argument(
        "--generated-dir",
        action="append",
        default=[],
        type=Path,
        help="Current generated directory whose files must all be linked from 00-index.md; repeat as needed",
    )
    args = parser.parse_args()

    video = args.video_project.resolve()
    errors: list[str] = []
    if not video.is_dir():
        print(f"ERROR: video project does not exist: {video}")
        return 1

    content_root = find_content_root(video, args.content_root)
    if content_root is None or not content_root.is_dir():
        errors.append(
            "cannot infer the 'Everyday With AI' content root; pass --content-root"
        )
    elif content_root != video and content_root not in video.parents:
        errors.append(f"video project is not beneath content root: {content_root}")
    else:
        try:
            video_from_root = video.relative_to(content_root)
        except ValueError:
            video_from_root = Path()
        if not video_from_root.parts or video_from_root.parts[0] != "videos":
            errors.append(
                "video project must be beneath the 'videos/' directory in the publishing root"
            )

    index = video / "00-index.md"
    if not index.is_file():
        errors.append(f"missing video index: {index}")
        index_text = ""
    else:
        index_text = index.read_text(encoding="utf-8")

    expected_viewer_url = ""
    if index.is_file() and content_root is not None:
        try:
            index_from_root = index.relative_to(content_root)
        except ValueError:
            index_from_root = Path()
        if index_from_root.parts:
            expected_viewer_url = (
                f"{LIVE_BASE}/viewer.html?f={encoded_viewer_path(index_from_root)}"
            )

    live_lines = LIVE_LINE_RE.findall(index_text)
    if len(live_lines) != 1:
        errors.append(
            f"00-index.md must contain exactly one 'Live:' viewer link; found {len(live_lines)}"
        )
    elif expected_viewer_url and live_lines[0] != expected_viewer_url:
        errors.append(
            f"00-index.md has the wrong viewer link; expected: {expected_viewer_url}"
        )

    index_nonblank = [line.strip() for line in index_text.splitlines() if line.strip()]
    if len(index_nonblank) < 3 or not index_nonblank[2].startswith("Live:"):
        errors.append(
            "00-index.md must place its Live: line after the title and one-line summary"
        )

    indexed_local_files: set[Path] = set()
    for raw_target in MARKDOWN_LINK_RE.findall(index_text):
        parsed = urlsplit(raw_target.strip())
        if parsed.scheme or raw_target.startswith("/"):
            continue
        local_part = unquote(parsed.path)
        if local_part:
            indexed_local_files.add((index.parent / local_part).resolve())

    generated_dirs = [path.resolve() for path in args.generated_dir]
    if not generated_dirs:
        inferred: set[Path] = set()
        for target in indexed_local_files:
            try:
                parts = target.relative_to(video).parts
            except ValueError:
                continue
            if parts and re.fullmatch(
                r"yt_(?:production_package|video_vizualizations)_v\d+", parts[0]
            ):
                inferred.add(video / parts[0])
        generated_dirs = sorted(inferred)

    scoped_markdown: set[Path] = {index} if index.is_file() else set()
    scoped_markdown.update(
        path for path in indexed_local_files if path.suffix.lower() == ".md" and path.is_file()
    )
    for generated_dir in generated_dirs:
        if not generated_dir.is_dir():
            errors.append(f"generated directory does not exist: {generated_dir}")
            continue
        try:
            generated_dir.relative_to(video)
        except ValueError:
            errors.append(f"generated directory is outside the video project: {generated_dir}")
            continue
        for artifact in generated_dir.rglob("*"):
            if not artifact.is_file() or any(part.startswith(".") for part in artifact.parts):
                continue
            if artifact.resolve() not in indexed_local_files:
                errors.append(
                    f"00-index.md does not link generated file: {artifact.relative_to(video)}"
                )
            if artifact.suffix.lower() == ".md":
                scoped_markdown.add(artifact.resolve())

    markdown_files = sorted(scoped_markdown)
    heading_cache: dict[Path, set[str]] = {}
    section_sequences: dict[Path, list[str]] = {}

    for source in markdown_files:
        text = source.read_text(encoding="utf-8")
        source_label = source.relative_to(video)

        if WIKILINK_RE.search(text):
            errors.append(f"{source_label}: contains a wikilink")

        if source != index:
            first = first_nonblank_line(text)
            back_match = BACK_LINK_RE.match(first)
            if not back_match:
                errors.append(
                    f"{source_label}: first non-blank line is not a ← Back to index link"
                )

        if re.search(r"(?:^|/)b_roll_requirements[^/]*\.md$", source.name, re.I):
            sections = SECTION_RE.findall(text)
            if sections:
                section_sequences[source] = sections
                for section_match in SECTION_RE.finditer(text):
                    tail = text[section_match.end() :].lstrip("\n")
                    first_after = tail.splitlines()[0].strip() if tail.splitlines() else ""
                    if not first_after.startswith("Related:"):
                        errors.append(
                            f"{source_label}#{heading_slug(section_match.group(1))}: missing immediate Related: line"
                        )

        for line_number, line in enumerate(text.splitlines(), start=1):
            links = MARKDOWN_LINK_RE.findall(line)
            if not links:
                continue
            for raw_target in links:
                target = raw_target.strip()
                if " " in target:
                    errors.append(
                        f"{source_label}:{line_number}: link contains an unencoded space: {target}"
                    )
                parsed = urlsplit(target)

                if parsed.scheme in {"http", "https"}:
                    if target.startswith(LIVE_BASE + "/"):
                        if parsed.path == "/viewer.html":
                            continue
                        if content_root is None:
                            continue
                        live_relative = Path(unquote(parsed.path.lstrip("/")))
                        local_from_live = (content_root / live_relative).resolve()
                        if not local_from_live.is_file():
                            errors.append(
                                f"{source_label}:{line_number}: live URL has no local source file: {target}"
                            )
                    continue

                if parsed.scheme or target.startswith("/") or target.startswith("file://"):
                    errors.append(
                        f"{source_label}:{line_number}: local link is not relative: {target}"
                    )
                    continue

                local_part = unquote(parsed.path)
                destination = (source.parent / local_part).resolve() if local_part else source
                if not destination.is_file():
                    errors.append(
                        f"{source_label}:{line_number}: missing linked file: {target}"
                    )
                    continue

                if parsed.fragment:
                    if destination.suffix.lower() != ".md":
                        errors.append(
                            f"{source_label}:{line_number}: heading fragment targets a non-Markdown file: {target}"
                        )
                        continue
                    headings = heading_cache.setdefault(
                        destination, markdown_headings(destination)
                    )
                    fragment = unquote(parsed.fragment)
                    if fragment not in headings:
                        errors.append(
                            f"{source_label}:{line_number}: missing heading '#{fragment}' in {destination.relative_to(video)}"
                        )

            local_visual_targets = []
            live_visual_targets = set()
            for raw_target in links:
                parsed = urlsplit(raw_target.strip())
                if parsed.scheme in {"http", "https"} and raw_target.startswith(LIVE_BASE + "/"):
                    live_visual_targets.add(raw_target.strip())
                elif parsed.path.lower().endswith(".html") and not parsed.scheme:
                    local_visual_targets.append(raw_target.strip())

            for local_target in local_visual_targets:
                if content_root is None:
                    continue
                local_path = (source.parent / unquote(urlsplit(local_target).path)).resolve()
                try:
                    root_relative = local_path.relative_to(content_root)
                except ValueError:
                    errors.append(
                        f"{source_label}:{line_number}: visualization is outside the publishing root: {local_target}"
                    )
                    continue
                expected_live = f"{LIVE_BASE}/{encoded_relative_path(root_relative)}"
                if expected_live not in live_visual_targets:
                    errors.append(
                        f"{source_label}:{line_number}: visualization lacks matching Open live link: {expected_live}"
                    )

    if section_sequences:
        sequences = list(section_sequences.items())
        canonical_path, canonical = sequences[0]
        for path, sections in sequences[1:]:
            if sections != canonical:
                errors.append(
                    f"section headings differ: {path.relative_to(video)} does not match {canonical_path.relative_to(video)}"
                )

    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAIL: {len(errors)} link/package error(s)")
        return 1

    print(
        f"PASS: {len(markdown_files)} Markdown file(s) checked; "
        "all local files, headings, back-links, visual pairs, viewer links, and live URL mappings are valid"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
