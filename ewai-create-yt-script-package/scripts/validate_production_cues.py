#!/usr/bin/env python3
"""Validate production-cue consistency inside an EwAI production package."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


CUE_RE = re.compile(
    r"^(?P<cue>\[(?:ON CAMERA|SCREEN[ _]RECORDING:[^\]]+|VISUALIZATION:[^\]]+|B-ROLL:[^\]]+)\])(?:\((?P<link>[^)]+)\))?\s*$",
    re.MULTILINE,
)
VIS_RE = re.compile(r"\b(\d{2}_[a-z0-9]+(?:_[a-z0-9]+)*\.html)\b")
BROLL_RE = re.compile(r"\b(\d{2}_[a-z0-9]+(?:_[a-z0-9]+)*\.mp4)\b")
VIS_COUNT_RE = re.compile(r"^###\s+Visualizations\s+\((\d+)\)", re.MULTILINE | re.I)
BROLL_COUNT_RE = re.compile(r"^###\s+B-roll clips\s+\((\d+)\)", re.MULTILINE | re.I)
BROLL_HEADING_RE = re.compile(
    r"^#{2,3}\s+(\d{2}_[a-z0-9]+(?:_[a-z0-9]+)*\.mp4)\s*$", re.MULTILINE
)
VIS_REQUIREMENTS_HEADING_RE = re.compile(
    r"^##\s+(\d{2}_[a-z0-9]+(?:_[a-z0-9]+)*\.html)\s*$", re.MULTILINE
)
SCREEN_CUE_RE = re.compile(r"\[SCREEN[ _]RECORDING: (\d{2,}): .+\]")
CAPTURE_HEADING_RE = re.compile(r"^### recording-(\d{2,})[ \t]*$", re.MULTILINE)
SECTION_RE = re.compile(r"^##\s+(Section\s+\d+\s+–\s+.+?)\s*$", re.MULTILINE)
TELLA_MAP_HEADING_RE = re.compile(r"^###\s+Tella edit map\s*$", re.MULTILINE)
WORD_RE = re.compile(r"\b[\w’'-]+\b")
OVERLAY_CUE_RE = re.compile(
    r"^\[OVERLAY: (?P<id>OV\d{2}) (?P<type>topic|card|stat|pop) — (?P<content>[^\]]+)\]\s*$", re.MULTILINE
)
ANY_OVERLAY_RE = re.compile(r"^\[OVERLAY:.*$", re.MULTILINE)
OVERLAYS_HEADING_RE = re.compile(r"^####\s+Overlays\s*$", re.MULTILINE)
FIELD_SPLIT_RE = re.compile(r"\s+/\s+")
MIN_INSERT_COVERAGE_WORDS = 18
# Shot pacing, from references/shot-layouts.md (about 2.2-2.5 spoken words a second).
MIN_SHOT_WORDS = 18          # ~8 s
PING_PONG_WORDS = 23         # ~10 s
MAX_CAMERA_WORDS = 90        # ~40 s
LONG_VIDEO_WORDS = 1100      # ~8 min
LAYOUTS_BY_COVERAGE = {
    "On camera": {"camera"},
    "Screen recording": {"screen-bubble", "screen-full", "split-right", "split-left"},
    "B-roll": {"screen-bubble", "screen-full", "split-right", "split-left"},
    "Visualization": {"viz-full", "viz-bubble", "split-right", "split-left", "split-half"},
}
ELGATO_CUE_RE = re.compile(
    r"^(\[(?:On camera|Screen recording [1-9]\d*|Visualization [1-9]\d*|B-roll [1-9]\d*)\])\s*$",
    re.MULTILINE,
)
ELGATO_UNSPEAKABLE_RE = re.compile(r"\.(?:html|mp4)\b|^\[(?:ON CAMERA|SCREEN[ _]RECORDING|VISUALIZATION|B-ROLL)\b", re.MULTILINE)


def ordered_unique(pattern: re.Pattern[str], text: str) -> list[str]:
    return list(dict.fromkeys(pattern.findall(text)))


def cues(text: str) -> list[str]:
    return [match.group("cue") for match in CUE_RE.finditer(text)]


def elgato_cue(cue: str) -> str:
    """Speakable prompter label for a production cue: no filenames, no leading zeros."""
    if cue == "[ON CAMERA]":
        return "[On camera]"
    recording = SCREEN_CUE_RE.fullmatch(cue)
    if recording:
        return f"[Screen recording {int(recording[1])}]"
    for kind, label, pattern in (("VISUALIZATION", "Visualization", VIS_RE), ("B-ROLL", "B-roll", BROLL_RE)):
        if cue.startswith(f"[{kind}:") and (asset := pattern.search(cue)):
            return f"[{label} {int(asset[1][:2])}]"
    return cue


def elgato_cues_of(text: str) -> list[str]:
    return ELGATO_CUE_RE.findall(text)


def section_labels(text: str, offsets: list[int]) -> list[str]:
    sections = list(SECTION_RE.finditer(text))
    return [
        next((section[1] for section in reversed(sections) if section.start() < offset), "")
        for offset in offsets
    ]


def validate_recordings(script_path: Path, script: str, errors: list[str]) -> None:
    recordings = [
        match for match in CUE_RE.finditer(script)
        if cue_coverage(match["cue"]) == "Screen recording"
    ]
    if not recordings:
        return

    notes_path = script_path.with_name(script_path.name.replace("production_script_", "recording_notes_", 1))
    if not notes_path.is_file():
        errors.append(f"missing same-version recording notes: {notes_path.name}")
        return
    notes = read(notes_path)
    headings = list(CAPTURE_HEADING_RE.finditer(notes))
    identifiers = [f"{index:02d}" for index in range(1, len(recordings) + 1)]
    if [heading[1] for heading in headings] != identifiers:
        errors.append("recording notes must contain one literal recording-XX heading per cue in order")
    if section_labels(notes, [heading.start() for heading in headings]) != section_labels(
        script, [cue.start() for cue in recordings]
    ):
        errors.append("recording notes capture headings must be under their owning script sections")
    for identifier, match in zip(identifiers, recordings):
        cue = SCREEN_CUE_RE.fullmatch(match["cue"])
        if not cue or cue[1] != identifier:
            errors.append(f"expected numbered screen recording cue {identifier}: {match['cue']}")
        if match["link"] != f"./{notes_path.name}#recording-{identifier}":
            errors.append(f"screen recording {identifier} must link to its literal same-version capture heading")


def one_file(package: Path, pattern: str, label: str, errors: list[str]) -> Path | None:
    matches = sorted(package.glob(pattern))
    if len(matches) != 1:
        errors.append(f"expected exactly one {label}; found {len(matches)}")
        return None
    return matches[0]


def read(path: Path | None) -> str:
    return path.read_text(encoding="utf-8") if path else ""


def insert_coverage(text: str) -> list[tuple[str, int]]:
    """Return each direct insert cue and the spoken-word count before the next cue."""
    matches = list(CUE_RE.finditer(text))
    coverage: list[tuple[str, int]] = []
    for index, match in enumerate(matches):
        cue = match.group("cue")
        if not (cue.startswith("[VISUALIZATION:") or cue.startswith("[B-ROLL:")):
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.end() : end]
        spoken_lines: list[str] = []
        for line in block.splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                break
            if stripped and not stripped.startswith(("-", "[OVERLAY:")):
                spoken_lines.append(line)
        coverage.append((cue, len(WORD_RE.findall(" ".join(spoken_lines)))))
    return coverage


def cue_blocks(text: str) -> list[tuple[str, int, bool]]:
    """Return every production cue with its spoken-word count and whether it carries an overlay."""
    matches = list(CUE_RE.finditer(text))
    blocks: list[tuple[str, int, bool]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        spoken: list[str] = []
        has_overlay = False
        for line in text[match.end() : end].splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                break
            if stripped.startswith("[OVERLAY:"):
                has_overlay = True
            elif stripped and not stripped.startswith("-"):
                spoken.append(line)
        blocks.append((match.group("cue"), len(WORD_RE.findall(" ".join(spoken))), has_overlay))
    return blocks


def pacing_warnings(script: str, layouts: list[str]) -> list[str]:
    """Shot-pacing warnings from references/shot-layouts.md. Layouts are in cue order."""
    blocks = cue_blocks(script)
    if len(blocks) != len(layouts):
        return []
    warnings: list[str] = []
    label = lambda i: f"beat {i + 1} ({blocks[i][0][:60]})"
    for i, (cue, words, has_overlay) in enumerate(blocks):
        if i > 0 and words < MIN_SHOT_WORDS and not cue.startswith(("[VISUALIZATION:", "[B-ROLL:")):
            warnings.append(f"{label(i)} has {words} spoken words (~{words / 2.3:.0f} s); shots should hold 8 s or more")
        if cue == "[ON CAMERA]" and words > MAX_CAMERA_WORDS and not has_overlay:
            warnings.append(
                f"{label(i)} runs {words} words (~{words / 2.3:.0f} s) on camera with no overlay; "
                "break it with a split, viz-bubble or overlay"
            )
        if 0 < i < len(blocks) - 1 and words < PING_PONG_WORDS and layouts[i - 1] == layouts[i + 1] != layouts[i]:
            warnings.append(f"{label(i)} is a {words}-word {layouts[i]} between two {layouts[i - 1]} shots (ping-pong)")
    vis = [(i, layouts[i]) for i, block in enumerate(blocks) if block[0].startswith("[VISUALIZATION:")]
    for (_, first), (j, second) in zip(vis, vis[1:]):
        if first == second:
            warnings.append(f"{label(j)} repeats the previous visualization's layout {second}; vary it unless they're a series")
    total = sum(block[1] for block in blocks)
    extra = set(layouts) - {"camera", "screen-bubble"}
    if total >= LONG_VIDEO_WORDS and len(extra) < 3:
        warnings.append(
            f"a ~{total / 2.3 / 60:.0f}-minute script uses only {len(extra)} layout(s) besides camera and "
            "screen-bubble; use at least three"
        )
    return warnings


def coverage_exception_names(script: str) -> set[str]:
    names: set[str] = set()
    for line in script.splitlines():
        if "Coverage exception:" not in line:
            continue
        names.update(VIS_RE.findall(line))
        names.update(BROLL_RE.findall(line))
    return names


def cue_coverage(cue: str) -> str:
    if cue.startswith("[ON CAMERA]"):
        return "On camera"
    if cue.startswith(("[SCREEN RECORDING:", "[SCREEN_RECORDING:")):
        return "Screen recording"
    if cue.startswith("[VISUALIZATION:"):
        return "Visualization"
    if cue.startswith("[B-ROLL:"):
        return "B-roll"
    return ""


def tella_map_rows(section_body: str) -> list[list[str]]:
    """Return cells from the first contiguous Markdown table in the section."""
    rows: list[list[str]] = []
    table_started = False
    for line in section_body.splitlines():
        if not line.strip():
            if table_started:
                break
            continue
        if not line.lstrip().startswith("|"):
            if table_started:
                break
            continue
        table_started = True
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0].lower() == "beat":
            continue
        if cells and set(cells[0]) <= {"-", ":"}:
            continue
        rows.append(cells)
    return rows


def validate_tella_maps(script: str, errors: list[str], map_path: Path, layouts: list[str] | None = None) -> None:
    map_text = read(map_path) if map_path.is_file() else script
    standalone = map_path.is_file()
    if standalone and TELLA_MAP_HEADING_RE.search(script):
        errors.append("standalone Tella edit map is duplicated in the production script")
    sections = list(SECTION_RE.finditer(script))
    map_sections = list(SECTION_RE.finditer(map_text))
    if [section[1] for section in map_sections] != [section[1] for section in sections]:
        errors.append("Tella edit map section headings/order must match the production script")
        return
    for index, section in enumerate(sections):
        end = sections[index + 1].start() if index + 1 < len(sections) else len(script)
        body = script[section.end() : end]
        map_start = map_sections[index].end()
        map_end = map_sections[index + 1].start() if index + 1 < len(map_sections) else len(map_text)
        map_body = map_text[map_start:map_end]
        if not standalone:
            heading = TELLA_MAP_HEADING_RE.search(map_body)
            map_body = map_body[heading.end():] if heading else ""
        rows = tella_map_rows(map_body)
        label = section.group(1)
        if not rows:
            errors.append(f"{label} is missing a Tella edit map")
            continue

        expected = [cue_coverage(match.group("cue")) for match in CUE_RE.finditer(body)]
        actual = []
        for row in rows:
            cell = row[1] if len(row) > 1 else ""
            actual.append(
                next(
                    (
                        coverage
                        for coverage in ("On camera", "Screen recording", "Visualization", "B-roll")
                        if cell == coverage
                        or cell.startswith(coverage + " ")
                        or cell.startswith(coverage + ":")
                    ),
                    cell,
                )
            )
        if actual != expected:
            errors.append(f"{label} Tella edit-map coverage order does not match production cues")
        for row_number, (row, coverage) in enumerate(zip(rows, actual), start=1):
            if len(row) != 6 or any(not cell for cell in row):
                errors.append(
                    f"{label} Tella edit-map row {row_number} must contain six non-empty cells "
                    "(Beat, Coverage, Layout, Start anchor, Hold through, Cut / handoff)"
                )
                continue
            layout = row[2].strip("` ").lower()
            allowed = LAYOUTS_BY_COVERAGE.get(coverage, set())
            if layout not in allowed:
                errors.append(
                    f"{label} Tella edit-map row {row_number}: layout {row[2]!r} doesn't fit {coverage}; "
                    f"use one of {', '.join(sorted(allowed))}"
                )
            if layouts is not None:
                layouts.append(layout)


def overlay_problems(kind: str, content: str) -> list[str]:
    fields = FIELD_SPLIT_RE.split(content.strip())
    words = lambda text: len(WORD_RE.findall(text))
    if kind == "topic":
        if len(fields) != 3 or not fields[0].isdigit() or not fields[2].isdigit():
            return ["topic content must be 'NN / Title / total'"]
        if words(fields[1]) > 5:
            return ["topic title must be 5 words or fewer"]
    elif kind == "card":
        if not 3 <= len(fields) <= 4:
            return ["card content must be 'Label / item / item' with 2-3 items"]
        problems = ["card label must be 5 words or fewer"] if words(fields[0]) > 5 else []
        problems += ["card items must be 6 words or fewer"] if any(words(f) > 6 for f in fields[1:]) else []
        return problems
    elif kind == "stat":
        if len(fields) != 2:
            return ["stat content must be 'value / caption'"]
        if words(fields[1]) > 6:
            return ["stat caption must be 6 words or fewer"]
    elif kind == "pop":
        count = words(content.replace("*", ""))
        if not 2 <= count <= 5:
            return ["pop phrase must be 2-5 words"]
    return []


def overlay_rows(map_body: str) -> list[list[str]]:
    heading = OVERLAYS_HEADING_RE.search(map_body)
    if not heading:
        return []
    rows: list[list[str]] = []
    for line in map_body[heading.end():].splitlines():
        stripped = line.strip()
        if not stripped:
            if rows:
                break
            continue
        if not stripped.startswith("|"):
            break
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells[0].lower() == "overlay" or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append(cells)
    return rows


def validate_overlays(script: str, elgato: str, map_path: Path, errors: list[str]) -> None:
    if ANY_OVERLAY_RE.search(elgato):
        errors.append("Elgato script must not contain [OVERLAY: ...] lines")
    all_lines = ANY_OVERLAY_RE.findall(script)
    overlays = list(OVERLAY_CUE_RE.finditer(script))
    if len(all_lines) != len(overlays):
        errors.append("every overlay line must read '[OVERLAY: OVnn <topic|card|stat|pop> — <content>]'")
    if not overlays:
        return
    ids = [int(match["id"][2:]) for match in overlays]
    if ids != list(range(1, len(ids) + 1)):
        errors.append(f"overlay ids must run OV01, OV02, ... in script order; found {ids}")
    cue_matches = list(CUE_RE.finditer(script))
    totals = set()
    numbers = []
    for match in overlays:
        label = f"{match['id']} {match['type']}"
        previous = [cue for cue in cue_matches if cue.start() < match.start()]
        if not previous or cue_coverage(previous[-1]["cue"]) != "On camera":
            errors.append(f"{label}: overlays may only sit inside an [ON CAMERA] beat")
        for problem in overlay_problems(match["type"], match["content"]):
            errors.append(f"{label}: {problem}")
        if match["type"] == "topic":
            fields = FIELD_SPLIT_RE.split(match["content"].strip())
            if len(fields) == 3 and fields[0].isdigit() and fields[2].isdigit():
                numbers.append(int(fields[0]))
                totals.add(int(fields[2]))
    if len(totals) > 1:
        errors.append("every topic overlay must name the same total")
    if numbers and numbers != sorted(numbers):
        errors.append("topic overlay numbers must increase through the script")

    if not map_path.is_file():
        errors.append("overlays need a standalone Tella edit map with '#### Overlays' tables")
        return
    map_text = read(map_path)
    sections = list(SECTION_RE.finditer(script))
    map_sections = list(SECTION_RE.finditer(map_text))
    if [section[1] for section in sections] != [section[1] for section in map_sections]:
        return  # already reported by validate_tella_maps
    for index, section in enumerate(sections):
        end = sections[index + 1].start() if index + 1 < len(sections) else len(script)
        expected = [
            (match["id"], match["type"], match["content"].strip())
            for match in overlays if section.end() <= match.start() < end
        ]
        map_end = map_sections[index + 1].start() if index + 1 < len(map_sections) else len(map_text)
        rows = overlay_rows(map_text[map_sections[index].end():map_end])
        actual = [tuple(row[:3]) for row in rows]
        if actual != expected:
            errors.append(f"{section[1]}: '#### Overlays' table must list this section's overlays (id, type, content) in script order")
        for row in rows:
            if len(row) != 5 or any(not cell for cell in row):
                errors.append(f"{section[1]}: overlay row {row[0] if row else '?'} must contain five non-empty cells")



SUBSCRIBE_RE = re.compile(r"\bsubscrib", re.I)
HOOK_FILLER_RE = re.compile(r"\b(in this video|hey everyone|hi everyone|welcome back|today I want to)\b", re.I)


def spoken_paragraphs(script: str) -> list[str]:
    """Spoken lines of the script body, in order: no headings, cues, lists or contract."""
    start = script.find("## Section")
    end = script.find("## Production asset contract")
    body = script[start if start >= 0 else 0 : end if end >= 0 else len(script)]
    lines = []
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "[", "-", "|", ">", "`", "Coverage exception")):
            continue
        lines.append(line)
    return lines


ACRONYM_RE = re.compile(r"\b[A-Z]{2,5}s?\b")
PLAIN_ACRONYMS = {"AI", "OK", "TV", "PM", "AM", "US", "UK", "I"}
QUOTE_RE = re.compile(r"[\"“]([^\"”]+)[\"”]")


def spoken_voice_warnings(lines: list[str], total: int) -> list[str]:
    """Checks from references/spoken-voice-guide.md: length, long lines, long quotes, acronyms."""
    warnings: list[str] = []
    if total > 1900:
        warnings.append(f"length: {total} spoken words; aim for 1,200-1,900 (6-12 minutes). Cut whole beats, not sentences")
    sentences = [s for line in lines for s in re.split(r"(?<=[.!?])\s+", line) if s]
    long = [s for s in sentences if len(s.split()) > 22]
    if long:
        sample = "; ".join(f"\"{' '.join(s.split()[:8])}…\" ({len(s.split())} words)" for s in long[:3])
        warnings.append(f"long lines: {len(long)} spoken sentences over 22 words; split them. First: {sample}")
    quotes = [q for line in lines for q in QUOTE_RE.findall(line) if len(q.split()) > 12]
    if quotes:
        warnings.append(f"quotes: {len(quotes)} spoken quotes over 12 words; put them on screen and say the gist")
    acronyms = sorted({a.rstrip("s") for line in lines for a in ACRONYM_RE.findall(line)} - PLAIN_ACRONYMS)
    if acronyms:
        warnings.append(f"jargon: acronyms {acronyms} are spoken; check each has plain words beside it the first time, or use the plain word")
    return warnings


def hook_and_cta_warnings(script: str, package: Path) -> list[str]:
    """Wording checks from story-structure-playbook sections 1, 10 and 12."""
    warnings: list[str] = []
    lines = spoken_paragraphs(script)
    words = [w for line in lines for w in line.split()]
    total = len(words)
    if total:
        first_sentence = re.split(r"(?<=[.!?])\s", lines[0], maxsplit=1)[0]
        if len(first_sentence.split()) > 15:
            warnings.append(f"hook: the first spoken sentence has {len(first_sentence.split())} words; keep it under 15")
        if HOOK_FILLER_RE.search(" ".join(words[:60])):
            warnings.append("hook: filler ('in this video', 'welcome back'…) in the first 60 words; open on the result")
        positions, seen = [], 0
        for line in lines:
            if SUBSCRIBE_RE.search(line):
                positions.append(round(100 * (seen + len(line.split()) / 2) / total))
            seen += len(line.split())
        if not positions:
            warnings.append("subscribe ask: none found; add one about 35-45% of the way in, after the first payoff")
        elif len(positions) > 1:
            warnings.append(f"subscribe ask: {len(positions)} found (at {', '.join(str(p) + '%' for p in positions)}); keep exactly one")
        elif not 25 <= positions[0] <= 55:
            warnings.append(f"subscribe ask: at {positions[0]}% of the spoken script; move it to about 35-45%, right after the first payoff")
        warnings.extend(spoken_voice_warnings(lines, total))
    metadata = sorted(package.glob("upload_metadata_v*.md"))
    if metadata:
        text = metadata[-1].read_text(encoding="utf-8")
        match = re.search(r"^## Recommended title\s*\n+(.+)$", text, re.M)
        if match:
            title = match.group(1).strip().strip("`*\"").strip()
            if len(title) > 60:
                warnings.append(f"title: {len(title)} characters; keep it to 60 or fewer: {title}")
            caps = [w for w in re.findall(r"[A-Za-z]{3,}", title) if w.isupper() and w not in {"API", "MCP", "CLI", "SEO", "PDF", "CSV", "AI"}]
            if caps:
                warnings.append(f"title: all-caps words {caps}; use title case")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="Path to yt_production_package_vN")
    parser.add_argument(
        "--outline",
        type=Path,
        help="Optional controlling project outline whose direct visualization cues must match the production script",
    )
    args = parser.parse_args()
    package = args.package.resolve()
    errors: list[str] = []
    warnings: list[str] = []

    if not package.is_dir():
        print(f"ERROR: package directory does not exist: {package}")
        return 1

    script_path = one_file(package, "production_script_v*.md", "production script", errors)
    elgato_path = one_file(package, "*elgato*_v*.txt", "Elgato script", errors)
    script = read(script_path)
    elgato = read(elgato_path)

    script_cues = cues(script)
    elgato_cues = elgato_cues_of(elgato)
    for cue in script_cues:
        if cue.startswith("[VISUALIZATION:") and not re.fullmatch(
            r"\[VISUALIZATION: \d{2}_[a-z0-9]+(?:_[a-z0-9]+)*\.html\]", cue
        ):
            errors.append(f"visualization cue must use only its reserved filename: {cue}")
    if not script_cues:
        errors.append("production script contains no recognized production cues")
    if [elgato_cue(cue) for cue in script_cues] != elgato_cues:
        errors.append(
            "Elgato cues must match the ordered production transitions as speakable labels: "
            "[On camera], [Screen recording N], [Visualization N], [B-roll N]"
        )
    for match in ELGATO_UNSPEAKABLE_RE.finditer(elgato):
        start = elgato.rfind("\n", 0, match.start()) + 1
        line = elgato[start:].split("\n", 1)[0].strip()
        errors.append(f"Elgato script must not contain filenames or uppercase production cues: {line}")
    if script_path:
        validate_recordings(script_path, script, errors)

    if script_path:
        map_path = script_path.with_name(script_path.name.replace("production_script_", "tella_edit_map_", 1))
        layouts: list[str] = []
        validate_tella_maps(script, errors, map_path, layouts)
        warnings = pacing_warnings(script, layouts)
        warnings += hook_and_cta_warnings(script, package)
        validate_overlays(script, elgato, map_path, errors)

    if args.outline:
        outline_path = args.outline.resolve()
        if not outline_path.is_file():
            errors.append(f"controlling outline does not exist: {outline_path}")
        else:
            outline_cues = [
                cue for cue in cues(read(outline_path))
                if cue.startswith("[VISUALIZATION:")
            ]
            script_visual_cues = [
                cue for cue in script_cues if cue.startswith("[VISUALIZATION:")
            ]
            if outline_cues != script_visual_cues:
                errors.append(
                    "controlling outline visualization cue sequence does not exactly match production script"
                )

    script_visuals = ordered_unique(VIS_RE, script)
    script_broll = ordered_unique(BROLL_RE, script)

    vis_count_match = VIS_COUNT_RE.search(script)
    broll_count_match = BROLL_COUNT_RE.search(script)
    if not vis_count_match:
        errors.append("production script is missing '### Visualizations (N)'")
    elif int(vis_count_match.group(1)) != len(script_visuals):
        errors.append(
            f"visualization contract says {vis_count_match.group(1)} but names {len(script_visuals)} unique HTML file(s)"
        )
    if not broll_count_match:
        errors.append("production script is missing '### B-roll clips (N)'")
    elif int(broll_count_match.group(1)) != len(script_broll):
        errors.append(
            f"B-roll contract says {broll_count_match.group(1)} but names {len(script_broll)} unique MP4 file(s)"
        )

    broll_requirements = sorted(package.glob("b_roll_requirements_v*.md"))
    if script_broll:
        if len(broll_requirements) != 1:
            errors.append(
                f"expected exactly one B-roll requirements file; found {len(broll_requirements)}"
            )
        else:
            requirement_names = BROLL_HEADING_RE.findall(read(broll_requirements[0]))
            if requirement_names != script_broll:
                errors.append("B-roll requirements headings/order do not match production script")

        linked_broll = [
            (match.group("cue"), match.group("link"))
            for match in CUE_RE.finditer(script)
            if match.group("cue").startswith("[B-ROLL:")
        ]
        if any(link is None or not link.startswith("./b_roll_requirements_v") for _, link in linked_broll):
            errors.append("every Markdown B-roll cue must link to its B-roll requirements section")
    elif broll_requirements:
        errors.append("B-roll requirements file exists although the production script reserves no B-roll")

    visualization_requirements = sorted(package.glob("visualization_requirements_v*.md"))
    if script_visuals:
        if len(visualization_requirements) != 1:
            errors.append(
                f"expected exactly one visualization requirements file; found {len(visualization_requirements)}"
            )
        else:
            requirement_names = VIS_REQUIREMENTS_HEADING_RE.findall(
                read(visualization_requirements[0])
            )
            if requirement_names != script_visuals:
                errors.append(
                    "visualization requirements headings/order do not match production script"
                )

        linked_visualizations = [
            (match.group("cue"), match.group("link"))
            for match in CUE_RE.finditer(script)
            if match.group("cue").startswith("[VISUALIZATION:")
        ]
        if any(
            link is None or not link.startswith("./visualization_requirements_v")
            for _, link in linked_visualizations
        ):
            errors.append(
                "every Markdown direct visualization cue must link to its visualization requirements section"
            )
    elif visualization_requirements:
        errors.append(
            "visualization requirements file exists although the production script reserves no visualization"
        )

    insert_moments = sum(
        1
        for cue in script_cues
        if cue.startswith("[VISUALIZATION:") or cue.startswith("[B-ROLL:")
    )
    coverage_exceptions = coverage_exception_names(script)
    for cue, word_count in insert_coverage(script):
        filename_match = VIS_RE.search(cue) or BROLL_RE.search(cue)
        filename = filename_match.group(1) if filename_match else ""
        if word_count < MIN_INSERT_COVERAGE_WORDS and filename not in coverage_exceptions:
            errors.append(
                f"{cue} has only {word_count} spoken word(s) before the next production cue; "
                f"move it earlier, provide at least {MIN_INSERT_COVERAGE_WORDS} words of relevant narration, "
                "or add a filename-specific 'Coverage exception:' to the production asset contract"
            )

    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAIL: {len(errors)} error(s)")
        return 1

    print(
        "PASS: cue sequences match; "
        f"{len(script_visuals)} visualization(s), {len(script_broll)} B-roll clip(s), "
        f"{insert_moments} insert moment(s)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
