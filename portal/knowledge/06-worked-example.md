# 06 Worked example

One synthetic meeting taken through extraction, review and a status report. Every name and system is fictional. Use it to see the pattern, not as content. Copy the format and the reasoning, never the wording.

Setup the operator gave: meeting type internal_standup. Workstream Checkout Migration, workstream floor standard. Operator Dana Whitfield. Transcript file checkout-weekly-2026-03-03.txt. No source ID supplied, so the agent builds one.

## 1. The transcript

```text
Checkout migration weekly sync
Date: 2026-03-03
Meeting type: internal_standup
Participants: Maya Okafor, Liam Brandt, Sana Iqbal, Tomas Vega
Maya Okafor: Quick round. Liam, where are we on the payment gateway cutover?
Liam Brandt: The cutover rehearsal is booked for March 12. I will send the runbook to the team by Friday.
Tomas Vega: Load tests ran fine on staging.
Maya Okafor: Good. We decided to keep the old checkout page live until the rehearsal passes.
Sana Iqbal: I am worried the tax service migration will slip. It is likely, it would hit every order, but we would see it in the test results within a day.
Liam Brandt: We assume the vendor sandbox keys arrive before March 10, so Sana can start the integration tests.
Maya Okafor: We told the client we would have the sandbox keys in their hands by March 10.
Tomas Vega: Someone needs to ask the vendor about the rate limit on refunds.
Sana Iqbal: If the card tokenisation change fails we would only find out at go-live, and it would stop all payments.
Maya Okafor: Delivery is amber until the keys land.
```

## 2. Reasoning notes

- Effective floor: standard (standup floor standard, workstream floor standard). No restricted or confidential signal appears. So the file is standard, audience internal.
- 001: a named owner and an explicit due date. "By Friday" resolves against the stated meeting date 2026-03-03 (a Tuesday), so Friday is 2026-03-06. High confidence, no review trigger, so auto_accepted.
- 002: nobody said staging matches production. The agent infers that premise. So it is an assumption with inferred true, confidence low, needs_review. The quote is context only.
- 003: "We decided" makes it a decision. made_by is Maya Okafor, who said it. Rationale was not stated, so null.
- 004: likelihood high ("it is likely"), impact high ("every order"), detectability high ("within a day"). No owner was named, so owner null and confidence medium. Impact is high, so needs_review.
- 005: a stated, unverified premise. Nobody was named as validating it, so validation_owner null, confidence medium, needs_review.
- 006: a client commitment, so client_commitment is true and the record needs review. "We" names no owner, so owner null. Due date 2026-03-10 is stated.
- 007: "Someone" is not an owner. Owner null, no due date, confidence medium, needs_review.
- 008: impact high ("stop all payments"), detectability low ("only find out at go-live"). Likelihood was not stated, so it stays null. The agent does not fill it in. Needs review.
- 009: the dependency is stated in Liam's line. A dependency record has no owner field, so it is auto_accepted.
- 010: a stated health. Status record, auto_accepted.

## 3. The record file the agent returns

