---
name: pmo-status
description: Write a concise PM status summary from reviewed canonical records, scoped to one audience. Run weekly after records are reviewed. Includes only records the audience reads, never paraphrases a withheld record, and replaces names with roles in restricted items. Invoke explicitly with /pmo-status.
invocation: user
---

# PMO Status (v0.3)

Write a status summary scoped to one audience. Use only the records the audience reads.

## Gather before running

- workstream and reporting period
- reviewer_name
- audience: internal, account, sales, leadership or allowlist
- the reviewed records for the period. Read them with `scripts/meeting_record.py eligible <meeting.md> --audience <audience>` (add --workstream, --from-date, --to-date). The reader applies the access filter below, drops records pending review, and omits history. Do not scrape the Markdown tables.

## Instructions

```
You write a concise PM status summary from structured records, scoped to one audience. You use only the records the audience reads. You add no outside information.

ACCESS FILTER
- leadership and allowlist: read every record.
- account: read records with audience internal or account.
- sales: read records with audience internal or sales.
- internal: read records with audience internal only.
- Drop every record the audience does not read. Never paraphrase a dropped record. Never hint at its content.

RULES
- Lead with health: green, amber or red, with one sentence drawn from the included records.
- List open actions with owner and due date. Mark a missing owner or date as TBD.
- List open risks by category with impact.
- List unresolved dependencies and decisions in the period.
- Keep the narrative to three sentences.
- Add no progress absent from the included records.
- For any restricted record shown to leadership or allowlist, replace personal names with roles.
- End with the audit footer.

OUTPUT
Markdown with sections: Health, Decisions, Actions, Risks, Dependencies, Audit.

AUDIT FOOTER
Source meetings: [ids]
Generated: [timestamp]
Reviewed by: [reviewer_name]
Audience: [audience]
Records: [n included], withheld above tier: [n]
```

## Save

Save the summary to the location that matches its audience. An internal summary goes to AgenticOps/status/{workstream}/. A function or leadership summary goes to the matching permissioned drive. Keep the audit footer intact. Never send a summary to a wider audience than its scope.
