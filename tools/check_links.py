#!/usr/bin/env python3
"""Kiểm tra ID và typed traceability links trong specs/ (chuẩn spec-linker / SpecRefer).

Chạy:  python3 tools/check_links.py [thư_mục_specs]   (mặc định: specs)
Cần:   pip install pyyaml

Mỗi file .md trong specs/ là một node; ID là mã ở đầu H1, vd `# BR-033: …` -> BR-033.
  UC-xx, BR-xxx, ENT-<Bảng>, API-F<N>-<NHÓM> (sinh bởi tools/split_nodes.py), OV-xx, MAN-xx.
Link khai trong front matter YAML (tùy chọn, đặt trước dòng H1):
  ---
  id: UC-43
  links:
    depends_on:  [{ref: BR-033, why: "..."}]   # A cần B mới hiểu/cài đúng
    required_by: [{ref: UC-59, why: "..."}]    # nghịch đảo của depends_on, phải khớp tuyệt đối
    related:     [{ref: UC-47, why: "..."}]    # đọc thêm có ích; đối xứng hai chiều
  ---
`ref` phải là ID của file. Mã endpoint (RP1, IV2, …) nằm trong file nhóm API không làm đích link;
ghi mã vào `why` và link tới nhóm API chứa nó.

Lỗi (mã thoát 1):
  1. Mỗi file có ID ở đầu H1; tên file bắt đầu bằng ID (trừ NAME_EXEMPT_GLOBS); ID không trùng.
  2. `id` trong front matter (nếu có) trùng ID ở H1.
  3. `ref` tồn tại và là ID file; không tự trỏ; một đích không xuất hiện hai lần trong một file.
  4. depends_on và required_by khớp nhau cả hai chiều; related đối xứng.
  5. Mọi link có `why`.
  6. Nếu có specs/SPEC_INDEX.md: mọi node có dòng đúng Path/ID và ngược lại.
Cảnh báo (không làm hỏng): related quá MAX_RELATED mục, `why` quá MAX_WHY_WORDS từ, vòng depends_on.
"""
import re
import sys
from pathlib import Path

import yaml

MAX_RELATED = 3
MAX_WHY_WORDS = 12
LINK_TYPES = ("depends_on", "required_by", "related")
FM = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)

# ID: chữ in hoa, gạch, rồi các khúc chữ/số nối bằng gạch (UC-01, BR-BOOKING-02, ENT-Account, API-F3-ROUTE-PLAN)
ID_RE = r"[A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"
H1_ID = re.compile(rf"^#\s+({ID_RE})(?=[:\s.])", re.M)

# Mã endpoint trong file nhóm API (chỉ để báo lỗi khi bị dùng làm đích link)
API_CODE = re.compile(r"^Mã endpoint:\s*(.+)$", re.M)

