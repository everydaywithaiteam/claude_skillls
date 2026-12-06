#!/usr/bin/env python3
"""Select the output directory for an EAI production package. Defaults to v1."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


VERSION_RE = re.compile(r"^yt_production_package_v([1-9]\d*)$")


def next_output_dir(project: Path) -> Path:
    versions: list[int] = []
    for child in project.iterdir():
        if not child.is_dir():
            continue
        match = VERSION_RE.fullmatch(child.name)
        if match:
            versions.append(int(match.group(1)))

    next_version = max(versions) + 1 if versions else 1
    return project / f"yt_production_package_v{next_version}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project directory to inspect")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--new-version", action="store_true", help="Select the next unused version")
    target.add_argument("--version", type=int, help="Select this exact positive version number")
    args = parser.parse_args()
    if args.version is not None and args.version < 1:
        parser.error("--version must be a positive integer")

    project = args.project.resolve()

    if not project.is_dir():
        print(f"ERROR: project directory does not exist: {project}", file=sys.stderr)
        return 1

    if args.new_version:
        print(next_output_dir(project))
    else:
        version = args.version if args.version is not None else 1
        print(project / f"yt_production_package_v{version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
