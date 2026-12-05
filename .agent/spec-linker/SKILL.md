---
name: spec-linker
description: Create, update and audit typed traceability links between specification files (use cases, business rules, entities, API contracts, plans, tests) in a Markdown spec repository, and keep the flat metadata index in sync (the SpecRefer method). Use this skill whenever the user asks to link specs, add or fix references between documents, build or update the spec index, find which specs depend on or are affected by a changed spec, or check link consistency in a spec-driven development repo — in English or Vietnamese ("đánh link", "liên kết các file spec", "thêm dependency giữa tài liệu", "cập nhật index", "spec này ảnh hưởng file nào"). Use it even if the user does not say "traceability" or "SpecRefer".
---

# Spec Linker (SpecRefer)

Maintain explicit, typed, **bounded** links between specification files so coding agents can (a) find the specs a task really needs, including ones the task never names, and (b) find which specs must be reviewed after one spec changes.

Two artifacts make up the method:

1. **Flat metadata index** — one file listing every spec: path, existing ID, type, one-line role. Used for discovery.
2. **Typed links in each spec's YAML front matter** — `depends_on`, `required_by`, `related`. Used for traversal.

You (the AI agent) author and maintain the links under the rules below. A **human reviews** them. Never present links as final; present them as proposals with a review summary.

## Files and formats

### Index: `SPEC_INDEX.md` (at the specs root, or the path the user gives)

```markdown
| Path | ID | Type | Role |
|------|----|------|------|
| specs/usecases/UC-012-checkout.md | UC-012 | use-case | Customer checkout flow from cart to payment confirmation |
| specs/rules/BR-003-discount-cap.md | BR-003 | business-rule | Caps total discount per order at 30% |
```

- One row per spec file. Path is repo-relative and uses `/`.
- Keep the project's **existing IDs**. If a file has none, write `-` and refer to it by path. Do not invent a new ID scheme.
- **Role** = one line (≤ 20 words) saying what the file is *for*, not a summary of its contents. Write it so an agent can decide "open or skip" from it alone.
- Write Role in the language the spec files use.

### Links: front matter of each spec

```yaml
---
id: UC-012
links:
  depends_on:
    - ref: BR-003
      why: discount cap applies at checkout total
    - ref: API-007
      why: payment endpoint contract used by step 5
  required_by:
    - ref: TC-020
      why: acceptance test for the checkout flow
  related:
    - ref: ENT-002
      why: Order entity fields shown on the confirmation screen
---
```

- `ref` is the target's ID, or its repo-relative path if it has no ID.
- `why` is mandatory, ≤ 12 words. It forces a real justification and lets later agents judge whether to follow the link.
- If a spec already has front matter, merge into it; never delete unrelated keys.
- Omit empty link types rather than writing empty lists.

## Link types — decide with these tests

| Type | Meaning | Test |
|------|---------|------|
| `depends_on` | A needs B to be understood or implemented **correctly** | "If an agent implements A without reading B, could it get A wrong?" Yes → `depends_on` |
| `required_by` | **Exact reverse** of `depends_on`: B lists A because A depends on B | Never authored independently; always mirrors a `depends_on` elsewhere |
| `related` | Helpful context, but A is still correct without B; symmetric | "Would B help a reader but not change what A must do?" Yes → `related` |

Prefer the stronger type only when the test is clearly met. When unsure between `depends_on` and `related`, choose `related`; an over-strong link drags irrelevant files into context and into change-review lists.

## Precision rules (links are costly: they add context and review work)

- **No cap on `depends_on` or `required_by`.** Fan-out and fan-in follow the repo's structure: use cases typically have many `depends_on` (business rules, entities, APIs), while business rules, entities and APIs typically have many `required_by`. Quantity is never a reason to drop a real link. Quality is the control: every `depends_on` must pass the test above and carry a specific `why`.
- `related` is the only type with a soft cap (default ≤ 3 per file), because it is judgement-based and is where noise accumulates. Exceed it only with a clear reason.
- Link **directly**: if A→B and B→C, do not add A→C unless A depends on C independently. Traversal follows chains; duplicating transitive links inflates context.
- No self-links, no duplicate targets, no link to files outside the index.
- Link only what the specs actually say or imply. Evidence = an explicit mention, a shared rule/entity/endpoint name, or a clear behavioural coupling. Do not link on topic similarity alone.
- Do not edit the body text of any spec. This skill only touches front matter and the index.

