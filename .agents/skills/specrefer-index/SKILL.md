---
name: specrefer-index
description: Build and maintain SPEC_INDEX.md, the flat metadata index of a specification repository (specbase) used in spec-driven development. Use when asked to create, refresh, sync, verify, or review a spec index, or when spec files change and the index must follow. Covers paths, existing IDs, and roles only; typed traceability links are out of scope.
---

# SpecRefer index: build and maintain

The index is one flat file at the specbase root, `SPEC_INDEX.md`. It lets a coding agent find which file to open without searching the whole repository. Each file has three fields: **path**, **existing identifiers**, and **role**.

## Hard rules

1. One row per specification file. No grouping, nesting, or per-section rows.
2. Never invent IDs. Copy them exactly as written in the file (`UC-27`, `BR60a`, `H08`). If a file has no ID, use `-`. Never create or rename IDs.
3. Write a role, not a content summary. State the kind of artifact and when to open it, in one present-tense sentence of about 25 words or fewer.
4. Do not add links, dependencies, or related-file information. Those belong in spec files.
5. Never edit spec files while working on the index. Only `SPEC_INDEX.md` changes in the specbase.
6. If a role is uncertain, write a best-effort role and append `[review]` to that row.
7. Exclude the index itself and non-specification files such as build output, images, tool config, and repository `README`s.

## File format

```markdown
# Spec Index
<!-- specrefer-index v1 | indexed_commit: <git sha or "none"> | files: <N> -->

| Path | IDs | Role |
|---|---|---|
| api/H08.md | H08 | API contract: POST borrow request; request/response and error codes. |
| business-rules/BR-60.md | BR60a, BR60b, BR60c | Business rules on fines and lateness. Open when any flow computes or waives a fine. |
| use-cases/UC-27-borrow-book.md | UC-27 | Use case: reader borrows a book; main/alt flows, preconditions, actor. Open when implementing or testing borrowing. |
```

- Sort rows by path, ascending. Use paths relative to the specbase root, with forward slashes and no leading `./`.
- List IDs separated by commas. For up to 30 IDs in one file, list all of them. Above 30, use a range and count such as `H01H180 (180)`; the checker does not validate the range.
- A file with many items, including a rules file or RACI/CRUD matrix, still gets one row. Mention the kind of items in its role.
- Replace `|` inside a cell with `/`.

## Choose a mode

### A. Build an initial index

1. Define the specbase scope. Run `git rev-parse HEAD` if available and list candidate specification files with `git ls-files`, filtered by the spec extension, usually `.md`. Also inspect untracked files and the directory layout. Directory names often identify artifact types. If the layout is ambiguous, choose a reasonable scope and report the decision.
2. Detect the ID scheme by opening up to 35 files per artifact type, or all files when fewer exist. Find where IDs occur (filename, title, heading, front matter, or table column) and record the pattern per type in working notes, not in the index.
3. For each file, read at least its title or heading, first section, and ID-bearing lines. For very large files, read headings and a sample. Extract IDs from the file itself, rather than memory, and determine what makes this file the right one to open.
4. Write a distinct role using `<Artifact type>: <what it specifies>. Open when <trigger>.` The trigger is optional when the type and purpose are obvious.
5. Create `SPEC_INDEX.md` in the format above. Set `indexed_commit` to the current HEAD or `none` without Git; set `files` to the row count.
6. Run the bundled checker: `python <skill-directory>/scripts/check_index.py <specbase-root>`. Fix every reported problem and rerun until clean. Pass `--exclude <glob>` for non-spec Markdown files inside the specbase, including `README.md` when present.
7. Report the row count, `[review]` rows, scope decisions, and exclusions briefly.

For hundreds of files, work by artifact type and save each batch before continuing.

### B. Maintain an existing index

Never rebuild from scratch when an index exists.

1. Read `indexed_commit` from the header. With Git, use `git diff --name-status <indexed_commit>..HEAD -- <spec dirs>`, then inspect working-tree and untracked changes too. If the SHA is unavailable, run the bundled checker and use its `MISSING` and `STALE` results; spot-check modified files by timestamp.
2. Apply each change:

| Change | Action |
|---|---|
| File added | Add a row using build steps 3–4. |
| File deleted | Remove its row. |
| File renamed or moved | Update the path; keep IDs and role unless the content changed too. |
| Content edited | Re-extract IDs. Rewrite the role only if the file's purpose changed. |
| File split | Replace the old row with one row per new file; assign IDs to the files now containing them. |
| Files merged | Keep one row for the result, with its actual IDs, and rewrite the role. |

3. Keep still-true roles unchanged to avoid noisy diffs.
4. Update `indexed_commit` and `files`, then sort rows by path.
5. Run the bundled checker until clean.
6. Report rows added, removed, path-changed, and role-changed (old → new, one line each), plus `[review]` rows. Let the user see this change log before calling the index final.

### C. Verify only

Run `python <skill-directory>/scripts/check_index.py <specbase-root>` and summarize the problems. Use `--ext` for another spec extension and `--exclude` for non-spec files. Do not edit anything unless asked. For a role audit, sample about 10 rows, open those files, and judge whether the role helps an agent choose correctly.

## Quality checklist

- Every spec file has exactly one row; no row points to a missing file.
- Every listed ID appears verbatim in its file; no ID is claimed by two files.
- Roles are distinct, about 25 words or fewer, and contain no link or dependency information.
- Uncertain roles are tagged `[review]`.
- Header commit and row count are current for the indexing run.
