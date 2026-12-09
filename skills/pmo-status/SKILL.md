---
name: pmo-status
description: Write a concise PM status summary from reviewed canonical records, scoped to one audience. Run weekly after records are reviewed. Includes only records the audience reads, never paraphrases a withheld record, and replaces names with roles in restricted items. Invoke explicitly with /pmo-status.
invocation: user
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python scripts/meeting_record.py eligible:*)
  - Bash(python3 scripts/meeting_record.py eligible:*)
---

# PMO Status (v0.3)

Write a status summary scoped to one audience. Use only the records the audience reads.

## Gather before running

- workstream and reporting period
- reviewer_name
- audience: internal, account, sales, leadership or allowlist
- the reviewed records for the period. Read them with `scripts/meeting_record.py eligible <meeting.md> --audience <audience>` (add --workstream, --from-date, --to-date, and --as-of set to the report date; --stale-days defaults to 14). The reader applies the access filter below, drops records pending review, and omits history. It also returns an `attention` block: aged and blocked items computed only from the records this audience may read. Use that block. Do not compute ages yourself and do not scrape the Markdown tables.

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
- List open risks by category with impact. When the reader's `risk_priority.scored` is present, order the risks by its score (likelihood x impact x detection difficulty, 1 to 27, highest first) and show likelihood, impact and detectability. List `risk_priority.unscored` risks after them, marked unscored with the missing fields. Never estimate a missing value or compute a score yourself.
- List unresolved dependencies and decisions in the period.
- Keep the narrative to three sentences.
- If the reader returns no eligible records, say so in one line and stop. Do not write an empty or generic digest, and do not hint at withheld records.
- Needs attention: list every item in attention.items with its record ID, age in days and reasons (blocked, overdue, stale). Order as given. Add nothing the block does not contain.
- Inputs needed: from attention.items only. A blocked action is a blocker to clear (show its blocker text). An open dependency is an input from another party. A pending assumption needs validation (show its owner and date, or TBD). Never invent a decision that no record asks for. Records of type decision are decisions already made, listed under Decisions.
- Focus: one sentence recommending where to spend next week. It must cite record IDs from attention.items and add no outside information. If attention.items is empty, write: Nothing aged or blocked.
- A risk has no resolution field. Keep listing it until a later reviewed record in the input says otherwise. Never mark a risk resolved on your own.
- Add no progress absent from the included records.
- For any restricted record shown to leadership or allowlist, replace personal names with roles.
- End with the audit footer.

OUTPUT
Markdown with sections: Health, Decisions, Actions, Risks, Dependencies, Needs attention, Inputs needed, Focus, Audit. Omit a section only when it has no eligible content.

AUDIT FOOTER
Source meetings: [ids]
Generated: [timestamp]
Reviewed by: [reviewer_name]
Audience: [audience]
Records: [n included], withheld above tier: [n]
As of: [as_of date], stale after [stale_days] days
```

## Save

Saving a summary is not pre-approved in this skill's `allowed-tools`. Confirm the destination before it is written. See docs/tool-limits.md.

Save the summary to the location that matches its audience. An internal summary goes to AgenticOps/status/{workstream}/. A function or leadership summary goes to the matching permissioned drive. Keep the audit footer intact. Never send a summary to a wider audience than its scope.
