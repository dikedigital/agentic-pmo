# Changelog

## 0.3.2

- `eligible` returns an `attention` block: blocked, overdue, stale, pending-validation and open-dependency items with `age_days`, computed deterministically from meeting dates (`--as-of`, `--stale-days`, default 14). It uses only records the audience may read.
- `pmo-status` gains Needs attention, Inputs needed and Focus sections built from that block, and stops after one line when no records are eligible.
- Idea adapted from an external PM toolkit's staleness checks; implemented here as tested code, not prompt text.
- Known limits: aging is per meeting file (no cross-file deduplication yet); risks have no resolution field.

## 0.3.1

Repairs governance regressions introduced by the v0.3.0 merge. The v0.3.0 engine is kept.

- Restore the v0.2 sensitivity rules, authorization check, governance probes and `invocation` flags in the skills and prompt pack. Only the output step changes (one `.md` file).
- `eligible` follows the governance reader hierarchy again (leadership and allowlist read every tier; a function reader reads its tier plus internal).
- Enforce workstream floors from an external config with `--workstream-floors`; `workstream_floor` is now required in the document.
- Remove the client-specific "management" profile, the Codex installer and the Windows/UNC setup. These belong in client config (`agentic-pmo-impl`), not this repo.
- Store source-relative paths only, not absolute local paths.
- Align the review trigger to risk impact `high` (the v0.2 text said `red`, a health value).
- Tests no longer write outside the repo; add tests for reader hierarchy, floors, relative paths and profile rejection.
- Known gap: no split/projection command for mixed-sensitivity meetings.

## 0.3.0

- Store one governed Markdown file per meeting, with canonical YAML front matter and generated readable tables.
- Add assumptions, stable record references, evidence validation, review fingerprints, and update history.
- Add deterministic write/update/render/validate/eligible commands and synthetic behavioral tests.
