# Use this repository in Codex

Install requirements.txt and run `scripts/configure_codex.py` to build the three
self-contained Codex skills in `.agents/skills/`. Use `$pmo-workflow`,
`$pmo-extract` and `$pmo-status`; extraction produces one structured Markdown file.

See [Codex setup and usage](docs/codex-install.md) for a synthetic first run,
Windows/macOS commands, optional installation into another workspace, and the
compatibility adjustments.

This is an additive Codex package. The original Claude skills, reference
documents, README and `.gitignore` are unchanged. Live integrations still need
configuration; the supplied skills support manual drafts.
