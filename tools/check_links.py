#!/usr/bin/env python3
"""Kiểm tra tính nhất quán của typed traceability links trong specs/.

Chạy:  python3 tools/check_links.py [thư_mục_specs]   (mặc định: specs)
Cần:   pip install pyyaml

ID lấy từ heading, không đặt thêm:
  - File đơn (UC, OV, MAN): ID là mã ở đầu H1, vd `# UC-01: Đăng ký` -> UC-01.
    Riêng UC: tên file phải bắt đầu bằng ID (NAME_PREFIX_GLOBS).
  - File chứa (CONTAINERS): không có ID file; ID con đọc từ heading/bảng bên trong
    (BR-033, API-A1, ENT-Account). Link trỏ tới ID con.
  - Front matter YAML (nếu có) chỉ dùng cho `links:`; không bắt buộc.

Các kiểm tra:
  1. File đơn có ID ở đầu H1 (UC: tên file bắt đầu bằng ID); file chứa có ít nhất 1 ID con.
  2. Mọi ID (file đơn + ID con) không trùng nhau.
  3. Mọi id trong links tồn tại; không tự trỏ vào chính mình.
  4. depends_on <-> depended_by nghịch đảo nhau khi đích là file đơn.
     Đích là ID con thì depended_by được tính tự động (không khai tay trong file chứa).
  5. depends_on / related phải có `why`; related tối đa MAX_RELATED mục.
  6. Nếu có specs/INDEX.md: mọi ID có dòng trong index và ngược lại.
Mã thoát 0 nếu sạch, 1 nếu có lỗi.
"""
import re
import sys
from pathlib import Path

import yaml

MAX_RELATED = 3
LINK_TYPES = ("depends_on", "depended_by", "related")
FM = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)

# ID hợp lệ: chữ in hoa, gạch, rồi các khúc chữ/số nối bằng gạch
# (UC-01, BR-033, BR-BOOKING-02, API-A10a, ENT-Account)
ID_RE = r"[A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"
H1_ID = re.compile(rf"^#\s+({ID_RE})(?=[:\s.])", re.M)

# Đường dẫn (tương đối với specs/) không quét.
SKIP_GLOBS = [
    "INDEX.md",
    "README.md",
    "use-cases/usecase-catalog*.md",
]

# File đơn mà tên file phải bắt đầu bằng ID. File đơn khác (OV-01 overall.md, MAN-01 incident_manual.md)
# chỉ lấy ID từ H1, giữ tên file vì đang được nhắc/link trong tài liệu khác.
NAME_PREFIX_GLOBS = ["use-cases/use-case-details/*/*.md"]

API_METHOD = r"`(?:GET|POST|PUT|PATCH|DELETE) /"
# glob đường dẫn file chứa -> ([regex lấy ID con], tiền tố thêm vào ID con). Lấy hợp các regex.
CONTAINERS = {
    # ### BR-033: ...   ### BR-BOOKING-02: ...
    "business-rules/business-rules.md": (
        [re.compile(r"^###\s+(BR-[A-Z0-9]+(?:-[A-Z0-9]+)*):", re.M)], ""),
    "api/flow*.md": ([
        # ### A10a. ...   #### IV2. ...
        re.compile(r"^#{3,4}\s+([A-Z]+\d+[a-z]?)\.\s", re.M),
        # dòng bảng endpoint: | **K3** | tên | `GET /...` |  (mã có trong bảng nhưng không có heading riêng)
        re.compile(rf"^\|\s*\**`?([A-Z]+\d+[a-z]?)`?\**\s*\|[^|\n]*\|\s*{API_METHOD}", re.M),
    ], "API-"),
    # # 1. `Account`
    "entities/*/*data_dictionary*.md": ([re.compile(r"^#\s+\d+\.\s+`(\w+)`", re.M)], "ENT-"),
}


def load(specs: Path):
    docs, errors = {}, []  # docs[id] = {path, links, parent}; parent = file chứa (ID con) hoặc None
    for p in sorted(specs.rglob("*.md")):
        rel = p.relative_to(specs)
        if any(rel.match(g) for g in SKIP_GLOBS):
            continue
        text = p.read_text(encoding="utf-8").lstrip("﻿")
        links = {}
        m = FM.match(text)
        if m:
            links = (yaml.safe_load(m.group(1)) or {}).get("links") or {}
            text = text[m.end():]

        cont = next((v for g, v in CONTAINERS.items() if rel.match(g)), None)
        if cont:
            if links:
                errors.append(f"{p}: file chứa không khai links (khai ở file đơn trỏ tới)")
            pats, prefix = cont
            # giữ thứ tự xuất hiện, bỏ trùng (một mã vừa ở heading vừa ở bảng là cùng một ID)
            items = list(dict.fromkeys(prefix + x for pat in pats for x in pat.findall(text)))
            if not items:
                errors.append(f"{p}: file chứa nhưng không tìm thấy ID con nào")
            for iid in items:
                if not re.fullmatch(ID_RE, iid):
                    errors.append(f"{p}: ID con sai định dạng: {iid}")
                elif iid in docs:
                    errors.append(f"{p}: ID {iid} trùng với {docs[iid]['path']}")
                else:
                    docs[iid] = {"path": p, "links": {}, "parent": p}
            continue

        h = H1_ID.search(text)
        if not h:
            errors.append(f"{p}: H1 không có ID ở đầu")
            continue
        did = h.group(1)
        if any(rel.match(g) for g in NAME_PREFIX_GLOBS) and not re.match(re.escape(did) + r"(?![0-9A-Za-z])", p.name):
            errors.append(f"{p}: ID {did} (H1) không khớp tên file")
        if did in docs:
            errors.append(f"{p}: ID {did} trùng với {docs[did]['path']}")
            continue
        docs[did] = {"path": p, "links": links, "parent": None}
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
                elif tid == did:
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
