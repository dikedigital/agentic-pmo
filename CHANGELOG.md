# Changelog

## Unreleased

- Add `portal/`: an upload pack for chat portals where an agent holds instructions and files. `agent-instructions.md` (7.6k characters) plus knowledge files and a client-config template. Same schema, floors, review gates and audience-scoped status. Manual mode works without code (no seals; the model labels and people store, review and enforce). Code mode (`08-code-tools.md`) switches on when the agent has a Code Interpreter tool and the two scripts are uploaded: it restores seals, validation, script-checked quotes, enforced workstream floors and script-computed aging and risk scores, and falls back to manual mode if the sandbox cannot run them. See `portal/README.md` for the limits of each mode.
- `tests/test_portal_pack.py` pins the pack to the engine: enums, floors, review triggers, escalation signals, reader hierarchy and risk score scales, and checks the worked example with the engine's own validator, renderer, aging and risk-priority code. It also runs the code-mode helper block against the real scripts.
- `scripts/build_portal_skill.py` packages the pack as an installable skill zip (instructions, knowledge files and scripts) for portals that take skills. The client config is bundled only with `--config`.
- `.gitignore` excludes `portal/local/` and `portal/knowledge/07-*` (a filled client config holds client names).

## 0.3.3

- Risks gain an optional `detectability` (how early a failure would be noticed). `eligible` returns a `risk_priority` block: likelihood x impact x detection difficulty (1 to 27), derived on read and never stored. A risk missing any input is listed as unscored; nothing is estimated. The Risks table shows a Detectability column only when used, so older documents render and validate unchanged.
- Skills declare narrow `allowed-tools` pre-approvals: read-only helper subcommands only. `write`, `update`, `render`, file writes and every connector tool still prompt, so the destination is confirmed by a person. `allowed-tools` is a pre-approval, not a restriction; hard limits belong in `permissions.deny` (see docs/tool-limits.md).
- `tests/test_skills.py` guards the pre-approvals and the `invocation` flags against regression.
- Idea adapted from an external PM toolkit's pre-mortem scoring and per-command tool lists, with the weaknesses of both addressed.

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
