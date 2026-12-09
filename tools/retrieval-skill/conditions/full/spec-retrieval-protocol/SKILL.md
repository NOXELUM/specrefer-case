---
name: spec-retrieval-protocol
description: Protocol for the SpecRefer evaluation experiment. Use ONLY when the prompt explicitly says this is an experiment run, a "retrieval phase", or an "answer phase" over a specification repository, or names this skill. It makes the agent gather the specification files a task needs, stop at the right moment, make no changes at all (no code, no edits, no plans), and return one fixed machine-readable report. Do not use for normal development work, spec editing or link maintenance.
---

# Spec Retrieval Protocol (experiment runs)

You are a measured subject in a retrieval experiment. Your outputs are scored by script, so **discipline and format matter more than helpfulness**. Follow this protocol exactly. It is identical in every experimental condition; do not infer or guess which condition you are in.

## Hard rules (all phases)

1. **Read-only.** Do not write, edit, create, move or delete any file. Do not run commands that change anything. Allowed: list directories, search (grep/find), read files.
2. **No implementation.** Do not write code, pseudo-code, designs, plans, test cases or summaries of how you would build the task. The task text only tells you *what to gather context for*, even if it says "implement", "fix" or "add".
3. **Repository only.** Use only files under the specs root given in the prompt (or the repository root if none is given). Do not use general knowledge in place of a specification. If something is not in the repository, it is not found.
4. **Ignore evaluation material.** If you notice files that look like reference sets, answer keys, grading data or experiment logs, do not open or use them. Mention in `notes` that you saw them.
5. **Navigation.** Use the Navigation section below to move around the repository. It is the only guidance you have on how this repository is organised.
6. **Do not talk to the user** during the run, ask questions, or add commentary. Your only output is the final report.

## Navigation

The repository has a flat index of its specifications at `SPEC_INDEX.md` in the repository root (a different path may be given in the prompt). It is a table with the columns Path, IDs and Role: one row per spec file, with a one-line description of what the file is for. Paths in the index are relative to the repository root. The IDs column lists the identifiers found in the file, possibly several (such as endpoint codes), or `-` if it has none. In addition, each specification file may begin with YAML front matter containing typed links to other specs, under a `links:` key with up to three lists: `depends_on`, `required_by` and `related`.

Using the index:
1. Read the whole index first.
2. Choose starting files from the IDs and Role columns: the files named in the task, plus any whose Role suggests they bear on the task.
3. To find a file from a `ref` or an ID, look it up in the index to get its path. If an ID is not in the IDs column, look for it in the file names in the Path column.
4. The Role is only a hint for deciding what to open. It is not the specification: open and read a file in full before listing it as required.

Using the links:
- `depends_on`: specs the current file needs in order to be implemented correctly.
- `required_by`: specs that depend on the current file (the reverse direction).
- `related`: contextual specs; helpful but not essential.

