# Synthetic examples

Safe-to-publish sample transcripts and expected outputs. No client data.

Every name, client and product below is fictional. The set is modeled on real
workflow runs, then fully anonymized. It doubles as a regression fixture: the
same input should produce the same shape of output across versions.

The fictional world is **Meridian Learning**, a company running an e-learning
platform. Recurring cast: Alex Rivera (PM and reviewer), Marek Kowalski, Karol
Nowak, Sam Chen, Dan Brooks, Nia Okafor, Omar Haddad. Fictional clients: Atlas
Consulting, Riverside University, Northbay, Harbor, Delta Retail.

## Contents

| Folder | Input | Output | Shows |
|---|---|---|---|
| `internal-standup/` | `transcript.md` | `records.json` | A standard-tier standup: actions, a dependency chain, and one `needs_review` risk. The full extract shape with `source_quote`, `confidence` and `review_status` on every record. |
| `weekly-status/` | (rolled up from records) | `status-internal.md` | The status output for an internal audience, including the audit footer with source meetings, reviewer and withheld count. |
| `confidential-escalation/` | — | `records.json` | The escalation mechanism: a record that starts at the standard tech floor but content escalates it to `confidential`, audience `sales`. Carries the `sensitivity` and `audience` fields and never auto-accepts. |

## How the tiers show up

- **standard** records (the standup) carry no `sensitivity` field and default to the internal audience.
- **confidential** and above carry an explicit `sensitivity` and `audience`, always `needs_review`, and reach only the owning function plus leadership.
- Restricted content never appears here, anonymized or not. Restricted stays out of any repository by rule.

See `references/canonical-schema.md` for field definitions and the sensitivity
and access model these examples follow.
