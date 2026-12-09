# Canonical PM record model (v0.3)

Tool-independent data model for AI-assisted PM extraction. v0.3 retains the governed record envelope, adds assumptions, and stores one meeting in structured Markdown. See [single-file format](single-file-format.md) for the authoritative container, rendering, review fingerprints, and validation commands.

The fields below define the record model; single-file-format.md defines its v0.3 storage contract. Legacy JSON examples below illustrate envelope fields only and are not the new output format.

## Changes in v0.3

- One `.md` per meeting: canonical YAML front matter and generated summary/tables/audit. No sidecar JSON.
- New record type `assumption`: required `statement` and `validation_status` (pending, validated, rejected); nullable `validation_owner` and `validation_date`; `validation_evidence` required for validated/rejected premises.
- Explicit `inferred` and `client_commitment` booleans on every record. Only assumptions may be inferred; they require low confidence and human review.
- Tool-maintained `content_sha256`; reviewed records also require `reviewed_by`, `reviewed_at`, `review_evidence`, and `reviewed_content_sha256`. Reviewers differ from the extraction operator.
- Optional `depends_on` links reference existing record IDs without cycles. IDs persist across updates.
- Material updates preserve previous record snapshots in `history` and invalidate approval. History participates in whole-file sensitivity.
- Summary/notes contain supporting `record_ids`; generated tables must match the canonical data.
- Source metadata stores the source-relative path and hash, never an absolute local path.
- Sensitivity floors are unchanged from v0.2: the effective floor is the higher of the meeting-type floor and the workstream floor. The validator can enforce the per-client workstream floors from a config kept outside this repo (`--workstream-floors`).
- Review trigger wording is aligned to the field values: risk impact `high` (the v0.2 text said `red`, which is a health value, not an impact value).

## What changed in v0.2

- New envelope field: sensitivity, with values standard, confidential, restricted.
- New envelope field: audience, the allowed reader group.
- New meeting types: account_meeting, sales_meeting, corporate_meeting.
- Governance binds to sensitivity, not confidence alone.
- Access control is defined here and enforced by the storage platform.

## Common envelope

Every extracted record shares these fields.

| Field | Type | Required | Description |
|---|---|---|---|
| record_id | string | yes | Stable identifier for the record |
| record_type | enum | yes | action, risk, decision, assumption, dependency, status |
| source_meeting_id | string | yes | Stable source id returned by the transcript adapter/reader |
| meeting_type | enum | yes | internal_standup, client_meeting, account_meeting, sales_meeting, corporate_meeting |
| sensitivity | enum | yes | standard, confidential, restricted |
| audience | enum | yes | internal, account, sales, leadership, allowlist |
| source_quote | string | yes | Verbatim line from the transcript supporting the record |
| confidence | enum | yes | high, medium, low |
| review_status | enum | yes | needs_review, reviewed, auto_accepted |
| extracted_at | datetime | yes | Timestamp of extraction |

## Record types

### action

| Field | Type | Required | Description |
|---|---|---|---|
| title | string | yes | Short statement of the action |
| owner | string | no | Person responsible. Null when not stated |
| due_date | date | no | Null when not stated |
| status | enum | yes | open, in_progress, blocked, done |
| blocker | string | no | Description of any blocker |

### risk

| Field | Type | Required | Description |
|---|---|---|---|
| description | string | yes | Statement of the risk |
| category | enum | yes | delivery, scope, resource, client, technical, operational |
| likelihood | enum | no | high, medium, low |
| impact | enum | no | high, medium, low |
| detectability | enum | no | high, medium, low. How early the failure would be noticed. High means easy to spot early. Null unless the transcript supports it |
| owner | string | no | Person tracking the risk |
| mitigation | string | no | Proposed mitigation |

### decision

| Field | Type | Required | Description |
|---|---|---|---|
| statement | string | yes | The decision reached |
| made_by | string | no | Decision maker |
| rationale | string | no | Stated reason |
| affects | string | no | Workstream or deliverable affected |

### assumption

| Field | Type | Required | Description |
|---|---|---|---|
| statement | string | yes | The premise being relied on |
| validation_status | enum | yes | pending, validated, rejected |
| validation_owner | string | no | Person who will validate it. Null when not stated |
| validation_date | date | no | Null when not stated |
| validation_evidence | string | conditional | Required when validated or rejected |

An assumption may be explicitly model-inferred (`inferred: true`). It then requires low confidence and review, and its quote is context, not a claim that someone stated it.

### dependency

| Field | Type | Required | Description |
|---|---|---|---|
| from_item | string | yes | The blocked item |
| on_item | string | yes | The item depended on |
| dependency_type | enum | no | internal, cross_team, client, vendor |
| status | enum | yes | open, resolved |

### status

| Field | Type | Required | Description |
|---|---|---|---|
| workstream | string | yes | Project or workstream name |
| period | string | yes | Reporting window |
| health | enum | yes | green, amber, red |
| narrative | string | yes | Two to three sentence summary |

## Confidence rules

- high: stated explicitly in the transcript, owner and detail clear.
- medium: stated, but missing owner or date or detail.
- low: inferred from context, not stated directly.

## Sensitivity tiers