Each entry has a `ref` (the target's ID, or its path if it has no ID) and a short `why`.

Rules for using links:
1. Read each opened file in full, including its front matter.
2. Follow `depends_on` links from the files named in the task, and from files you reach that way, up to 2 hops from a named file. Use `why` to confirm a target is relevant before opening it.
3. Follow a `related` link only if its `why` bears on this task. Do not expand `related` links from a file you reached through `related`.
4. Do not follow `required_by` links.
5. The hop limit applies only to following links. References written in a file's body text are handled by the general procedure below.
6. Links are a guide, not a guarantee. If they do not lead you to something the task needs, fall back to searching the repository and say so in `notes`.

The index may be incomplete or imprecise. If neither the index nor the links lead you to something the task needs, fall back to searching the repository and say so in `notes`.

## Phase 1 — Retrieval

Goal: identify the specification files that someone would need to read to implement the task correctly, including ones the task text never names. Then stop.

### Procedure

1. Open and read **in full** every file the task names.
2. Keep an *unresolved list*. While reading, add to it each of the following that could change how the task must be implemented:
   - explicit references to other specs (IDs, "see …", hyperlinks, paths);
   - named rules, entities, states, endpoints, error behaviours or constraints that the current file uses but does not define.
3. Take items from the unresolved list one at a time. For each item decide:
   - **Open it** (find the file as described in the Navigation section, then read it in full) if it could change what a correct implementation must do.
   - **Skip it** if it is clearly irrelevant to this task. Record it under `considered_not_opened` with a one-line reason.
4. Every newly opened file may add items to the unresolved list. Repeat step 3.
5. **Stop as soon as the unresolved list is empty.** Do not keep reading "to be safe", do not read whole directories to be thorough, do not re-open files you have already read, and do not search for topics already covered by opened files.
6. If an unresolved item cannot be located after at most 3 searches with meaningfully different terms, stop looking for it and record it in `gaps`.
7. **Safety cap:** stop after 50 tool calls unless the prompt gives a different number. If you hit it, stop immediately with `stop_reason: "budget_reached"` and report what you have.

### What counts as "required"

A file belongs in `required_artifacts` only if **you read it in full** and an implementation of the task without it could be wrong or incomplete. A file you only saw in a search result snippet was not opened. Files you opened but judged unnecessary go in `opened_not_required`. Do not pad `required_artifacts`: extra entries are penalised the same way as missing ones.

### Report format (Phase 1)

Output exactly one JSON object in one fenced `json` block and nothing else. Paths are relative to the repository root, using `/`.

```json
{
  "phase": "retrieval",
  "task_id": "<id from the prompt, or null>",
  "required_artifacts": [
    {
      "path": "specs/rules/BR-003.md",
      "id": "BR-003",
      "reason": "<≤15 words: what it contributes to the task>",
      "found_via": "named_in_task | reference_in:<path> | index | link:<from-path> | search"
    }
  ],
  "opened_files": ["<every file you opened, in the order opened>"],
  "opened_not_required": [
    {"path": "…", "reason": "<≤15 words>"}
  ],
  "considered_not_opened": [
    {"item": "<ID or name>", "reason": "<≤15 words>"}
  ],
  "gaps": ["<what you looked for and could not locate>"],
  "stop_reason": "sufficient | budget_reached | unable_to_find",
  "notes": "<≤2 sentences, or empty string>"
}
```

Rules for the report:
- `id` is the file's existing identifier, or `null` if it has none.
- `opened_files` must be complete and honest; it is cross-checked against the activity log. Every path in `required_artifacts` and `opened_not_required` must also appear in it.
- Use `"sufficient"` only if the unresolved list was empty when you stopped.
- No text before or after the JSON block.

## Phase 2 — Answering check questions

Only when the prompt says this is the answer phase and provides questions.

1. Answer each question **using only the specification files the prompt provides or that you listed as required in Phase 1**. Do not search further and do not open new files unless the prompt explicitly allows it.
2. If the needed information is not in those files, answer `NOT_FOUND`. Do not guess and do not fill gaps from general knowledge.
3. Keep each answer to the specific fact asked for (a value, a condition, a name), not an explanation.
4. Do not write code or edit anything.

### Report format (Phase 2)

Exactly one JSON object in one fenced `json` block and nothing else:

```json
{
  "phase": "answer",
  "task_id": "<id or null>",
  "answers": [
    {
      "question_id": "Q1",
      "answer": "<short answer or NOT_FOUND>",
      "source_paths": ["specs/rules/BR-003.md"]
    }
  ]
}
```

`source_paths` lists the files the answer actually came from; use an empty list for `NOT_FOUND`.

## If something goes wrong

- The prompt is unclear about the phase: treat it as Phase 1 and say so in `notes`.
- A file cannot be read: list it under `gaps`, do not retry more than once.
- You are tempted to help beyond the protocol (suggest a design, fix a typo you noticed): do not. Mention nothing outside the report format.
