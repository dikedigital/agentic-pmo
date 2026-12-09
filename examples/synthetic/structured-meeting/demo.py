"""Generate exactly one synthetic meeting .md at an explicitly selected path."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import file_source
import meeting_record as mr


def document():
    directory = Path(__file__).resolve().parent
    source = file_source.read_source(directory, "transcript.txt")
    stamp = "2026-01-05T12:00:00+00:00"
    def record(number, kind, quote, **fields):
        return dict(record_id=f"demo-{number:03d}", record_type=kind,
                    source_meeting_id=source["source_meeting_id"],
                    meeting_type="internal_standup", sensitivity="standard", audience="internal",
                    source_quote=quote, confidence="high", review_status="auto_accepted",
                    extracted_at=stamp, client_commitment=False, inferred=False, **fields)
    records = [
        record(1, "action", "Alex Morgan: I will verify the package before January 8.",
               title="Verify the package", owner="Alex Morgan", due_date="2026-01-08",
               status="blocked", blocker="Token access", depends_on=["demo-005"]),
        record(2, "decision", "Blair Chen: We decided to deploy audit mode first.",
               statement="Deploy audit mode first", made_by="Blair Chen", rationale=None),
        record(3, "risk", "Casey Rivera: The vendor may delay token access.",
               description="Vendor token access may be delayed", category="delivery",
               likelihood="medium", impact="medium", owner="Casey Rivera", mitigation=None),
        record(4, "assumption", "Alex Morgan: We assume the sandbox mirrors production; I will validate that.",
               statement="The sandbox mirrors production", validation_owner="Alex Morgan",
               validation_date=None, validation_status="pending"),
        record(5, "dependency", "Blair Chen: Package verification depends on token access.",
               from_item="Package verification", on_item="Token access", dependency_type="vendor", status="open"),
        record(6, "status", "Casey Rivera: Delivery is amber until access arrives.",
               workstream="demo", period="2026-01-05", health="amber", narrative="Delivery awaits token access."),
    ]
    return dict(schema_version="0.3", document_type="meeting_record", profile="generic",
                workstream="demo", operator="synthetic-operator", extracted_at=stamp,
                publication_status="draft", audience="internal", sensitivity="standard",
                workstream_floor="standard",
                meeting=dict(source_meeting_id=source["source_meeting_id"], title="Demo sync",
                             date="2026-01-05", meeting_type="internal_standup",
                             participants=[dict(name=name, role=None) for name in
                                           ("Alex Morgan", "Blair Chen", "Casey Rivera")],
                             participant_quote="Participants: Alex Morgan, Blair Chen, Casey Rivera"),
                sources=[dict(source_meeting_id=source["source_meeting_id"], path=source["relative_path"],
                              sha256=source["sha256"])],
                summary=dict(text="Audit-mode deployment is agreed; package verification awaits token access.",
                             record_ids=["demo-001", "demo-002", "demo-005"]), notes=[], records=records,
                storage=dict(audience="internal", sensitivity="standard", permissions_verified=False,
                             permission_evidence=None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output; existing files are preserved")
    data = mr.prepare(document())
    problems = mr.validate(data, Path(__file__).with_name("source.json"))
    if problems:
        raise SystemExit("; ".join(problems))
    mr.atomic_write(args.output, mr.serialize(data))
    print(args.output.resolve())


if __name__ == "__main__":
    main()