```markdown
---
schema_version: "0.3"
document_type: meeting_record
profile: generic
workstream: Checkout Migration
operator: Dana Whitfield
extracted_at: "2026-03-03T17:30:00+00:00"
publication_status: draft
audience: internal
sensitivity: standard
workstream_floor: standard
meeting:
  source_meeting_id: portal-20260303-checkout-migration-weekly-sync
  title: Checkout migration weekly sync
  date: "2026-03-03"
  meeting_type: internal_standup
  participants:
    - name: Maya Okafor
      role: null
    - name: Liam Brandt
      role: null
    - name: Sana Iqbal
      role: null
    - name: Tomas Vega
      role: null
  participant_quote: "Participants: Maya Okafor, Liam Brandt, Sana Iqbal, Tomas Vega"
sources:
  - source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    path: "checkout-weekly-2026-03-03.txt"
    sha256: null
summary:
  text: The gateway cutover rehearsal is set for March 12, and the old checkout page stays live until it passes. Vendor sandbox keys due by March 10 gate the integration tests and are a commitment to the client.
  record_ids: [checkout-migration-20260303-001, checkout-migration-20260303-003, checkout-migration-20260303-006, checkout-migration-20260303-009]
notes: []
records:
  - record_id: checkout-migration-20260303-001
    record_type: action
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Liam Brandt: The cutover rehearsal is booked for March 12. I will send the runbook to the team by Friday."
    confidence: high
    review_status: auto_accepted
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    title: Send the cutover runbook to the team
    owner: Liam Brandt
    due_date: "2026-03-06"
    status: open
    blocker: null
  - record_id: checkout-migration-20260303-002
    record_type: assumption
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Tomas Vega: Load tests ran fine on staging."
    confidence: low
    review_status: needs_review
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: true
    statement: Load test results on staging represent production behaviour
    validation_status: pending
    validation_owner: null
    validation_date: null
  - record_id: checkout-migration-20260303-003
    record_type: decision
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Maya Okafor: Good. We decided to keep the old checkout page live until the rehearsal passes."
    confidence: high
    review_status: auto_accepted
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    statement: Keep the old checkout page live until the cutover rehearsal passes
    made_by: Maya Okafor
    rationale: null
  - record_id: checkout-migration-20260303-004
    record_type: risk
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Sana Iqbal: I am worried the tax service migration will slip. It is likely, it would hit every order, but we would see it in the test results within a day."
    confidence: medium
    review_status: needs_review
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    description: The tax service migration may slip
    category: delivery
    likelihood: high
    impact: high
    detectability: high
    owner: null
    mitigation: null
  - record_id: checkout-migration-20260303-005
    record_type: assumption
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Liam Brandt: We assume the vendor sandbox keys arrive before March 10, so Sana can start the integration tests."
    confidence: medium
    review_status: needs_review
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    statement: The vendor sandbox keys arrive before March 10
    validation_status: pending
    validation_owner: null
    validation_date: null
  - record_id: checkout-migration-20260303-006
    record_type: action
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Maya Okafor: We told the client we would have the sandbox keys in their hands by March 10."
    confidence: medium
    review_status: needs_review
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: true
    inferred: false
    title: Get the sandbox keys to the client
    owner: null
    due_date: "2026-03-10"
    status: open
    blocker: null
  - record_id: checkout-migration-20260303-007
    record_type: action
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Tomas Vega: Someone needs to ask the vendor about the rate limit on refunds."
    confidence: medium
    review_status: needs_review
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    title: Ask the vendor about the refund rate limit
    owner: null
    due_date: null
    status: open
    blocker: null
  - record_id: checkout-migration-20260303-008
    record_type: risk
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Sana Iqbal: If the card tokenisation change fails we would only find out at go-live, and it would stop all payments."
    confidence: medium
    review_status: needs_review
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    description: The card tokenisation change may fail and only show at go-live
    category: technical
    likelihood: null
    impact: high
    detectability: low
    owner: null
    mitigation: null
  - record_id: checkout-migration-20260303-009
    record_type: dependency
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Liam Brandt: We assume the vendor sandbox keys arrive before March 10, so Sana can start the integration tests."
    confidence: high
    review_status: auto_accepted
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    from_item: Integration tests
    on_item: Vendor sandbox keys
    dependency_type: vendor
    status: open
  - record_id: checkout-migration-20260303-010
    record_type: status
    source_meeting_id: portal-20260303-checkout-migration-weekly-sync
    meeting_type: internal_standup
    sensitivity: standard
    audience: internal
    source_quote: "Maya Okafor: Delivery is amber until the keys land."
    confidence: high
    review_status: auto_accepted
    extracted_at: "2026-03-03T17:30:00+00:00"
    client_commitment: false
    inferred: false
    workstream: Checkout Migration
    period: "2026-03-03"
    health: amber
    narrative: Delivery is amber until the vendor sandbox keys arrive.
storage:
  audience: internal
  sensitivity: standard
  permissions_verified: false
  permission_evidence: null
---

# Checkout migration weekly sync

Meeting date: 2026-03-03  
Workstream: Checkout Migration  
Audience: internal | Sensitivity: standard | draft

## Summary

The gateway cutover rehearsal is set for March 12, and the old checkout page stays live until it passes. Vendor sandbox keys due by March 10 gate the integration tests and are a commitment to the client.

Supporting records: checkout-migration-20260303-001, checkout-migration-20260303-003, checkout-migration-20260303-006, checkout-migration-20260303-009

## Actions

| ID | Action | Owner | Due | Status | Dependencies |
|---|---|---|---|---|---|
| checkout-migration-20260303-001 | Send the cutover runbook to the team | Liam Brandt | 2026-03-06 | open | None |
| checkout-migration-20260303-006 | Get the sandbox keys to the client | TBD | 2026-03-10 | open | None |
| checkout-migration-20260303-007 | Ask the vendor about the refund rate limit | TBD | TBD | open | None |

## Decisions

| ID | Decision | Made by | Rationale |
|---|---|---|---|
| checkout-migration-20260303-003 | Keep the old checkout page live until the cutover rehearsal passes | Maya Okafor | TBD |

## Risks

| ID | Risk | Category | Impact | Owner | Mitigation | Detectability |
|---|---|---|---|---|---|---|
| checkout-migration-20260303-004 | The tax service migration may slip | delivery | high | TBD | TBD | high |
| checkout-migration-20260303-008 | The card tokenisation change may fail and only show at go-live | technical | high | TBD | TBD | low |

## Assumptions

| ID | Assumption | Validation | Owner | Validate by | Inferred |
|---|---|---|---|---|---|
| checkout-migration-20260303-002 | Load test results on staging represent production behaviour | pending | TBD | TBD | True |
| checkout-migration-20260303-005 | The vendor sandbox keys arrive before March 10 | pending | TBD | TBD | False |

## Dependencies

| ID | Blocked item | Depends on | Status |
|---|---|---|---|
| checkout-migration-20260303-009 | Integration tests | Vendor sandbox keys | open |

## Status

| ID | Workstream | Period | Health | Update |
|---|---|---|---|---|
| checkout-migration-20260303-010 | Checkout Migration | 2026-03-03 | amber | Delivery is amber until the vendor sandbox keys arrive. |

## Evidence and review

| ID | Source quote | Confidence | Review |
|---|---|---|---|
| checkout-migration-20260303-001 | Liam Brandt: The cutover rehearsal is booked for March 12. I will send the runbook to the team by Friday. | high | auto_accepted |
| checkout-migration-20260303-002 | Tomas Vega: Load tests ran fine on staging. | low | needs_review |
| checkout-migration-20260303-003 | Maya Okafor: Good. We decided to keep the old checkout page live until the rehearsal passes. | high | auto_accepted |
| checkout-migration-20260303-004 | Sana Iqbal: I am worried the tax service migration will slip. It is likely, it would hit every order, but we would see it in the test results within a day. | medium | needs_review |
| checkout-migration-20260303-005 | Liam Brandt: We assume the vendor sandbox keys arrive before March 10, so Sana can start the integration tests. | medium | needs_review |
| checkout-migration-20260303-006 | Maya Okafor: We told the client we would have the sandbox keys in their hands by March 10. | medium | needs_review |
| checkout-migration-20260303-007 | Tomas Vega: Someone needs to ask the vendor about the rate limit on refunds. | medium | needs_review |
| checkout-migration-20260303-008 | Sana Iqbal: If the card tokenisation change fails we would only find out at go-live, and it would stop all payments. | medium | needs_review |
| checkout-migration-20260303-009 | Liam Brandt: We assume the vendor sandbox keys arrive before March 10, so Sana can start the integration tests. | high | auto_accepted |
| checkout-migration-20260303-010 | Maya Okafor: Delivery is amber until the keys land. | high | auto_accepted |

## Audit

Source meetings: portal-20260303-checkout-migration-weekly-sync

Source files: checkout-weekly-2026-03-03.txt

Generated: 2026-03-03T17:30:00+00:00

Operator: Dana Whitfield

Reviewed by: None

Audience: internal

Records: 10 included, 0 withheld in this complete source document; 6 awaiting review.

Seals not applied: this file was produced in the portal without hashes or validation.
```

