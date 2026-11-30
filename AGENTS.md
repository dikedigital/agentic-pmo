# Maintaining and using Agentic PMO

For transcript notes/action requests, use the v0.3 skills and single-file contract. A meeting
produces one structured Markdown file with canonical YAML front matter and generated tables;
do not revert to narrative-only notes or add a JSON sidecar. Preserve evidence, sensitivity,
audience and independent review gates. Real client data stays outside this source checkout.

`skills/` and `references/` are authoritative. Rebuild installed Codex skills with
`scripts/configure_codex.py` after source changes; never patch only the generated copies.
Run `python -m unittest discover -s tests -v` and installer integrity checks before delivery.
Record tools require requirements.txt; installer/file-source code remains standard-library only.

Keep generated meeting/status files, local configuration, installation reports, credentials
and validation outputs out of commits. Use only synthetic examples in the repository.
