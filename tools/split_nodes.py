#!/usr/bin/env python3
"""Tách các file đặc tả lớn thành mỗi node một file, chép NGUYÊN VĂN từng byte.

Chạy:
  python3 tools/split_nodes.py <thư_mục_nguồn> --ids-file docs/scope-ids.txt --out specs [--map docs/split-map.md]
  python3 tools/split_nodes.py <thư_mục_nguồn> --list        # in mọi ID có thể tách (để lập scope-ids.txt)

<thư_mục_nguồn> có cấu trúc như specs/:
  business-rules/business-rules.md            -> BR: mỗi heading `### BR-…:` một file (tới heading cấp ≤3 kế tiếp)
  api/flow<N>.md                              -> API: mỗi nhóm `## ` có endpoint một file, ID `API-F<N>-<TÊN-NHÓM>`
  entities/*/*data_dictionary*.md             -> ENT: mỗi bảng `` # n. `Bảng` `` một file, ID `ENT-<Bảng>`
  use-cases/use-case-details/flow*/UC-*.md    -> UC: đã là file riêng, chép nguyên (ID lấy từ H1)

scope-ids.txt: mỗi dòng một ID; bỏ dòng trống và phần sau `#`. Chỉ ID có trong file mới được tách/chép.

File mới = 2 dòng đầu (+1 dòng mã endpoint với API) rồi phần thân chép nguyên văn:
  # <ID>: <tiêu đề>
  Nguồn: <file gốc>:<dòng đầu>-<dòng cuối>
  Mã endpoint: <mã, …>            (chỉ API)
  <các dòng gốc, từng byte, giữ CRLF/LF>
Các dòng thêm dùng cùng kiểu xuống dòng với file gốc.

Kiểm chứng: với mỗi file lớn, đọc lại các file đã ghi, bỏ các dòng thêm, ghép với phần không thuộc lát cắt
theo đúng thứ tự -> phải bằng file gốc từng byte. In OK/FAIL (kèm dòng lệch đầu tiên).
Mã thoát 0 nếu mọi kiểm chứng OK, 1 nếu có lỗi.
"""
import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

API_CODE_HEAD = re.compile(rb"^#{3,4}\s+([A-Z]+\d+[a-z]?)\.\s")
API_CODE_ROW = re.compile(rb"^\|\s*\**`?([A-Z]+\d+[a-z]?)`?\**\s*\|[^|\n]*\|\s*`(?:GET|POST|PUT|PATCH|DELETE) /")
BR_HEAD = re.compile(rb"^###\s+(BR-[A-Z0-9]+(?:-[A-Z0-9]+)*):\s*(.*?)\s*$")
ENT_HEAD = re.compile(rb"^#\s+\d+\.\s+`(\w+)`")
H1_ID = re.compile(rb"^\xef?\xbb?\xbf?#\s+([A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)(?=[:\s.])")
ID_RE = re.compile(r"[A-Z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")


def read_lines(p: Path):
    """Danh sách dòng dạng bytes, giữ nguyên ký tự xuống dòng (CRLF/LF)."""
    return p.read_bytes().splitlines(keepends=True)


def eol(lines):
    return b"\r\n" if lines and lines[0].endswith(b"\r\n") else b"\n"


def text(b: bytes) -> str:
    return b.decode("utf-8").lstrip("﻿").rstrip("\r\n")


def level(line: bytes):
    m = re.match(rb"^(#{1,6})\s", line)
    return len(m.group(1)) if m else None


def slug(name: str) -> str:
    name = re.sub(r"^\d+\.\s*", "", name)          # bỏ số thứ tự "9. "
    name = re.sub(r"\([^)]*\)", " ", name)          # bỏ ngoặc "(UC-43, …)"
    name = name.split(" — ")[0]                     # bỏ phần sau gạch dài
    name = name.replace("đ", "d").replace("Đ", "D")
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").upper()


# ---------- tìm node (lát cắt) trong từng loại file ----------
# node = dict(id, title, start, end (0-based, end exclusive), extra)

