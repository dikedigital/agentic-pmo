"""Read, validate, render and update single-file PMO meeting records (v0.3).

Canonical YAML front matter is authoritative. No JSON sidecar is generated.
The CLI's JSON responses go to stdout for orchestration/status consumption only.
"""
import argparse
from copy import deepcopy
from datetime import date, datetime, timezone
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sys
import tempfile

try:
    import yaml
except ImportError:
    raise SystemExit("PyYAML is required: install this project's requirements.txt")

from file_source import read_source, source_settings

VERSION = "0.3"
LIMIT = 8 * 1024 * 1024
TYPES = {"action", "decision", "risk", "assumption", "dependency", "status"}
TIERS = {"standard": 0, "confidential": 1, "restricted": 2}
AUDIENCES = {"internal", "account", "sales", "leadership", "allowlist"}
# Reader hierarchy from references/governance.md: leadership and allowlist read every tier,
# a function reader reads its own tier plus internal, an internal reader reads internal only.
READS = {"internal": {"internal"}, "account": {"internal", "account"}, "sales": {"internal", "sales"},
         "leadership": AUDIENCES, "allowlist": AUDIENCES}
STALE_DAYS = 14
OPEN_ACTION = {"open", "in_progress", "blocked"}
MEETINGS = {"internal_standup", "client_meeting", "account_meeting", "sales_meeting", "corporate_meeting"}
ENVELOPE = {"record_id", "record_type", "source_meeting_id", "meeting_type", "source_quote",
            "confidence", "sensitivity", "audience", "review_status", "extracted_at"}
REVIEW_KEYS = {"review_status", "reviewed_by", "reviewed_at", "review_evidence",
               "reviewed_content_sha256", "content_sha256", "history", "extracted_at"}


class RecordError(ValueError):
    pass


class StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent) or getattr(self.peek_event(), "anchor", None):
            raise RecordError("YAML anchors and aliases are not supported")
        return super().compose_node(parent, index)


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str) or key in result:
            raise RecordError("YAML mapping keys must be unique strings")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def now():
    return datetime.now(timezone.utc).isoformat()


def load_yaml(text):
    if len(text.encode("utf-8")) > LIMIT:
        raise RecordError("Meeting document exceeds 8 MiB")
    try:
        data = yaml.load(text, Loader=StrictLoader)
        # Reject implicit dates, sets, binary values and non-JSON values.
        json.dumps(data, allow_nan=False)
    except (yaml.YAMLError, TypeError, ValueError) as exc:
        raise RecordError(f"Invalid JSON-compatible YAML (quote dates/timestamps): {exc}") from exc
    if not isinstance(data, dict):
        raise RecordError("Document must be a mapping")
    return data


