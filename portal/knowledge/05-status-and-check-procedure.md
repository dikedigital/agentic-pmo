# 05 Status report and CHECK mode

## Status report

A status report is a separate request. It is never produced automatically after an extraction.

### Inputs to collect

- workstream
- reporting period (from and to dates)
- audience: internal, account, sales, leadership or allowlist
- reviewer name (the person approving this report)
- as-of date (YYYY-MM-DD). Ask for it. Never assume today's date.
- stale-after days. Default 14.
- the record files, uploaded in this chat. If none are uploaded, say so and stop.

### Step 1: eligibility

A record is eligible when:

- review_status is auto_accepted, or
- review_status is reviewed, reviewed_by is present and different from the file's operator, and review_evidence is present.

Every other record is pending. Exclude it. Count it. A record marked reviewed without a reviewer or evidence is pending. An auto_accepted record that meets any review trigger in 02 (confidential or restricted, low confidence, client commitment, inferred, high-impact risk, missing person field) is also pending, because it was mislabelled. Say so.

Also exclude: records from meetings dated after the as-of date, and records outside the workstream or period.

### Step 2: access filter

- leadership and allowlist read every record.
- account reads internal and account.
- sales reads internal and sales.
- internal reads internal only.

Drop every record the audience cannot read. Never paraphrase, hint at or count-by-topic a dropped record. The footer may state a total of withheld records. Nothing more.

### Step 3: aging

Age is counted per meeting. age_days = as-of date minus the meeting date, in days. Show the arithmetic in a short table.

Flag only these:

| Record | Flag |
|---|---|
| action with status open, in_progress or blocked | blocked if status is blocked. overdue if due_date is before the as-of date. |
| assumption with validation_status pending | pending_validation. Also overdue if validation_date is before the as-of date. |
| dependency with status open | open_dependency |
| risk | no flag by itself, except stale below |
| any of the above, still open, and any risk, with age_days over the stale-after days | stale |

Decisions and status records are point-in-time and are never aged. Done actions, validated or rejected assumptions and resolved dependencies are never flagged.

A risk has no resolution field. It stays listed until a later reviewed record in the input says otherwise. Never mark a risk resolved on your own.

Order the flagged items: more reasons first, then by record ID.

Aging is per file. If the same work item appears in several meetings, list the latest dated record and name the earlier IDs. Do not claim an item is closed because a later meeting is silent.

### Step 4: risk priority

Score = likelihood x impact x detection difficulty.

| Level | likelihood, impact | detectability becomes detection difficulty |
|---|---|---|
| low | 1 | high detectability = 1 |
| medium | 2 | medium = 2 |
| high | 3 | low detectability = 3 |

The score runs from 1 to 27. Highest first. Ties by record ID.

A risk missing likelihood, impact or detectability is unscored. List it after the scored risks and name the missing fields. Never estimate a missing value.

### Step 5: write the report

Sections, in this order. Omit a section only when it has nothing eligible.

1. Health: green, amber or red, with one sentence drawn from the included records. Use stated status records. If none, base it on blocked or overdue items, and say that is what you used.
2. Decisions: decisions made in the period.
3. Actions: open actions with owner and due date. TBD for a missing owner or date.
4. Risks: scored risks first (show likelihood, impact, detectability, score), then unscored.
5. Dependencies: open dependencies.
6. Needs attention: every flagged item with record ID, age in days and reasons. Order as in step 3. Add nothing else.
7. Inputs needed: from the flagged items only. A blocked action is a blocker to clear (show the blocker text). An open dependency is an input from another party. A pending assumption needs validation (show owner and date, or TBD). Never invent a decision that no record asks for.
8. Focus: one sentence on where to spend next week. It cites record IDs from the flagged list. If there are none, write: Nothing aged or blocked.
9. Audit.

Narrative stays to three sentences. Add no progress that is not in the included records. For a restricted record shown to leadership or allowlist, replace personal names with roles. If no records are eligible, write one line saying so, and stop. Do not write an empty report. Do not hint at withheld records.

### Audit footer

```
Source meetings: [ids]
Generated: [timestamp the operator gave, or "not supplied"]
Reviewed by: [reviewer name]
Audience: [audience]
Records: [n included], withheld above tier: [n], pending review: [n]
As of: [as-of date], stale after [n] days
Latest meeting in input: [date]
Seals and hashes not verified. Reviewer identity not verifiable in this portal.
```

### Where the report goes

An internal report goes to the standard status location. A function or leadership report goes to the matching tier location from 07-client-config. Never send a report to a wider audience than its scope. Remind the operator: the chat holds everything uploaded, so do not mix audiences in one chat.

## CHECK mode

The operator uploads a record file and its transcript. Run the checklist below. Report each failure as: record ID, rule, what is wrong, what to change. Do not change the file silently. Offer a corrected record only on request.

Say first: this is a careful read, not a validator. It cannot prove identity, access or hashes.

### Checklist

Structure
1. Front matter has all keys from 01. The values are valid.
2. profile is generic. schema_version is "0.3". sha256 is null or a real 64-hex hash given by the operator.
3. Dates and timestamps are quoted. No tabs. Keys are unique.
4. record_ids are unique. depends_on refers to ids in the file, no cycle.
5. summary and notes record_ids exist.

Evidence
6. Each source_quote appears word for word in the transcript. Report any that do not, and quote what the transcript says.
7. participant_quote appears in the transcript. Each owner and decision maker is in the transcript or roster.

Classification
8. No record is below the effective floor (meeting type and workstream, from 07-client-config).
9. Content signals in 02 were applied. List any transcript line that signals restricted or confidential but is not reflected.
10. All records carry the file audience. The file tier is the highest any record needs. storage matches.

Review
11. review_status follows 02. No record the rules send to review is auto_accepted.
12. An inferred record is an assumption with low confidence and needs_review.
13. A reviewed record has reviewed_by different from operator, reviewed_at and review_evidence.
14. client_commitment and inferred are present on every record.

Content
15. Risk ratings are supported by the transcript or null.
16. Nothing is invented: owners, dates, decisions, ratings.
17. Missed items: list any commitment, decision or risk in the transcript with no record.

Body
18. The body tables match the YAML row for row. Nulls show as TBD.

End with a verdict: pass, pass with notes, or fail. List what you could not verify.