def nodes_br(lines):
    out = []
    for i, l in enumerate(lines):
        m = BR_HEAD.match(l)
        if m:
            end = next((k for k in range(i + 1, len(lines)) if (level(lines[k]) or 9) <= 3), len(lines))
            out.append(dict(id=m.group(1).decode(), title=m.group(2).decode().rstrip("\r"), start=i, end=end))
    return out


def nodes_api(lines, flow_no):
    out = []
    heads = [i for i, l in enumerate(lines) if level(l) in (1, 2)]
    for k, i in enumerate(heads):
        if level(lines[i]) != 2:
            continue
        end = heads[k + 1] if k + 1 < len(heads) else len(lines)
        codes = []
        for l in lines[i + 1:end]:
            m = API_CODE_HEAD.match(l) or API_CODE_ROW.match(l)
            if m and m.group(1).decode() not in codes:
                codes.append(m.group(1).decode())
        if not codes:
            continue  # nhóm không có endpoint (Mục lục, Quy ước, …) -> không tách
        title = text(lines[i])[3:].strip()
        out.append(dict(id=f"API-F{flow_no}-{slug(title)}", title=title, start=i, end=end, extra=codes))
    return out


def nodes_ent(lines):
    out = []
    starts = [(i, ENT_HEAD.match(l)) for i, l in enumerate(lines)]
    starts = [(i, m) for i, m in starts if m]
    for k, (i, m) in enumerate(starts):
        end = next((j for j in range(i + 1, len(lines)) if level(lines[j]) == 1), len(lines))
        name = m.group(1).decode()
        out.append(dict(id=f"ENT-{name}", title=name, start=i, end=end))
    return out


def discover(src: Path):
    """Trả về [(file_gốc, kind, nodes)] cho các file lớn, và {UC-id: path} cho UC."""
    big = []
    p = src / "business-rules" / "business-rules.md"
    if p.exists():
        big.append((p, "br", nodes_br(read_lines(p))))
    for p in sorted((src / "api").glob("flow*.md")):
        m = re.fullmatch(r"flow(\d+)\.md", p.name)
        if m:
            big.append((p, "api", nodes_api(read_lines(p), m.group(1))))
    for p in sorted((src / "entities").glob("*/*data_dictionary*.md")):
        big.append((p, "ent", nodes_ent(read_lines(p))))
    ucs = {}
    for p in sorted((src / "use-cases" / "use-case-details").glob("flow*/UC-*.md")):
        first = next((l for l in read_lines(p) if l.strip()), b"")
        m = H1_ID.match(first)
        if m:
            ucs[m.group(1).decode()] = p
    return big, ucs


# ---------- ghi và kiểm chứng ----------

def out_path(out: Path, kind: str, src_file: Path, nid: str) -> Path:
    if kind == "br":
        return out / "business-rules" / f"{nid}.md"
    if kind == "api":
        return out / "api" / src_file.stem / f"{nid}.md"
    return out / "entities" / f"{nid}.md"


def header(nid, title, rel_src, start, end, nl, codes=None):
    h = [f"# {nid}: {title}".encode() + nl, f"Nguồn: {rel_src}:{start + 1}-{end}".encode() + nl]
    if codes is not None:
        h.append(("Mã endpoint: " + ", ".join(codes)).encode() + nl)
    return h


