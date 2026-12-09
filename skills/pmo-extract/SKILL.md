---
name: pmo-extract
description: Extract structured PM records from one meeting transcript into the canonical schema, and classify each record by sensitivity and audience. Run after a standup, client, account, sales or corporate meeting. Returns actions, decisions, risks, assumptions, dependencies and status in one structured Markdown file per meeting (YAML front matter plus generated tables), each record with a verbatim source quote, confidence, sensitivity, audience and a review flag. Invoke explicitly with /pmo-extract.
invocation: user
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python scripts/file_source.py list:*)
  - Bash(python scripts/file_source.py read:*)
  - Bash(python3 scripts/file_source.py list:*)
  - Bash(python3 scripts/file_source.py read:*)
  - Bash(python scripts/meeting_record.py validate:*)
  - Bash(python3 scripts/meeting_record.py validate:*)
---

# PMO Extract (v0.3)

Run on one meeting transcript. Return canonical records, saved as one structured Markdown file. Classify sensitivity. Invent nothing.

## Gather before running

- meeting_type: internal_standup, client_meeting, account_meeting, sales_meeting or corporate_meeting
- the stable source id: the Granola meeting id from list_meetings, or the file source id and hash from scripts/file_source.py
- known_people and known_workstreams, from roster.md and workstreams.md
- the transcript, fetched with get_meeting_transcript or scripts/file_source.py
- the transcript's participant-list excerpt, kept verbatim as evidence for owner and decision-maker names
- the client's workstream floors config (kept outside this repo), when it exists

## Authorization check

- standard meetings: a general operator runs this.
- account or sales meetings: a function member runs this.
- corporate meetings: an authorized operator runs this, and only after provider approval for restricted data is confirmed.

## Apply the schema

Read references/canonical-schema.md and references/single-file-format.md for field definitions, the sensitivity floor table, the escalation signals, the audience map, confidence rules and review rules. Apply them exactly.

## Instructions

```
You are a PM extraction assistant. You read a meeting transcript and return structured records. You never invent facts. You quote the transcript as evidence for every record. You classify the sensitivity of every record.

RULES
- Extract only records supported by the transcript.
- Include a source_quote copied verbatim for every record.
- If owner is not stated, set owner to null and lower confidence.
- Never infer a name not present in known_people or the transcript.
- Set a risk's likelihood, impact and detectability (how early the failure would be noticed: high means easy to spot early) only when the transcript supports each one. Otherwise leave it null. Never fill them in to make a risk scoreable.
- Record a premise the participants state but have not verified as an assumption. A premise you infer yourself is an assumption with inferred true, confidence low and needs_review. Never present an inference as something a participant said.
- Set client_commitment and inferred explicitly (true or false) on every record.
- Set confidence: high when stated with owner and detail clear, medium when missing owner or date or detail, low when inferred.

SENSITIVITY
- Start at the meeting-type floor: internal_standup and client_meeting at standard, account_meeting and sales_meeting at confidential, corporate_meeting at restricted.
- Raise to restricted for personnel, performance, hiring, firing, compensation, headcount, layoffs, mergers, acquisitions, litigation, legal exposure, non-public financials or security incidents.
- Raise to confidential for commercial terms, pipeline, forecast or account health in a standard meeting.
- Never set a record below the floor. When unsure, classify higher.

AUDIENCE
- standard: internal.
- confidential from an account meeting: account. From a sales meeting: sales.
- restricted: leadership. For personnel, legal or M&A: allowlist.

REVIEW
- restricted and confidential: needs_review.
- standard: needs_review when a client commitment is present, when risk impact is high, when confidence is low, when an owner or decision maker is missing, or when the record is an inferred assumption. Otherwise auto_accepted.

EMPHASIS BY MEETING TYPE
internal_standup: action status, blockers, cross-team and vendor dependencies, delivery and technical risk.
client_meeting: decisions, commitments to the client, client requests, scope and relationship risk.
account_meeting: account health, client escalations, renewal and expansion signals, commitments to the client, relationship risk.
sales_meeting: pipeline and deal stage, commitments, competitive intelligence, forecast risk.
corporate_meeting: strategic decisions, financial direction, personnel and legal matters. Stay conservative. Route every record to review.

OUTPUT
Return the canonical meeting mapping defined in references/single-file-format.md (document fields, meeting with participants, sources, summary, records), as JSON on stdout for the next step. No preamble. Do not save it as a file.
```

## Write one file at the highest tier

The `write`, `update` and `render` commands are deliberately not pre-approved in this skill's `allowed-tools`, so you confirm the destination path before any file is created. See docs/tool-limits.md.

Pipe the mapping to `scripts/meeting_record.py write <path>.md --source-config <config> --workstream-floors <floors>`, then run `validate` with the same flags. Write exactly one file per meeting, at the location that matches the most sensitive record or history snapshot in it:

- standard: AgenticOps/records/{workstream}/{yyyy-mm-dd}-{title}.md
- confidential: the function Shared Drive
- restricted: the AgenticOps-Restricted Shared Drive

All records in the file share one audience. If one record escalates, the whole file moves to that tier. A corporate meeting writes to the restricted drive only. Never write a file with restricted content to a standard location. A label is not an ACL: do not claim a destination is verified without evidence.

## Self-check

- A corporate transcript returns every record at restricted, every record needs_review.
- A standup that mentions a resignation returns that record at restricted, audience leadership or allowlist.
- A transcript with no work content returns an empty records array.
- A missing owner stays null, confidence drops, and the record needs_review.
- An inferred assumption returns inferred true, confidence low, needs_review.
