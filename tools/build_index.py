#!/usr/bin/env python3
"""Sinh specs/SPEC_INDEX.md (Path | ID | Type | Role) theo spec-linker.

Chạy từ gốc repo:  python3 tools/build_index.py [gốc_repo]   (mặc định: .)
Role của dòng đã có được giữ nguyên (để người sửa tay); dòng mới lấy tiêu đề H1, cắt còn MAX_ROLE_WORDS từ.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ROOT / "tools"))
import check_links as CL  # noqa: E402

MAX_ROLE_WORDS = 20
TYPES = {"UC": "use-case", "BR": "business-rule", "API": "api-contract", "ENT": "entity", "OV": "overview", "MAN": "manual"}
ORDER = list(TYPES)

SPECS = ROOT / "specs"
IDX = SPECS / "SPEC_INDEX.md"
docs, _, errs = CL.load(SPECS)
assert not errs, errs
old = {}
if IDX.exists():
    for line in IDX.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 4 and c[1] in docs:
            old[c[1]] = c[3]


def role(did):
    body = CL.FM.sub("", docs[did]["path"].read_text(encoding="utf-8").lstrip("﻿"), count=1)
    h1 = next(l for l in body.splitlines() if l.startswith("# "))
    t = re.sub(rf"^#\s+{re.escape(did)}\s*[:.]?\s*", "", h1)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t).replace("**", "").replace("`", "").replace("|", "/").strip()
    w = t.split()
    return " ".join(w[:MAX_ROLE_WORDS]) + (" …" if len(w) > MAX_ROLE_WORDS else "")


out = ["# Spec Index", "", "| Path | ID | Type | Role |", "|------|----|------|------|"]
for did in sorted(docs, key=lambda i: (ORDER.index(i.split("-")[0]), str(docs[i]["path"]))):
    out.append(f"| {docs[did]['path'].relative_to(ROOT).as_posix()} | {did} | {TYPES[did.split('-')[0]]} | {old.get(did) or role(did)} |")
IDX.write_text("\n".join(out) + "\n", encoding="utf-8")
print(len(docs), "dòng ->", IDX.relative_to(ROOT))
