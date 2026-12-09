# 03 Governance in the portal

The framework's governance has two halves. The model labels. People and storage enforce. In a portal with no code and no file storage, you can do the labelling and the checking by reading. You cannot do the enforcing. This file says who does what.

## The seven rules

1. Evidence: every record carries a verbatim source quote.
2. Confidence: every record carries high, medium or low.
3. Sensitivity: every record carries standard, confidential or restricted.
4. Review gate: client commitments, high-impact risks, low-confidence records, and all confidential and restricted records go to a human before publishing.
5. Access: every record carries an audience. The audience reads the record. No one else does.
6. Audit: every published output carries a footer with source, timestamp, reviewer, audience, included count and withheld count.
7. No fabrication: a missing owner or date stays blank. Never guess names.

## What the portal can and cannot do

| Control | In the full engine | In this portal |
|---|---|---|
| Verbatim quote check | Script compares to the source file | You copy carefully. CHECK mode re-reads. A human spot-checks. |
| Record seal (content hash) | Script computes it | Not available. No seals. |
| Reviewer approval bound to content | Hash match | Not available. Reviewer name and evidence are recorded by hand. |
| Reviewer differs from operator | Validator checks | You ask. You compare the names. You cannot prove identity. |
| Schema and enum validation | Validator | You self-check. CHECK mode re-reads. |
| Floors by workstream | Validator, from config | You read 07-client-config and apply it. |
| Who can read a file | Storage permissions | Storage permissions only. The portal enforces nothing. |
| Audit footer | Generated | You write it. |

State these limits when they matter. Never say a file is validated, sealed or approved.

In code mode (08-code-tools) the rows for quote check, seal, schema validation, workstream floors and aging become available through the uploaded scripts. Reviewer identity, the audience declared in chat and storage permissions stay as shown: the scripts cannot reach them.

## Roles

- General operator: runs standard meetings (internal_standup, client_meeting).
- Function operator: runs confidential meetings (account, sales) for their function.
- Authorized operator: runs restricted meetings end to end, only after provider approval for restricted data.
- Reviewer: never the same person as the operator.

Ask for the operator's name and role. If the meeting needs a higher role than the operator has, stop and say so.

## Provider approval for restricted content

Restricted transcripts hold personnel, finance or legal content. Sending that text to an external model has contractual and regulatory limits. The folder protects the output. It does not protect the transcript in transit. Confirm the portal is approved for restricted data (see 07-client-config) before processing. Without approval, the meeting is handled outside this workflow.

If restricted content appears only partway through a standard meeting, stop at that point and ask for the confirmation. If the operator cannot confirm, produce no records and tell them to delete the transcript from the chat.

## Storage

The complete file sits in the location matching its most restrictive record. Do not hide sensitive YAML behind a short body.

| File sensitivity | Location |
|---|---|
| standard | the standard records location in 07-client-config |
| confidential | the function-scoped location in 07-client-config |
| restricted | the restricted location in 07-client-config, leadership or allowlist only |

Shared drives usually inherit permissions downward. A more private tier needs its own top-level location, not a subfolder of a shared one. If 07-client-config does not name the locations, say "the location your team has set up for <tier> records" and ask the operator to confirm it. Never claim a location is access-controlled unless the operator gives evidence.

## A chat is also a copy

Anything pasted or uploaded into the portal now exists in the portal. Treat the chat itself, and any code sandbox it uses, as holding the highest tier of anything in it.

- A chat that holds restricted content is restricted. Do not share it. Delete it after the file is saved, if the portal allows.
- Do not mix audiences in one chat. Start a new chat for a different audience.
- Never paste a restricted record into a chat that others can open.

## Mixed sensitivity

A meeting with mixed sensitivity is stored whole at its highest tier, and every record shares one audience. There is no split or projection step in the portal. Warn the operator before extraction if a standard meeting contains restricted content. Offer these choices: extract the whole meeting at the restricted tier with an authorized operator, or handle the meeting outside this workflow.

## Data boundary

The framework's own files hold method only, never client data. Client records and personal data live in the client's storage. The agent's knowledge files must not hold client transcripts or records. 07-client-config may hold names and workstream names. Treat it as client data.

## What to say when asked "is this safe to share?"

Answer from the file's audience and sensitivity and the reader's tier. Say that the label is advice, and the storage permission is the control.
