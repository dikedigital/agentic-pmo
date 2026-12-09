# Single-file meeting records v0.3

A meeting produces one Markdown file with authoritative YAML front matter and a generated body.
No JSON or YAML sidecar is generated. JSON on a helper's stdout is an interchange response, not a saved deliverable.

## Container

```yaml
---
schema_version: "0.3"
document_type: meeting_record
profile: generic
workstream: demo
operator: extraction-operator
extracted_at: "2026-01-05T12:00:00+00:00"
publication_status: draft
audience: internal
sensitivity: standard
workstream_floor: standard
meeting:
  source_meeting_id: file-returned-by-reader
  title: Demo sync
  date: "2026-01-05"
  meeting_type: internal_standup
  participants:
    - name: Alex Morgan
      role: null
  participant_quote: "Participants: Alex Morgan"
sources:
  - source_meeting_id: file-returned-by-reader
    path: "demo.txt"  # source-relative; never an absolute local path
    sha256: "<actual source SHA-256 from reader>"
summary:
  text: Alex will validate the rollout.
  record_ids: [demo-act-001]
notes: []
records: [] # Populate canonical records; summary references must resolve.
storage:
  audience: internal
  sensitivity: standard
  permissions_verified: false
  permission_evidence: null
---
```

This is a field guide, not a valid completed record. See the runnable synthetic example.
`profile` must be `generic`. `workstream_floor` is required; pass `--workstream-floors <json>` (kept in the implementation config, outside this repo) so the validator enforces the client's real floor instead of trusting the declared value.
Quote ISO dates/timestamps. YAML must contain JSON-compatible values, unique string keys, and no anchors,
aliases, executable tags, or implicit timestamps. The parser uses a safe loader.

Each canonical record retains the envelope and type fields in canonical-schema.md.
Add explicit boolean `client_commitment` and `inferred` flags and a tool-maintained `content_sha256`.
Optional `depends_on` is a list of existing record IDs, never a free-text substitute for a link.
All records in one complete source document share its audience. Store the complete file at a tier at
least as restrictive as every record and every history snapshot. File permission metadata is an
operator attestation with evidence, not an ACL enforcement mechanism. Do not infer verified access.

`summary` and each `notes` entry contain `text` and supporting `record_ids`. They introduce no
new facts, inferred owners, or classifications. Unanswered questions belong in assumption/dependency
records, not an untracked shadow register.

## Write, check, update

Install `requirements.txt` in the selected Python environment. The installer itself remains standard-library only.
Use the file-source reader for stable IDs, exact text, and source hashes.

Pass canonical YAML (or JSON, which is valid YAML) through stdin, without saving an intermediate file:

```text
python scripts/meeting_record.py write /approved/records/demo/2026-01-05-demo.md --source-config /approved/source-config.json
python scripts/meeting_record.py validate /approved/records/demo/2026-01-05-demo.md --source-config /approved/source-config.json
python scripts/meeting_record.py update /approved/records/demo/2026-01-05-demo.md --source-config /approved/source-config.json
python scripts/meeting_record.py eligible /approved/records/demo/2026-01-05-demo.md --audience internal
```

`write` refuses an existing file. `update` takes the complete proposed canonical mapping on stdin,
reads the existing file, preserves IDs, sources and old record snapshots in `history`, invalidates
approval on material changes, and atomically replaces the same file after validation.
The default creates no second persistent output. Temporary atomic-write files are cleaned up.

`render` regenerates the body in place from front matter. Use it only when intentionally reconciling
body differences; otherwise `validate` catches table edits rather than silently discarding them.
An in-place edit to sealed record data invalidates its review. Use `update` for complete history.

Validation checks required fields, enums, dates, roster assignments, explicit evidence, internal
references/cycles, fingerprints, review gates, whole-file classification/storage metadata, and
agreement between records and rendered tables. With `--source-config`, it also verifies source hashes,
identities and verbatim quotes, including the participant-list excerpt. Without that flag the result
explicitly reports evidence as unverified; do not claim a full evidence check.
It cannot prove semantic completeness, actual reviewer identity, ACL membership, or real-world progress.

## Rendering and editing

The tool generates Summary, Key notes when supplied, Actions, Decisions, Risks, Assumptions,
Dependencies, Status, Evidence and review, and Audit. Empty categories say None identified.
Action tables show ID, action, owner, due, status and dependencies. Missing values render as TBD;
canonical values remain null. Source quotes and review flags remain visible for checking.

Reconcile user table edits or dated updates into canonical records before rendering. Unclear updates
remain needs_review. Stable IDs are not renumbered by table position. A later meeting may cite the same
work-item ID with new dated source evidence; it must not silently overwrite an earlier meeting artifact.
A prior approval never transfers to changed content. Lowering classification or changing audiences
requires a separately authorized, logged migration; the update helper refuses it.

## Review and status reporting

A reviewed record includes reviewed_by (different from operator), reviewed_at, review_evidence
(an approval reference or authorized human instruction), and reviewed_content_sha256 matching its
current material fingerprint. Never fabricate these to pass validation.
A material update resets review to needs_review and publication to draft.
Human review of confidential/restricted content and the existing provider/operator rules remain mandatory.

Meeting notes are complete draft source artifacts, not audience-filtered published status reports.
Do not hide sensitive front matter behind a broad-audience body.
The optional pmo-status step reads the structured data through `eligible`, applies the governance reader hierarchy
(leadership and allowlist read every tier, a function reader reads its tier plus internal, internal reads internal only),
excludes pending/ineligible records, and omits old history from its output. It returns records only
in memory/stdout. It never guesses legacy audience mappings.
Apply period/workstream filtering and replace names with stated roles for eligible restricted narrative.

`eligible` returns a `risk_priority` block for the risks the audience may read. Score = likelihood x impact x detection difficulty, with low=1, medium=2, high=3 for likelihood and impact, and detection difficulty 1 for high detectability, 2 for medium, 3 for low. The range is 1 to 27. A risk missing any of the three inputs is listed as `unscored` with the missing fields; nothing is estimated. The score is derived on read and never stored. The readable Risks table gains a Detectability column only when a risk uses the field, so documents written earlier render unchanged.

`eligible` also returns an `attention` block (`--as-of` defaults to today in UTC; `--stale-days` defaults to 14).
Meetings dated after `--as-of` are excluded. Each item has `record_id`, `record_type`, `age_days` (days from
the meeting date to `--as-of`) and `reasons`: `blocked` (action), `overdue` (open action past `due_date`, or pending
assumption past `validation_date`), `pending_validation` (assumption), `open_dependency` (dependency) and `stale`
(open item older than `--stale-days`). Decisions and status records are point-in-time and never aged. Done actions,
validated or rejected assumptions and resolved dependencies are not flagged. Risks have no resolution field, so a
risk stays open, and can go stale, until a later reviewed record supersedes it. The block is computed only from
records the audience may read, so it cannot hint at withheld content. Aging is per meeting file; combining
several meetings, and deduplicating the same work item across them, is still the report author's job.
A separately requested report has its own audit footer and approved destination; it is not automatically
generated for every transcript.

## Compatibility

Legacy JSON and plain Markdown remain unchanged. They are not silently promoted to v0.3, reviewed,
or relabelled. A conversion is explicit and must return to transcript evidence and validation.
Changing a file extension or quoting the old notes is insufficient.
