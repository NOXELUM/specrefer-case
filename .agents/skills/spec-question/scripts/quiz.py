#!/usr/bin/env python3
"""Kiểm bộ đề, xuất đề không kèm đáp án, đối chiếu đáp án và chấm bài.

    quiz.py check  dap-an.json [--root .]
    quiz.py export dap-an.json
    quiz.py artifacts de-nhap.json
    quiz.py grade  dap-an.json tra-loi.json
    quiz.py compare de-nhap.json tra-loi-doc-lap.json [--root .]
"""
import argparse
import json
import re
import sys
from pathlib import Path

LEVELS = {"de": 2, "tb": 2, "kho": 2}
TRUE, FALSE = {"true", "co", "có", "yes"}, {"false", "khong", "không", "no"}


class _Missing:
    """Bài làm không có ô, khác với ô được trả giá trị null."""

    def __repr__(self):
        return "(không có ô)"


MISSING = _Missing()


def norm(v):
    return re.sub(r"\s+", " ", str(v).replace("`", "")).strip().strip(".").lower()


def flat(text):
    """Bỏ định dạng markdown để so quote nguyên văn."""
    return re.sub(r"\s+", " ", re.sub(r"[`*]", "", text)).strip()


def check(quiz, root):
    errors, ids = [], set()
    count = {k: 0 for k in LEVELS}
    required = set()
    for a in quiz.get("required_artifacts", []):
        name = a.get("file", "")
        if not (root / name).is_file():
            errors.append(f"required_artifacts: không có file '{name}'")
        if not a.get("reason"):
            errors.append(f"required_artifacts: thiếu reason cho '{name}'")
        if name in required:
            errors.append(f"required_artifacts: trùng '{name}'")
        required.add(name)
    if not required:
        errors.append("thiếu required_artifacts")
    for q in quiz.get("questions", []):
        qid, level = q.get("id", "?"), q.get("level")
        err = lambda m: errors.append(f"{qid}: {m}")
        if qid in ids:
            err("trùng id")
        ids.add(qid)
        if level not in LEVELS:
            err(f"level phải là {list(LEVELS)}")
            continue
        count[level] += 1
        if not q.get("question") or not q.get("fields"):
            err("thiếu question hoặc fields")
        for name, f in q.get("fields", {}).items():
            t, a = f.get("type"), f.get("answer")
            ok = (t == "value" and isinstance(a, str) and a) or (t == "bool" and isinstance(a, bool)) \
                or (t == "set" and isinstance(a, list) and a)
            if not ok:
                err(f"ô {name}: type/answer không hợp lệ")
            for item in (a if t == "set" and isinstance(a, list) else [a] if t == "value" else []):
                if len(norm(item)) >= 4 and norm(item) in norm(q.get("question", "")):
                    print(f"CẢNH BÁO {qid}: đáp án '{item}' xuất hiện trong câu hỏi")
        files = set()
        for s in q.get("sources", []):
            path = root / s.get("file", "")
            files.add(s.get("file", ""))
            if not path.is_file():
                err(f"không có file {s.get('file')}")
            elif not s.get("quote") or flat(s["quote"]) not in flat(path.read_text(encoding="utf-8-sig")):
                err(f"quote không có nguyên văn trong {s.get('file')}")
        if not files:
            err("thiếu sources")
        for name in sorted(files - required if required else []):
            err(f"nguồn {name} không có trong required_artifacts")
        if level == "de" and not (len(files) == 1 and all("/business-rules/" in f for f in files)):
            err("câu dễ phải dùng đúng một file BR")
        if level == "tb" and not (len(files) == 1 and all(re.search(r"/(api|use-cases)/", f) for f in files)):
            err("câu trung bình phải dùng đúng một file UC hoặc API")
        if level == "kho" and q.get("kind") not in ("state", "error_alt"):
            err("câu khó cần kind: state hoặc error_alt")
    for level, n in LEVELS.items():
        if count[level] != n:
            errors.append(f"cần {n} câu '{level}', đang có {count[level]}")
    return errors


def export(quiz):
    out = [
        "Trả lời các câu hỏi dựa trên tài liệu trong thư mục specs/.",
        "Chỉ trả về một mảng JSON theo mẫu ở cuối, không thêm chữ nào khác.",
        "Giữ nguyên mã lỗi và tên trạng thái như tài liệu. Ô kiểu danh sách trả về mảng, ô có/không trả true hoặc false.",
        "Không tìm thấy thì ghi \"KHONG_TIM_THAY\", không đoán.",
        "",
    ]
    blank = {"value": "", "bool": None, "set": []}
    template = []
    for q in quiz["questions"]:
        hints = "; ".join(f"{n}: {f.get('hint') or f['type']}" for n, f in q["fields"].items())
        out += [f"{q['id']}. {q['question']}", f"    Các ô: {hints}", ""]
        template.append({"id": q["id"], "answer": {n: blank[f["type"]] for n, f in q["fields"].items()},
                         "files_used": []})
    return "\n".join(out + ["Mẫu trả lời:", json.dumps(template, ensure_ascii=False, indent=2)])


