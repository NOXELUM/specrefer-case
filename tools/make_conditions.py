#!/usr/bin/env python3
"""Sinh 4 nhánh thí nghiệm: link lấy từ nhánh link, index lấy từ nhánh có index.

Chạy từ create-link, sau khi đã push mọi sửa đổi spec và link:

    git fetch
    python3 tools/make_conditions.py --force
    git push --force-with-lease origin cond-1-free cond-2-index cond-3-links cond-4-full

    python3 tools/make_conditions.py --check     # chỉ kiểm tra 4 nhánh ở local

Mặc định: --source origin/create-link, --index-source origin/cond-4-full.
Thêm hoặc đổi tên file spec thì index phải có dòng tương ứng, nếu không script dừng và báo.

Mỗi nhánh là một commit không có cha, chỉ gồm README.md, specs/ và SPEC_INDEX.md ở gốc (nếu có).
Cả 4 nhánh được bỏ dòng "Nguồn: archive/..." và siêu liên kết tương đối "](../..." trong thân bài.
Script không đụng working tree hay index của git đang dùng, và không tự push.
Đừng sửa tay trên cond-*.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

INDEX = "specs/SPEC_INDEX.md"  # vị trí trên nhánh nguồn
OUT_INDEX = "SPEC_INDEX.md"  # vị trí trên nhánh thí nghiệm (gốc repo, theo skill)
# file không đưa vào nhánh thí nghiệm; dòng tương ứng trong index cũng bị bỏ
EXCLUDE = re.compile(r"^specs/use-cases/usecase-catalog[^/]*\.md$")
# tên nhánh -> (có index, có link)
CONDITIONS = {
    "cond-1-free": (False, False),
    "cond-2-index": (True, False),
    "cond-3-links": (False, True),
    "cond-4-full": (True, True),
}
README = (
    "# Đặc tả Pegaxus\n\n"
    "Tài liệu đặc tả hệ thống quản lý vận chuyển ngựa đua nằm trong thư mục `specs/`.\n"
).encode("utf-8")
MESSAGE = "docs: specification snapshot"
# dòng ghi nguồn trỏ vào archive/, thư mục không có trong nhánh thí nghiệm
SOURCE_LINE = re.compile("^Nguồn: archive/split-sources/[^\r\n]*(?:\r?\n|\\Z)".encode("utf-8"), re.M)
# siêu liên kết markdown sang file khác trong thân bài: giữ chữ, bỏ đích
BODY_LINK = re.compile(rb"\[([^\]\r\n]*)\]\(\.\./[^)\r\n]*\)")
FRONT_MATTER = re.compile(rb"\A(\xef\xbb\xbf)?---\r?\n(.*?)\r?\n---\r?\n(?:\r?\n)?", re.S)


def git(*args, data=None, env=None):
    return subprocess.run(["git", *args], input=data, env=env, check=True, capture_output=True).stdout


def tree(ref):
    """{đường dẫn: (mode, blob)} của một ref."""
    out = {}
    for entry in git("ls-tree", "-r", "-z", "--full-tree", ref).split(b"\0")[:-1]:
        meta, path = entry.split(b"\t", 1)
        mode, _, sha = meta.decode().split()
        out[path.decode()] = (mode, sha)
    return out


def blob(sha):
    return git("cat-file", "blob", sha)


def store(data):
    return git("hash-object", "-w", "--stdin", data=data).decode().strip()


def strip_links(data):
    """Bỏ front matter có khóa links; giữ BOM và thân bài."""
    m = FRONT_MATTER.match(data)
    if not m or not re.search(rb"^links:", m[2], re.M):
        return data
    extra = [l for l in m[2].splitlines() if l[:1] not in (b" ", b"\t") and not l.startswith((b"id:", b"links:"))]
    if extra:
        sys.exit(f"front matter có khóa ngoài id/links, cần xem lại: {extra}")
    return (m[1] or b"") + data[m.end():]


def clean(data):
    """Làm sạch thân bài, áp dụng giống nhau cho cả 4 nhánh."""
    return BODY_LINK.sub(rb"\1", SOURCE_LINE.sub(b"", data))


def index_rows(data):
    """Đường dẫn (từ gốc repo) của các dòng trong index; cột Path tính từ specs/."""
    return ["specs/" + m for m in re.findall(r"^\|\s*([^|\s]+/[^|\s]+)\s*\|", data.decode("utf-8"), re.M)]


def prepare_index(data, files):
    """Bỏ dòng của file bị loại, sửa số file ở header; các dòng khác giữ nguyên."""
    kept, dropped = [], 0
    for line in data.splitlines(keepends=True):
        rows = index_rows(line)
        if rows and EXCLUDE.match(rows[0]):
            dropped += 1
        else:
            kept.append(line)
    data = b"".join(kept)
    data = re.sub(rb"(\| files: )(\d+)", lambda m: m[1] + str(int(m[2]) - dropped).encode(), data, count=1)
    listed = set(index_rows(data))
    missing = sorted(p for p in files if p.endswith(".md") and p not in listed)
    stale = sorted(listed - set(files))
    if missing or stale:
        sys.exit(f"index không khớp specs: thiếu {missing}; thừa {stale}")
    # index nằm ở gốc nên cột Path phải tính từ gốc repo
    return re.sub(rb"(?m)^(\|\s*)(?=[^|\s]+/)", rb"\1specs/", data)


def build(source, index_source, force):
    src = {p: v for p, v in tree(source).items()
           if p.startswith("specs/") and p != INDEX and not EXCLUDE.match(p)}
    idx_tree = tree(index_source)
    if INDEX in idx_tree:
        index_data = blob(idx_tree[INDEX][1])
    elif OUT_INDEX in idx_tree:  # index đã ở gốc: đưa cột Path về tính từ specs/
        index_data = re.sub(rb"(?m)^(\|\s*)specs/", rb"\1", blob(idx_tree[OUT_INDEX][1]))
    else:
        sys.exit(f"{index_source} không có {INDEX} hay {OUT_INDEX}")
    # index phải được lập trên cùng thân bài với nguồn link
    for path in src:
        if path.endswith(".md") and path in idx_tree and \
                clean(strip_links(blob(src[path][1]))) != clean(strip_links(blob(idx_tree[path][1]))):
            print(f"CẢNH BÁO: thân bài khác nhau giữa {source} và {index_source}: {path}")
    index_entry = ("100644", store(prepare_index(index_data, src)))
    existing = [b for b in CONDITIONS
                if subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/heads/{b}"],
                                  capture_output=True).returncode == 0]
    if existing and not force:
        sys.exit(f"nhánh đã tồn tại: {', '.join(existing)} (thêm --force để ghi đè)")
    current = git("branch", "--show-current").decode().strip()
    if current in CONDITIONS:
        sys.exit(f"đang đứng trên {current}; chuyển nhánh trước")

    for branch, (has_index, has_links) in CONDITIONS.items():
        entries = {"README.md": ("100644", store(README))}
        if has_index:
            entries[OUT_INDEX] = index_entry
        for path, (mode, sha) in src.items():
            if path.endswith(".md"):
                data = blob(sha)
                cleaned = clean(data)
                if not has_links:
                    cleaned = strip_links(cleaned)
                if cleaned != data:
                    sha = store(cleaned)
            entries[path] = (mode, sha)
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, "index"))
            info = "".join(f"{m} {s}\t{p}\0" for p, (m, s) in entries.items())
            git("update-index", "-z", "--index-info", data=info.encode(), env=env)
            tree_sha = git("write-tree", env=env).decode().strip()
        commit = git("commit-tree", tree_sha, "-m", MESSAGE).decode().strip()
        git("update-ref", f"refs/heads/{branch}", commit)
        print(f"{branch}: {commit[:7]}, {len(entries)} file")


def check():
    """4 nhánh chỉ được khác nhau ở index và front matter link."""
    trees = {b: tree(b) for b in CONDITIONS}
    base = trees["cond-1-free"]
    errors = []
    for branch, (has_index, has_links) in CONDITIONS.items():
        t = trees[branch]
        outside = [p for p in t if p not in ("README.md", OUT_INDEX) and not p.startswith("specs/")]
        if outside:
            errors.append(f"{branch}: file ngoài specs/: {outside}")
        if (OUT_INDEX in t) != has_index:
            errors.append(f"{branch}: SPEC_INDEX sai điều kiện")
        if set(t) - {OUT_INDEX} != set(base) - {OUT_INDEX}:
            errors.append(f"{branch}: danh sách file khác cond-1-free")
        for path, (_, sha) in t.items():
            if path.endswith(".md") and clean(blob(sha)) != blob(sha):
                errors.append(f"{branch}: {path} còn dòng Nguồn: archive/ hoặc siêu liên kết trong thân bài")
        if INDEX in t:
            errors.append(f"{branch}: còn index trong specs/")
        if OUT_INDEX in t:
            rows = re.findall(r"^\|\s*(specs/[^|\s]+)\s*\|", blob(t[OUT_INDEX][1]).decode("utf-8"), re.M)
            if len(rows) < 200 or set(rows) - set(t):
                errors.append(f"{branch}: đường dẫn trong index sai: {sorted(set(rows) - set(t))[:3]}")
        linked = 0
        for path in set(t) & set(base) - {OUT_INDEX}:
            if t[path] != base[path]:
                data = blob(t[path][1])
                if strip_links(data) != blob(base[path][1]):
                    errors.append(f"{branch}: {path} khác ngoài phần link")
                linked += 1
        for path in base:
            if path.endswith(".md"):
                m = FRONT_MATTER.match(blob(base[path][1]))
                if m and re.search(rb"^links:", m[2], re.M):
                    errors.append(f"cond-1-free: {path} còn link")
        if bool(linked) != has_links:
            errors.append(f"{branch}: {linked} file có link, sai điều kiện")
        if git("rev-list", "--count", branch).strip() != b"1":
            errors.append(f"{branch}: có lịch sử")
        print(f"{branch}: {len(t)} file, {linked} file có link, index {'có' if OUT_INDEX in t else 'không'}")
    for a, b in (("cond-2-index", "cond-4-full"),):
        if trees[a][OUT_INDEX] != trees[b][OUT_INDEX]:
            errors.append("SPEC_INDEX khác nhau giữa cond-2 và cond-4")
    for path in set(trees["cond-3-links"]):
        if trees["cond-3-links"][path] != trees["cond-4-full"].get(path):
            errors.append(f"cond-3 và cond-4 khác nhau: {path}")
    for e in errors:
        print("LỖI", e)
    print(f"{len(errors)} lỗi")
    return 1 if errors else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="origin/create-link", help="ref chứa link")
    ap.add_argument("--index-source", default="origin/cond-4-full", help="ref chứa SPEC_INDEX.md")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    os.chdir(git("rev-parse", "--show-toplevel").decode().strip())
    if not a.check:
        build(a.source, a.index_source, a.force)
    sys.exit(check())