def verify(src_file: Path, written):
    """written = [(node, path_mới, số_dòng_header)] theo thứ tự trong file gốc."""
    orig = src_file.read_bytes()
    lines = orig.splitlines(keepends=True)
    parts, pos = [], 0
    for node, path, nh in sorted(written, key=lambda w: w[0]["start"]):
        if node["start"] < pos:
            return f"FAIL {src_file}: lát cắt {node['id']} chồng lên lát cắt trước (dòng {node['start'] + 1})"
        parts.append(b"".join(lines[pos:node["start"]]))           # phần không thuộc lát cắt
        parts.append(b"".join(read_lines(path)[nh:]))               # thân đọc lại từ file mới
        pos = node["end"]
    parts.append(b"".join(lines[pos:]))
    rebuilt = b"".join(parts)
    if rebuilt == orig:
        return f"OK   {src_file} ({len(written)} lát cắt, {len(orig)} byte)"
    a, b = orig.splitlines(keepends=True), rebuilt.splitlines(keepends=True)
    k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
    return f"FAIL {src_file}: lệch từ dòng {k + 1} (gốc {len(orig)} byte, ghép {len(rebuilt)} byte)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("--ids-file")
    ap.add_argument("--out")
    ap.add_argument("--map", default="docs/split-map.md")
    ap.add_argument("--list", action="store_true", help="chỉ in các ID có thể tách")
    a = ap.parse_args()
    src = Path(a.src)
    big, ucs = discover(src)

    errors = []
    seen = {}
    for f, _, nodes in big:
        for n in nodes:
            if not ID_RE.fullmatch(n["id"]):
                errors.append(f"ID sai định dạng: {n['id']} ({f}:{n['start'] + 1})")
            if n["id"] in seen:
                errors.append(f"ID trùng: {n['id']} ở {seen[n['id']]} và {f}:{n['start'] + 1}")
            seen[n["id"]] = f"{f}:{n['start'] + 1}"

    if a.list:
        for f, kind, nodes in big:
            print(f"## {f} ({len(nodes)})")
            for n in nodes:
                ex = f"  [{', '.join(n['extra'])}]" if kind == "api" else ""
                print(f"{n['id']}\t{n['start'] + 1}-{n['end']}{ex}")
        print(f"## UC ({len(ucs)})")
        print("\n".join(sorted(ucs)))
        for e in errors:
            print("LỖI:", e)
        sys.exit(1 if errors else 0)

    if not (a.ids_file and a.out):
        ap.error("cần --ids-file và --out (hoặc --list)")
    scope = []
    for l in Path(a.ids_file).read_text(encoding="utf-8").splitlines():
        l = l.split("#")[0].strip()
        if l:
            scope.append(l)
    known = set(seen) | set(ucs)
    for i in scope:
        if i not in known:
            errors.append(f"ID trong scope không tìm thấy trong nguồn: {i}")
    scope = set(scope)

    out = Path(a.out)
    rows, results = [], []
    for f, kind, nodes in big:
        lines = read_lines(f)
        nl = eol(lines)
        rel_src = f.as_posix()  # đường dẫn như truyền vào (chạy từ gốc repo -> đường dẫn tương đối gốc repo)
        written = []
        for n in nodes:
            if n["id"] not in scope:
                continue
            dest = out_path(out, kind, f, n["id"])
            if dest.exists():
                errors.append(f"file đích đã tồn tại, không ghi đè: {dest}")
                continue
            h = header(n["id"], n["title"], rel_src, n["start"], n["end"], nl, n.get("extra") if kind == "api" else None)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(b"".join(h + lines[n["start"]:n["end"]]))
            written.append((n, dest, len(h)))
            rows.append((n["id"], dest.as_posix(), rel_src, f"{n['start'] + 1}-{n['end']}"))
        if written:
            results.append(verify(f, written))

    for uid in sorted(scope & set(ucs)):
        p = ucs[uid]
        dest = out / p.relative_to(src)
        if dest.exists() and dest.read_bytes() == p.read_bytes():
            pass
        elif dest.exists():
            errors.append(f"file đích đã tồn tại và khác nguồn: {dest}")
            continue
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)
        ok = dest.read_bytes() == p.read_bytes()
        results.append(f"{'OK  ' if ok else 'FAIL'} {p} (chép nguyên)")
        rows.append((uid, dest.as_posix(), p.as_posix(), f"1-{len(read_lines(p))}"))

    mp = Path(a.map)
    mp.parent.mkdir(parents=True, exist_ok=True)
    md = ["# Split map", "", f"Sinh bởi `tools/split_nodes.py` từ `{a.src}` (scope: `{a.ids_file}`).", "",
          "| ID | File mới | File gốc | Dòng |", "|---|---|---|---|"]
    md += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in rows]
    mp.write_text("\n".join(md) + "\n", encoding="utf-8")

    for r in results:
        print(r)
    for e in errors:
        print("LỖI:", e)
    kinds = {}
    for r in rows:
        k = r[0].split("-")[0]
        kinds[k] = kinds.get(k, 0) + 1
    print(f"{len(rows)} file ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}), map: {mp}")
    sys.exit(1 if errors or any(r.startswith("FAIL") for r in results) else 0)


if __name__ == "__main__":
    main()
