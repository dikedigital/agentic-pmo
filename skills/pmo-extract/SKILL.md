---
name: pmo-extract
description: Extract one meeting transcript into one structured Markdown file with actions, decisions, risks, assumptions, dependencies, evidence and review metadata. Use for transcript summaries, meeting notes and action-point requests, including established follow-ups.
---

# PMO Extract v0.3

Produce one meeting Markdown file, never parallel JSON and notes files.
Read [canonical schema](references/canonical-schema.md), [single-file format](references/single-file-format.md),
and [governance](references/governance.md). Apply a configured local profile before generic defaults.

## Source and context

Establish the selected transcript, its stable source ID and hash, meeting date/type, workstream,
approved participant list, operator, audience and destination. A supplied transcript is valid.
Use a configured file reader when available; do not infer meeting type, owners or participant-list
membership from filenames or dialogue mentions. Use known session context without repeating setup.

Generic meeting types are internal_standup, client_meeting, account_meeting, sales_meeting and
corporate_meeting. Generic floors are standard for internal/client, confidential for account/sales,
restricted for corporate, combined with the workstream floor. A local profile can explicitly override
meeting types, floor, audience and roster source. Content escalation always applies.

## Extract and classify

- Extract action, decision, risk, assumption, dependency and status records, each with a verbatim
  source_quote. No evidence means no record.
- Preserve explicit assignments. Missing or unlisted owners/decision makers stay null, with reduced
  confidence and needs_review. A mentioned person is not automatically an approved participant.
- Record stated but unverified premises as assumptions. A model-inferred premise must be clearly
  marked inferred: true, confidence low, needs_review; its quote is contextual support, not a claim
  that someone stated the inference. Never disguise a proposed follow-up as an assigned action.
- Separate proposals, participant/vendor claims, conditions and actual decisions. Blank update cells
  do not establish completion. Unreliable timestamp gaps do not prove an interruption.
- Set confidence high/medium/low, sensitivity and audience on every record. Raise sensitivity for
  personnel, legal, financial, security-incident and other established escalation signals.
- Confidential/restricted records, high-impact risks, client commitments, low confidence, inferred
  assumptions and unresolved roster assignments require review. Eligible standard records may be
  auto_accepted. Do not invent approvals or reviewer metadata.
- Use source-linked stable IDs and explicit dependencies. Preserve IDs on updates and dated history;
  do not renumber existing items. Populate summary/notes only from referenced records.

## Save and validate

Prepare the mapping described in single-file-format.md and pass it through stdin to
`scripts/meeting_record.py write <destination>.md`. On an existing structured file use `update`.
Use `--source-config` for source verification in file-based instances. The generated body contains
readable summary and Actions/Decisions/Risks/Assumptions/Dependencies tables plus audit information.
Then run `validate` with the same source configuration. Reconcile failures before delivery.

Use one file in AgenticOps/records/{workstream}/{yyyy-mm-dd}-{title}.md at an approved destination.
The entire file, including front matter and history, must fit the most restrictive record's access
tier. Classifications are not ACLs. If a destination is not approved, return an authorized draft
without claiming publication or saving to a broader location.

Return the file link and a rendered action table when useful. Do not create tasks, send messages,
publish a status report, or change external applications unless separately requested.