## Modes

Pick the mode from the request. If unclear, ask one short question.

### Mode A — Bootstrap (no links yet, or new repo)

1. List all spec files. Build or refresh `SPEC_INDEX.md` (see Index rules above). Ask the user only if the set of "spec files" is ambiguous (e.g. whether `docs/` or `tests/` count).
2. Read files in layers, top-down: requirements/use cases → business rules/entities → API contracts → plans/tests. For each file, read it fully before assigning links.
3. For each file, propose `depends_on` and `related` by the tests above. Cite evidence mentally; write only the `why`.
4. Generate every `required_by` mechanically from the `depends_on` set. Do not judge them separately.
5. Make `related` symmetric: if A lists B, B lists A.
6. Run the validator (below), fix all errors.
7. Write the review summary and change log (below).

### Mode B — Update after a spec changed

1. Identify the changed file(s) (user says so, or use `git diff --name-only`).
2. Re-read each changed file. Decide whether its relationships changed: new/removed references to rules, entities, endpoints, use cases; renamed IDs; new or deleted file.
3. Update only that file's links, plus the **mirror entries** in the files on the other end (`required_by`, symmetric `related`). Update the index row if the role changed or the file was added/removed/renamed.
4. If an ID or path changed, grep all front matter for the old reference and fix every occurrence.
5. Run the validator, then log the changes.
6. Separately, report which neighbours (via `required_by` and `related`) should be reviewed for content changes — as a list for the human; do **not** edit their bodies. See `references/traversal-rules.md`.

### Mode C — Audit

1. Run the validator.
2. Spot-check up to ~10 links: re-read both ends and confirm the type and `why` hold. Prioritise links with vague `why`, files over the `related` cap, and files with no links at all (orphans). Use the fan-out/fan-in stats the validator prints to find unusual files, not to cut links.
3. Report findings; fix only if the user asked for fixes.

## Validator

```bash
pip install pyyaml --break-system-packages   # if missing
python scripts/validate_links.py --index SPEC_INDEX.md [--root .] [--max-related 3]
```

It checks: unresolved refs, missing mirror (`depends_on` without `required_by` and vice versa), asymmetric `related`, self/duplicate links, missing `why`, `related` cap, index↔disk mismatch, specs missing from the index, `depends_on` cycles, and orphans. Exit code 1 means errors. **Do not report the work as done while errors remain.** Warnings go to the reviewer.

## Review summary (always produce at the end)

Give the human a short, scannable summary:

- Counts: files indexed, links added / removed / changed, by type.
- **Needs attention** (max ~10): links you are least sure of, each with `A → B (type)` and one line of doubt.
- Files over the `related` cap, orphans, cycles.
- What you did **not** do (e.g. skipped files, unresolved ambiguity).

## Change log (for measuring maintenance effort)

Append to `LINK_CHANGELOG.md` (create if missing), one block per run:

```markdown
## 2026-11-12 — Mode B — triggered by change to BR-003
- + UC-012 depends_on BR-003 (why: discount cap applies at checkout total)
- ~ API-007 related→depends_on UC-012
- - TC-018 required_by UC-009 (target no longer references it)
- Human revisions: (filled in after review: kept / edited / rejected, per link)
```

When the user later corrects links, record those corrections under `Human revisions`; this is the data for how often AI-generated links need human fixes.

## Reading the links later (for consumer and maintainer agents)

See `references/traversal-rules.md` for the rules agents follow when *using* the index and links (task-time retrieval and change-time review). Read it when the user asks how to use the links, or wants those rules added to `AGENTS.md`/`CLAUDE.md`.
