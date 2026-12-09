---
name: pmo-workflow
description: Lightweight governed AI-assisted PM workflow, v0.3. Use when turning meeting transcripts into trusted PM records and audience-scoped status reports, with sensitivity tiers and access control. Orchestrates extraction, classification, a human review gate and audience-scoped reporting. Invoke for the full procedure, or use /pmo-extract and /pmo-status for single steps.
invocation: auto
allowed-tools:
  - Read
  - Glob
  - Grep
---

# PMO Workflow (v0.3)

Turn a meeting transcript into trusted PM records and an audience-scoped status report. Built to run by hand, run by the right person, and leave behind as an enhancement.

## When to use

- After any meeting, to capture actions, risks, decisions and dependencies with a sensitivity label.
- Weekly, to produce a status summary scoped to a named audience.

## The two commands

1. /pmo-extract reads one transcript, returns records (actions, decisions, risks, assumptions, dependencies, status) with sensitivity and audience, and writes one structured Markdown file per meeting to the location matching its highest tier. Manual.
2. /pmo-status reads reviewed records and writes a summary for a named audience. Manual.

## Governance, non-negotiable

- Evidence: a verbatim source quote on every record.
- Confidence: high, medium or low.
- Sensitivity: standard, confidential or restricted. Meeting type sets a floor. Content raises it. Automation only raises.
- Review gate: confidential and restricted records always wait for review. Standard records wait on client commitments, red risks or low confidence.
- Access: the audience reads the record. No one else does. The model labels. Drive membership enforces.
- Audit: footer with source meeting, timestamp, reviewer, audience, included count and withheld count.
- No fabrication: a missing owner or date stays blank. Guess no names.

## Separation of duties

- General operator: standard meetings.
- Function operator: confidential meetings for that function.
- Authorized operator: restricted meetings end to end, after provider approval for restricted data.
- Reviewer: never the person who ran the extraction.

## Storage

- standard: AgenticOps Shared Drive.
- confidential: a function-scoped Shared Drive.
- restricted: AgenticOps-Restricted Shared Drive, leadership or allowlist only.

Drive inherits sharing downward, so restricted is a separate top-level drive, not a subfolder.

## References

- references/canonical-schema.md, the data model, sensitivity tiers and access map.
- references/single-file-format.md, the one-file container, validation and update rules.
- references/governance.md, the rules.
- references/sop.md, the step-by-step procedure.

## Data boundary

Client records and personal data live in client storage. Restricted records live in the restricted drive. The repository holds method and code only, never client data.
