#!/usr/bin/env python3
"""Regex-only anonymizer for specs/ (no AI/LLM rewriting).

Replaces:
  email                    -> <EMAIL_n>     (placeholder domains such as example.com are kept and listed)
  phone number             -> <PHONE_n>
  password literal in JSON -> <PASSWORD>
  JWT / token literal      -> <TOKEN>
  file:///... path         -> <LOCAL_PATH>
  member in Creator/Assignee fields -> <MEMBER_n> (team labels "Đội ngũ ..." are kept and listed)

Numbering is consistent across files (same value -> same n), assigned in sorted file order.
The value->n mapping is never written to disk.

Usage:
  python3 tools/anonymize.py [--root specs]            # dry-run, prints report
  python3 tools/anonymize.py [--root specs] --apply    # rewrite files in place
"""
import argparse
import os
import re
import sys
from collections import defaultdict

PLACEHOLDER_DOMAIN = re.compile(
    r"(^|\.)(example\.(com|org|net)|test\.com|test|example|invalid|localhost)$", re.I
)

RE_LOCAL_PATH = re.compile(r"file:///[^\s)\]>\"'`]+")
RE_JWT = re.compile(r"eyJ[A-Za-z0-9_\-]+(?:\.[A-Za-z0-9_\-]*)*(?:\.\.\.)?")
RE_TOKEN_KV = re.compile(
    r"(\"(?:[A-Za-z]*[Tt]oken|apiKey|api_key|[A-Za-z]*[Ss]ecret)\"\s*:\s*\")([^\"<]{16,})(\")"
)
RE_PASSWORD_KV = re.compile(r"(\"[A-Za-z_]*[Pp]assword\"\s*:\s*\")([^\"<]+)(\")")
RE_NAME_LIKE_LOCAL = re.compile(r"^[A-Za-z]+[._][A-Za-z]+$")
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
RE_PHONE = re.compile(
    r"(?<![\w.+])(?:"
    r"\+\d{1,3}(?:[ -]\(?\d{1,4}\)?){2,5}"  # +33 1 23 45 67 89 / +44-123-456
    r"|\+\d{9,14}"                          # +84912345678
    r"|0[35789]\d{8}"                       # 0912345678 (VN mobile)
    r")(?![\w])"
)
RE_CREATOR = re.compile(r"^(\s*-\s*\*\*Creator\*\*:\s*)(\S.*?)\s*$")
RE_ASSIGNEE_HDR = re.compile(r"^\s*-\s*\*\*Assignee\*\*:\s*$")
# any indented "- <Role>: value" sub-item inside an Assignee block (e.g. Backend, QA, Backend/Frontend)
RE_ASSIGNEE_ROLE = re.compile(r"^(\s+-\s*[^:*`\n]{1,40}:\s*)(\S.*?)\s*$")

CATS = ["EMAIL", "PHONE", "PASSWORD", "TOKEN", "LOCAL_PATH", "MEMBER", "MEMBER_OUTSIDE"]


class Numberer:
    def __init__(self, tag):
        self.tag, self.map = tag, {}

    def __call__(self, value):
        if value not in self.map:
            self.map[value] = len(self.map) + 1
        return f"<{self.tag}_{self.map[value]}>"


