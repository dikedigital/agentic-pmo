---
name: pmo-status
description: Produce an audience-scoped PM status report from eligible structured Markdown meeting records. Use for requested status reports and reviewed-record rollups; do not generate a second file for each transcript by default.
---

# PMO Status v0.3

Read [single-file format](references/single-file-format.md) and [governance](references/governance.md).
Apply the configured local profile before generic defaults.

## Input

Establish workstream, reporting period, audience, reviewer and an approved output destination.
Read canonical front matter with `scripts/meeting_record.py eligible <meeting.md> --audience <audience>`,
using --from-date/--to-date when applicable. Validate source evidence with --source-config for local files.
Filter workstream before including results. Do not scrape prose tables or accept legacy JSON/plain
notes as v0.3 without explicit conversion, classification and evidence validation.

## Eligibility

- Include only the exact authorized audience and records that are reviewed or validly auto_accepted.
- Never treat a named allowlist as generic leadership access or infer management mappings for legacy data.
- Exclude pending review, unsupported meeting types, out-of-period/workstream items and their history.
- Do not quote, paraphrase or hint at excluded content. Do not fetch inaccessible data merely to count it.
  Report unavailable withheld counts as unknown.
- Never mark records reviewed on a human's behalf. Verify approvals match the current fingerprint.
- For eligible restricted narrative use stated roles rather than names; use a neutral reference when
  a role is not known. The complete source file still requires appropriate access.

## Report

Lead with health supported by eligible status/risk evidence; if it cannot be determined, say unknown.
Use sections Health, Decisions, Actions, Risks, Assumptions, Dependencies, Audit. Include only relevant
nonempty sections. Keep narrative concise; unknown owners/dates render TBD.
Deduplicate recurring work by stable record ID without silently overwriting evidence; use dated
observations and flag conflicting updates for review.

End with source meeting IDs, generation timestamp, actual reviewer(s), audience, included count and
withheld count (or unknown). Do not invent reviewer names. Save only if a separate status report was
requested and the destination is approved. Use the reviewed meeting records directly; no intermediate
JSON export is needed. This step grants no distribution permission.
