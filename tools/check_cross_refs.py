"""Check that the index-only spec corpus has no cross-document reference cues."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "specs"
HEADING_ID = re.compile(r"^#\s+([A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)(?=[:\s.])", re.M)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()

    documents = {}
    for path in SPECS.rglob("*.md"):
        if path.name == "SPEC_INDEX.md":
            continue
        text = path.read_text(encoding="utf-8-sig")
        heading = HEADING_ID.search(text)
        if heading:
            documents[path] = heading.group(1)

    ids = sorted(set(documents.values()), key=len, reverse=True)
    pattern = re.compile(r"(?<![A-Za-z0-9-])(?:" + "|".join(map(re.escape, ids)) + r")(?![A-Za-z0-9-])")
    matches = []
    for path, own_id in documents.items():
        for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            refs = sorted({m.group() for m in pattern.finditer(line)} - {own_id})
            if refs:
                matches.append((path.relative_to(ROOT), line_number, refs, line))
            if re.search(r"\]\([^)]*\.md\)|^## References\s*$|^links:\s*$", line):
                matches.append((path.relative_to(ROOT), line_number, ["reference cue"], line))

    for path, line_number, refs, line in matches[: args.limit]:
        print(f"{path}:{line_number}: {', '.join(refs)}: {line[:200]}")
    print(f"{len(matches)} reference cues in {len(documents)} spec files")
    raise SystemExit(1 if matches else 0)


if __name__ == "__main__":
    main()
