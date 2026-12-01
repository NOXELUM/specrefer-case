#!/usr/bin/env python3
"""Kiểm tra tính nhất quán của typed traceability links trong specs/ (bản v2: nhiều ID trong một file).

Chạy:  python3 tools/check_links.py [thư_mục_specs]   (mặc định: specs)
Cần:   pip install pyyaml

Hai loại tài liệu:
  - File đơn (UC, ...): một file = một ID, như bản cũ. Tên file phải bắt đầu bằng id.
  - File chứa (type có trong ITEM_PATTERNS): front matter vẫn có id + type, nhưng các ID con
    được đọc từ heading bên trong file (BR-033, API-A1, ENT-Account). Link trỏ được tới ID con.

Các kiểm tra:
  1. Mỗi file có front matter với id, type; file đơn: id trùng tiền tố tên file.
  2. Mọi ID (file + ID con) không trùng nhau; file chứa phải có ít nhất 1 ID con.
  3. Mọi id trong links tồn tại; không tự trỏ vào chính mình.
  4. depends_on <-> depended_by nghịch đảo nhau khi đích là file đơn.
     Đích là ID con thì depended_by được tính tự động (không khai tay trong file chứa).
  5. depends_on / related phải có `why`; related tối đa MAX_RELATED mục.
  6. Nếu có specs/INDEX.md: mọi ID (file + ID con) có dòng trong index và ngược lại.
Mã thoát 0 nếu sạch, 1 nếu có lỗi.
"""
import re
import sys
from pathlib import Path

import yaml

MAX_RELATED = 3
LINK_TYPES = ("depends_on", "depended_by", "related")
FM = re.compile(r"\A﻿?---\r?\n(.*?)\r?\n---\r?\n", re.S)

# Đường dẫn (tương đối với specs/) không quét. CHỜ CHỐT: vd "00-overview/*", "use-cases/usecase-catalog*.md".
SKIP_GLOBS = ["INDEX.md", "README.md"]

# type của file chứa -> ([regex lấy ID con], tiền tố thêm vào ID con). Lấy hợp các regex.
ITEM_PATTERNS = {
    # ### BR-033: ...   ### BR-BOOKING-02: ...
    "business-rule": ([re.compile(r"^###\s+(BR-[A-Z0-9]+(?:-[A-Z0-9]+)*):", re.M)], ""),
    "api": ([
        # ### A10a. ...   #### IV2. ...
        re.compile(r"^#{3,4}\s+([A-Z]+\d+[a-z]?)\.\s", re.M),
        # dòng bảng endpoint: | **K3** | tên | `GET /...` |  (mã có trong bảng nhưng không có heading riêng)
        re.compile(r"^\|\s*\**`?([A-Z]+\d+[a-z]?)`?\**\s*\|[^|\n]*\|\s*`(?:GET|POST|PUT|PATCH|DELETE) /", re.M),
    ], "API-"),
    # # 1. `Account`
    "entity": ([re.compile(r"^#\s+\d+\.\s+`(\w+)`", re.M)], "ENT-"),
}

# ID hợp lệ: chữ in hoa, gạch, rồi các khúc chữ/số nối bằng gạch
# (UC-01, BR-033, BR-BOOKING-02, API-A10a, ENT-Account)
ID_RE = r"[A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"


def skipped(p: Path, specs: Path) -> bool:
    rel = p.relative_to(specs)
    return any(rel.match(g) for g in SKIP_GLOBS)


def load(specs: Path):
    docs, errors = {}, []  # docs[id] = {path, links, container, parent}
    for p in sorted(specs.rglob("*.md")):
        if skipped(p, specs):
            continue
        text = p.read_text(encoding="utf-8")
        m = FM.match(text)
        if not m:
            errors.append(f"{p}: thiếu front matter")
            continue
        meta = yaml.safe_load(m.group(1)) or {}
        did, dtype = meta.get("id"), meta.get("type")
        if not did or not dtype:
            errors.append(f"{p}: thiếu id hoặc type")
            continue
        container = dtype in ITEM_PATTERNS
        if not container and not re.match(re.escape(did) + r"(?![0-9A-Za-z])", p.name):
            errors.append(f"{p}: id {did} không khớp tên file")
        if did in docs:
            errors.append(f"{p}: id {did} trùng với {docs[did]['path']}")
        docs[did] = {"path": p, "links": meta.get("links") or {}, "container": container, "parent": None}
        if container:
            pats, prefix = ITEM_PATTERNS[dtype]
            # giữ thứ tự xuất hiện, bỏ trùng (một mã vừa ở heading vừa ở bảng là cùng một ID)
            items = list(dict.fromkeys(prefix + x for pat in pats for x in pat.findall(text)))
            if not items:
                errors.append(f"{p}: type {dtype} nhưng không tìm thấy ID con nào")
            for iid in items:
                if not re.fullmatch(ID_RE, iid):
                    errors.append(f"{p}: ID con sai định dạng: {iid}")
                if iid in docs:
                    errors.append(f"{p}: ID con {iid} trùng với {docs[iid]['path']}")
                docs[iid] = {"path": p, "links": {}, "container": False, "parent": did}
    return docs, errors


def targets(links, kind):
    return [item if isinstance(item, dict) else {"id": item} for item in links.get(kind) or []]


def check(docs, errors):
    dep = set()  # (a, b): a depends_on b
    for did, d in docs.items():
        for kind in LINK_TYPES:
            for t in targets(d["links"], kind):
                tid = t.get("id")
                if tid not in docs:
                    errors.append(f"{did}: {kind} trỏ tới id không tồn tại: {tid}")
                elif tid == did or docs[tid]["parent"] == did:
                    errors.append(f"{did}: {kind} tự trỏ vào chính mình")
                if kind in ("depends_on", "related") and not t.get("why"):
                    errors.append(f"{did}: {kind} -> {tid} thiếu `why`")
        if len(targets(d["links"], "related")) > MAX_RELATED:
            errors.append(f"{did}: related vượt {MAX_RELATED} mục")
        for t in targets(d["links"], "depends_on"):
            dep.add((did, t.get("id")))
    declared = {(t.get("id"), did) for did, d in docs.items() for t in targets(d["links"], "depended_by")}
    for a, b in dep:
        if b not in docs or docs[b]["parent"]:  # đích là ID con: depended_by tính tự động
            continue
        if (a, b) not in declared:
            errors.append(f"{b}: thiếu depended_by {a} (vì {a} depends_on {b})")
    for a, b in declared:
        if (a, b) not in dep:
            errors.append(f"{b}: depended_by {a} nhưng {a} không depends_on {b}")


def check_index(specs, docs, errors):
    idx = specs / "INDEX.md"
    if not idx.exists():
        return
    listed = set(re.findall(rf"^\|\s*({ID_RE})\s*\|", idx.read_text(encoding="utf-8"), re.M))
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
    n_files = sum(1 for d in docs.values() if not d["parent"])
    print(f"{n_files} tài liệu, {len(docs) - n_files} ID con, {len(errors)} lỗi")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