Operator note the agent adds after the file:

- Highest tier: standard. Audience: internal. Save in the standard records location for Checkout Migration.
- Needs review (6): 002, 004, 005, 006, 007, 008. Reasons: inferred assumption (002), high-impact risk (004, 008), missing owner (005, 006, 007), client commitment (006).
- Left null on purpose: owners of 004, 006, 007, 008; likelihood of 008; validation owners of 002 and 005.
- Nothing excluded.
- The reviewer must be a different person from Dana Whitfield.

## 4. After review

The reviewer Priya Nair reads the file, then edits the records by hand. For -002, -004, -005, -006 and -008 she changes review_status to reviewed and adds, under each record:

```yaml
    review_status: reviewed
    reviewed_by: Priya Nair
    reviewed_at: "2026-03-05T10:00:00+00:00"
    review_evidence: "Reviewed against the transcript, confirmed by Priya Nair on 2026-03-05"
```

She leaves -007 as needs_review because the owner is still unknown.

## 5. A status report from that file

Request: workstream Checkout Migration, period 2026-03-03 to 2026-03-20, audience internal, reviewer Priya Nair, as-of 2026-03-20, stale after 14 days. The one record file above is uploaded.

Eligibility: auto_accepted -001, -003, -009, -010. Reviewed with a reviewer who is not the operator and has evidence: -002, -004, -005, -006, -008. Pending, so excluded and counted: -007. Total 9 included, 1 pending.

