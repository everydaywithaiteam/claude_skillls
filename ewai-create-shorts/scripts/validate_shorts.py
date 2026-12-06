#!/usr/bin/env python3
"""Validate an EwAI Shorts Markdown package and Elgato Prompter file."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


SHORT_HEADING = re.compile(r"^## Short (\d+)$")
PROMPTER_SEPARATOR = "\n\n\n"
MARKDOWN_FIELDS = ("Title", "Description", "Tags", "Script", "On-screen phrases")


@dataclass
class Short:
    number: int
    script: str
    tags: str
    on_screen_phrases: str


def compact(text: str) -> str:
    return " ".join(text.split())


def parse_markdown(path: Path) -> list[Short]:
    lines = path.read_text(encoding="utf-8").splitlines()
    starts: list[tuple[int, int]] = []
    for index, line in enumerate(lines):
        match = SHORT_HEADING.match(line)
        if match:
            starts.append((index, int(match.group(1))))

    shorts: list[Short] = []
    for position, (start, number) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        block = lines[start + 1 : end]
        expected_markers = [f"### {label}" for label in MARKDOWN_FIELDS]
        actual_markers = [line for line in block if line.startswith("### ")]
        if actual_markers != expected_markers:
            raise ValueError(
                f"Short {number} fields are {actual_markers}; expected {expected_markers} "
                "in that order."
            )
        fields: dict[str, str] = {}
        for label in MARKDOWN_FIELDS:
            marker = f"### {label}"
            marker_index = block.index(marker)
            value_lines: list[str] = []
            for line in block[marker_index + 1 :]:
                if line.startswith(("### ", "## ")):
                    break
                if line.strip():
                    value_lines.append(line.strip())
            if label in ("Script", "Tags") and len(value_lines) != 1:
                raise ValueError(
                    f"Short {number} {label.lower()} must be on exactly one physical line."
                )
            value = value_lines[0] if label == "Script" else compact(" ".join(value_lines))
            if not value:
                raise ValueError(f"Short {number} has an empty {label.lower()} field.")
            fields[label] = value
        shorts.append(
            Short(
                number=number,
                tags=fields["Tags"],
                script=fields["Script"],
                on_screen_phrases=fields["On-screen phrases"],
            )
        )
    return shorts


def parse_prompter(path: Path) -> list[str]:
    text = path.read_bytes().decode("utf-8")
    if not text.endswith("\n"):
        raise ValueError("The final script must end with one LF newline.")

    scripts = text[:-1].split(PROMPTER_SEPARATOR)
    for number, script in enumerate(scripts, start=1):
        if not script or script != script.strip() or script.splitlines() != [script]:
            raise ValueError(
                f"Short {number} must be one spoken line, with exactly two empty "
                "lines between scripts and no leading or trailing blank lines."
            )
    return scripts


def validate(markdown: Path, prompter: Path, expected_count: int) -> list[str]:
    errors: list[str] = []
    try:
        md_shorts = parse_markdown(markdown)
    except (OSError, ValueError) as exc:
        return [f"Markdown error: {exc}"]
    try:
        prompter_shorts = parse_prompter(prompter)
    except (OSError, ValueError) as exc:
        return [f"Prompter error: {exc}"]

    if len(md_shorts) != expected_count:
        errors.append(f"Markdown contains {len(md_shorts)} Shorts; expected {expected_count}.")
    if len(prompter_shorts) != expected_count:
        errors.append(f"Prompter contains {len(prompter_shorts)} Shorts; expected {expected_count}.")

    expected_numbers = list(range(1, expected_count + 1))
    md_numbers = [short.number for short in md_shorts]
    if md_numbers != expected_numbers:
        errors.append(f"Markdown numbering is {md_numbers}; expected {expected_numbers}.")

    for md_short, prompter_script in zip(md_shorts, prompter_shorts):
        if md_short.script != prompter_script:
            errors.append(f"Short {md_short.number} script differs between files.")

    for md_short in md_shorts:
        tags = [tag.strip() for tag in md_short.tags.split(",")]
        if any(not tag for tag in tags):
            errors.append(f"Short {md_short.number} tags contain an empty comma-separated item.")
        if not 6 <= len(tags) <= 10:
            errors.append(
                f"Short {md_short.number} contains {len(tags)} tags; expected 6 to 10."
            )
        if any("#" in tag for tag in tags):
            errors.append(f"Short {md_short.number} tags must not contain hashtags.")
        if "everyday with ai" not in {tag.casefold() for tag in tags}:
            errors.append(f"Short {md_short.number} tags must include 'Everyday With AI'.")

        phrases = [phrase.strip() for phrase in md_short.on_screen_phrases.split("→")]
        if not 2 <= len(phrases) <= 3 or any(not phrase for phrase in phrases):
            errors.append(
                f"Short {md_short.number} must contain 2 or 3 non-empty on-screen "
                "phrases separated by '→'."
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--markdown", required=True, type=Path)
    parser.add_argument("--prompter", required=True, type=Path)
    parser.add_argument("--expected-count", required=True, type=int)
    args = parser.parse_args()

    if args.expected_count < 1:
        print("ERROR: --expected-count must be at least 1.", file=sys.stderr)
        return 2

    errors = validate(args.markdown, args.prompter, args.expected_count)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(
        f"Validated {args.expected_count} Shorts: upload-ready Markdown field order, "
        "comma-separated tags, on-screen phrases, matching spoken scripts, and "
        "two empty lines between Prompter scripts are correct."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
