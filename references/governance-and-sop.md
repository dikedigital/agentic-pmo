# Governance and operating procedure

Lightweight governed AI-assisted PM workflow. Built to run by hand, run by anyone and leave behind as an enhancement.

## Governance model

Five rules. No tooling required.

- Evidence: every record carries a verbatim source quote.
- Confidence: every record carries high, medium or low.
- Review gate: client commitments, red risks and low-confidence records route to human review before publishing.
- Audit: every published output carries a footer with source meeting, timestamp, reviewer and record counts.
- No fabrication: a missing owner or date stays blank. The model guesses no names.

## Roles

- Operator: runs the procedure. Any team member after a 15 minute walkthrough.
- Reviewer: approves flagged records. The PM or account lead.

## Procedure, manual-first

1. Capture the meeting in Granola. Export the transcript.
2. Open the extraction prompt. Set meeting_type. Paste known people and workstreams. Paste the transcript.
3. Run the prompt. Receive canonical records as JSON.
4. Review every record flagged needs_review. Approve, edit or reject.
5. Run the status summary prompt on the reviewed records.
6. Create Asana tasks from approved actions. Map owner and due date.
7. Save the status summary to Google Drive. Keep the audit footer.

## What to automate later

- Automate the highest-friction step first, Asana task creation.
- Automate only after the manual procedure proves useful for two weeks.
- Do not automate the extraction logic a vendor will ship inside their platform.
- Automate the glue, not the reasoning.

## What stays portable

- The canonical model.
- The prompt pack.
- These governance rules.

This set moves to any client and any stack. The Granola, Asana and Drive steps are the swappable adapters for this engagement.

## Success test

A team member other than you runs the procedure end to end and produces a status summary you would send to a client. If only you run the procedure, the leave-behind failed.
