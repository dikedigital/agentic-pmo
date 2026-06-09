# Canonical PM record model

Tool-independent data model for AI-assisted PM extraction. The model stays constant across clients and tools. Source tools and output surfaces change. The model does not.

## Why a canonical model

- One schema decouples reasoning from any vendor.
- Swap Asana for Jira by changing the output step. The schema holds.
- Swap one AI model for another by changing the provider. The schema holds.
- The model plus the prompt pack plus the governance rules form the portable asset you carry between engagements.

## Common envelope

Every extracted record shares these fields.

| Field | Type | Required | Description |
|---|---|---|---|
| record_id | string | yes | Stable identifier for the record |
| record_type | enum | yes | action, risk, decision, dependency, status |
| source_meeting_id | string | yes | Identifier of the source transcript |
| meeting_type | enum | yes | internal_standup or client_meeting |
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
| owner | string | no | Person tracking the risk |
| mitigation | string | no | Proposed mitigation |

### decision

| Field | Type | Required | Description |
|---|---|---|---|
| statement | string | yes | The decision reached |
| made_by | string | no | Decision maker |
| rationale | string | no | Stated reason |
| affects | string | no | Workstream or deliverable affected |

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

## Meeting type drives emphasis

The same schema serves both meeting types. The extraction emphasis differs.

- internal_standup: action status, blockers, cross-team and vendor dependencies, delivery and technical risk.
- client_meeting: decisions reached, commitments made to the client, client requests, scope and relationship risk, actions owned by your team.

## Confidence rules

- high: stated explicitly in the transcript, owner and detail clear.
- medium: stated, but missing owner or date or detail.
- low: inferred from context, not stated directly.

## Review rules

- Any record with a client commitment routes to needs_review.
- Any risk with red impact routes to needs_review.
- Any record with low confidence routes to needs_review.
- All other records set to auto_accepted and stay editable.

## Audit trail

Every published output carries a footer with source meeting id, extraction timestamp, reviewer name, count of auto-accepted records and count of reviewed records.

## Extending to IT operations

The envelope and governance rules hold for IT operations work. Add record types as needed, for example incident, change_request, service_request. Keep the common envelope. Keep the confidence and review rules. Do not fork the governance model per domain.

## Example extraction output

```json
{
  "records": [
    {
      "record_id": "act-001",
      "record_type": "action",
      "source_meeting_id": "standup-2026-06-01",
      "meeting_type": "internal_standup",
      "source_quote": "Maria will push the login fix before Thursday demo",
      "confidence": "high",
      "review_status": "auto_accepted",
      "extracted_at": "2026-06-02T14:00:00Z",
      "title": "Push login fix",
      "owner": "Maria",
      "due_date": "2026-06-04",
      "status": "in_progress",
      "blocker": null
    },
    {
      "record_id": "rsk-001",
      "record_type": "risk",
      "source_meeting_id": "client-2026-06-01",
      "meeting_type": "client_meeting",
      "source_quote": "we told them the new module ships next sprint, the API is still unconfirmed",
      "confidence": "medium",
      "review_status": "needs_review",
      "extracted_at": "2026-06-02T14:00:00Z",
      "description": "Module ship commitment depends on unconfirmed API",
      "category": "client",
      "likelihood": "medium",
      "impact": "red",
      "owner": null,
      "mitigation": null
    }
  ],
  "extraction_notes": "Risk owner not named in transcript. Routed to review."
}
```
