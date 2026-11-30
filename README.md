# Agentic PMO Workflow (Full)

Current version: **0.3.0**. See [changes](CHANGELOG.md).

Meeting extraction now produces **one structured Markdown file**: canonical YAML front matter plus
generated Actions, Decisions, Risks, Assumptions, Dependencies and evidence/review tables.
There is no JSON sidecar. See the [single-file format](references/single-file-format.md) and
[Codex setup](docs/codex-install.md). Install `requirements.txt` for the Python reader/renderer/validator.
The source records remain authoritative, approvals are invalidated on material edits, and separately
requested status reports consume eligible structured records rather than parsing narrative tables.

Consulting source of truth for a lightweight governed AI-assisted PM workflow. This repo holds the complete solution. The public repo ships a curated subset of this one.

## What this is

A portable method for turning meeting transcripts into trusted PM records and status reports. Three parts stay constant across clients:

- the canonical record model
- the reasoning prompts
- the governance rules

Source tools and output surfaces change per client. The core does not.

## Repo structure

```
skills/             slash-command skills: pmo-workflow, pmo-extract, pmo-status
references/         the canonical schema and the governance and operating procedure
adapters/           swappable integrations per source and surface (Granola, Google Drive, Asana, others)
analytics/          private. historical risk and effort analysis across meetings over time
extensions/         private. domain extensions, starting with IT operations
examples/synthetic/ synthetic transcripts and expected outputs. safe to publish
docs/               boundary rules, export process, versioning notes
LICENSE
.gitignore
README.md
```

## Public and private boundary

The public repo is a snapshot export of this one, minus the consulting moat. Define every file as public or private once. Do not maintain two codebases.

Public, ships with articles:

- the canonical schema
- the governance rules and the operating procedure
- the base extraction and status prompts
- synthetic examples

Private, the consulting moat:

- historical analytics across meetings, risk trends and effort estimation
- the database layer and migrations
- automation and scheduling
- multi-source adapters beyond the base three
- the IT operations extension

Rule: a file moves to public only after review. Default is private.

## Using the skills

Copy `skills/` into `~/.claude/skills/` for personal use, or into a project `.claude/skills/` to share with a team. Keep `references/` beside the skills so the path references resolve. Run `/pmo-extract` after a meeting. Run `/pmo-status` weekly.

## Versioning

Tag every release with semantic versioning, starting v0.1.0. Each client deployment pins a tag. A pinned tag makes every client claim auditable. You know which version ran where and when.

## Data boundary

This repo holds method and code, never client data. No transcripts, no records, no names, no commitments. Client data lives in each client's own storage. Synthetic data only in `examples/`.

## Roadmap

- Phase 1, now: manual run, base three adapters, human review gate.
- Phase 2: automate the highest-friction step, task creation.
- Phase 3: historical analytics and the database layer.
- Phase 4: the IT operations extension.

## License

This repo is proprietary. All rights reserved. The public export carries an open license chosen at export time, for example MIT for code and CC-BY for docs.
