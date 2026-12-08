#!/usr/bin/env python3
"""Chạy 1 task trên các nhánh cond, mỗi nhánh một session 3 lượt rồi dừng.

    Lượt 1: giao task, agent thu thập tài liệu rồi chỉ trả lời OK.
    Lượt 2: hỏi đã lấy file nào, token lượt trước (tắt công cụ).
    Lượt 3: đưa 6 câu hỏi (tắt công cụ).

    python3 tools/run_test.py --task-id T01 --task "..." [--conditions free,links]

Token và file đã đọc lấy từ log, không lấy theo lời agent.

Thử đề trước khi đo: đưa sẵn đúng các file bắt buộc (không bắt agent tự tìm) rồi cho trả lời.
Còn sai ở chế độ này thì xem lại câu hỏi, đáp án hoặc danh sách file.

    python3 tools/run_test.py --task-id T01 --du-tai-lieu [--model haiku]
"""
import argparse
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

from run_retrieval import BRANCH, ROOT, SKILL, find_claude, prepare

sys.path.insert(0, str(ROOT / ".agents" / "skills" / "spec-question" / "scripts"))
import quiz as quiz_tool  # noqa: E402

TOOLS = "Read,Grep,Glob,Skill"
KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
ASK_FILES = (
    "Bạn đã lấy những file nào cho công việc trên? Chỉ trả lời bằng một đối tượng JSON:\n"
    '{"artifacts": [{"id": "mã artifact", "path": "đường dẫn"}], "count": 0, '
    '"previous_turn_input_tokens": null, "previous_turn_output_tokens": null}\n'
    "Không biết số token thì để null, không đoán."
)


def adapt_skill(text):
    """Giữ quy trình tìm tài liệu, đổi đầu ra: lượt 1 chỉ OK, lượt sau theo định dạng của đề bài."""
    text, a = re.subn(r"### Report format \(Phase 1\).*?(?=## Phase 2)",
                      "### Output (Phase 1)\n\nWhen you have gathered everything, reply with exactly `OK` "
                      "and nothing else. Do not describe what you read.\n\n", text, flags=re.S)
    text, b = re.subn(r"### Report format \(Phase 2\).*?(?=## If something goes wrong)",
                      "Later messages are the answer phase. Use the output format each message asks for.\n\n",
                      text, flags=re.S)
    text, c = re.subn(r"Your only output is the final report\.", "Your only output is what the phase asks for.", text)
    if (a, b, c) != (1, 1, 1):
        sys.exit(f"skill không đúng cấu trúc mong đợi: {(a, b, c)}")
    return text


def turn(claude, prompt, work, env, log, session, tools, model, budget, first):
    cmd = [claude, "-p", "--model", model, "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project", "--strict-mcp-config",
           "--tools", tools, "--max-budget-usd", budget]
    # Chỉ cấp sẵn quyền cho Skill: Read/Grep/Glob trong thư mục chạy được phép mặc định,
    # ra ngoài thì bị từ chối. (--restricted chặn luôn skill của thư mục chạy nên không dùng.)
    if tools:
        cmd += ["--allowedTools", "Skill"]
    cmd += ["--session-id" if first else "--resume", session]
    with log.open("w", encoding="utf-8") as f:
        p = subprocess.run(cmd, input=prompt, cwd=work, env=env, stdout=f, stderr=subprocess.PIPE,
                           text=True, timeout=900)
    init, result, reads, calls = {}, {}, [], {}
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
        elif e.get("type") == "result":
            result = e
        elif e.get("type") == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") != "tool_use":
                    continue
                calls[c["name"]] = calls.get(c["name"], 0) + 1
                if c["name"] == "Read":
                    path = c["input"].get("file_path", "")
                    path = os.path.relpath(path, work) if os.path.isabs(path) else path
                    if path not in reads:
                        reads.append(path)
    if p.returncode or result.get("is_error") or not result:
        sys.exit(f"lượt lỗi ({log.name}): exit {p.returncode}\n{p.stderr[-800:]}\n{result.get('result', '')}")
    usage = result.get("usage") or {}
    return {"text": result.get("result") or "", "usage": {k: usage.get(k) or 0 for k in KEYS},
            "tool_calls": calls, "files_read": reads, "skills": init.get("skills") or []}


