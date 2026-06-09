---
name: pmo-workflow
description: Lightweight governed AI-assisted PM workflow. Use when turning meeting transcripts into trusted PM records and status reports. Orchestrates extraction and status reporting with a human review gate. Invoke for the full procedure, or use the focused commands /pmo-extract and /pmo-status for single steps.
invocation: auto
---

# PMO Workflow

Turn a meeting transcript into trusted PM records and a status report. Built to run by hand, run by any operator and leave behind as an enhancement.

## When to use

- After an internal standup or a client meeting, to capture actions, risks, decisions and dependencies.
- Weekly, to produce a status summary for a workstream.

## The two steps

1. `/pmo-extract` reads one transcript and returns canonical records as JSON. Manual.
2. `/pmo-status` reads the week's reviewed records and writes a status summary. Manual for now. Automate only on client-owned infrastructure.

## Governance, non-negotiable

- Evidence: every record carries a verbatim source quote.
- Confidence: every record is high, medium or low.
- Review gate: client commitments, red risks and low-confidence records route to human review before publishing.
- Audit: every published output carries a footer with source meeting, timestamp, reviewer and record counts.
- No fabrication: a missing owner or date stays blank. Guess no names.

## Procedure

1. Capture the meeting in Granola. Export the transcript.
2. Run `/pmo-extract`. Set meeting_type. Provide known people and workstreams. Paste the transcript.
3. Save the JSON to the client Drive at PMO-Workflow/records/{workstream}/{meeting-id}.json.
4. Review every record flagged needs_review. Approve, edit or reject. Update review_status in the file.
5. On Friday, run `/pmo-status` on the week's reviewed records for the workstream.
6. Create tasks from approved actions in the client task tool. Map owner and due date.
7. Save the status summary to the client Drive. Keep the audit footer.

## References

- references/canonical-schema.md, the data model and rules.
- references/governance-and-sop.md, the full operating procedure.

## Portability

The schema, the prompts and the governance rules move to any client and any stack. Granola, the Drive and the task tool are swappable adapters. Swap them per client without touching the core.

## Data boundary

Client records live in the client's own storage. Never commit client transcripts, records, names or commitments to any code repository, public or private.
