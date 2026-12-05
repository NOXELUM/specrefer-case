#!/usr/bin/env python3
"""Validate SpecRefer typed links and the flat metadata index.

Usage:
  python validate_links.py --index SPEC_INDEX.md [--root .] [--max-related 3]

Exit code 1 if any error is found (warnings do not fail).
"""
import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML missing: pip install pyyaml --break-system-packages")

TYPES = ("depends_on", "required_by", "related")
FRONT = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.S)


def parse_index(index_path):
    rows = []
    for line in index_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 4:
            continue
        if cells[0].lower() == "path" or set(cells[0]) <= set("-: "):
            continue
        path = cells[0].strip("`").replace("\\", "/")
        sid = cells[1].strip("`")
        rows.append({"path": path, "id": None if sid in ("", "-") else sid,
                     "type": cells[2], "role": cells[3]})
    return rows


def read_links(file_path):
    """Return (links dict, error or None)."""
    text = file_path.read_text(encoding="utf-8")
    m = FRONT.match(text)
    if not m:
        return {}, None
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        return {}, f"invalid YAML front matter: {e}"
    links = data.get("links") or {}
    out = {}
    for t in TYPES:
        items = links.get(t) or []
        norm = []
        for it in items:
            if isinstance(it, str):
                norm.append({"ref": it, "why": None})
            elif isinstance(it, dict) and "ref" in it:
                norm.append({"ref": str(it["ref"]), "why": it.get("why")})
            else:
                return {}, f"malformed entry in {t}: {it!r}"
        out[t] = norm
    return out, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--max-related", type=int, default=3)
    a = ap.parse_args()

    root = Path(a.root)
    index_path = Path(a.index)
    errors, warnings = [], []

    rows = parse_index(index_path)
    by_path = {r["path"]: r for r in rows}
    by_id = {}
    for r in rows:
        if r["id"]:
            if r["id"] in by_id:
                errors.append(f"duplicate ID in index: {r['id']}")
            by_id[r["id"]] = r["path"]

    def resolve(ref):
        if ref in by_id:
            return by_id[ref]
        if ref in by_path:
            return ref
        return None

    # index <-> disk
    for r in rows:
        if not (root / r["path"]).is_file():
            errors.append(f"index lists missing file: {r['path']}")
        if not r["role"]:
            warnings.append(f"empty Role in index: {r['path']}")
        elif len(r["role"].split()) > 25:
            warnings.append(f"Role longer than ~20 words: {r['path']}")
    skip = {index_path.resolve()}
    for p in root.rglob("*.md"):
        rel = p.relative_to(root).as_posix()
        if p.resolve() in skip or rel in by_path:
            continue
        if p.name.upper() in ("README.MD", "LINK_CHANGELOG.MD", "AGENTS.MD", "CLAUDE.MD"):
            continue
        if any(part.startswith(".") or part == "node_modules" for part in p.parts):
            continue
        warnings.append(f"markdown file not in index (spec?): {rel}")

    # load links
    graph = {}  # path -> {type: [(target_path, why)]}
    for r in rows:
        fp = root / r["path"]
        if not fp.is_file():
            continue
        links, err = read_links(fp)
        if err:
            errors.append(f"{r['path']}: {err}")
            continue
        g = {t: [] for t in TYPES}
        for t in TYPES:
            seen = set()
            for it in links.get(t, []):
                target = resolve(it["ref"])
                if target is None:
                    errors.append(f"{r['path']}: unresolved ref '{it['ref']}' in {t}")
                    continue
                if target == r["path"]:
                    errors.append(f"{r['path']}: self-link in {t}")
                    continue
                if target in seen:
                    errors.append(f"{r['path']}: duplicate target {it['ref']} in {t}")
                    continue
                seen.add(target)
                if not it["why"]:
                    errors.append(f"{r['path']}: missing 'why' for {t} -> {it['ref']}")
                elif len(str(it["why"]).split()) > 16:
                    warnings.append(f"{r['path']}: long 'why' for {t} -> {it['ref']}")
                g[t].append((target, it["why"]))
        graph[r["path"]] = g

    def targets(p, t):
        return {x[0] for x in graph.get(p, {}).get(t, [])}

    # mirror checks
    for p, g in graph.items():
        for target, _ in g["depends_on"]:
            if p not in targets(target, "required_by"):
                errors.append(f"missing mirror: {p} depends_on {target}, but {target} lacks required_by {p}")
        for target, _ in g["required_by"]:
            if p not in targets(target, "depends_on"):
                errors.append(f"orphan mirror: {p} required_by {target}, but {target} does not depend_on {p}")
        for target, _ in g["related"]:
            if p not in targets(target, "related"):
                errors.append(f"asymmetric related: {p} -> {target} not reciprocated")

    # caps: only `related` (judgement-based). depends_on / required_by are uncapped.
    for p, g in graph.items():
        if len(g["related"]) > a.max_related:
            warnings.append(f"{p}: {len(g['related'])} related (> {a.max_related})")

    # orphans
    for p, g in graph.items():
        if not any(g[t] for t in TYPES):
            warnings.append(f"orphan (no links): {p}")

    # cycles on depends_on
    state = {}
    def dfs(n, stack):
        state[n] = 1
        for t, _ in graph.get(n, {}).get("depends_on", []):
            if state.get(t) == 1:
                cyc = stack[stack.index(t):] + [t] if t in stack else [n, t]
                warnings.append("depends_on cycle: " + " -> ".join(cyc))
            elif t not in state:
                dfs(t, stack + [t])
        state[n] = 2
    for n in graph:
        if n not in state:
            dfs(n, [n])

    n_links = {t: sum(len(g[t]) for g in graph.values()) for t in TYPES}
    print(f"Files indexed: {len(rows)} | links: " + ", ".join(f"{t}={n_links[t]}" for t in TYPES))
    for label, t in (("fan-out (depends_on)", "depends_on"), ("fan-in (required_by)", "required_by")):
        top = sorted(((len(g[t]), p) for p, g in graph.items()), reverse=True)[:5]
        top = [f"{p} ({n})" for n, p in top if n]
        if top:
            print(f"INFO   top {label}: " + "; ".join(top))
    for w in warnings:
        print("WARN  ", w)
    for e in errors:
        print("ERROR ", e)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