def read_document(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise RecordError("No structured front matter; legacy notes require explicit conversion")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise RecordError("Unterminated YAML front matter")
    return load_yaml("".join(lines[1:end])), "".join(lines[end + 1:]).lstrip("\r\n")


def fingerprint(record):
    material = {k: v for k, v in record.items() if k not in REVIEW_KEYS}
    return hashlib.sha256(json.dumps(material, sort_keys=True, ensure_ascii=False,
                                     allow_nan=False).encode("utf-8")).hexdigest()


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def iso_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def timestamp(value):
    try:
        return nonempty(value) and datetime.fromisoformat(value.replace("Z", "+00:00")).utcoffset() is not None
    except ValueError:
        return False


def review_required(record):
    person_field = {"action": "owner", "risk": "owner", "decision": "made_by",
                    "assumption": "validation_owner"}.get(record.get("record_type"))
    return (record.get("sensitivity") in {"confidential", "restricted"}
            or record.get("confidence") == "low"
            or record.get("client_commitment", False)
            or record.get("inferred", False)
            or (record.get("record_type") == "risk" and record.get("impact") == "high")
            or bool(person_field and not record.get(person_field)))


def validate(data, source_config=None, check_seals=True, floors=None):
    errors = []

    def require(condition, message):
        if not condition:
            errors.append(message)

    require(data.get("schema_version") == VERSION, "schema_version must be 0.3")
    require(data.get("document_type") == "meeting_record", "document_type must be meeting_record")
    require(data.get("profile") == "generic", "profile must be generic")
    for key in ("workstream", "operator", "extracted_at", "audience"):
        require(nonempty(data.get(key)), f"Missing document {key}")
    require(timestamp(data.get("extracted_at")), "Document extracted_at must have a time zone")
    require(data.get("publication_status") in {"draft", "published"}, "Invalid publication_status")
    meeting = data.get("meeting", {})
    sources = data.get("sources", [])
    records = data.get("records", [])
    if not isinstance(meeting, dict) or not isinstance(sources, list) or not isinstance(records, list):
        return errors + ["meeting must be a mapping; sources and records must be lists"]
    for key in ("source_meeting_id", "title", "participant_quote"):
        require(nonempty(meeting.get(key)), f"Missing meeting {key}")
    require(iso_date(meeting.get("date")), "Meeting date must be YYYY-MM-DD")
    require(meeting.get("meeting_type") in MEETINGS, "Invalid meeting_type")
    require(data.get("audience") in AUDIENCES, "Invalid audience")
    participants = meeting.get("participants", [])
    require(isinstance(participants, list) and bool(participants), "Explicit participant list required")
    roster = set()
    for participant in participants if isinstance(participants, list) else []:
        if not isinstance(participant, dict) or not nonempty(participant.get("name")):
            errors.append("Invalid participant")
            continue
        require(participant["name"] not in roster, "Duplicate participant")
        roster.add(participant["name"])
        require(participant["name"] in meeting.get("participant_quote", ""),
                f"Participant absent from participant-list evidence: {participant['name']}")

    source_map = {}
    texts = {}
    for source in sources:
        if not isinstance(source, dict):
            errors.append("Invalid source metadata")
            continue
        source_id = source.get("source_meeting_id")
        require(nonempty(source_id) and source_id not in source_map, "Missing/duplicate source ID")
        source_map[source_id] = source
        require(nonempty(source.get("path")), "Source path required")
        require(isinstance(source.get("sha256"), str) and bool(re.fullmatch(r"[0-9a-f]{64}", source["sha256"])),
                "Source SHA-256 required")
        if source_config:
            try:
                root, _, encoding = source_settings(source_config)
                actual = read_source(root, source.get("path", ""), encoding)
                require(actual["source_meeting_id"] == source_id, "Source identity does not match reader")
                require(actual["sha256"] == source.get("sha256"), "Source hash changed")
                texts[source_id] = actual["text"]
            except (OSError, ValueError) as exc:
                errors.append(f"Source verification failed: {exc}")
    require(meeting.get("source_meeting_id") in source_map, "Meeting source absent from sources")
    if texts and meeting.get("source_meeting_id") in texts:
        require(meeting.get("participant_quote", "") in texts[meeting["source_meeting_id"]],
                "Participant quote is not verbatim source text")

    ids = [r.get("record_id") for r in records if isinstance(r, dict)]
    require(len(ids) == len(records) and all(nonempty(i) for i in ids) and len(set(ids)) == len(ids),
            "Record IDs must be nonempty and unique")
    for record in records:
        if not isinstance(record, dict):
            continue
        prefix = str(record.get("record_id", "record")) + ": "
        require(ENVELOPE <= record.keys(), prefix + "Missing required envelope fields")
        kind = record.get("record_type")
        require(kind in TYPES, prefix + "Invalid record_type")
        require(record.get("source_meeting_id") in source_map, prefix + "Unknown source")
        require(record.get("meeting_type") == meeting.get("meeting_type"), prefix + "Meeting type mismatch")
        require(record.get("sensitivity") in TIERS, prefix + "Invalid sensitivity")
        require(record.get("audience") == data.get("audience"), prefix + "Mixed audiences require separate authorized projections")
        require(record.get("confidence") in {"high", "medium", "low"}, prefix + "Invalid confidence")
        require(record.get("review_status") in {"needs_review", "reviewed", "auto_accepted"}, prefix + "Invalid review_status")
        if record.get("sensitivity") == "restricted":
            require(record.get("audience") in {"leadership", "allowlist"}, prefix + "Restricted content cannot use a broad audience")
        if record.get("sensitivity") == "confidential":
            require(record.get("audience") in {"account", "sales", "leadership", "allowlist"}, prefix + "Confidential content cannot use internal audience")
        require(nonempty(record.get("source_quote")), prefix + "Verbatim source quote required")
        require(timestamp(record.get("extracted_at")), prefix + "Invalid extracted_at")
        if record.get("source_meeting_id") in texts:
            require(record.get("source_quote", "") in texts[record["source_meeting_id"]], prefix + "Quote is not verbatim")
        for flag in ("client_commitment", "inferred"):
            require(isinstance(record.get(flag), bool), prefix + f"{flag} must be explicitly true/false")
        if kind != "assumption":
            require(not record.get("inferred"), prefix + "Only assumptions may be explicitly model-inferred")
        for key in ("owner", "made_by", "validation_owner"):
            if key in record:
                require(record[key] is None or record[key] in roster, prefix + f"{key} must resolve to approved roster or null")
        for key in ("due_date", "validation_date"):
            if key in record:
                require(record[key] is None or iso_date(record[key]), prefix + f"{key} must be an ISO date or null")
        type_fields = {
            "action": ("title", "status"), "decision": ("statement",),
            "risk": ("description", "category"), "assumption": ("statement", "validation_status"),
            "dependency": ("from_item", "on_item", "status"),
            "status": ("workstream", "period", "health", "narrative"),
        }
        for field in type_fields.get(kind, ()):
            require(nonempty(record.get(field)), prefix + f"Missing {field}")
        if kind == "action":
            require(record.get("status") in {"open", "in_progress", "blocked", "done"}, prefix + "Invalid action status")
        if kind == "risk":
            require(record.get("category") in {"delivery", "scope", "resource", "client", "technical", "operational"}, prefix + "Invalid risk category")
            for field in ("likelihood", "impact", "detectability"):
                require(record.get(field) is None or record[field] in {"high", "medium", "low"}, prefix + f"Invalid {field}")
        if kind == "assumption":
            require(record.get("validation_status") in {"pending", "validated", "rejected"}, prefix + "Invalid assumption status")
            if record.get("inferred"):
                require(record.get("confidence") == "low", prefix + "Inferred assumptions require low confidence")
            if record.get("validation_status") != "pending":
                require(nonempty(record.get("validation_evidence")), prefix + "Assumption validation evidence required")
        if kind == "dependency":
            require(record.get("status") in {"open", "resolved"}, prefix + "Invalid dependency status")
        if kind == "status":
            require(record.get("health") in {"green", "amber", "red"}, prefix + "Invalid health")
        if kind == "dependency":
            require(record.get("dependency_type") is None or record["dependency_type"] in {"internal", "cross_team", "client", "vendor"}, prefix + "Invalid dependency type")
        refs = record.get("depends_on", [])
        require(isinstance(refs, list) and all(i in ids and i != record.get("record_id") for i in refs), prefix + "Invalid depends_on reference")
        if record.get("review_status") == "auto_accepted":
            require(not review_required(record), prefix + "Record requires human review")
        if record.get("review_status") == "reviewed":
            require(nonempty(record.get("reviewed_by")) and record["reviewed_by"] != data.get("operator"), prefix + "Independent reviewer required")
            require(timestamp(record.get("reviewed_at")) and nonempty(record.get("review_evidence")), prefix + "Review time and evidence required")
            require(record.get("reviewed_content_sha256") == fingerprint(record), prefix + "Review approval does not match content")
        if check_seals:
            require(record.get("content_sha256") == fingerprint(record), prefix + "Unsealed/changed record; use write/update/render")
        history = record.get("history", [])
        require(isinstance(history, list), prefix + "History must be a list")

    # Validate dependency graph references without inventing links from prose.
    graph = {r.get("record_id"): r.get("depends_on", []) for r in records if isinstance(r, dict)}
    def cyclic(node, active, visited):
        if node in active:
            return True
        if node in visited:
            return False
        visited.add(node)
        return any(cyclic(i, active | {node}, visited) for i in graph.get(node, []))
    require(not any(cyclic(node, set(), set()) for node in graph), "Dependency cycle")

    summary = data.get("summary", {})
    require(isinstance(summary, dict), "Summary must be an evidence-linked mapping")
    notes = data.get("notes", [])
    require(isinstance(notes, list), "Notes must be a list")
    for item in [summary] + (notes if isinstance(notes, list) else []):
        if not isinstance(item, dict):
            errors.append("Summary/notes must contain text and record_ids")
            continue
        require(nonempty(item.get("text")), "Summary/note text required")
        refs = item.get("record_ids")
        require(isinstance(refs, list) and all(i in ids for i in refs) and (bool(refs) or not records), "Summary/note references missing or invalid")
    # The entire file, including old revisions, must fit the storage tier.
    sensitivities = [r.get("sensitivity") for r in records if isinstance(r, dict)]
    for r in records:
        if isinstance(r, dict) and isinstance(r.get("history"), list):
            for old in r["history"]:
                if not isinstance(old, dict) or old.get("sensitivity") not in TIERS:
                    errors.append("Invalid history snapshot")
                else:
                    sensitivities.append(old["sensitivity"])
    highest = max((TIERS.get(t, 2) for t in sensitivities), default=0)
    require(data.get("sensitivity") in TIERS and TIERS.get(data.get("sensitivity"), -1) >= highest,
            "File sensitivity must cover every record and history snapshot")
    storage = data.get("storage", {})
    if not isinstance(storage, dict):
        return errors + ["Storage metadata required"]
    require(TIERS.get(storage.get("sensitivity"), -1) >= TIERS.get(data.get("sensitivity"), 2), "Storage tier is too broad")
    require(storage.get("audience") == data.get("audience"), "Storage audience mismatch")
    require(isinstance(storage.get("permissions_verified"), bool), "Storage permission-verification flag required")
    if storage.get("permissions_verified"):
        require(nonempty(storage.get("permission_evidence")), "Storage permission evidence required")
    if data.get("publication_status") == "published":
        require(storage.get("permissions_verified") is True, "Publication requires verified storage permissions")
        require(all(r.get("review_status") != "needs_review" for r in records if isinstance(r, dict)), "Cannot publish pending review records")
    # Effective floor = higher of the meeting-type floor and the workstream floor (governance.md).
    declared = TIERS.get(data.get("workstream_floor"), None)
    require(declared is not None, "workstream_floor must be standard, confidential or restricted")
    if floors is not None:
        configured = TIERS.get(floors.get(data.get("workstream")), None)
        require(configured is not None, "Workstream has no configured floor; add it to the floors config")
        require(declared is not None and configured is not None and declared >= configured,
                "Declared workstream_floor is below the configured floor for this workstream")
        declared = max(declared if declared is not None else 0, configured if configured is not None else 0)
    floor = max({"account_meeting": 1, "sales_meeting": 1, "corporate_meeting": 2}.get(meeting.get("meeting_type"), 0),
                declared if declared is not None else 2)
    require(all(TIERS.get(r.get("sensitivity"), -1) >= floor for r in records if isinstance(r, dict)), "Record below meeting/workstream floor")
    return errors


def cell(value):
    if value is None or value == "":
        return "TBD"
    if isinstance(value, list):
        value = ", ".join(str(i) for i in value) or "None"
    return html.escape(str(value), quote=False).replace("\\", "\\\\").replace("|", "&#124;").replace("\r\n", "\n").replace("\n", "<br>")


TABLES = (
    ("Actions", "action", [("ID", "record_id"), ("Action", "title"), ("Owner", "owner"), ("Due", "due_date"), ("Status", "status"), ("Dependencies", "depends_on")]),
    ("Decisions", "decision", [("ID", "record_id"), ("Decision", "statement"), ("Made by", "made_by"), ("Rationale", "rationale")]),
    ("Risks", "risk", [("ID", "record_id"), ("Risk", "description"), ("Category", "category"), ("Impact", "impact"), ("Owner", "owner"), ("Mitigation", "mitigation")]),
    ("Assumptions", "assumption", [("ID", "record_id"), ("Assumption", "statement"), ("Validation", "validation_status"), ("Owner", "validation_owner"), ("Validate by", "validation_date"), ("Inferred", "inferred")]),
    ("Dependencies", "dependency", [("ID", "record_id"), ("Blocked item", "from_item"), ("Depends on", "on_item"), ("Status", "status")]),
    ("Status", "status", [("ID", "record_id"), ("Workstream", "workstream"), ("Period", "period"), ("Health", "health"), ("Update", "narrative")]),
)


def render_body(data):
    records = data["records"]
    lines = [f"# {cell(data['meeting']['title'])}", "", f"Meeting date: {data['meeting']['date']}  ",
             f"Workstream: {cell(data['workstream'])}  ",
             f"Audience: {cell(data['audience'])} | Sensitivity: {data['sensitivity']} | {data['publication_status']}",
             "", "## Summary", "", cell(data["summary"]["text"]), "",
             "Supporting records: " + cell(data["summary"]["record_ids"]), ""]
    if data.get("notes"):
        lines += ["## Key notes", ""]
        for note in data["notes"]:
            lines += [f"- {cell(note['text'])} ({cell(note['record_ids'])})"]
        lines += [""]
    for heading, kind, columns in TABLES:
        rows = [r for r in records if r["record_type"] == kind]
        if kind == "risk" and any(r.get("detectability") for r in rows):
            # Added only when used, so documents written before v0.3.3 still render identically.
            columns = columns + [("Detectability", "detectability")]
        lines += [f"## {heading}", ""]
        if not rows:
            lines += ["None identified.", ""]
            continue
        lines += ["| " + " | ".join(c[0] for c in columns) + " |",
                  "|" + "|".join("---" for _ in columns) + "|"]
        for record in rows:
            lines += ["| " + " | ".join(cell(record.get(key, [] if key == "depends_on" else None)) for _, key in columns) + " |"]
        lines += [""]
    lines += ["## Evidence and review", "", "| ID | Source quote | Confidence | Review |", "|---|---|---|---|"]
    for record in records:
        lines += [f"| {cell(record['record_id'])} | {cell(record['source_quote'])} | {record['confidence']} | {record['review_status']} |"]
    if not records:
        lines += ["", "No records extracted."]
    lines += ["", "## Audit", "", "Source meetings: " + cell([s["source_meeting_id"] for s in data["sources"]]),
              "", "Source files: " + cell([s["path"] for s in data["sources"]]),
              "", "Generated: " + data["extracted_at"], "", "Operator: " + cell(data["operator"]),
              "", "Reviewed by: " + cell(sorted({r["reviewed_by"] for r in records if r.get("reviewed_by")})),
              "", "Audience: " + cell(data["audience"]), "",
              f"Records: {len(records)} included, 0 withheld in this complete source document; "
              f"{sum(r['review_status'] == 'needs_review' for r in records)} awaiting review.",
              "", "This file includes all canonical records and history. Its complete content requires the stated storage tier. "
              "Readable sections are generated; edit canonical data through the update command.", ""]
    return "\n".join(lines)


def serialize(data):
    return "---\n" + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100) + "---\n\n" + render_body(data)