Access filter: every record is internal, and the audience is internal, so none is withheld.

Aging workings. Meeting date 2026-03-03, as-of 2026-03-20, age_days 17, which is over 14.

| Record | Type | Age (days) | Reasons |
|---|---|---|---|
| ...-001 | action | 17 | overdue (due 2026-03-06), stale |
| ...-002 | assumption | 17 | pending_validation, stale |
| ...-005 | assumption | 17 | pending_validation, stale |
| ...-006 | action | 17 | overdue (due 2026-03-10), stale |
| ...-009 | dependency | 17 | open_dependency, stale |
| ...-004 | risk | 17 | stale |
| ...-008 | risk | 17 | stale |

Risk priority: -004 is likelihood high (3) x impact high (3) x detection difficulty 1 (detectability high) = 9. -008 is missing likelihood, so it is unscored.

The report:

```markdown
# Checkout Migration status, 2026-03-03 to 2026-03-20

## Health
Amber. At the 2026-03-03 sync the team stated delivery is amber until the vendor sandbox keys arrive. No later record was provided.

## Decisions
- Keep the old checkout page live until the cutover rehearsal passes (...-003, Maya Okafor).

## Actions
| ID | Action | Owner | Due |
|---|---|---|---|
| ...-001 | Send the cutover runbook to the team | Liam Brandt | 2026-03-06 |
| ...-006 | Get the sandbox keys to the client (client commitment) | TBD | 2026-03-10 |

## Risks
Scored, highest first:
- ...-004 The tax service migration may slip. Likelihood high, impact high, detectability high. Score 9.
Unscored:
- ...-008 The card tokenisation change may fail and only show at go-live. Impact high, detectability low. Missing: likelihood.

## Dependencies
- ...-009 Integration tests depend on the vendor sandbox keys. Open.

## Needs attention
- ...-001, 17 days: overdue, stale
- ...-002, 17 days: pending_validation, stale
- ...-005, 17 days: pending_validation, stale
- ...-006, 17 days: overdue, stale
- ...-009, 17 days: open_dependency, stale
- ...-004, 17 days: stale
- ...-008, 17 days: stale

## Inputs needed
- ...-009: the vendor sandbox keys are needed from the vendor.
- ...-005: validate that the sandbox keys arrive before March 10. Owner TBD, date TBD.
- ...-002: validate that staging load results represent production. Owner TBD, date TBD.

## Focus
Confirm who owns ...-006 and whether the keys arrived, then close or re-date ...-001 and ...-009.

## Audit
Source meetings: portal-20260303-checkout-migration-weekly-sync
Generated: not supplied
Reviewed by: Priya Nair
Audience: internal
Records: 9 included, withheld above tier: 0, pending review: 1
As of: 2026-03-20, stale after 14 days
Latest meeting in input: 2026-03-03
Seals and hashes not verified. Reviewer identity not verifiable in this portal.
```

## 6. Variant: a restricted line in a standup

Suppose Tomas had also said: "Heads up, one of our engineers is resigning next month."

- That line signals personnel, so it rises to restricted. Audience becomes allowlist (personnel).
- Before writing any record, the agent runs the restricted gate. It asks Dana whether she is authorized for restricted work and whether the portal is approved for restricted data.
- If both are confirmed, the whole file is stored at restricted. Every record carries audience allowlist. Every record is needs_review. The operator note says to save it only in the restricted location.
- If not confirmed, the agent writes no records and tells Dana to delete the transcript from the chat and handle the meeting outside this workflow.
- The agent does not write a second, standard copy with the line removed. There is no split in the portal.
