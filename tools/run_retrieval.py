#!/usr/bin/env python3
"""Chạy pha 1 (retrieval) của thí nghiệm: mỗi điều kiện một phiên headless riêng.

    python3 tools/run_retrieval.py --task-id T00 --task "..." [--conditions free,index]

Mỗi lần chạy: xuất nhánh cond-* ra thư mục tạm ngoài repo, cài đúng một bản skill,
chạy agent chỉ có quyền đọc, lưu log stream-json và tóm tắt vào eval/runs/.
"""
import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANCH = {"free": "cond-1-free", "index": "cond-2-index", "links": "cond-3-links", "full": "cond-4-full"}
TOOLS = "Read,Grep,Glob,Skill"
SKILL = "spec-retrieval-protocol"


def find_claude():
    found = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    if found:
        return found
    hits = sorted(Path.home().glob(".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude"))
    if not hits:
        sys.exit("không tìm thấy claude; đặt biến CLAUDE_BIN")
    return str(hits[-1])


def prepare(cond, skill_zip, work):
    data = subprocess.run(["git", "archive", BRANCH[cond]], cwd=ROOT, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        t.extractall(work, filter="data")
    # bản skill commit sẵn trên nhánh không được để đối tượng đo thấy; runner nạp bản riêng bên dưới
    shutil.rmtree(work / ".agents", ignore_errors=True)
    with zipfile.ZipFile(skill_zip) as z:
        text = z.read(f"conditions/{cond}/{SKILL}/SKILL.md")
    d = work / ".claude" / "skills" / SKILL
    d.mkdir(parents=True)
    (d / "SKILL.md").write_bytes(text)


def summarize(log, work):
    reads, calls, result, init = [], {}, {}, {}
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = {k: e.get(k) for k in ("model", "tools", "mcp_servers", "skills")}
        elif e.get("type") == "result":
            result = e
        elif e.get("type") == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    calls[c["name"]] = calls.get(c["name"], 0) + 1
                    if c["name"] == "Read":
                        p = c["input"].get("file_path", "")
                        p = os.path.relpath(p, work) if os.path.isabs(p) else p
                        if p not in reads:
                            reads.append(p)
    text = result.get("result") or ""
    report = None
    if "{" in text:
        try:
            report = json.loads(text[text.index("{"):text.rindex("}") + 1])
        except (ValueError, json.JSONDecodeError):
            pass
    usage = result.get("usage") or {}
    keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    return {
        "init": init, "is_error": result.get("is_error"), "subtype": result.get("subtype"),
        "turns": result.get("num_turns"), "duration_ms": result.get("duration_ms"),
        "cost_usd": result.get("total_cost_usd"), "usage": {k: usage.get(k) for k in keys},
        "tool_calls": calls, "files_read": reads, "report": report,
        "json_only": text.strip().startswith("```json") and text.strip().endswith("```"),
        "raw_result": None if report else text[:2000],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-id", required=True)
    ap.add_argument("--task", required=True)
    ap.add_argument("--conditions", default=",".join(BRANCH))
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--max-budget-usd", default="1.5")
    ap.add_argument("--skill-zip", default=str(ROOT / "spec-retrieval-experiment-v2.zip"))
    a = ap.parse_args()
    claude = find_claude()
    out = ROOT / "eval" / "runs" / f"{a.task_id}-{time.strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    prompt = (f"This is an experiment run. Use the {SKILL} skill, Phase 1.\n"
              f"Specs root: specs/\nTask ID: {a.task_id}\nTask: {a.task}\n")
    (out / "prompt.txt").write_text(prompt, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    for cond in a.conditions.split(","):
        with tempfile.TemporaryDirectory(prefix="run-") as tmp:
            work = Path(tmp).resolve()
            prepare(cond, a.skill_zip, work)
            log = out / f"{cond}.jsonl"
            cmd = [claude, "-p", prompt, "--model", a.model, "--output-format", "stream-json", "--verbose",
                   "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
                   "--tools", TOOLS, "--allowedTools", TOOLS, "--max-budget-usd", a.max_budget_usd]
            with log.open("w", encoding="utf-8") as f:
                p = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=f,
                                   stderr=subprocess.PIPE, text=True, timeout=900)
            s = summarize(log, work)
            s.update(condition=cond, commit=subprocess.run(
                ["git", "rev-parse", "--short", BRANCH[cond]], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
                exit_code=p.returncode, stderr=p.stderr[-2000:])
            (out / f"{cond}.summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
            u = s["usage"]
            print(f"{cond}: exit {p.returncode}, {s['subtype']}, turns {s['turns']}, read {len(s['files_read'])}, "
                  f"calls {s['tool_calls']}, tokens {u}, ${s['cost_usd']}", flush=True)
            if p.returncode:
                print(p.stderr[-800:] or s["raw_result"])
                break
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
