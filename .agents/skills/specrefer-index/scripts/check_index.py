#!/usr/bin/env python3
"""Check a SpecRefer index with simple text and path comparisons."""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path


ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]*\d[A-Za-z0-9]*")
HEADER_RE = re.compile(
    r"<!--\s*specrefer-index v1\s*\|\s*indexed_commit:\s*(?:[0-9a-fA-F]{40}|none)\s*\|\s*files:\s*(\d+)\s*-->"
)
RANGE_RE = re.compile(r"\S+\s+\(\d+\)\Z")


def disk_files(root: Path, extension: str, excludes: list[str]) -> set[str]:
    """Use Git's tracked file list when possible, otherwise walk the directory."""
    repo = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if repo.returncode == 0:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.decode(errors="replace").strip())
        paths = (
            root / part.decode("utf-8", errors="surrogateescape")
            for part in result.stdout.split(b"\0")
            if part
        )
    else:
        paths = root.rglob(f"*{extension}")

    found: set[str] = set()
    for path in paths:
        if not path.is_file() or not path.name.endswith(extension):
            continue
        try:
            relative = path.relative_to(root).as_posix()
        except ValueError:
            continue
        if relative == "SPEC_INDEX.md" or any(fnmatch.fnmatchcase(relative, glob) for glob in excludes):
            continue
        if ".git" in path.relative_to(root).parts:
            continue
        found.add(relative)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="specbase root")
    parser.add_argument("--ext", default=".md", help="spec file extension (default: .md)")
    parser.add_argument(
        "--exclude", action="append", default=[], metavar="GLOB",
        help="exclude a non-spec file or glob relative to the specbase (repeatable)",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    extension = args.ext if args.ext.startswith(".") else f".{args.ext}"
    index = root / "SPEC_INDEX.md"
    if not index.is_file():
        print(f"MISSING INDEX: {index}")
        return 1

    try:
        candidates = disk_files(root, extension, args.exclude)
    except (OSError, RuntimeError) as error:
        print(f"ERROR: cannot list spec files: {error}")
        return 1

    source = index.read_text(encoding="utf-8-sig")
    lines = source.splitlines()
    problems: list[str] = []
    if not lines or lines[0].strip() != "# Spec Index":
        problems.append("line 1: FORMAT: expected '# Spec Index'")
    header = HEADER_RE.search(source)
    if not header:
        problems.append("FORMAT: missing or invalid specrefer-index v1 header")

    rows: dict[str, tuple[str, str, int]] = {}
    claimed: dict[str, tuple[str, int]] = {}
    table_found = False
    for line_no, line in enumerate(lines, 1):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells == ["Path", "IDs", "Role"]:
            table_found = True
            continue
        if not table_found or all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if len(cells) != 3:
            problems.append(f"line {line_no}: FORMAT: expected 3 cells, found {len(cells)}")
            continue
        path, ids_cell, role = cells
        if path in rows:
            problems.append(f"line {line_no}: DUPLICATE PATH: {path} (first on line {rows[path][2]})")
            continue
        rows[path] = (ids_cell, role, line_no)
        if role in {"", "-", "TODO"}:
            problems.append(f"line {line_no}: EMPTY ROLE: {path}")
        if not ids_cell:
            problems.append(f"line {line_no}: EMPTY IDs: {path}; use '-' for no ID")
        if path.startswith("./") or "\\" in path or Path(path).is_absolute() or ".." in Path(path).parts:
            problems.append(f"line {line_no}: INVALID PATH: {path}")

        file = root / path
        if not file.is_file():
            problems.append(f"line {line_no}: STALE: {path}")
            continue
        if ids_cell == "-" or RANGE_RE.fullmatch(ids_cell):
            continue
        content = file.read_text(encoding="utf-8-sig")
        for identifier in dict.fromkeys(ID_RE.findall(ids_cell)):
            if identifier not in content:
                problems.append(f"line {line_no}: ABSENT ID: {identifier} in {path}")
            prior = claimed.get(identifier)
            if prior and prior[0] != path:
                problems.append(
                    f"line {line_no}: DUPLICATE ID: {identifier} in {prior[0]} "
                    f"(line {prior[1]}) and {path}"
                )
            claimed[identifier] = (path, line_no)

    if not table_found:
        problems.append("FORMAT: missing Path / IDs / Role table")
    if header and int(header.group(1)) != len(rows):
        problems.append(f"COUNT: header says {header.group(1)}, table has {len(rows)} rows")
    for path in sorted(candidates - rows.keys()):
        problems.append(f"MISSING: {path}")
    if list(rows) != sorted(rows):
        problems.append("ORDER: paths are not sorted ascending")

    for problem in problems:
        print(problem)
    print(f"{len(rows)} rows, {len(candidates)} files on disk, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
