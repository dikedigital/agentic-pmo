# Governance (v0.3)

Policy for the governed AI-assisted PM workflow. This document holds the rules; the SOP gives the procedure. The v0.3 single-file contract is in [single-file-format.md](single-file-format.md).

## v0.3 storage and review amendment

- Save one structured Markdown file per meeting, not JSON plus notes. YAML front matter is canonical; tables and summaries are generated from it.
- The entire file (including YAML, notes and history) must fit its most restrictive content and authorized audience. Storage permission claims need evidence; classification labels alone never grant access.
- Preserve the original envelope, quotes and review gates. Add assumptions with validation status and explicit inference flags. Inferred assumptions require low confidence and review; never present them as participant statements.
- Changes preserve record IDs and evidence/history; changed material invalidates approval and returns the artifact to draft. Independent human approvals must match the material fingerprint and include real approval evidence.
- A meeting file is a complete source artifact. Audience-scoped status reports are separately requested projections of eligible records, never an automatic second output.
- Meeting-type floors, workstream floors, the reader hierarchy and the separation-of-duties rules are unchanged from v0.2. Per-client workstream floors live in the implementation config and are enforced with `--workstream-floors`.

## What changed in v0.2

- Sensitivity tiers drive governance.
- Access control is part of governance.
- Status summaries are scoped to an audience.
- Separation of duties applies to confidential and restricted content.

## Governance rules

Seven rules. No tooling beyond storage permissions.

- Evidence: every record carries a verbatim source quote.
- Confidence: every record carries high, medium or low.
- Sensitivity: every record carries standard, confidential or restricted.
- Review gate: client commitments, red risks, low-confidence records, and all confidential and restricted records route to human review before publishing.
- Access: every record carries an audience. The audience reads the record. No one else does.
- Audit: every published output carries a footer with source meeting, timestamp, reviewer, audience, included count and withheld count.
- No fabrication: a missing owner or date stays blank. The model guesses no names.

## Sensitivity model

Three tiers.

- standard: delivery and PM work.
- confidential: sales and client-account work. Pipeline, deal terms, account health.
- restricted: corporate, finance, personnel, legal, C-level.

Meeting type sets a floor. Internal standups and client meetings floor at standard. Account and sales meetings floor at confidential. Corporate meetings floor at restricted. Content raises a record above the floor. Automation only raises. Lowering a label is a reviewer action, logged. The full floor table and the escalation signals live in the canonical schema.

Workstream sets a second floor. A meeting belongs to a workstream, and each workstream carries a minimum classification. A standup in a financial or executive workstream floors at restricted even though a standup would otherwise floor at standard. The effective floor is the higher of the meeting-type floor and the workstream floor. Content then raises from there. The per-client workstream floor table lives in the implementation config and in the client roster, never in this repo, because the workstream names belong to the client. Each workstream also names the operator tier allowed to run it, so the floor and the operator identity are set together.

## Access control

The model assigns the label. The storage platform enforces the access. Both must match.

Reader tiers, broad to narrow: internal, then account or sales, then leadership, then allowlist.

- Leadership reads every tier.
- A function reader reads the matching function records and internal records.
- An internal reader reads internal records only.
- allowlist is a named set of people for the most sensitive restricted records. Write the list down before any restricted content runs. An empty allowlist means restricted-top content has no valid reader, which stalls the workflow. That is the safe failure.

### Storage and the Drive constraint

Google Drive inherits sharing downward. A subfolder of a team-shared folder reaches everyone who reads the parent. A more private tier needs a separate top-level location, not a nested subfolder.

- standard: AgenticOps Shared Drive. Team membership.
- confidential: a function-scoped Shared Drive, open to that function and leadership.
- restricted: AgenticOps-Restricted Shared Drive, open to leadership or the allowlist only.

The agent writes the complete meeting file to the location matching its most restrictive included content and audience. Drive membership stops the wrong reader. The workflow never relies on a filtered body or the model to block access.

## Separation of duties

- A general operator handles standard work, after a short walkthrough.
- A function member handles confidential work for that function.
- An authorized operator handles restricted transcripts end to end. A general operator never runs extraction on a restricted transcript. A general operator's account holds no membership in the restricted drive, so the write step fails for them, which is the safe failure.
- The reviewer is never the same person who ran the extraction.

## Provider approval for restricted content

A restricted transcript holds personnel, finance or legal content. Sending that text to an external model has contractual and regulatory limits. Confirm provider approval for restricted data before processing a restricted transcript. The folder protects the output. The folder does not protect the transcript in transit. Without approval, handle restricted meetings outside this workflow.

## Data boundary

The repository holds method and code, never client data. Client records and personal data live in the client storage. Restricted records live in the separately permissioned restricted drive. The Granola transcript for a restricted meeting stays private to the authorized operator.

## What to automate later

- Automate the highest-friction step first, task creation for standard work.
- Automate only after the manual procedure proves useful for two weeks.
- Never automate the publishing of restricted records.
- Automate the glue, not the reasoning and not the access decisions.

## What stays portable

- The canonical model.
- The prompt pack.
- The sensitivity tiers, the access model and these governance rules.

This set moves to any client and any stack. Granola, the storage tool and the task tool are swappable adapters.

## Success tests

- A team member who is not on the restricted allowlist runs an internal-audience summary and sees no restricted content, in full or in paraphrase.
- An authorized reviewer produces a leadership summary that includes restricted items with names replaced by roles.
- A general operator's account fails to write or read a restricted record.

If any test fails, the access layer is not working. Fix it before a corporate or finance meeting enters the workflow.
