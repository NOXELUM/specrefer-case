# Traversal rules for agents using SpecRefer

Two roles use the same index and links in different directions. Traversal is **bounded** on purpose: every extra file read costs context and can add noise.

## Consumer agent (implementing or answering a task)

Goal: gather the specs needed to do the task correctly, including ones the task does not name.

1. **Discover.** Read `SPEC_INDEX.md`. Pick the entry specs: files named in the task plus any whose Role clearly matches it.
2. **Open** each entry spec fully.
3. **Follow `depends_on` links** from every opened spec, using `why` to confirm relevance. Open those targets. Repeat from the newly opened specs, up to **2 hops** from an entry spec.
4. **`related` links**: read the `why`; open only if it bears on the current task. Do not expand `related` from files you reached via `related`.
5. **Do not follow `required_by`** when implementing. Those files depend on this spec; they are not needed to build it.
6. Stop when no unopened `depends_on` target remains within 2 hops. If the task still seems under-specified, fall back to grep/search, and say that the links did not cover it.
7. Keep a short list of what you opened and why; it is useful for review.

## Maintainer agent (a spec changed)

Goal: list documents that **should be considered for review or update**. This is candidate identification, not automatic editing.

1. Identify the changed spec(s) and what changed (behaviour, rule, field, endpoint, ID).
2. **Follow `required_by`** from the changed spec: these directly depend on it. All are candidates. Continue through `required_by` of those candidates up to **2 hops**. Business rules, entities and APIs often have many `required_by`, so the candidate list can be long; that is expected. Keep it usable by grouping by hop, using each `why` to say what to check, and marking low-confidence candidates, rather than trimming real ones.
3. **`related`** neighbours of the changed spec: one hop only; include a candidate only if the change touches what the `why` describes.
4. **`depends_on` targets** of the changed spec are usually *not* affected by the change. Include one only if the change contradicts it (then the conflict itself needs resolving).
5. Output candidates grouped by hop, each with the link type and `why` that brought it in, and a one-line note on what to check. Mark low-confidence candidates.
6. Do not modify candidate documents unless the user asks.

## Suggested snippet for `AGENTS.md` / `CLAUDE.md`

```markdown
## Specifications
- Index of all specs: SPEC_INDEX.md. Links live in each spec's front matter (`links:`).
- Implementing/answering: open the relevant specs, then follow `depends_on` up to 2 hops
  and `related` only when the `why` matches the task. Do not follow `required_by`.
- After editing a spec: use the spec-linker skill to update its links and the index,
  then list `required_by`/`related` neighbours that need review.
```
