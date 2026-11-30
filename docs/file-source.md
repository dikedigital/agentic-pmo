# File-based transcript source

The local instance can read `.md`, `.markdown`, `.txt` and `.docx` transcripts
from a directory instead of Granola. Local paths, mapped drives and UNC shares
use the same reader, with the Windows account's existing file permissions.
The reader never edits source files and does not connect to an MCP server.

## Source configuration

Keep the local configuration outside the source checkout and installed skills.
For this workspace, `pmo-source.local.json` lives at the workspace root beside
`Transcripts/` and the nested `agentic-pmo/` checkout:

```json
{
  "directory": "Transcripts",
  "recursive": false,
  "text_encoding": "auto"
}
```

Relative directories resolve against the configuration file's location.
An absolute mapped drive or UNC path can also be used; JSON requires escaping
backslashes, for example `"\\\\server\\share\\Transcripts"`.
The directory must already exist and be accessible. Connection and permission
errors are reported rather than treated as an empty folder.

## List and read

Run the helper with Python 3. On Windows with the Python launcher:

```powershell
py -3 scripts\file_source.py --config '..\pmo-source.local.json' list
py -3 scripts\file_source.py --config '..\pmo-source.local.json' read 'Meeting.docx'
```

Use the bundled Python executable when the launcher is unavailable. Pass
`--root <directory>` instead of `--config` for a one-time directory, or set
`PMO_SOURCE_CONFIG` to the configuration file path. Add `list --recursive` to
include subdirectories. Word's `~$` temporary files and directory links are
excluded. Select one listed file for extraction rather than combining meetings.

Reads return JSON with `text`, stable `source_meeting_id`, source path, modified
timestamp and a content SHA-256. Moving or renaming a file changes its identity;
editing it keeps its identity and changes the content hash. No meeting date,
meeting type, owner or workstream is guessed from a filename.

Text supports UTF-8, UTF-16/32 with a BOM, and Windows-1252 fallback. The detected
encoding is reported; fallback produces a warning. Use `read --encoding <name>`
for a known different encoding. Markdown remains plain source text.

Word extraction includes body paragraphs and tables in document order, then
headers, footers, footnotes and endnotes. Inserted text is included; deleted
tracked text is excluded. Formatting, images, comments and OCR are not included.
An image-only or encrypted document produces an error. File size and extracted
Word XML are limited to 32 MiB. Source quotes should match the returned text.

## Enable for a local Codex instance

From the repository root, install the file-source variant to the workspace's
skills directory, supplying the external configuration file:

```powershell
py -3 scripts\configure_codex.py --dest '..\.agents\skills' --source-config '..\pmo-source.local.json'
py -3 scripts\configure_codex.py --dest '..\.agents\skills' --source-config '..\pmo-source.local.json' --check
```

The variant bundles this reader and guide into each local skill. It replaces
Granola acquisition instructions for this instance. The repository's generic
Codex copies and original Claude content remain unchanged. PM review,
sensitivity and audience rules still apply; source file permissions do not
configure publication destinations.
