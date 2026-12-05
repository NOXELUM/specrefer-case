#!/usr/bin/env python3
"""Sinh docs/inventory.md: mỗi node trong specs/ một dòng (ID, đường dẫn, tiêu đề, nguồn, mã endpoint, nhắc tới, được nhắc bởi).
Chỉ trích xuất bằng regex, không suy diễn. Bộ ID lấy từ tools/check_links.py.
Chạy từ gốc repo:  python3 tools/build_inventory.py [gốc_repo]   (mặc định: .)
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ROOT / "tools"))
import check_links as CL  # noqa: E402

SPECS = ROOT / "specs"
docs, codes, errs = CL.load(SPECS)
assert not errs, errs
files = sorted(p for p in SPECS.rglob("*") if p.is_file() and p.name not in (".gitkeep", "SPEC_INDEX.md"))
# bỏ front matter: "nhắc tới" tính theo thân bài, không tính link
text = {p: CL.FM.sub("", p.read_text(encoding="utf-8").lstrip("\ufeff"), count=1) for p in files}


def rel(p):
    return str(Path(p).relative_to(ROOT))


def clean(t):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t.rstrip("\r"))
    return t.replace("|", "\\|").replace("**", "").replace("`", "").strip()


def kind(i):
    return i.split("-", 1)[0]


uc_br_ov = {i for i in docs if kind(i) in ("UC", "BR", "OV", "MAN")}
ent_names = {i[4:] for i in docs if kind(i) == "ENT"}
api_ment = {c for c in codes if re.match(r"^[A-Z]{2,}\d", c)}
RE_ID = re.compile(r"\b(?:UC|BR|OV|MAN)-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
RE_API = re.compile(r"\b(" + "|".join(sorted(map(re.escape, api_ment), key=len, reverse=True)) + r")\b")
RE_ENT = re.compile(r"`(" + "|".join(sorted(map(re.escape, ent_names), key=len, reverse=True)) + r")(?:\.[A-Za-z_]+)?`")


def mentions(t):
    out = {i for i in RE_ID.findall(t) if i in uc_br_ov}
    out |= {codes[c] for c in RE_API.findall(t)}
    out |= {"ENT-" + e for e in RE_ENT.findall(t)}
    return out


info = {}
for did, d in docs.items():
    t = text[d["path"]]
    body = t
    h1 = next(l for l in body.split("\n") if l.startswith("# "))
    title = clean(re.sub(rf"^#\s+{re.escape(did)}\s*[:.]?\s*", "", h1))
    src = re.search(r"^Nguồn:\s*(.+?)\s*$", body, re.M)
    cs = CL.API_CODE.search(body)
    info[did] = dict(title=title, src=src.group(1) if src else "", codes=cs.group(1).strip() if cs else "",
                     mentions=mentions(body) - {did})

mentioned_by = defaultdict(set)
for p in files:
    for i in mentions(text[p]):
        mentioned_by[i].add(rel(p))
    for did in ("OV-01", "OV-02", "OV-03", "OV-04", "MAN-01"):
        if did in docs and docs[did]["path"] != p and docs[did]["path"].name in text[p]:
            mentioned_by[did].add(rel(p))

undefined = defaultdict(set)
for p in files:
    for i in RE_ID.findall(text[p]):
        if i not in docs:
            undefined[i].add(rel(p))

order = {"UC": 0, "OV": 1, "MAN": 2, "BR": 3, "API": 4, "ENT": 5}
cnt = Counter(kind(i) for i in docs)
out = [
    "# Inventory",
    "",
    "Sinh tự động từ `specs/` bằng regex, chỉ trích xuất văn bản có sẵn (không suy diễn).",
    "Mỗi file trong `specs/` là một node, ID ở đầu H1; bộ ID trùng với `tools/check_links.py`.",
    "BR, API, ENT được tách bằng `tools/split_nodes.py` (xem [split-map.md](split-map.md)); file gốc ở `archive/split-sources/`.",
    "",
    "## Quy ước ID",
    "",
    "| Loại | File | Ví dụ | Số |",
    "|---|---|---|---|",
    f"| UC | `use-cases/use-case-details/flow*/UC-xx-<slug>.md` | `UC-43` | {cnt['UC']} |",
    f"| OV | `00-overview/*.md` (giữ tên cũ) | `OV-01` = overall.md | {cnt['OV']} |",
    f"| MAN | `business-rules/incident_manual.md` (giữ tên cũ) | `MAN-01` | {cnt['MAN']} |",
    f"| BR | `business-rules/BR-xxx.md` | `BR-033`, `BR-BOOKING-02` | {cnt['BR']} |",
    f"| API | `api/flow<N>/API-F<N>-<NHÓM>.md`, mỗi nhóm `##` một file, dòng `Mã endpoint:` liệt kê mã | `API-F3-ROUTE-PLAN` | {cnt['API']} ({len(codes)} mã endpoint) |",
    f"| ENT | `entities/ENT-<Bảng>.md` (từ data dictionary v10) | `ENT-RoutePlan` | {cnt['ENT']} |",
    "",
    f"Tổng: {len(docs)} node. Link chỉ trỏ tới ID node; mã endpoint ghi trong `why`.",
    "",
    "## Quy ước cột",
    "",
    "- **Nhắc tới**: ID node xuất hiện trong file (mã endpoint quy về nhóm API chứa nó; tên bảng trong backtick quy về ENT).",
    "- **Được nhắc bởi**: file nhắc tới ID đó (OV/MAN tính cả file nhắc tên file cũ, vd `overall.md`).",
    f"- Giới hạn khớp: mã endpoint chỉ dò mã có ≥2 chữ cái đầu ({len(api_ment)}/{len(codes)}); mã 1 chữ cái (`A1`, `C1`, …) "
    "dễ trùng ký hiệu khác nên không dò. ENT chỉ khớp tên bảng trong backtick.",
    "",
    "## Bảng node",
    "",
    "| ID | Loại | Đường dẫn | Tiêu đề | Nguồn | Mã endpoint | Nhắc tới | Được nhắc bởi |",
    "|---|---|---|---|---|---|---|---|",
]
for did in sorted(docs, key=lambda i: (order[kind(i)], str(docs[i]["path"]))):
    r = info[did]
    mb = sorted(mentioned_by[did] - {rel(docs[did]["path"])})
    out.append(f"| {did} | {kind(did)} | {rel(docs[did]['path'])} | {r['title']} | {r['src']} | {r['codes']} | "
               f"{', '.join(sorted(r['mentions']))} | {', '.join(mb)} |")
out += ["", "## File trong specs/ không phải node", "", "| Đường dẫn | Lý do |", "|---|---|"]
for p in files:
    if p.suffix != ".md" or any(p.relative_to(SPECS).match(g) for g in CL.SKIP_GLOBS):
        out.append(f"| {rel(p)} | {'không quét (SKIP_GLOBS)' if p.suffix == '.md' else 'không phải .md'} |")
(ROOT / "docs" / "inventory.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("nodes", dict(cnt), "total", len(docs))
for i, ws in sorted(undefined.items()):
    print("nhắc nhưng không định nghĩa:", i, sorted(ws))
