#!/usr/bin/env python3
"""Build the four condition-specific copies of spec-retrieval-protocol from source/SKILL.template.md."""
from pathlib import Path

FREE = """## Navigation

No guidance on how this repository is organised is provided. Explore it yourself: list directories to see the layout, search for identifiers and key terms from the task and from the files you read, and read files in full before relying on them. If a search finds nothing, retry with different terms (names, synonyms, ID patterns). Do not assume a file's name reflects its content."""

INDEX_ONLY = """## Navigation

The repository has a flat index of its specifications at `SPEC_INDEX.md` in the repository root (a different path may be given in the prompt). It is a table with the columns Path, IDs and Role: one row per spec file, with a one-line description of what the file is for. Paths in the index are relative to the repository root. The IDs column lists the identifiers found in the file, possibly several (such as endpoint codes), or `-` if it has none.

1. Read the whole index first.
2. Choose candidate files from the IDs and Role columns: the files named in the task, plus any whose Role suggests they bear on the task.
3. To resolve a reference to an ID, look it up in the index to get its path. If an ID is not in the IDs column, look for it in the file names in the Path column.
4. The Role is only a hint for deciding what to open. It is not the specification: open and read a file in full before listing it as required.
5. The index may be incomplete or imprecise. If it does not lead you to something the task needs, fall back to searching the repository and say so in `notes`."""

LINK_RULES = """- `depends_on`: specs the current file needs in order to be implemented correctly.
- `required_by`: specs that depend on the current file (the reverse direction).
- `related`: contextual specs; helpful but not essential.

Each entry has a `ref` (the target's ID, or its path if it has no ID) and a short `why`.

Rules for using links:
1. Read each opened file in full, including its front matter.
2. Follow `depends_on` links from the files named in the task, and from files you reach that way, up to 2 hops from a named file. Use `why` to confirm a target is relevant before opening it.
3. Follow a `related` link only if its `why` bears on this task. Do not expand `related` links from a file you reached through `related`.
4. Do not follow `required_by` links.
5. The hop limit applies only to following links. References written in a file's body text are handled by the general procedure below.
6. Links are a guide, not a guarantee. If they do not lead you to something the task needs, fall back to searching the repository and say so in `notes`."""

LINKS_ONLY = f"""## Navigation

There is no index. Each specification file may begin with YAML front matter containing typed links to other specs, under a `links:` key with up to three lists: `depends_on`, `required_by` and `related`.

{LINK_RULES}

To find a file from a `ref` that is an ID, search the repository for that ID (for example in the `id:` field of front matter)."""

FULL = f"""## Navigation

The repository has a flat index of its specifications at `SPEC_INDEX.md` in the repository root (a different path may be given in the prompt). It is a table with the columns Path, IDs and Role: one row per spec file, with a one-line description of what the file is for. Paths in the index are relative to the repository root. The IDs column lists the identifiers found in the file, possibly several (such as endpoint codes), or `-` if it has none. In addition, each specification file may begin with YAML front matter containing typed links to other specs, under a `links:` key with up to three lists: `depends_on`, `required_by` and `related`.

Using the index:
1. Read the whole index first.
2. Choose starting files from the IDs and Role columns: the files named in the task, plus any whose Role suggests they bear on the task.
3. To find a file from a `ref` or an ID, look it up in the index to get its path. If an ID is not in the IDs column, look for it in the file names in the Path column.
4. The Role is only a hint for deciding what to open. It is not the specification: open and read a file in full before listing it as required.

Using the links:
{LINK_RULES}

The index may be incomplete or imprecise. If neither the index nor the links lead you to something the task needs, fall back to searching the repository and say so in `notes`."""

FOUND = {
    "free":  "named_in_task | reference_in:<path> | search",
    "index": "named_in_task | reference_in:<path> | index | search",
    "links": "named_in_task | reference_in:<path> | link:<from-path> | search",
    "full":  "named_in_task | reference_in:<path> | index | link:<from-path> | search",
}
NAV = {"free": FREE, "index": INDEX_ONLY, "links": LINKS_ONLY, "full": FULL}

root = Path(__file__).resolve().parent
tpl = (root / "source" / "SKILL.template.md").read_text(encoding="utf-8")
for cond in NAV:
    out = tpl.replace("{{NAV}}", NAV[cond]).replace("{{FOUND_VIA}}", FOUND[cond])
    d = root / "conditions" / cond / "spec-retrieval-protocol"
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(out, encoding="utf-8")
    print(cond, len(out.split()), "words")