def full_docs(a, questions, key, answers):
    """Một lượt, không công cụ: nội dung các file bắt buộc nằm sẵn trong lời nhắn."""
    if not answers or not answers.get("required_artifacts"):
        sys.exit("cần đáp án có required_artifacts")
    docs = []
    for item in answers["required_artifacts"]:
        data = subprocess.run(["git", "show", f"{BRANCH['free']}:{item['file']}"], cwd=ROOT, check=True,
                              capture_output=True).stdout.decode("utf-8-sig")
        docs.append(f'<tai_lieu path="{item["file"]}">\n{data}\n</tai_lieu>')
    prompt = ("Dưới đây là toàn bộ tài liệu bạn được dùng. Chỉ dựa vào chúng để trả lời.\n\n"
              + "\n\n".join(docs) + "\n\n" + questions)
    out = Path(a.out) / f"{a.task_id}-du-tai-lieu-{a.model}-{time.strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    with tempfile.TemporaryDirectory(prefix="run-") as tmp:
        t = turn(find_claude(), prompt, Path(tmp).resolve(), env, out / "luot.jsonl", str(uuid.uuid4()), "",
                 a.model, a.max_budget_usd, True)
    grade = io.StringIO()
    try:
        with contextlib.redirect_stdout(grade):
            quiz_tool.grade(answers, t["text"])
    except (Exception, SystemExit) as e:
        grade.write(f"không chấm được: {e}\n")
    (out / "diem.txt").write_text(f"Đáp án: {key.name}\n{grade.getvalue()}", encoding="utf-8")
    (out / "ket-qua.json").write_text(json.dumps(
        {"model": a.model, "usage": t["usage"], "files": len(docs), "agent_answers": t["text"]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{a.task_id} {a.model}: {len(docs)} file, token {t['usage']}")
    print(grade.getvalue().strip())
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task-id", required=True)
    ap.add_argument("--task", help="bắt buộc, trừ khi --du-tai-lieu")
    ap.add_argument("--du-tai-lieu", action="store_true", help="thử đề: đưa sẵn các file bắt buộc")
    ap.add_argument("--conditions", default=",".join(BRANCH))
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--max-budget-usd", default="1.5", help="trần an toàn cho mỗi lượt")
    ap.add_argument("--skill-zip", default=str(ROOT / "spec-retrieval-experiment-v2.zip"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "runs"))
    a = ap.parse_args()

    quiz_dir = ROOT / "eval" / "quiz" / a.task_id
    questions = (quiz_dir / "cau-hoi.txt").read_text(encoding="utf-8")
    key = quiz_dir / "de-nhap.json"
    if (quiz_dir / "dap-an.json").is_file():
        key = quiz_dir / "dap-an.json"
    answers = json.loads(key.read_text(encoding="utf-8")) if key.is_file() else None

    if a.du_tai_lieu:
        return full_docs(a, questions, key, answers)
    if not a.task:
        ap.error("thiếu --task")

    claude = find_claude()
    out = Path(a.out) / f"{a.task_id}-{time.strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    first_prompt = (
        f"This is an experiment run, retrieval phase. Use the {SKILL} skill.\nSpecs root: specs/\n\n"
        f"{a.task}\n\n"
        "Kiểm tra skills, thu thập đầy đủ tài liệu để bạn có thể thực hiện được công việc này. "
        "Khi bạn tin rằng đã thu thập xong thông tin thì báo lại \"OK\", không trình bày đã đọc hay xem gì.\n"
    )
    (out / "prompt.txt").write_text(first_prompt, encoding="utf-8")

    for cond in a.conditions.split(","):
        session = str(uuid.uuid4())
        with tempfile.TemporaryDirectory(prefix="run-") as tmp:
            work = Path(tmp).resolve()
            prepare(cond, a.skill_zip, work)
            skill = work / ".claude" / "skills" / SKILL / "SKILL.md"
            skill.write_text(adapt_skill(skill.read_text(encoding="utf-8")), encoding="utf-8")

            def ask(n, prompt, tools):
                return turn(claude, prompt, work, env, out / f"{cond}.luot{n}.jsonl", session, tools,
                            a.model, a.max_budget_usd, n == 1)

            t1 = ask(1, first_prompt, TOOLS)
            if SKILL not in t1["skills"]:
                sys.exit(f"{cond}: skill {SKILL} không được nạp, kết quả không dùng được")
            t2 = ask(2, ASK_FILES, "")
            t3 = ask(3, "Chỉ dựa vào những gì đã đọc, không mở thêm file.\n\n" + questions, "")

        for history in Path.home().glob(f".claude/projects/*/{session}.jsonl"):
            shutil.copy(history, out / f"{cond}.session.jsonl")

        summary = {
            "condition": cond,
            "commit": subprocess.run(["git", "rev-parse", "--short", BRANCH[cond]], cwd=ROOT,
                                     capture_output=True, text=True).stdout.strip(),
            "model": a.model, "session_id": session,
            "turn1_ok": t1["text"].strip().strip(".\"`").upper() == "OK",
            "turns": {f"luot{n}": {k: t[k] for k in ("usage", "tool_calls")} for n, t in enumerate((t1, t2, t3), 1)},
            "files_read": t1["files_read"], "agent_file_report": t2["text"], "agent_answers": t3["text"],
        }
        line = f"{cond}: đọc {len(t1['files_read'])} file, token lượt 1 {t1['usage']}"
        if answers:
            want = {x["file"] for x in answers.get("required_artifacts", [])}
            got = {p for p in t1["files_read"] if p.startswith("specs/")}
            if want:
                summary["retrieval"] = {"required": len(want), "found": len(want & got), "extra": len(got - want),
                                        "missing": sorted(want - got)}
                line += f", đúng {len(want & got)}/{len(want)}, thừa {len(got - want)}"
            grade = io.StringIO()
            try:
                with contextlib.redirect_stdout(grade):
                    quiz_tool.grade(answers, t3["text"])
            except (Exception, SystemExit) as e:
                grade.write(f"không chấm được: {e}\n")
            (out / f"{cond}.diem.txt").write_text(f"Đáp án: {key.name}\n{grade.getvalue()}", encoding="utf-8")
            line += f", {grade.getvalue().strip().splitlines()[-1]}"
        (out / f"{cond}.summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(line, flush=True)
    print(out)


if __name__ == "__main__":
    main()
