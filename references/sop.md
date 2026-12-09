# Standard Operating Procedure (v0.3)

## Current single-file procedure

This v0.3 procedure replaces the JSON-output and per-record storage steps in the historical adapter walkthrough below. Its Granola/Drive steps are optional adapter examples; a configured local file source may replace Granola as the transcript reader.

1. Establish authorized source, meeting type, workstream, explicit participant roster, operator, audience and destination. Read through the configured transcript adapter; retain source ID/path/hash and exact participant-list evidence.
2. Extract canonical actions, decisions, risks, assumptions, dependencies and status. Apply classification, confidence and review gates without invented assignments or approvals.
3. Build the mapping in single-file-format.md and pipe it to `scripts/meeting_record.py write <approved-path>.md --source-config <config> --workstream-floors <floors-config>` for a local source and the client's workstream floors. The renderer writes the canonical front matter and readable tables into one file, atomically. Do not save an intermediate JSON file.
4. Run `validate` with the same source configuration to check evidence, schema and table consistency. Unknown owners/dates remain null; the body renders TBD.
5. Independently review flagged records. Record actual reviewer/time/approval evidence and the matching content fingerprint. Pipe the revised mapping to `update` on the same file, preserving history. Do not claim review from a draft label.
6. Reconcile user table edits into the canonical mapping before regenerating. Never overwrite one representation independently of the other. Changes invalidate prior approval.
7. Only when requested, use pmo-status and the `eligible` reader to produce a separate audience-scoped report with an audit footer. Do not create that extra file for every transcript.

See single-file-format.md for commands, dependencies, update semantics, limitations and legacy handling.

## 1. SOP title

AI-Assisted PM Record Extraction and Status Reporting

## 2. Purpose

To standardize the end-to-end procedure for capturing meeting outcomes, extracting structured PM records with AI, classifying sensitivity, conducting a human review gate, and publishing audience-scoped status reports, so the right team member runs the procedure consistently and leaves behind a governed audit trail.

## 3. Scope

Applies to all operators and reviewers in the PMO workflow for any active engagement. Covers internal standups, client meetings, account meetings, sales meetings and corporate meetings captured in Granola and stored in Google Drive. The governance rules, the sensitivity tiers and the access model live in the companion Governance document.

## 4. Materials and prerequisites

- Granola: meeting capture and transcript export. The operator is the note creator, or has access to the meeting.
- Google Drive, AgenticOps Shared Drive: storage for standard records and status summaries. Path: AgenticOps/.
- Google Drive, function and restricted Shared Drives: storage for confidential and restricted records. Membership matches the tier.
- AI agent (Antigravity): runs /pmo-extract and /pmo-status against the canonical schema.
- config/roster.md: known people and roles on the account.
- config/workstreams.md: active workstreams.
- references/canonical-schema.md: the v0.2 record schema.
- references/reasoning-prompt-pack.md: the v0.2 reasoning instructions.

## 5. Procedure steps

### Step 1. Capture the meeting in Granola

Attend with Granola running. Granola produces a transcript automatically. After the meeting, verify the transcript is complete and the meeting is visible under your account. For a meeting that touches people, money or legal matters, keep the Granola note private to the authorized operator.

Tool: Granola.
Output: a meeting record with a stable Granola meeting id and a full transcript.

### Step 2. Set the meeting type and route the operator

Decide the meeting type: internal_standup, client_meeting, account_meeting, sales_meeting or corporate_meeting. The meeting type sets the sensitivity floor.

- standard floor (internal_standup, client_meeting): a general operator runs the procedure.
- confidential floor (account_meeting, sales_meeting): a member of that function runs the procedure.
- restricted floor (corporate_meeting): an authorized operator runs the procedure end to end.

Confirm provider approval before processing a restricted transcript. Without approval, stop and handle the meeting outside this workflow.

Tool: none.
Output: a meeting type and the correct operator.

### Step 3. Identify the meeting in Granola

Open the agent and list recent meetings:

```
list my recent meetings from Granola
```

Confirm the correct meeting. Note the date, title and Granola meeting id.

Tool: Granola MCP (list_meetings).
Output: meeting metadata including id, title, date and participants.

### Step 4. Run /pmo-extract

Invoke extraction for the target meeting:

```
/pmo-extract for [meeting date and time], meeting_type [type]
```

The agent will:
1. Fetch the transcript from Granola by meeting id.
2. Read roster.md and workstreams.md for context.
3. Extract action, risk, decision, dependency and status records.
4. Set confidence, sensitivity and audience on every record, applying the floor and the escalation signals.
5. Set review_status. Confidential and restricted records always route to review.
6. Write each record to the location that matches its tier:
   - the complete meeting file to AgenticOps/records/{workstream}/{yyyy-mm-dd}-{title}.md when all content fits the standard destination
   - confidential records to the function Shared Drive
   - restricted records to the AgenticOps-Restricted Shared Drive

A standard meeting writes to AgenticOps only. A corporate meeting writes to the restricted drive only. A standard meeting that escalates one record writes that record to the restricted drive, which is why a meeting that might escalate runs under an authorized operator from the start.

Tool: Granola MCP (get_meeting_transcript) plus the AI agent.
Output: canonical records written to the matching Drive locations.

### Step 5. Human review gate

Open the saved records. Review every record where review_status is needs_review.

- A general operator reviews standard records only.
- A function member reviews that function's confidential records.
- An authorized reviewer reviews restricted records.
- The reviewer is never the person who ran the extraction.

For each flagged record, take one action:

| Action | What to do |
|---|---|
| Approve | Set review_status to reviewed. |
| Edit | Correct the source_quote, owner, title or any field. Set review_status to reviewed. |
| Reject | Delete the record. |
| Lower sensitivity | An authorized reviewer only. Lower the label and log the change. |

Tool: Google Drive.
Output: reviewed records with no remaining needs_review.

### Step 6. Run /pmo-status for an audience

Invoke the status summary for a named audience:

```
/pmo-status for {workstream}, {reporting period}, audience [internal, account, sales, leadership or allowlist]
```

The agent reads the reviewed records, drops every record the audience does not read, and produces a summary with health, decisions, actions, risks and dependencies, plus an audit footer. A withheld record never appears, in full or in paraphrase. Restricted items shown to leadership carry roles in place of names.

Tool: the AI agent.
Output: an audience-scoped status summary in Markdown.

### Step 7. Save the status summary

Save the summary to the location that matches its audience.

- internal audience to AgenticOps/status/{workstream}/{yyyy-mm-dd}-status.md
- function or leadership audience to the matching permissioned drive

Preserve the audit footer exactly. Do not edit the footer after saving.

Tool: Google Drive.
Output: a published status summary with an audit trail.

### Step 8. Distribute, optional

Share the status summary link with the matching audience. Never share raw records. Never send a summary to a wider audience than the one it was scoped to.

## 6. Governance

The governance rules, the sensitivity tiers and the access model live in the companion Governance document. Follow them on every run.

## 7. Roles

| Role | Responsibility |
|---|---|
| General operator | Runs standard meetings, Steps 1 to 4 and 6 to 7. Any team member after a 15-minute walkthrough. |
| Function operator | Runs confidential meetings for that function. |
| Authorized operator | Runs restricted meetings end to end. A member of the restricted drive. |
| Reviewer | Runs Step 5. Matches the tier. Never the person who ran the extraction. |

## 8. Success test

A team member other than you runs a standard meeting end to end, from Granola capture to a published internal status summary, without your help. A general operator cannot open a restricted record. An internal-audience summary built from a mixed record set shows no restricted content. If only you can run it, or if the access tests fail, the leave-behind has failed.
