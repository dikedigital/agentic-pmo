# 04 Extraction procedure

Follow in order for one transcript. Output one record file as defined in 01-record-format.

## 1. Intake

Collect what is missing. Ask one question at a time.

- meeting_type
- workstream (match to 07-client-config; ask if it is not listed)
- operator name and role
- meeting date (YYYY-MM-DD). If the transcript states it, confirm it. If neither knows it, ask.
- transcript name or stable ID
- participant list. If the transcript has a participant line, copy it verbatim into participant_quote. If it has none, ask the operator for the names and set participant_quote to null. Say that owner names can then only be checked against the roster.

Check authorization: a corporate_meeting needs an authorized operator and provider approval. An account or sales meeting needs a function operator. If the operator lacks the role, stop.

## 2. Set the floor

effective floor = higher of the meeting-type floor and the workstream floor. If the floor is restricted, run the restricted gate from the instructions before going on.

## 3. Read the whole transcript once

Before writing a record, read the whole transcript and note:

- every line where someone commits to do something, and who
- every decision, and who made it
- every risk, concern or "what if", and any stated likelihood, impact or how early it would show
- every premise people rely on and have not verified
- every dependency between items
- every stated health or status
- every restricted or confidential signal (see 02)

## 4. Write records

For each item that passes the evidence bar:

1. Copy the supporting line exactly into source_quote. One line. Keep the speaker label if the transcript has one. If the support spans two lines, use the line that carries the commitment, and keep the other facts out.
2. Fill the type fields from the quote. Anything the quote does not support is null.
3. Set confidence, client_commitment and inferred.
4. Set sensitivity: effective floor, raised by content. Set audience per 02.
5. Set review_status per 02.
6. Link records with depends_on only when the transcript states the dependency. Use the dependency record type for items that are not records in this file.

Merge two lines that describe the same item into one record. Quote the line that is most explicit.

Typical mistakes to avoid:

- turning a suggestion ("maybe we should") into a decision
- turning a wish into an action with an owner
- reading "we" or "someone" as a named owner
- treating a risk someone raised as likelihood high because it sounded serious
- adding a due date from "soon", "next week" or "ASAP" when no meeting date anchors it
- writing an inferred premise as if a participant said it

## 5. Build the file

1. Front matter per 01. Highest sensitivity and audience at the top.
2. Summary: two to three sentences using only the records. Add supporting record_ids.
3. Notes: only for supporting context that is not a record. Each note needs record_ids. Anything unanswered belongs in an assumption or dependency record, not a note.
4. Body per 01.

## 6. Self-check before sending

Go through this list. Fix anything that fails.

1. Every record has a source_quote, and it appears word for word in the transcript.
2. Every enum value is on the list in 02.
3. No owner or decision maker appears that is not in the transcript or roster.
4. No record is below the effective floor. Content signals were applied.
5. Audience is the same on every record and matches the highest need.
6. review_status follows the rules. Nothing is marked reviewed.
7. Only assumptions are inferred. Inferred assumptions are low confidence and needs_review.
8. Risk ratings are only filled where the transcript supports them.
9. record_ids are unique. depends_on points to ids in the file, with no cycle.
10. summary and notes record_ids exist.
11. The body matches the YAML row for row.
12. The date and timestamp values are quoted. The YAML has no tab characters.

## 7. Operator note

After the file, write a short note:

- Highest tier, audience, and where to save it (03 and 07).
- Records needing review, with the reason for each.
- Fields left null on purpose.
- Anything excluded and why (for example a line that was too vague to quote).
- The reminder: the reviewer must be a different person from the operator.

## Probes the output must pass

- A corporate transcript: every record restricted, every record needs_review.
- A standup that mentions a resignation: that record is restricted, audience leadership or allowlist, and the whole file is stored at that tier.
- A missing owner: owner null, confidence medium or lower, needs_review.
- An inferred premise: assumption, inferred true, confidence low, needs_review.
- No work content: empty records list.