def prepare(data, previous=None):
    data = deepcopy(data)
    prior = {r["record_id"]: r for r in previous.get("records", [])} if previous else {}
    if previous:
        if previous.get("meeting", {}).get("source_meeting_id") != data.get("meeting", {}).get("source_meeting_id"):
            raise RecordError("Update cannot change the meeting identity")
        missing = prior.keys() - {r.get("record_id") for r in data.get("records", [])}
        if missing:
            raise RecordError("Do not silently delete records; retain them with an explicit disposition")
        if TIERS.get(data.get("sensitivity"), -1) < TIERS.get(previous.get("sensitivity"), 2):
            raise RecordError("Sensitivity lowering needs a separately authorized, logged migration")
        if data.get("audience") != previous.get("audience"):
            raise RecordError("Audience changes require a separately authorized projection")
        if data.get("summary") != previous.get("summary") or data.get("notes") != previous.get("notes"):
            data["publication_status"] = "draft"
        old_sources = {s["source_meeting_id"]: s for s in previous.get("sources", [])}
        new_sources = {s["source_meeting_id"]: s for s in data.get("sources", [])}
        if any(new_sources.get(k) != v for k, v in old_sources.items()):
            raise RecordError("Do not replace original source provenance during an update")
    for record in data.get("records", []):
        old = prior.get(record.get("record_id"))
        digest = fingerprint(record)
        changed = (old is not None and fingerprint(old) != digest) or (record.get("content_sha256") not in {None, digest})
        if old:
            if TIERS.get(record.get("sensitivity"), -1) < TIERS.get(old.get("sensitivity"), 2):
                raise RecordError("Record sensitivity cannot be automatically lowered")
            record["history"] = deepcopy(old.get("history", []))
            if changed:
                record["history"].append({k: deepcopy(v) for k, v in old.items() if k != "history"})
        if changed:
            record["review_status"] = "needs_review"
            for key in ("reviewed_by", "reviewed_at", "review_evidence", "reviewed_content_sha256"):
                record.pop(key, None)
            data["publication_status"] = "draft"
        record["content_sha256"] = digest
    return data


