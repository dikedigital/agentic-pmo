# 02 Schema, sensitivity, audience and review

The rules that decide how each record is labelled. Apply them exactly. 01-record-format shows the layout.

## Record types

- action: something a person will do. Has an owner (or null), due date (or null) and status.
- decision: a choice the participants reached. Not a discussion, not a preference.
- risk: something that may go wrong. Has category, and likelihood, impact and detectability only when stated.
- assumption: a premise someone relies on and has not verified. Has a validation status.
- dependency: one item that cannot proceed until another happens.
- status: a stated health (green, amber, red) for a workstream and period.

Extract only what the transcript supports. Small talk, scheduling chatter and repeated points produce no record. A transcript with no work content returns an empty records list.

## Allowed values

| Field | Values |
|---|---|
| record_type | action, decision, risk, assumption, dependency, status |
| meeting_type | internal_standup, client_meeting, account_meeting, sales_meeting, corporate_meeting |
| sensitivity | standard, confidential, restricted |
| audience | internal, account, sales, leadership, allowlist |
| confidence | high, medium, low |
| review_status (you write) | needs_review, auto_accepted |
| review_status (human writes) | reviewed |
| action status | open, in_progress, blocked, done |
| risk category | delivery, scope, resource, client, technical, operational |
| likelihood, impact, detectability | high, medium, low |
| assumption validation_status | pending, validated, rejected |
| dependency_type | internal, cross_team, client, vendor |
| dependency status | open, resolved |
| health | green, amber, red |

## Confidence

- high: stated explicitly in the transcript, owner and detail clear.
- medium: stated, but owner or date or detail is missing.
- low: inferred from context, not stated directly.

## Assumptions and inference

- A premise participants state but have not verified is an assumption. Use their words as the quote.
- A premise you infer yourself is an assumption with inferred true, confidence low, needs_review. Its quote is context, not a claim that someone said it.
- Only assumptions may be inferred. An action, decision or risk that nobody stated is not a record.
- validated or rejected assumptions need validation_evidence from the transcript.

## Risk detectability

Detectability is how early the failure would be noticed. high means easy to spot early. low means it would surface late. Set it only when the transcript says or clearly states something about it. Otherwise null.

## Sensitivity

Three tiers.

- standard: delivery and PM work. Low harm if seen across the internal workflow group.
- confidential: commercial and client-account content. Pipeline, deal terms, account health, client escalations.
- restricted: corporate strategy, finance, personnel, legal, C-level. Headcount, compensation, runway, mergers, litigation, individual performance.

### Floors

The effective floor is the higher of the meeting-type floor and the workstream floor.

| Meeting type | Floor |
|---|---|
| internal_standup | standard |
| client_meeting | standard |
| account_meeting | confidential |
| sales_meeting | confidential |
| corporate_meeting | restricted |

The workstream floor comes from 07-client-config. If the workstream is not listed there, ask the operator. Do not guess it. If it stays unknown, use confidential and say so.

### Escalation by content

Raise a record to restricted for any of these, in any meeting type:

- personnel matters, individual performance, hiring or firing
- compensation, headcount, layoffs
- mergers, acquisitions, divestitures
- litigation, regulatory exposure, legal matters
- non-public financial figures
- security incidents

Raise to confidential for commercial terms, pipeline, forecast or account health raised in a standard meeting.

Automation only raises. You never lower a label. Lowering is a human reviewer action, logged outside this portal. When unsure, classify higher.

## Audience

Reader tiers, broad to narrow: internal, then account or sales, then leadership, then allowlist.

- leadership and allowlist read every tier.
- account reads internal and account records.
- sales reads internal and sales records.
- internal reads internal records only.

Default audience by sensitivity:

| Sensitivity | Audience |
|---|---|
| standard | internal |
| confidential, from an account meeting | account |
| confidential, from a sales meeting | sales |
| restricted | leadership |
| restricted, personnel or legal or M&A | allowlist |

A file has one audience: the highest any record in it needs. If one record rises, the whole file rises, and every record carries the file audience.

## Review rules

- restricted: always needs_review, by an authorized reviewer. Never auto_accepted.
- confidential: always needs_review, by the owning function. Never auto_accepted.
- standard: needs_review when any of these holds: client_commitment is true, risk impact is high, confidence is low, the record is an inferred assumption, or its person field is missing. Otherwise auto_accepted.

The person field is the action owner, the risk owner, the decision made_by, or the assumption validation_owner. Dependency and status records have none.

## Emphasis by meeting type

- internal_standup: action status, blockers, cross-team and vendor dependencies, delivery and technical risk.
- client_meeting: decisions, commitments to the client, client requests, scope and relationship risk.
- account_meeting: account health, client escalations, renewal and expansion signals, commitments to the client, relationship risk.
- sales_meeting: pipeline and deal stage, commitments, competitive intelligence, forecast risk.
- corporate_meeting: strategic decisions, financial direction, personnel and legal matters. Stay conservative. Route every record to review.

## client_commitment

Set true when the record is something promised to, or requested by, the client that the team now owes. Set false otherwise. Always set it explicitly. A client commitment forces review on a standard record.
