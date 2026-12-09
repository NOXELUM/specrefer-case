# Notes for the experimenter (not part of the skills)

Do not put this file inside any repo copy or skill folder the agent can see.

## Layout
- `conditions/<free|index|links|full>/spec-retrieval-protocol/SKILL.md`: four copies of the same skill. Everything is identical except the **Navigation** section and the `found_via` values in the report format.
- `source/SKILL.template.md` + `build_variants.py`: edit the template or the navigation texts in the script, then run `python3 tools/retrieval-skill/build_variants.py` from the repository root to regenerate all four. Never edit the generated files by hand, or the conditions will drift apart.

## What each condition gets

| Condition | Repo copy contains | Skill variant |
|---|---|---|
| 1. Free exploration | specs only: no `SPEC_INDEX.md`, no `links:` front matter | `free` |
| 2. Index only | specs + `SPEC_INDEX.md`; `links:` removed | `index` |
| 3. Links only | specs with `links:`; no index file | `links` |
| 4. Full SpecRefer | specs + index + `links:` | `full` |

Install exactly one variant per run (same skill name in all of them, so the prompt is identical).
Do **not** add `AGENTS.md`/`CLAUDE.md` navigation text to any repo copy: the Navigation section is the only guidance, so a second source would double-count and confound length. Do not load `spec-linker` in measured runs.

## Things to know when interpreting results
1. **The retrieval rules are part of the treatment.** The links/full variants include the SpecRefer traversal rules (follow `depends_on` up to 2 hops, `related` only when `why` matches, never `required_by`). The index variant has no such rules beyond "read the index, pick by Role". So "links only" vs "free" measures links *plus their traversal rules*, as in the proposal's component 3. Say so in the report.
2. **Length differs by variant** (free ≈ 1,130 words, index ≈ 1,290, links ≈ 1,320, full ≈ 1,520). The difference is small next to repository content, but record it as a limitation, or pad the shorter variants with neutral text if you want to equalise.
3. **Hop limit vs body references.** In link conditions the 2-hop cap applies to following links only. A reference written in a file's body is handled by the general procedure, as in the free condition. If you want hop limits to cover body references too, change `LINK_RULES` rule 5.
4. **Fallback.** In index/links/full the agent may fall back to search when the structure does not lead to something it needs, and must say so in `notes`. Count these cases per condition: they show where the structure was insufficient.

## Prompt templates
Retrieval run (fresh session per run):
```
This is an experiment run. Use the spec-retrieval-protocol skill, Phase 1.
Specs root: specs/
Task ID: T03
Task: <task text, naming one file only>
```
Answer run (separate session, cost recorded separately):
```
This is an experiment run. Use the spec-retrieval-protocol skill, Phase 2.
Task ID: T03
Provided files: <paths of the files to answer from>
Questions:
Q1: …
Q2: …
```

## Decisions still open (assumptions in the skill)
1. **Answer-phase input**: the agent's own `required_artifacts` (realistic, end-to-end) or the reference set (isolates answering). Pick one before the pilot and keep it fixed.
2. **Safety cap of 50 tool calls** and the **3-search rule** are guesses. Check in the pilot how often they trigger.

## Scoring
- Recall / coverage: from the **activity log** (files actually read). Use the JSON only for `required_artifacts` and `stop_reason`.
- Every path in `required_artifacts` must appear in the log; flag mismatches as self-report errors.
- Opened but not required = log files minus the reference set.
- Answer correctness: compare to the key; report `NOT_FOUND` separately from wrong answers.

## Pilot checks
- Text outside the JSON block (parse failures).
- Any write/edit/code in a run (should be zero).
- `found_via` values used per condition: does the index variant ever report `search` for things the index should have found?
- Stopping behaviour: if early/late stopping looks the same across all conditions, the stopping rule rather than the repo structure is driving results.