def process(text, path, nums, hits, kept):
    out = []
    in_assignee = False
    for lineno, line in enumerate(text.split("\n"), 1):
        cr = line.endswith("\r")
        if cr:
            line = line[:-1]

        def hit(cat, n=1):
            hits[cat][(path, lineno)] += n

        # LOCAL_PATH
        line, n = RE_LOCAL_PATH.subn("<LOCAL_PATH>", line)
        if n: hit("LOCAL_PATH", n)
        # TOKEN
        line, n = RE_JWT.subn("<TOKEN>", line)
        if n: hit("TOKEN", n)
        line, n = RE_TOKEN_KV.subn(lambda m: m.group(1) + "<TOKEN>" + m.group(3), line)
        if n: hit("TOKEN", n)
        # PASSWORD
        line, n = RE_PASSWORD_KV.subn(lambda m: m.group(1) + "<PASSWORD>" + m.group(3), line)
        if n: hit("PASSWORD", n)

        # EMAIL
        def email_sub(m):
            v = m.group(0)
            local, domain = v.split("@", 1)
            # placeholder domain is kept only when the local part does not look like a person (first.last)
            if PLACEHOLDER_DOMAIN.search(domain) and not RE_NAME_LIKE_LOCAL.match(local):
                kept["EMAIL"].append((path, lineno, v))
                return v
            hit("EMAIL")
            return nums["EMAIL"](v.lower())
        line = RE_EMAIL.sub(email_sub, line)

        # PHONE
        def phone_sub(m):
            hit("PHONE")
            return nums["PHONE"](re.sub(r"\D", "", m.group(0)))
        line = RE_PHONE.sub(phone_sub, line)

        # MEMBER (Creator / Assignee fields only)
        m = RE_CREATOR.match(line)
        if m and m.group(2).startswith("<MEMBER_"):
            in_assignee = False  # already anonymized
        elif m:
            line = m.group(1) + nums["MEMBER"](m.group(2)); hit("MEMBER")
            in_assignee = False
        elif RE_ASSIGNEE_HDR.match(line):
            in_assignee = True
        elif in_assignee:
            r = RE_ASSIGNEE_ROLE.match(line)
            if r:
                value = r.group(2)
                if value.startswith("<MEMBER_"):
                    pass  # already anonymized
                elif value.startswith("Đội ngũ"):
                    kept["TEAM"].append((path, lineno, value))
                else:
                    name, sep, rest = value.partition(" (")
                    line = r.group(1) + nums["MEMBER"](name.strip()) + (sep + rest if sep else "")
                    hit("MEMBER")
                    if sep:
                        kept["MEMBER_NOTE"].append((path, lineno, "(" + rest))
            elif not re.match(r"^\s+-\s*\w+:\s*$", line):
                in_assignee = False
        out.append(line + ("\r" if cr else ""))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="specs")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    nums = {c: Numberer(c) for c in ("EMAIL", "PHONE", "MEMBER")}
    hits = {c: defaultdict(int) for c in CATS}
    kept = defaultdict(list)
    changed = []

    files = sorted(
        os.path.join(r, f) for r, _, fs in os.walk(args.root) for f in fs if f != ".gitkeep"
    )
    results = {}
    for path in files:
        with open(path, "rb") as fh:
            raw = fh.read()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            print(f"SKIP (not utf-8): {path}", file=sys.stderr)
            continue
        results[path] = (text, process(text, path, nums, hits, kept))

    # Pass 2: member names collected from Creator/Assignee fields, replaced wherever else they occur.
    member_pats = [
        (re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)"), f"<MEMBER_{n}>")
        for name, n in sorted(nums["MEMBER"].map.items(), key=lambda kv: -len(kv[0]))
        if len(name) >= 3
    ]
    for path, (text, new) in results.items():
        lines = new.split("\n")
        for i, l in enumerate(lines):
            for pat, tag in member_pats:
                l, n = pat.subn(tag, l)
                if n:
                    hits["MEMBER_OUTSIDE"][(path, i + 1)] += n
            lines[i] = l
        new = "\n".join(lines)
        results[path] = (text, new)
        if new != text:
            changed.append(path)
            if args.apply:
                with open(path, "wb") as fh:
                    fh.write(new.encode("utf-8"))

    mode = "APPLY" if args.apply else "DRY-RUN"
    print(f"# anonymize report ({mode})\n")
    print(f"Files scanned: {len(files)}, files changed: {len(changed)}\n")
    for c in CATS:
        per_file = defaultdict(lambda: [[], 0])
        for (p, ln), n in hits[c].items():
            per_file[p][0].append(ln); per_file[p][1] += n
        total = sum(v[1] for v in per_file.values())
        distinct = f", distinct values: {len(nums[c].map)}" if c in nums else ""
        print(f"## {c}: {total} replacements{distinct}\n")
        if per_file:
            print("| File | Lines | Count |\n|---|---|---|")
            for p in sorted(per_file):
                lns, n = per_file[p]
                print(f"| {p} | {', '.join(map(str, sorted(lns)))} | {n} |")
            print()
    print("## Kept placeholder emails (review)\n")
    for p, ln, v in kept["EMAIL"]:
        print(f"- {p}:{ln} `{v}`")
    print("\n## Kept team labels in Assignee (review)\n")
    agg = defaultdict(list)
    for p, ln, v in kept["TEAM"]:
        agg[v].append(f"{p}:{ln}")
    for v, locs in agg.items():
        print(f"- `{v}`: {len(locs)} lines")
    print("\n## Parenthetical notes kept after <MEMBER_n> (review)\n")
    for p, ln, _ in kept["MEMBER_NOTE"]:
        print(f"- {p}:{ln}")
    print("\n## Member names still present after anonymization (should be none)\n")
    left = [
        f"{p}:{i}"
        for p, (_, t) in results.items()
        for i, l in enumerate(t.split("\n"), 1)
        for pat, _ in member_pats
        if pat.search(l)
    ]
    print("- none" if not left else "- " + ", ".join(left))


if __name__ == "__main__":
    main()
