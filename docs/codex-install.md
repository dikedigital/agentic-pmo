# Codex setup v0.3

The original skills and references are the maintained source. configure_codex.py bundles standalone
Codex copies into .agents/skills. It translates invocation syntax and can add the file-source/local
management profile. The installed extraction skill handles ordinary transcript notes/action requests.

## Setup and integrity

Install requirements.txt into your approved Python environment (PyYAML is needed by meeting_record.py).
The installer itself uses only Python's standard library.

```text
python -m pip install -r requirements.txt
python scripts/configure_codex.py
python scripts/configure_codex.py --check
```

To install for another workspace using its external source configuration:

```text
python scripts/configure_codex.py --dest /approved/workspace/.agents/skills --source-config /approved/workspace/pmo-source.local.json --report /approved/workspace/installation.local.json
```

The local profile defaults are in local-profile.md. Source config/data and installation reports stay
outside the method/code checkout and installed skills. No connectors or publication rights are created.

## Upgrading known installations

Before changing sources, save a current installation report with --report. After reviewing source
changes, use --upgrade-from <that-report> when installing. It only replaces older files whose byte
hashes still match that report; other local edits are refused. Every file is preflighted before writes.
The report's destination must match --dest. Choose a new destination if no trusted baseline exists.
--check is read-only, verifies current expected content and cannot be combined with upgrade/report.

## Use

For a synthetic first run, use examples/synthetic/structured-meeting/transcript.txt. Explicitly supply
the generic demo context, approved fictional roster, operator and a temporary output destination.
See its README for a one-file write/validate/update/status exercise.

For real meetings, read the transcript through file_source.py, prepare the canonical mapping,
and use meeting_record.py write/update. One .md includes YAML front matter plus summary, action,
decision, risk, assumption and dependency tables. Run validate with --source-config. No JSON sidecar.

Status summaries are separate, requested outputs. pmo-status consumes structured front matter through
eligible and preserves audience/review gates. Plain notes/old JSON remain historical until explicitly
converted against their transcripts. Reopen the workspace if skill discovery caches old descriptions.

## Checks

```text
python -m unittest discover -s tests -v
python scripts/configure_codex.py --check
```

The record validator checks schema, provenance/quotes when a source config is provided, ID/reference
integrity, review fingerprints and generated-body consistency. It cannot establish ACL membership
or semantic extraction accuracy. Codex skill-creator's quick_validate.py can check installed skill
front matter. Neither validator grants permission for external writes.
