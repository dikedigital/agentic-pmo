# Local management profile

This user-approved profile applies only to the configured local instance.
It overrides the original workflow's meeting-type options, sensitivity floors,
default audience and external roster requirement. The original generic floors
and audience rules remain available for other installations; the v0.3 storage
format is shared across both profiles.

## v0.3 meeting output

New extraction writes one structured Markdown file with profile `management`,
audience `management`, canonical YAML records and generated readable tables.
Use the single-file format and validator; no JSON sidecar. This serialization
change does not relax participant evidence, null-owner handling, sensitivity,
review, or destination requirements. Separately requested status reports read
eligible records from front matter; legacy notes/JSON are not silently promoted.

## Meeting types

Only `internal_standup` and `corporate_meeting` are supported. Use an explicit
meeting type in the transcript or supplied by the user. If unclear, ask which
of these two applies. Do not offer client, account or sales meetings in this
instance, or guess the type from a filename.

## Sensitivity

The starting floor is always `standard`, for both meeting types and all
workstreams. A corporate meeting does not automatically start as restricted.
Content can still raise an individual record to confidential or restricted.
Apply the existing content signals and review requirements; a floor is not a
fixed classification or a sensitivity cap. Operator/provider requirements
follow actual content sensitivity rather than the corporate meeting label.

## Audience

Use the local audience value `management` for new records and reports. This
replaces the default internal/account/sales/leadership audience mapping in the
original schema for this local instance. Management reports include eligible
records explicitly assigned to management and with completed review gates.
Do not automatically include legacy records labelled internal, account, sales,
leadership or allowlist; obtain an explicit audience mapping before reuse.

Restricted records still require authorized review and an appropriate approved
destination before publication. Replace personal names with stated roles in
restricted report narrative; if no role is given, use a neutral reference such
as "a participant" rather than inventing a role. A management audience label
does not establish storage permissions or authorize wider distribution.

## Approved roster

The transcript's explicit participant/attendee list is the approved roster for
that meeting. No external `roster.md` or separate roster approval is required.
Preserve names as listed and retain the participant-list excerpt as evidence.
Names elsewhere in the dialogue and speaker labels do not automatically add
people to the roster. If there is no clear participant list, ask for it rather
than constructing one from mentions.

Resolve owners and decision makers only against that roster. Keep missing,
ambiguous or unlisted people null, lower confidence and flag the record for
review; preserve the original assignment quote in the extraction evidence.
Do not infer roles or resolve ambiguous initials without supporting evidence.
The participant list identifies people for extraction; it does not grant them
management audience membership, reviewer authority or access permissions.

## Local configuration

Add this object to the existing external `pmo-source.local.json`:

```json
{
  "workflow": {
    "meeting_types": ["internal_standup", "corporate_meeting"],
    "sensitivity_floor": "standard",
    "audience": "management",
    "roster_source": "transcript_participants"
  }
}
```

Reconfigure with `--source-config` as described in the file-source guide. The
installer validates the profile and bundles this reference into the local
skills. Do not repeat setup questions for these already configured defaults.
Workstream identity, operator identity, reviewer and publication destination
remain run-specific inputs when needed; their permissions are not inferred.
