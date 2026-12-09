# Tool limits for the PMO skills

Each skill declares `allowed-tools` in its frontmatter. This is a **pre-approval**, not a
restriction. It lets the listed tools run without a permission prompt while the skill is
active. It does not block any other tool: an unlisted tool is still available and simply
prompts under your normal permission settings. Do not describe it as a security boundary.

## What each skill pre-approves

| Skill | Pre-approved |
|---|---|
| pmo-workflow | Read, Glob, Grep |
| pmo-extract | Read, Glob, Grep, `file_source.py list`, `file_source.py read`, `meeting_record.py validate` |
| pmo-status | Read, Glob, Grep, `meeting_record.py eligible` |

All of these are read-only. Deliberately **not** pre-approved, so each one prompts:

- `meeting_record.py write`, `update`, `render`: you see the destination path before a file is created.
- Write and Edit: a status summary is saved only after you confirm the destination.
- Every connector tool (Drive, Slack, mail, Granola). Sending or publishing is never implied.

`tests/test_skills.py` fails if a skill's pre-approvals widen beyond this list, or if the
`invocation` flags change.

## Hard limits belong in your settings

If a tool must never run, deny it in your Claude Code permission settings (`permissions.deny`),
because pre-approval cannot do that. Deny the send and publish tools of the connectors you
have installed, using the exact tool names your client lists for them.

## Things to know

- Pre-approval applies when the skill runs. In an unattended `claude -p` run, a project skill's
  `allowed-tools` takes effect even in a folder you have not trusted, which is one reason this
  list is kept short.
- Skills delivered by an MCP server have their frontmatter fields ignored by Claude Code.
- Other hosts may ignore unknown frontmatter. The RW3 deployment loads skills through
  Antigravity; whether it honours `allowed-tools` is untested. Treat the field as harmless
  there, not as protection.

Source: https://code.claude.com/docs/en/skills (the `allowed-tools` field).
