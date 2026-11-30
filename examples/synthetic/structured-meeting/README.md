# Single-file synthetic exercise

All names and facts here are fictional. Install the root requirements.txt first.
From the repository root:

```text
python examples/synthetic/structured-meeting/demo.py --output /approved/temp/demo.md
python scripts/meeting_record.py validate /approved/temp/demo.md --source-config examples/synthetic/structured-meeting/source.json
python scripts/meeting_record.py eligible /approved/temp/demo.md --audience internal
```

Exactly one meeting .md is produced, with six record types and generated tables.
The status reader prints eligible records as JSON on stdout; it creates no file.
The source.json here is a checked-in synthetic reader configuration, not an output sidecar.
The real tests also exercise history, review invalidation, source mismatches and denied publication.
