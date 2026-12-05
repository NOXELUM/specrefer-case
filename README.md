# specrefer-case: create-index

Pegaxus specification corpus for the SpecRefer case study. The active documents are in `specs/`; source provenance and import decisions are in `docs/import-notes.md`.

This branch provides a flat metadata catalog at `specs/SPEC_INDEX.md`. Each document has one row with its path, existing identifiers, and role. The instructions are in `.agents/skills/specrefer-index/SKILL.md`.

Check the catalog with:

```sh
python .agents/skills/specrefer-index/scripts/check_index.py specs
```