- standard: delivery and PM content. Low harm if seen across the internal workflow group.
- confidential: commercial and client-account content. Pipeline, deal terms, account health, client escalations. Harm if seen outside the owning function or by the client.
- restricted: corporate strategy, finance, personnel, legal, C-level content. Severe harm if mishandled. Headcount, compensation, runway, mergers, litigation, individual performance.

### Sensitivity floor by meeting type

The meeting type sets a minimum. A record never falls below the floor.

| Meeting type | Sensitivity floor |
|---|---|
| internal_standup | standard |
| client_meeting | standard |
| account_meeting | confidential |
| sales_meeting | confidential |
| corporate_meeting | restricted |

### Content escalation

A record rises above the floor when the content warrants. Raise to restricted for any of these signals, in any meeting type:

- personnel matters, individual performance, hiring or firing
- compensation, headcount, layoffs
- mergers, acquisitions, divestitures
- litigation, regulatory exposure, legal matters
- non-public financial figures
- security incidents

Raise to confidential for commercial terms, pipeline, forecast or account health raised in a standard meeting.

Rule: automation only raises sensitivity. Lowering a label is a human action, performed by an authorized reviewer, and logged.

## Meeting-type emphasis

The same schema serves every meeting type. Extraction emphasis differs.

- internal_standup: action status, blockers, cross-team and vendor dependencies, delivery and technical risk.
- client_meeting: decisions, commitments made to the client, client requests, scope and relationship risk.
- account_meeting: account health, client escalations, renewal and expansion signals, commitments to the client, relationship risk.
- sales_meeting: pipeline and deal stage, commitments, competitive intelligence, forecast risk.
- corporate_meeting: strategic decisions, financial direction, personnel and legal matters. Stay conservative. Route every record to review.

## Access model

Reader tiers, from broad to narrow: internal, then each function (account, sales), then leadership, then allowlist.

- Leadership reads every tier.
- A function reader reads the matching function records and internal records.
- An internal reader reads internal records only.
- allowlist is a named set of people for the most sensitive restricted records.

Default audience by sensitivity:

| Sensitivity | Default audience |
|---|---|
| standard | internal |
| confidential, account_meeting | account |
| confidential, sales_meeting | sales |
| restricted | leadership |
| restricted, personnel or legal or M&A | allowlist |

The model assigns the audience label. The storage platform enforces who opens each location. The label and the folder membership must match.

## Review rules

Sensitivity sets a hard review floor. Confidence refines within a tier.

- restricted: always needs_review by an authorized reviewer. Never auto_accepted. Excluded from cross-team roll-ups by default. Names replaced by roles in any output that leaves the restricted audience.
- confidential: never auto_accepted. needs_review by the owning function before publishing. Reach limited to that function.
- standard: needs_review when a client commitment is present, when risk impact is high, when confidence is low, when an owner or decision maker is missing, or when the record is a model-inferred assumption. Otherwise auto_accepted.

## Storage placement

The complete meeting file lives in a location whose membership matches its most restrictive included record or history snapshot. Do not hide sensitive YAML behind a filtered body. Google Drive inherits sharing downward, so a more private tier needs a separate top-level location, not a subfolder of a shared parent.

| Sensitivity | Location |
|---|---|
| standard | AgenticOps Shared Drive: records/{workstream}/ |
| confidential | A function-scoped Shared Drive, open to that function and leadership |
| restricted | AgenticOps-Restricted Shared Drive, open to leadership or the allowlist only |

File name pattern: {yyyy-mm-dd}-{meeting-title-kebab}.md. The source metadata preserves adapter identity, source-relative path and hash. One file is generated per meeting; separate status reports are optional requests.

A meeting with mixed sensitivity is stored whole at its highest tier and every record in that file shares one audience. There is no split or projection command yet, so extract such a meeting only where the restricted destination and operator are approved.

The repository never holds client records or personal data. Only synthetic examples belong in a repository.

## Legacy v0.2 JSON illustration (not new output)

```json
{
  "records": [
    {
      "record_id": "act-001",
      "record_type": "action",
      "source_meeting_id": "granola-8f31",
      "meeting_type": "internal_standup",
      "sensitivity": "standard",
      "audience": "internal",
      "source_quote": "Maria will push the login fix before Thursday demo",
      "confidence": "high",
      "review_status": "auto_accepted",
      "extracted_at": "2026-06-16T14:00:00Z",
      "title": "Push login fix",
      "owner": "Maria",
      "due_date": "2026-06-18",
      "status": "in_progress",
      "blocker": null
    },
    {
      "record_id": "rsk-014",
      "record_type": "risk",
      "source_meeting_id": "granola-8f31",
      "meeting_type": "internal_standup",
      "sensitivity": "restricted",
      "audience": "allowlist",
      "source_quote": "heads up, Priya is resigning next month",
      "confidence": "high",
      "review_status": "needs_review",
      "extracted_at": "2026-06-16T14:00:00Z",
      "description": "Key engineer departure, delivery continuity at risk",
      "category": "resource",
      "likelihood": "high",
      "impact": "high",
      "owner": null,
      "mitigation": null
    }
  ],
  "extraction_notes": "Second record escalated from standard floor to restricted on a personnel signal. Route to authorized reviewer and the restricted drive."
}
```

## Extending to IT operations

The envelope, sensitivity tiers, access model and governance rules hold for IT operations work. Add record types as needed, for example incident, change_request, service_request. Keep the common envelope. Keep the sensitivity and access rules. Do not fork the governance model per domain.
