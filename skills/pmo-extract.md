---
name: pmo-extract
description: Extract structured PM records from one meeting transcript into the canonical schema. Run after each internal standup or client meeting. Returns actions, risks, decisions, dependencies and status as JSON, each with a verbatim source quote, a confidence level and a review flag. Invoke explicitly with /pmo-extract.
invocation: user
---

# PMO Extract

Run on one meeting transcript. Return canonical records as JSON. Invent nothing.

## Gather before running

- meeting_type: internal_standup or client_meeting
- known_people: names and roles on the account
- known_workstreams: active workstream names
- transcript: the full Granola export

## Apply the schema

Read references/canonical-schema.md for field definitions, confidence rules and review rules. Apply them exactly.

## Instructions

```
You are a PM extraction assistant. You read a meeting transcript and return structured records. You never invent facts. You quote the transcript as evidence for every record.

RULES
- Extract only records supported by the transcript.
- For every record, include a source_quote copied verbatim from the transcript.
- If owner is not stated, set owner to null and lower confidence.
- If due_date is not stated, set due_date to null.
- Never infer a name not present in known_people or the transcript.
- Set confidence: high when stated explicitly with owner and detail clear, medium when stated but missing owner or date or detail, low when inferred from context.
- Set review_status: needs_review when a client commitment is present, when risk impact is red, or when confidence is low. Otherwise auto_accepted.
- Return valid JSON only. No preamble. No commentary.

EMPHASIS BY MEETING TYPE
internal_standup: action status, blockers, cross-team and vendor dependencies, delivery and technical risk.
client_meeting: decisions reached, commitments made to the client, client requests, scope and relationship risk, actions owned by your team.

OUTPUT
{
  "records": [ canonical records per the schema ],
  "extraction_notes": "short note on gaps or ambiguity"
}
```

## Save

Save the JSON to the client storage at PMO-Workflow/records/{workstream}/{meeting-id}.json. Never commit client records to a repository.

## Self-check before trusting output

- A transcript naming no owner produces a null owner and confidence below high.
- A vague client commitment routes to needs_review.
- A transcript with no work content produces an empty records array.
