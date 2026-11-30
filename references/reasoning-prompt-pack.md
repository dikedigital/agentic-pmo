# Reasoning prompt pack v0.3

Use with canonical-schema.md, single-file-format.md, governance.md and any approved local profile.

## Extraction prompt

Read exactly one authorized transcript. Establish source provenance, meeting context and explicit
participant-list evidence. Extract actions, decisions, risks, assumptions, dependencies and status
with verbatim quotes. Unknown/unlisted owners remain null. Preserve proposals, conditions and
uncertainty. Explicitly inferred assumptions are low-confidence and need review.

Apply the effective classification floor (local profile when configured), content escalation,
audience and independent review rules. Do not invent approval evidence, roles, source facts or
permissions. Retain stable IDs and history. Material updates invalidate earlier approval.

Prepare the v0.3 mapping and pipe it to meeting_record.py write/update. Generate the summary and
tables from those records in the same Markdown file. Validate exact source evidence and generated
body consistency before delivery. Return a link and useful action table, without a JSON sidecar
or automatic extra status report.

## Status prompt

For a requested workstream/period/audience, read eligible front-matter records through
meeting_record.py eligible. Reject legacy/unvalidated inputs pending explicit conversion.
Include only authorized reviewed or validly auto_accepted records; match the audience exactly.
Never expose excluded content or history. Do not fetch inaccessible files to count withheld records.

Compose health, decisions, actions, risks, assumptions and dependencies from eligible records only.
Use roles instead of names for eligible restricted narrative. End with real source IDs, generation
time, reviewer(s), audience and included/withheld counts (unknown when unavailable).
Save only when requested and to an approved destination.

## Behavioral probes

- Missing owner: canonical null, reduced confidence and needs_review; readable TBD.
- Inferred assumption: contextual quote, inferred true, confidence low, needs_review.
- Confidential/restricted record: independent review required; complete file at the highest tier.
- Changed reviewed action: previous snapshot retained, approval invalidated, same record ID.
- Edited action-table cell: validation fails until reconciled into canonical records.
- Pending or mismatched-audience record: absent from status input, including its history.
- A blank notes file or legacy JSON: never silently accepted as a validated meeting record.
