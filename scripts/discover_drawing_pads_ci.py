#!/usr/bin/env python3
"""Discover drawing-pads board/mechanical CI matrix rows from changed files.

Usage:
  discover_drawing_pads_ci.py board --all
  discover_drawing_pads_ci.py board --base <sha> --head <sha>
  discover_drawing_pads_ci.py board --changed-files file1 file2 ...
  discover_drawing_pads_ci.py mechanical ...
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

SIZES = ("small", "medium", "large")

BOARD_ROWS = [
    {
        "size": size,
        "cpl": f"ism-drawing-pad-{size}-cpl.csv",
        "gerbers": f"ism-drawing-pad-{size}-gerbers.zip",
    }
    for size in SIZES
]

MECHANICAL_ROWS = [{"size": size} for size in SIZES]

SIZE_NAMES = set(SIZES)

GENERATOR = "scripts/build_drawing_pads.py"
DISCOVER = "scripts/discover_drawing_pads_ci.py"

BOARD_SHARED = (
    ".github/workflows/ci.yml",
    DISCOVER,
    GENERATOR,
    "scripts/ism_hw/",
)

MECHANICAL_SHARED = (
    ".github/workflows/ci.yml",
    DISCOVER,
)

BOARD_PARTS = {"kicad", "fab"}
MECHANICAL_PARTS = {"shell"}
DOC_SUFFIXES = {".md", ".txt", ".rst"}


def changed_files_from_git(base: str, head: str) -> list[str]:
    proc = subprocess.run(
        ["git", "diff", "--no-renames", "--name-only", "-z", f"{base}...{head}", "--"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
    )
    return [os.fsdecode(path) for path in proc.stdout.split(b"\0") if path]


def _is_doc(path: str) -> bool:
    return Path(path).suffix.lower() in DOC_SUFFIXES


def _size_of(path: str) -> str | None:
    top = path.split("/", 1)[0]
    return top if top in SIZE_NAMES else None


def select_board_sizes(files: list[str]) -> list[str]:
    if not files:
        return []
    selected: set[str] = set()
    for raw in files:
        norm = raw.replace("\\", "/")
        if _is_doc(norm):
            continue
        if any(norm == s.rstrip("/") or norm.startswith(s) for s in BOARD_SHARED):
            return sorted(SIZE_NAMES)
        if norm.startswith("scripts/"):
            return sorted(SIZE_NAMES)
        size = _size_of(norm)
        if size is None:
            # Unowned non-doc path (e.g. root firmware tooling) → full board matrix.
            return sorted(SIZE_NAMES)
        parts = Path(norm).parts
        if any(part in BOARD_PARTS for part in parts[1:]):
            selected.add(size)
            continue
        # shell/, firmware/, or other non-board size paths: skip for board CI.
    return sorted(selected)


def select_mechanical_sizes(files: list[str]) -> list[str]:
    if not files:
        return []
    selected: set[str] = set()
    for raw in files:
        norm = raw.replace("\\", "/")
        if _is_doc(norm):
            continue
        if any(norm == s.rstrip("/") or norm.startswith(s) for s in MECHANICAL_SHARED):
            return sorted(SIZE_NAMES)
        size = _size_of(norm)
        if size is None:
            continue
        parts = Path(norm).parts
        if any(part in MECHANICAL_PARTS for part in parts[1:]):
            selected.add(size)
    return sorted(selected)


def matrix_for(kind: str, sizes: list[str]) -> dict:
    rows = BOARD_ROWS if kind == "board" else MECHANICAL_ROWS
    by_size = {row["size"]: row for row in rows}
    if not sizes:
        if kind == "board":
            return {
                "include": [
                    {
                        "size": "__none__",
                        "cpl": "__none__",
                        "gerbers": "__none__",
                    }
                ]
            }
        return {"include": [{"size": "__none__"}]}
    return {"include": [by_size[name] for name in sizes]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kind", choices=("board", "mechanical"))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--base")
    ap.add_argument("--head")
    ap.add_argument("--changed-files", nargs="*")
    ap.add_argument("--pretty", action="store_true")
    args = ap.parse_args(argv)

    selector = select_board_sizes if args.kind == "board" else select_mechanical_sizes

    if args.all:
        sizes = sorted(SIZE_NAMES)
    elif args.changed_files is not None:
        sizes = selector(args.changed_files)
    elif args.base and args.head:
        try:
            changed = changed_files_from_git(args.base, args.head)
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"Could not determine changes; selecting all: {error}", file=sys.stderr)
            sizes = sorted(SIZE_NAMES)
        else:
            sizes = selector(changed)
    else:
        sizes = sorted(SIZE_NAMES)

    payload = matrix_for(args.kind, sizes)
    if args.pretty:
        print(json.dumps(payload, indent=2))
    else:
        print(json.dumps(payload, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
