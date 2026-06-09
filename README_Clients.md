# Client Implementations

Per-client deployment records for the agentic PMO workflow. This repo holds configuration and per-client code, never client data.

## What lives here

- one folder per client under `clients/`
- a config file per client, from the template
- a per-client changelog
- per-client prompt or adapter overrides, code only

## What never lives here

- transcripts, meeting records, status outputs
- client employee names or rosters
- credentials, tokens, API keys
- any personal data

Client data and personal data live in the client's own storage. This repo points to the location and never holds the content.

## Onboard a new client

1. Copy `clients/_TEMPLATE/` to `clients/<client-key>/`.
2. Fill `config.yaml`. Pin `skill_version` to a tag from the full repo.
3. Record the authorization reference. A link to the written approval, not the approval text.
4. Set adapter targets: source, storage path, task tool.
5. Store the roster and workstream list in the client's own storage. Point to them from the config.
6. Run the workflow from the pinned skill version.

## Why pin a version

Each client runs a known release. When you report results, you know which version produced them. This makes every testimonial and every consulting claim auditable.

## Structure

```
clients/
  _TEMPLATE/
    config.yaml
    CHANGELOG.md
  rw3-culturewizard/
  savor/
README.md
.gitignore
```

Keep a short CHANGELOG.md per client. Log the deploy date, the skill version and any per-client override. One line per change.
