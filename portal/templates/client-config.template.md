# 07 Client config (TEMPLATE)

Fill this in, save it as `07-client-config.md`, and upload it with the other knowledge files. Keep the filled copy OUT of the repository (use `portal/local/`, which is ignored by git). It holds client names, so treat it as client data.

Delete every line of guidance and every example row before uploading. The agent treats everything here as fact.

Config status: TEMPLATE. Replace this line with `Config status: FILLED, <date>, owner <name>` when done.

## Engagement

- Client name:
- Engagement or project name:
- Date this config was last confirmed:
- Config owner (who updates it):

## Roster

People the agent may name as owners, decision makers or participants. The agent will not invent names beyond this list and the transcript.

| Name | Role | Organisation | Operator tier | Notes |
|---|---|---|---|---|
| (example) Dana Whitfield | PMO lead | Consultancy | general operator | can run standard meetings |
| (example) Priya Nair | Delivery manager | Client | reviewer | reviews standard records |

Operator tier is one of: general operator, function operator (name the function), authorized operator (restricted work), reviewer, leadership reader, allowlist member.

## Workstreams and floors

Each workstream has a minimum sensitivity. The effective floor is the higher of this and the meeting-type floor.

| Workstream | Floor (standard, confidential or restricted) | Who may operate it |
|---|---|---|
| (example) Checkout Migration | standard | general operator |
| (example) Commercial Terms | confidential | function operator, Sales |
| (example) Executive Planning | restricted | authorized operator |

If a workstream is not in this table, the agent asks the operator and, if still unknown, applies confidential.

Code mode reads this JSON block, so keep it identical to the table above. Workstream names must match the names used in records exactly. Delete the example entries and list yours.

```json
{
  "Checkout Migration": "standard",
  "Commercial Terms": "confidential",
  "Executive Planning": "restricted"
}
```

## Reader groups

Who sits in each audience. Write names or the group name used in the client's directory.

| Audience | Members |
|---|---|
| internal | |
| account | |
| sales | |
| leadership | |
| allowlist | |

An empty allowlist means restricted-top content has no valid reader. The agent will stall on it. That is the safe failure.

## Storage locations

Where complete record files and reports are saved. The agent tells operators these by tier.

| Tier | Location (name or path pattern) | Who has access |
|---|---|---|
| standard | | |
| confidential | | |
| restricted | | |

File name pattern: `{yyyy-mm-dd}-{meeting-title-kebab}.md`.

## Approvals

State plainly what has been approved. The agent relies on this for the restricted gate. If a line is blank or unclear, the agent treats it as NOT approved.

- This portal agent is approved for standard client data: yes / no (approved by, date, reference)
- This portal agent is approved for confidential data: yes / no (approved by, date, reference)
- This portal agent is approved for restricted data (personnel, finance, legal): yes / no (approved by, date, reference)

## Local rules

Anything the client requires beyond the framework: naming rules, retention, review turnaround, banned content, required wording. One bullet each.

-
