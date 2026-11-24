#!/usr/bin/env python3
"""Kiểm tra tính nhất quán của typed traceability links trong specs/.

Chạy:  python3 tools/check_links.py [thư_mục_specs]   (mặc định: specs)
Cần:   pip install pyyaml

Các kiểm tra:
  1. Mỗi file có front matter với id, type; id trùng tiền tố tên file.
  2. id không trùng nhau.
  3. Mọi id trong links tồn tại; không tự trỏ vào chính mình.
  4. depends_on và depended_by phải là nghịch đảo của nhau.
  5. depends_on / related phải có `why`; related tối đa MAX_RELATED mục.
  6. Nếu có specs/INDEX.md: mọi file đều có dòng trong index và ngược lại.
Mã thoát 0 nếu sạch, 1 nếu có lỗi.
"""
import re
import sys
from pathlib import Path

import yaml

MAX_RELATED = 3
LINK_TYPES = ("depends_on", "depended_by", "related")
FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def load(specs: Path):
    docs, errors = {}, []
    for p in sorted(specs.rglob("*.md")):
        if p.name in ("INDEX.md", "README.md"):
            continue
        m = FM.match(p.read_text(encoding="utf-8"))
        if not m:
            errors.append(f"{p}: thiếu front matter")
            continue
        meta = yaml.safe_load(m.group(1)) or {}
        did = meta.get("id")
        if not did or not meta.get("type"):
            errors.append(f"{p}: thiếu id hoặc type")
            continue
        if not p.name.startswith(did):
            errors.append(f"{p}: id {did} không khớp tên file")
        if did in docs:
            errors.append(f"{p}: id {did} trùng với {docs[did]['path']}")
        docs[did] = {"path": p, "links": meta.get("links") or {}}
    return docs, errors


def targets(links, kind):
    out = []
    for item in links.get(kind) or []:
        out.append(item if isinstance(item, dict) else {"id": item})
    return out


def check(docs, errors):
    rev = {}  # (a, b) nghĩa là a depends_on b
    for did, d in docs.items():
        for kind in LINK_TYPES:
            for t in targets(d["links"], kind):
                tid = t.get("id")
                if tid not in docs:
                    errors.append(f"{did}: {kind} trỏ tới id không tồn tại: {tid}")
                elif tid == did:
                    errors.append(f"{did}: {kind} tự trỏ vào chính mình")
                if kind in ("depends_on", "related") and not t.get("why"):
                    errors.append(f"{did}: {kind} -> {tid} thiếu `why`")
        if len(targets(d["links"], "related")) > MAX_RELATED:
            errors.append(f"{did}: related vượt {MAX_RELATED} mục")
        for t in targets(d["links"], "depends_on"):
            rev[(did, t["id"])] = "dep"
    declared_rev = {
        (t["id"], did)
        for did, d in docs.items()
        for t in targets(d["links"], "depended_by")
    }
    for a, b in rev:  # a depends_on b  =>  b phải có depended_by a
        if (a, b) not in declared_rev:
            errors.append(f"{b}: thiếu depended_by {a} (vì {a} depends_on {b})")
    for a, b in declared_rev:  # b khai depended_by a => a phải depends_on b
        if (a, b) not in rev:
            errors.append(f"{b}: depended_by {a} nhưng {a} không depends_on {b}")


def check_index(specs, docs, errors):
    idx = specs / "INDEX.md"
    if not idx.exists():
        return
    listed = set(re.findall(r"^\|\s*([A-Z]+-\d+)\s*\|", idx.read_text(encoding="utf-8"), re.M))
    for did in docs:
        if did not in listed:
            errors.append(f"INDEX.md: thiếu {did}")
    for lid in listed - set(docs):
        errors.append(f"INDEX.md: {lid} không có file tương ứng")


def main():
    specs = Path(sys.argv[1] if len(sys.argv) > 1 else "specs")
    docs, errors = load(specs)
    check(docs, errors)
    check_index(specs, docs, errors)
    for e in errors:
        print("LỖI:", e)
    print(f"{len(docs)} tài liệu, {len(errors)} lỗi")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