# Đường dẫn (tương đối với specs/) không quét.
SKIP_GLOBS = [
    "SPEC_INDEX.md",
    "README.md",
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
        fm_id = None
        m = FM.match(text)
        if m:
            data = yaml.safe_load(m.group(1)) or {}
            fm_id, links = data.get("id"), data.get("links") or {}
            text = text[m.end():]
        h = H1_ID.search(text)
        if not h:
            errors.append(f"{p}: H1 không có ID ở đầu")
            continue
        did = h.group(1)
        if fm_id is not None and fm_id != did:
            errors.append(f"{p}: id trong front matter ({fm_id}) khác ID ở H1 ({did})")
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
    return [item if isinstance(item, dict) else {"ref": item} for item in links.get(kind) or []]


def check(docs, codes, errors):
    warnings = []
    graph = {}  # id -> {loại: {đích}}
    for did, d in docs.items():
        graph[did] = {k: set() for k in LINK_TYPES}
        unknown = set(d["links"]) - set(LINK_TYPES)
        if unknown:
            errors.append(f"{did}: loại link không hợp lệ: {', '.join(sorted(unknown))}")
        seen = set()
        for kind in LINK_TYPES:
            for t in targets(d["links"], kind):
                ref, why = t.get("ref"), t.get("why")
                if ref not in docs:
                    code = ref[4:] if isinstance(ref, str) and ref.startswith("API-") else ref
                    if code in codes:
                        errors.append(f"{did}: {kind} trỏ tới mã endpoint {ref}; link tới nhóm {codes[code]} và ghi mã vào `why`")
                    else:
                        errors.append(f"{did}: {kind} trỏ tới ref không tồn tại: {ref}")
                    continue
                if ref == did:
                    errors.append(f"{did}: {kind} tự trỏ vào chính mình")
                if ref in seen:
                    errors.append(f"{did}: đích {ref} xuất hiện hơn một lần")
                seen.add(ref)
                if not why:
                    errors.append(f"{did}: {kind} -> {ref} thiếu `why`")
                elif len(str(why).split()) > MAX_WHY_WORDS:
                    warnings.append(f"{did}: {kind} -> {ref} `why` quá {MAX_WHY_WORDS} từ")
                graph[did][kind].add(ref)
        if len(graph[did]["related"]) > MAX_RELATED:
            warnings.append(f"{did}: related vượt {MAX_RELATED} mục")
    mirror = {"depends_on": "required_by", "required_by": "depends_on", "related": "related"}
    for did, g in graph.items():
        for kind, other in mirror.items():
            for ref in sorted(g[kind]):
                if did not in graph[ref][other]:
                    errors.append(f"{ref}: thiếu {other} {did} (vì {did} khai {kind} {ref})")
    state = {}

    def walk(n, stack):
        state[n] = 1
        for t in sorted(graph[n]["depends_on"]):
            if state.get(t) == 1:
                warnings.append("vòng depends_on: " + " -> ".join(stack[stack.index(t):] + [t]))
            elif t not in state:
                walk(t, stack + [t])
        state[n] = 2

    for n in graph:
        if n not in state:
            walk(n, [n])
    return graph, warnings


def check_index(specs, docs, errors):
    idx = specs / "SPEC_INDEX.md"
    if not idx.exists():
        return
    listed = {}
    for path, did in re.findall(rf"^\|\s*(\S+)\s*\|\s*({ID_RE})\s*\|", idx.read_text(encoding="utf-8"), re.M):
        if did in listed:
            errors.append(f"SPEC_INDEX.md: {did} có hai dòng")
        listed[did] = path
    for did, d in docs.items():
        want = f"{specs.resolve().name}/{d['path'].relative_to(specs).as_posix()}"
        if did not in listed:
            errors.append(f"SPEC_INDEX.md: thiếu {did}")
        elif listed[did] != want:
            errors.append(f"SPEC_INDEX.md: {did} ghi đường dẫn {listed[did]}, đúng là {want}")
    for lid in sorted(set(listed) - set(docs)):
        errors.append(f"SPEC_INDEX.md: {lid} không có file tương ứng")


def main():
    specs = Path(sys.argv[1] if len(sys.argv) > 1 else "specs")
    docs, codes, errors = load(specs)
    graph, warnings = check(docs, codes, errors)
    check_index(specs, docs, errors)
    for w in warnings:
        print("CẢNH BÁO:", w)
    for e in errors:
        print("LỖI:", e)
    kinds = {}
    for did in docs:
        k = did.split("-")[0]
        kinds[k] = kinds.get(k, 0) + 1
    print(f"{len(docs)} tài liệu ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}), "
          f"{len(codes)} mã endpoint, {len(errors)} lỗi")
    n = {k: sum(len(g[k]) for g in graph.values()) for k in LINK_TYPES}
    linked = sum(1 for g in graph.values() if any(g.values()))
    print(f"link: depends_on {n['depends_on']}, required_by {n['required_by']}, related {n['related']}; "
          f"{linked}/{len(graph)} file có link; {len(warnings)} cảnh báo")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