def artifacts(quiz):
    """Danh sách artifact bắt buộc, kèm tổng số và số lượng theo thư mục con của specs/."""
    items = sorted(quiz.get("required_artifacts", []), key=lambda a: a["file"])
    group = {}
    for a in items:
        parts = Path(a["file"]).parts
        key = parts[1] if len(parts) > 2 else "khác"
        group[key] = group.get(key, 0) + 1
    out = [f"Task {quiz.get('task', '?')}: {quiz.get('description', '')}",
           "BẢN NHÁP, cần người duyệt. Không đưa cho đối tượng được kiểm tra.",
           f"Tổng: {len(items)} artifact",
           "Theo loại: " + ", ".join(f"{k} {n}" for k, n in sorted(group.items())),
           ""]
    out += [f"{i}. {a['file']}\n    {a.get('reason', '')}" for i, a in enumerate(items, 1)]
    return "\n".join(out)


def score(field, given):
    t, a = field["type"], field["answer"]
    if given is MISSING or given == "":
        return 0.0
    if given is None:
        # null của JSON chỉ là một câu trả lời ở ô value mà đáp án nhận chuỗi "null"
        if t != "value":
            return 0.0
        given = "null"
    if t == "bool":
        g = norm(given)
        return float((g in TRUE and a) or (g in FALSE and not a))
    if t == "set":
        alias = {norm(x): norm(k) for k, v in field.get("accept_items", {}).items() for x in v}
        got = {alias.get(norm(x), norm(x)) for x in (given if isinstance(given, list) else str(given).split(","))}
        want = {norm(x) for x in a}
        return len(got & want) / len(got | want)
    return float(norm(given) in {norm(x) for x in [a, *field.get("accept", [])]})


def grade(quiz, text):
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < 0:
        sys.exit("bài làm không có mảng JSON")
    answers = {x["id"]: x.get("answer", {}) for x in json.loads(text[start:end + 1])}
    by_level = {k: [] for k in LEVELS}
    for q in quiz["questions"]:
        given = answers.get(q["id"], {})
        parts = {n: score(f, given.get(n, MISSING)) for n, f in q["fields"].items()}
        total = sum(parts.values()) / len(parts)
        by_level[q["level"]].append(total)
        wrong = [f"{n}={given.get(n, MISSING)!r}" for n, v in parts.items() if v < 1]
        print(f"{q['id']} ({q['level']}): {total:.2f}" + (f"  sai/thiếu: {', '.join(wrong)}" if wrong else ""))
    for level, v in by_level.items():
        if v:
            print(f"{level}: {sum(v) / len(v):.2f}")
    every = [x for v in by_level.values() for x in v]
    print(f"TỔNG: {sum(every) / len(every):.2f}")


def compare(quiz, text, root):
    """Liệt kê ô mà bài trả lời độc lập lệch đáp án dự kiến, và kiểm trích dẫn của bài đó."""
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < 0:
        sys.exit("bài làm không có mảng JSON")
    answers = {x["id"]: x for x in json.loads(text[start:end + 1])}
    differ = bad = 0
    for q in quiz["questions"]:
        given = answers.get(q["id"], {})
        for name, f in q["fields"].items():
            got = given.get("answer", {}).get(name, MISSING)
            if score(f, got) < 1:
                differ += 1
                print(f"LỆCH {q['id']}.{name}: dự kiến {f['answer']!r} | độc lập {got!r}")
        evidence = given.get("evidence", [])
        if not evidence:
            bad += 1
            print(f"THIẾU TRÍCH DẪN {q['id']}")
        for e in evidence:
            path = root / e.get("file", "")
            if not (path.is_file() and e.get("quote") and flat(e["quote"]) in flat(path.read_text(encoding="utf-8-sig"))):
                bad += 1
                print(f"TRÍCH DẪN SAI {q['id']}: {e.get('file')}")
    print(f"{differ} ô lệch, {bad} lỗi trích dẫn")
    return differ + bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "export", "artifacts", "grade", "compare"])
    ap.add_argument("quiz")
    ap.add_argument("answers", nargs="?")
    ap.add_argument("--root", default=".", help="thư mục chứa specs/")
    a = ap.parse_args()
    quiz = json.loads(Path(a.quiz).read_text(encoding="utf-8"))
    if a.command == "check":
        errors = check(quiz, Path(a.root))
        for e in errors:
            print("LỖI", e)
        print(f"{len(errors)} lỗi")
        sys.exit(1 if errors else 0)
    if a.command == "export":
        print(export(quiz))
        return
    if a.command == "artifacts":
        print(artifacts(quiz))
        return
    if not a.answers:
        sys.exit("thiếu file bài làm")
    text = Path(a.answers).read_text(encoding="utf-8")
    if a.command == "compare":
        sys.exit(1 if compare(quiz, text, Path(a.root)) else 0)
    grade(quiz, text)


if __name__ == "__main__":
    main()