def atomic_write(path, text):
    path = Path(path)
    if path.suffix.lower() != ".md":
        raise RecordError("New meeting outputs must use .md")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise RecordError("Refusing to replace a symlink")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=path.parent,
                                         prefix=".pmo-", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(text)
        os.replace(temporary, path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def eligible(data, audience):
    """Records the given reader audience may read, per the governance reader hierarchy."""
    readable = READS.get(audience, set())
    return [{k: deepcopy(v) for k, v in r.items() if k != "history"} for r in data["records"] if r["audience"] in readable
            and (r["review_status"] == "reviewed" or
                 (r["review_status"] == "auto_accepted" and not review_required(r)))]


def attention(records, meeting_day, as_of, stale_days=STALE_DAYS):
    """Aging and attention flags for records the reader may already see.

    Computed only from the records passed in, so it can reveal nothing about withheld
    records. Decisions and status records are point-in-time and are never aged. Risks
    have no resolution field, so a risk stays open (and can go stale) until a later
    reviewed record supersedes it.
    """
    age = (date.fromisoformat(as_of) - date.fromisoformat(meeting_day)).days
    items = []
    for record in records:
        kind, reasons = record["record_type"], []
        if kind == "action" and record.get("status") in OPEN_ACTION:
            if record["status"] == "blocked":
                reasons.append("blocked")
            if record.get("due_date") and record["due_date"] < as_of:
                reasons.append("overdue")
        elif kind == "assumption" and record.get("validation_status") == "pending":
            reasons.append("pending_validation")
            if record.get("validation_date") and record["validation_date"] < as_of:
                reasons.append("overdue")
        elif kind == "dependency" and record.get("status") == "open":
            reasons.append("open_dependency")
        elif kind != "risk":
            continue
        if age > stale_days:
            reasons.append("stale")
        if reasons:
            items.append({"record_id": record["record_id"], "record_type": kind,
                          "age_days": age, "reasons": reasons})
    items.sort(key=lambda item: (-len(item["reasons"]), item["record_id"]))
    counts = {}
    for item in items:
        for reason in item["reasons"]:
            counts[reason] = counts.get(reason, 0) + 1
    return {"as_of": as_of, "stale_days": stale_days, "items": items, "counts": dict(sorted(counts.items()))}


LEVEL = {"low": 1, "medium": 2, "high": 3}
# Detectability is how early a failure would be noticed. Hard-to-detect risks score worse.
DETECT_FACTOR = {"high": 1, "medium": 2, "low": 3}


def risk_priority(records):
    """Pre-mortem style priority: likelihood x impact x detection difficulty (1 to 27).

    Derived on read, never stored. A risk missing any of the three inputs is reported as
    unscored with the missing fields. Nothing is estimated or defaulted.
    """
    scored, unscored = [], []
    for record in records:
        if record["record_type"] != "risk":
            continue
        fields = {k: record.get(k) for k in ("likelihood", "impact", "detectability")}
        missing = [k for k, v in fields.items() if v is None]
        if missing:
            unscored.append({"record_id": record["record_id"], "missing": missing})
            continue
        score = LEVEL[fields["likelihood"]] * LEVEL[fields["impact"]] * DETECT_FACTOR[fields["detectability"]]
        scored.append({"record_id": record["record_id"], "score": score, **fields})
    scored.sort(key=lambda item: (-item["score"], item["record_id"]))
    unscored.sort(key=lambda item: item["record_id"])
    return {"scored": scored, "unscored": unscored}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("write", "update", "render", "validate", "eligible"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--source-config", type=Path, help="Verify source hashes, IDs and exact quotes with the file reader")
    parser.add_argument("--audience", help="Required for eligible; reader audience (hierarchy per governance.md)")
    parser.add_argument("--workstream-floors", type=Path,
                        help="JSON map of workstream -> minimum sensitivity; keep it in the impl config, not this repo")
    parser.add_argument("--workstream", help="Optional exact workstream filter for eligible")
    parser.add_argument("--as-of", help="eligible: evaluate aging as of this ISO date (default today, UTC); "
                                        "meetings after it are excluded")
    parser.add_argument("--stale-days", type=int, default=STALE_DAYS,
                        help=f"eligible: open items older than this many days since the meeting are stale (default {STALE_DAYS})")
    parser.add_argument("--from-date", help="Optional inclusive meeting-date filter for eligible")
    parser.add_argument("--to-date", help="Optional inclusive meeting-date filter for eligible")
    args = parser.parse_args()
    try:
        floors = None
        if args.workstream_floors:
            floors = json.loads(args.workstream_floors.read_text(encoding="utf-8-sig"))
            if not isinstance(floors, dict) or not all(v in TIERS for v in floors.values()):
                raise RecordError("Workstream floors must map workstream names to standard/confidential/restricted")
        old = None
        if args.command in {"write", "update"}:
            if args.command == "write" and args.path.exists():
                raise RecordError("Output already exists; use update to preserve history")
            if args.command == "update":
                old, body = read_document(args.path)
                problems = validate(old, floors=floors)
                if problems or body != render_body(old):
                    raise RecordError("Existing document is invalid or edited outside update; reconcile before updating")
            data = prepare(load_yaml(sys.stdin.read()), old)
        else:
            data, body = read_document(args.path)
            if args.command == "render":
                # Detect in-place edits to sealed content and invalidate the old review.
                data = prepare(data)
        problems = validate(data, args.source_config, floors=floors)
        if problems:
            raise RecordError("; ".join(problems))
        if args.command in {"validate", "eligible"} and body != render_body(data):
            raise RecordError("Readable body differs from canonical records; reconcile table edits before rendering")
        if args.command in {"write", "update", "render"}:
            atomic_write(args.path, serialize(data))
        if args.command == "eligible":
            if args.audience not in AUDIENCES:
                raise RecordError("eligible requires --audience: " + ", ".join(sorted(AUDIENCES)))
            as_of = args.as_of or datetime.now(timezone.utc).date().isoformat()
            for bound in (args.from_date, args.to_date, as_of):
                if bound and not iso_date(bound):
                    raise RecordError("Period bounds and --as-of must be ISO dates")
            if args.stale_days < 1:
                raise RecordError("--stale-days must be at least 1")
            selected = eligible(data, args.audience)
            if args.workstream:
                selected = [r for r in selected if r.get("workstream", data["workstream"]) == args.workstream]
            day = data["meeting"]["date"]
            if (args.from_date and day < args.from_date) or (args.to_date and day > args.to_date) or day > as_of:
                selected = []
            result = {"records": selected, "attention": attention(selected, day, as_of, args.stale_days),
                      "risk_priority": risk_priority(selected), "audit": {"source_meetings": sorted({r["source_meeting_id"] for r in selected}),
                      "generated_at": now(), "audience": args.audience, "included_count": len(selected),
                      "withheld_count": len(data["records"]) - len(selected)}}
        else:
            result = {"valid": True, "path": str(args.path.resolve()), "records": len(data["records"]),
                      "evidence_verified": bool(args.source_config)}
        print(json.dumps(result, ensure_ascii=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
