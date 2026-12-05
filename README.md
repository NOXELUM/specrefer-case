# specrefer-case: create-link

Pegaxus specification corpus for the SpecRefer case study. The active documents are in `specs/`; source provenance and import decisions are in `docs/import-notes.md`.

This branch uses typed references between specification documents. The instructions are in `.agents/skills/spec-linker/SKILL.md`. References are stored in each document's YAML front matter.

Validate them with:

```sh
python .agents/skills/spec-linker/scripts/validate_links.py --root specs
```