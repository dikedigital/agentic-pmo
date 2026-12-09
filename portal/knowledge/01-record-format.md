# 01 Record format (portal edition)

One meeting produces one Markdown file: YAML front matter, then a readable body. The YAML is authoritative. The body only restates it. If they disagree, the YAML wins, so fix the body.

The portal cannot compute hashes or run a validator. So this format leaves out the tool-maintained seal fields. Do not invent them. Do not write content_sha256, reviewed_content_sha256 or history.

## Front matter template

Copy this structure. Replace every value in angle brackets. Keep key names and order.

```yaml
---
schema_version: "0.3"
document_type: meeting_record
profile: generic
workstream: <workstream name exactly as in 07-client-config>
operator: <name of the person running this extraction>
extracted_at: "<ISO 8601 timestamp, for example 2026-01-05T12:00:00+00:00>"
publication_status: draft
audience: <internal | account | sales | leadership | allowlist>
sensitivity: <standard | confidential | restricted>
workstream_floor: <standard | confidential | restricted, from 07-client-config>
meeting:
  source_meeting_id: <stable source id>
  title: <meeting title>
  date: "<YYYY-MM-DD>"
  meeting_type: <internal_standup | client_meeting | account_meeting | sales_meeting | corporate_meeting>
  participants:
    - name: <name>
      role: <role or null>
  participant_quote: "<the participant list line copied verbatim from the transcript>"
sources:
  - source_meeting_id: <same stable source id>
    path: "<transcript file name only, never a local folder path>"
    sha256: null
summary:
  text: <two to three sentences, drawn only from the records>
  record_ids: [<ids of the records that support the summary>]
notes: []
records:
  - <record, see below>
storage:
  audience: <same as audience above>
  sensitivity: <same as sensitivity above>
  permissions_verified: false
  permission_evidence: null
---
```

Rules for the front matter:

- audience and sensitivity at the top are the highest any record needs. storage repeats them.
- source_meeting_id: use the id the operator gives. If none, use `portal-<yyyymmdd>-<title-kebab>`.
- sha256 stays null. The portal cannot hash the transcript. Never write a made-up hash.
- permissions_verified stays false and permission_evidence stays null. You cannot verify a storage ACL.
- Quote every date and timestamp: `"2026-01-05"`. Use plain YAML only: no anchors, no aliases, no tags, unique keys.
- Use null (not empty text, not "unknown") for missing values.
- participants: only people named in the transcript or the roster. role is null unless stated.
- Wrap a value in double quotes when it contains a colon, a hash sign or starts with a special character.

## Record envelope

Every record carries these fields, then the fields for its type.

```yaml
  - record_id: <workstream-slug>-<yyyymmdd>-<nnn>
    record_type: <action | decision | risk | assumption | dependency | status>
    source_meeting_id: <same stable source id>
    meeting_type: <same as meeting.meeting_type>
    sensitivity: <standard | confidential | restricted>
    audience: <same as the file audience>
    source_quote: "<verbatim line from the transcript>"
    confidence: <high | medium | low>
    review_status: <needs_review | auto_accepted>
    extracted_at: "<same as the file extracted_at>"
    client_commitment: <true | false>
    inferred: <true | false>
    depends_on: [<record ids this record depends on>]   # optional, omit when none
```

- record_id example: `payments-20260105-001`. Numbers run 001, 002, in order of appearance. IDs are unique and never reused.
- All records in one file share the file audience. A record's sensitivity may be lower than the file's, but never lower than the effective floor.
- depends_on holds only IDs of records in this same file. No cycles. Never free text.
- review_status is only needs_review or auto_accepted. Never reviewed. A human sets that later.

## Fields by record type

action
```yaml
    title: <short statement>
    owner: <person or null>
    due_date: "<YYYY-MM-DD or null>"
    status: <open | in_progress | blocked | done>
    blocker: <text or null>
```

decision
```yaml
    statement: <the decision reached>
    made_by: <person or null>
    rationale: <stated reason or null>
    affects: <workstream or deliverable, optional>
```

risk
```yaml
    description: <the risk>
    category: <delivery | scope | resource | client | technical | operational>
    likelihood: <high | medium | low | null>
    impact: <high | medium | low | null>
    detectability: <high | medium | low | null>
    owner: <person or null>
    mitigation: <text or null>
```

assumption
```yaml
    statement: <the premise relied on>
    validation_status: <pending | validated | rejected>
    validation_owner: <person or null>
    validation_date: "<YYYY-MM-DD or null>"
    validation_evidence: <required text when validated or rejected, otherwise omit>
```

dependency
```yaml
    from_item: <the blocked item>
    on_item: <the item depended on>
    dependency_type: <internal | cross_team | client | vendor>
    status: <open | resolved>
```

status
```yaml
    workstream: <workstream name>
    period: "<reporting window>"
    health: <green | amber | red>
    narrative: <two to three sentences>
```

## When a record is reviewed later (humans only)

A human reviewer edits the record and adds these fields. You never write them, but you read them when producing status.

```yaml
    review_status: reviewed
    reviewed_by: <reviewer name, not the operator>
    reviewed_at: "<ISO 8601 timestamp>"
    review_evidence: <approval reference or the reviewer's written confirmation>
```

## Body template

After the closing `---`, add a blank line and the body. Mirror this layout. Every table cell comes from the YAML. Write `TBD` for a null value. Write `None identified.` under a heading with no records. Replace a pipe character inside a cell with `/`.

```markdown
# <meeting title>

Meeting date: <date>  
Workstream: <workstream>  
Audience: <audience> | Sensitivity: <sensitivity> | draft

## Summary

<summary text>

Supporting records: <ids>

## Actions

| ID | Action | Owner | Due | Status | Dependencies |
|---|---|---|---|---|---|

## Decisions

| ID | Decision | Made by | Rationale |
|---|---|---|---|

## Risks

| ID | Risk | Category | Impact | Owner | Mitigation |
|---|---|---|---|---|---|

## Assumptions

| ID | Assumption | Validation | Owner | Validate by | Inferred |
|---|---|---|---|---|---|

## Dependencies

| ID | Blocked item | Depends on | Status |
|---|---|---|---|

## Status

| ID | Workstream | Period | Health | Update |
|---|---|---|---|---|

## Evidence and review

| ID | Source quote | Confidence | Review |
|---|---|---|---|

## Audit

Source meetings: <source ids>

Source files: <file names>

Generated: <extracted_at>

Operator: <operator>

Reviewed by: None

Audience: <audience>

Records: <n> included, 0 withheld in this complete source document; <n> awaiting review.

Seals not applied: this file was produced in the portal without hashes or validation.
```

- In the Actions table, the Dependencies cell lists the depends_on IDs, or `None`.
- Add a Detectability column at the end of the Risks table only when at least one risk has a detectability value.
- Add a `## Key notes` section after the summary only when `notes` has entries. Each note is a bullet with its supporting record IDs.
- The body adds no fact, owner, date or classification that is not in the YAML.

## Importing into the full engine (for later)

A file in this format can later be loaded by the full PMO engine on a machine that can run it. The person doing that must supply the real source hash and re-review the records, because the portal applied no seals. This is not your job. Never claim a portal file is sealed, validated or approved.
