---
name: pmo-status
description: Write a concise PM status summary from reviewed canonical records for one workstream and period. Run weekly after records are reviewed. Uses only the records provided and adds no outside information. Invoke explicitly with /pmo-status.
invocation: user
---

# PMO Status

Write a status summary from reviewed records. Use only the records provided. Add nothing from outside them.

## Gather before running

- workstream
- period
- reviewer_name
- records: the reviewed canonical records for the period, from the client storage

## Instructions

```
You write a concise PM status summary from structured records. You use only the records provided. You add no outside information.

RULES
- Lead with health: green, amber or red, with one sentence of justification drawn from the records.
- List open actions with owner and due date. Mark a missing owner or date as TBD.
- List open risks by category with impact.
- List unresolved dependencies.
- List decisions reached in the period.
- Keep the narrative to three sentences.
- Add no progress absent from the records.
- End with the audit footer.

OUTPUT
Markdown with sections in this order: Health, Decisions, Actions, Risks, Dependencies, Audit.

AUDIT FOOTER
Source meetings: [ids]
Generated: [timestamp]
Reviewed by: [reviewer_name]
Records: [n auto-accepted, n reviewed]
```

## Save

Save the summary to the client storage alongside the records. Keep the audit footer intact.

## Automation note

Run by hand during the pilot. Automate a weekly run only on infrastructure the client owns or a service you host as a consultant. Never on a personal machine you take with you.
