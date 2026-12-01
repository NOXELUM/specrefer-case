#!/usr/bin/env python3
"""Kiểm tra tính nhất quán của typed traceability links trong specs/.

Chạy:  python3 tools/check_links.py [thư_mục_specs]   (mặc định: specs)
Cần:   pip install pyyaml

Mỗi file .md trong specs/ là một node; ID là mã ở đầu H1, vd `# BR-033: …` -> BR-033.
  UC-xx, BR-xxx, ENT-<Bảng>, API-F<N>-<NHÓM> (sinh bởi tools/split_nodes.py), OV-xx, MAN-xx.
Link khai trong front matter YAML (tùy chọn, đặt trước dòng H1):
  ---
  links:
    depends_on:  [{id: BR-033, why: "..."}]   # A cần B mới hiểu/cài đúng
    depended_by: [UC-43]                      # nghịch đảo, phải khớp tuyệt đối
    related:     [{id: UC-47, why: "..."}]    # đọc thêm có ích, không bắt buộc
  ---
Đích link phải là ID của file. Mã endpoint (RP1, IV2, …) nằm trong file nhóm API không làm đích link;
ghi mã vào `why` và link tới nhóm API chứa nó.

Các kiểm tra:
  1. Mỗi file có ID ở đầu H1; tên file bắt đầu bằng ID (trừ NAME_EXEMPT_GLOBS).
  2. ID không trùng nhau.
  3. Mọi id trong links tồn tại và là ID file (không phải mã endpoint); không tự trỏ vào chính mình.
  4. depends_on và depended_by là nghịch đảo của nhau (khớp tuyệt đối, cả hai chiều).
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

# ID: chữ in hoa, gạch, rồi các khúc chữ/số nối bằng gạch (UC-01, BR-BOOKING-02, ENT-Account, API-F3-ROUTE-PLAN)
ID_RE = r"[A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"
H1_ID = re.compile(rf"^#\s+({ID_RE})(?=[:\s.])", re.M)

# Mã endpoint trong file nhóm API (chỉ để báo lỗi khi bị dùng làm đích link)
API_CODE = re.compile(r"^Mã endpoint:\s*(.+)$", re.M)

# Đường dẫn (tương đối với specs/) không quét.
SKIP_GLOBS = [
    "INDEX.md",
    "SPEC_INDEX.md",
    "README.md",
    "use-cases/usecase-catalog*.md",
]
# File giữ tên cũ (đang được nhắc/link trong tài liệu khác): không bắt tên file bắt đầu bằng ID.
NAME_EXEMPT_GLOBS = [
    "00-overview/*.md",
    "business-rules/incident_manual.md",
]


def load(specs: Path):
    docs, codes, errors = {}, {}, []  # docs[id] = {path, links}; codes[mã endpoint] = ID nhóm API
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
        h = H1_ID.search(text)
        if not h:
            errors.append(f"{p}: H1 không có ID ở đầu")
            continue
        did = h.group(1)
        if not any(rel.match(g) for g in NAME_EXEMPT_GLOBS) and not re.match(re.escape(did) + r"(?![0-9A-Za-z])", p.name):
            errors.append(f"{p}: ID {did} (H1) không khớp tên file")
        if did in docs:
            errors.append(f"{p}: ID {did} trùng với {docs[did]['path']}")
            continue
        docs[did] = {"path": p, "links": links}
        c = API_CODE.search(text)
        if did.startswith("API-") and c:
            for code in (x.strip() for x in c.group(1).split(",")):
                codes.setdefault(code, did)
    return docs, codes, errors


def targets(links, kind):
    return [item if isinstance(item, dict) else {"id": item} for item in links.get(kind) or []]


def check(docs, codes, errors):
    dep = set()  # (a, b): a depends_on b
    for did, d in docs.items():
        for kind in LINK_TYPES:
            for t in targets(d["links"], kind):
                tid = t.get("id")
                if tid not in docs:
                    code = tid[4:] if isinstance(tid, str) and tid.startswith("API-") else tid
                    if code in codes:
                        errors.append(f"{did}: {kind} trỏ tới mã endpoint {tid}; link tới nhóm {codes[code]} và ghi mã vào `why`")
                    else:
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
    for a, b in dep:  # a depends_on b  =>  b phải có depended_by a
        if b in docs and (a, b) not in declared:
            errors.append(f"{b}: thiếu depended_by {a} (vì {a} depends_on {b})")
    for a, b in declared:  # b khai depended_by a  =>  a phải depends_on b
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
    docs, codes, errors = load(specs)
    check(docs, codes, errors)
    check_index(specs, docs, errors)
    for e in errors:
        print("LỖI:", e)
    kinds = {}
    for did in docs:
        k = did.split("-")[0]
        kinds[k] = kinds.get(k, 0) + 1
    print(f"{len(docs)} tài liệu ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}), "
          f"{len(codes)} mã endpoint, {len(errors)} lỗi")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
