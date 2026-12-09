"""Behavioral v0.3 tests; fictional data only, no external services."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import meeting_record as mr

EXAMPLE = ROOT / "examples/synthetic/structured-meeting"
spec = importlib.util.spec_from_file_location("synthetic_demo", EXAMPLE / "demo.py")
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class MeetingRecordTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pmo-v03-")
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "meeting.md"
        self.data = mr.prepare(demo.document())

    def cli(self, command, data=None, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/meeting_record.py"),
                               command, str(self.path), *map(str, args)],
                              input=None if data is None else json.dumps(data),
                              capture_output=True, text=True, encoding="utf-8")

    def test_one_file_roundtrip_has_all_six_types_and_source_evidence(self):
        result = self.cli("write", self.data, "--source-config", EXAMPLE / "source.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([p.name for p in self.path.parent.iterdir()], ["meeting.md"])
        data, body = mr.read_document(self.path)
        self.assertEqual(mr.validate(data, EXAMPLE / "source.json"), [])
        self.assertEqual(body, mr.render_body(data))
        self.assertEqual({r["record_type"] for r in data["records"]}, mr.TYPES)
        self.assertIn("Verify the package", body)
        self.assertIn("The sandbox mirrors production", body)

    def test_duplicate_unsafe_yaml_and_implicit_dates_rejected(self):
        for text in ("key: 1\nkey: 2", "x: &a [1]\ny: *a", "x: !!python/object:bad {}",
                     "date: 2026-01-05", "{1: value}"):
            with self.subTest(text=text), self.assertRaises((mr.RecordError, ValueError)):
                mr.load_yaml(text)

    def test_quote_or_hash_mismatch_rejected(self):
        bad = deepcopy(self.data)
        bad["records"][0]["source_quote"] = "An invented promise"
        bad = mr.prepare(bad)
        self.assertTrue(any("not verbatim" in e for e in mr.validate(bad, EXAMPLE / "source.json")))
        bad = deepcopy(self.data)
        bad["sources"][0]["sha256"] = "0" * 64
        self.assertTrue(any("hash changed" in e for e in mr.validate(bad, EXAMPLE / "source.json")))

    def test_table_edit_is_detected_and_does_not_overwrite(self):
        self.assertEqual(self.cli("write", self.data).returncode, 0)
        text = self.path.read_text(encoding="utf-8")
        front, body = text.split("---\n\n", 1)
        self.path.write_text(front + "---\n\n" + body.replace("Verify the package", "Delete the package"), encoding="utf-8")
        before = self.path.read_bytes()
        result = self.cli("validate")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("body differs", result.stderr)
        self.assertEqual(self.path.read_bytes(), before)

    def reviewed(self):
        data = deepcopy(self.data)
        r = data["records"][0]
        r.update(review_status="reviewed", reviewed_by="Blair Chen",
                 reviewed_at="2026-01-05T13:00:00Z", review_evidence="Synthetic human approval",
                 reviewed_content_sha256=mr.fingerprint(r))
        return data

    def test_material_update_preserves_id_history_and_invalidates_review(self):
        original = self.reviewed()
        self.assertEqual(self.cli("write", original).returncode, 0)
        change = deepcopy(original)
        change["records"][0]["due_date"] = "2026-01-09"
        result = self.cli("update", change)
        self.assertEqual(result.returncode, 0, result.stderr)
        data, body = mr.read_document(self.path)
        current = data["records"][0]
        self.assertEqual(current["record_id"], "demo-001")
        self.assertEqual(current["review_status"], "needs_review")
        self.assertNotIn("reviewed_by", current)
        self.assertEqual(current["history"][0]["due_date"], "2026-01-08")
        self.assertEqual(data["publication_status"], "draft")
        self.assertEqual(body, mr.render_body(data))
        self.assertEqual(len(list(self.path.parent.iterdir())), 1)

    def test_in_place_content_change_invalidates_review_on_render(self):
        original = self.reviewed()
        self.assertEqual(self.cli("write", original).returncode, 0)
        text = self.path.read_text(encoding="utf-8").replace("due_date: '2026-01-08'", "due_date: '2026-01-09'")
        self.path.write_text(text, encoding="utf-8")
        self.assertNotEqual(self.cli("validate").returncode, 0)
        self.assertEqual(self.cli("render").returncode, 0)
        current, _ = mr.read_document(self.path)
        self.assertEqual(current["records"][0]["review_status"], "needs_review")

    def test_pending_low_confidence_unknown_owner_and_inference_not_auto_accepted(self):
        for update in ({"owner": None}, {"owner": "Unlisted Person"}, {"confidence": "low"},
                       {"client_commitment": True}):
            bad = deepcopy(self.data)
            bad["records"][0].update(update)
            self.assertTrue(mr.validate(bad, check_seals=False))
        bad = deepcopy(self.data)
        bad["records"][3].update(inferred=True, confidence="low")
        self.assertTrue(mr.validate(bad, check_seals=False))
        bad["records"][3]["review_status"] = "needs_review"
        self.assertFalse(mr.validate(mr.prepare(bad)))

    def test_status_reader_excludes_pending_audience_and_history(self):
        data = deepcopy(self.data)
        data["records"][0]["review_status"] = "needs_review"
        data["records"][1]["history"] = [deepcopy(data["records"][1])]
        self.assertEqual(self.cli("write", data).returncode, 0)
        result = self.cli("eligible", None, "--audience", "internal")
        self.assertEqual(result.returncode, 0, result.stderr)
        response = json.loads(result.stdout)
        self.assertEqual(response["audit"]["included_count"], 5)
        self.assertEqual(response["audit"]["withheld_count"], 1)
        self.assertTrue(all("history" not in r for r in response["records"]))
        self.assertNotEqual(self.cli("eligible", None, "--audience", "management").returncode, 0)
        self.assertEqual(json.loads(self.cli("eligible", None, "--audience", "internal", "--from-date", "2026-02-01").stdout)["records"], [])

    def test_restricted_storage_review_and_publication_gates(self):
        bad = deepcopy(self.data)
        bad["records"][0].update(sensitivity="restricted", review_status="needs_review")
        self.assertTrue(any("sensitivity" in e for e in mr.validate(mr.prepare(bad))))
        bad.update(sensitivity="restricted", audience="leadership", publication_status="published")
        for r in bad["records"]:
            r["audience"] = "leadership"
        bad["storage"].update(sensitivity="restricted", audience="leadership")
        bad = mr.prepare(bad)
        bad["publication_status"] = "published"
        errors = mr.validate(bad)
        self.assertTrue(any("permissions" in e for e in errors))
        self.assertTrue(any("pending review" in e for e in errors))

    def test_review_fingerprint_and_independent_reviewer_required(self):
        bad = self.reviewed()
        bad["records"][0]["reviewed_by"] = bad["operator"]
        self.assertTrue(any("Independent" in e for e in mr.validate(bad)))
        bad = self.reviewed()
        bad["records"][0]["reviewed_content_sha256"] = "0" * 64
        self.assertTrue(any("approval" in e for e in mr.validate(bad)))

    def test_missing_ids_cycles_and_duplicate_ids_rejected(self):
        for refs in (["not-here"], ["demo-001"]):
            bad = deepcopy(self.data)
            bad["records"][0]["depends_on"] = refs
            self.assertTrue(mr.validate(mr.prepare(bad)))
        bad = deepcopy(self.data)
        bad["records"][4]["depends_on"] = ["demo-001"]
        self.assertTrue(any("cycle" in e for e in mr.validate(mr.prepare(bad))))
        bad = deepcopy(self.data)
        bad["records"][1]["record_id"] = "demo-001"
        self.assertTrue(mr.validate(mr.prepare(bad)))

    def test_update_cannot_drop_records_sources_audience_or_sensitivity(self):
        self.assertEqual(self.cli("write", self.data).returncode, 0)
        for change in ("drop", "source", "audience"):
            bad = deepcopy(self.data)
            if change == "drop":
                bad["records"].pop()
            elif change == "source":
                bad["sources"][0]["sha256"] = "0" * 64
            else:
                bad["audience"] = "account"
            before = self.path.read_bytes()
            self.assertNotEqual(self.cli("update", bad).returncode, 0)
            self.assertEqual(before, self.path.read_bytes())

    def test_legacy_notes_and_json_are_not_silently_promoted(self):
        for text in ("# Old meeting notes\n", '{"records": []}'):
            self.path.write_text(text, encoding="utf-8")
            self.assertNotEqual(self.cli("validate").returncode, 0)

    def test_table_special_characters_do_not_create_columns_or_html(self):
        data = deepcopy(self.data)
        data["records"][0]["title"] = "A | B\n<script>"
        data = mr.prepare(data)
        body = mr.render_body(data)
        self.assertIn("A &#124; B<br>&lt;script&gt;", body)
        self.assertNotIn("<script>", body)

    def test_workstream_filter_and_unknown_profile_rejected(self):
        self.assertEqual(self.cli("write", self.data).returncode, 0)
        selected = self.cli("eligible", None, "--audience", "internal", "--workstream", "other")
        self.assertEqual(json.loads(selected.stdout)["records"], [])
        data = deepcopy(self.data)
        data["profile"] = "management"
        self.assertTrue(any("profile" in e for e in mr.validate(mr.prepare(data))))
        data = deepcopy(self.data)
        data["meeting"]["meeting_type"] = "working_session"
        self.assertTrue(mr.validate(mr.prepare(data)))

    def test_reader_hierarchy_matches_governance(self):
        data = deepcopy(self.data)
        self.assertEqual(len(mr.eligible(data, "internal")), 6)
        self.assertEqual(len(mr.eligible(data, "leadership")), 6)
        self.assertEqual(len(mr.eligible(data, "allowlist")), 6)
        self.assertEqual(len(mr.eligible(data, "account")), 6)
        self.assertEqual(mr.eligible(data, "management"), [])
        data["records"][0].update(audience="account")
        data["records"][1].update(audience="sales")
        self.assertEqual(len(mr.eligible(data, "internal")), 4)
        self.assertEqual(len(mr.eligible(data, "account")), 5)
        self.assertEqual(len(mr.eligible(data, "sales")), 5)
        self.assertEqual(len(mr.eligible(data, "leadership")), 6)

    def test_workstream_floor_is_enforced_from_config_not_self_declared(self):
        data = deepcopy(self.data)
        data["workstream"] = "executive"
        self.assertEqual(mr.validate(mr.prepare(data)), [])  # self-declared floor alone passes
        errors = mr.validate(mr.prepare(data), floors={"executive": "restricted"})
        self.assertTrue(any("below the configured floor" in e for e in errors))
        self.assertTrue(any("no configured floor" in e for e in
                            mr.validate(mr.prepare(data), floors={"other": "standard"})))
        data["workstream_floor"] = "bogus"
        self.assertTrue(any("workstream_floor" in e for e in mr.validate(mr.prepare(data))))

    def test_source_paths_are_relative(self):
        self.assertFalse(Path(self.data["sources"][0]["path"]).is_absolute())

    def attention(self, data=None, *args):
        # Modifying a sealed record correctly drops it to needs_review, so tests that edit
        # fields start from an unsealed document and let write seal it.
        self.assertEqual(self.cli("write", data or demo.document()).returncode, 0)
        result = self.cli("eligible", None, "--audience", "internal", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        response = json.loads(result.stdout)
        return {i["record_id"]: i for i in response["attention"]["items"]}, response

    def test_attention_flags_blocked_pending_and_open_items(self):
        items, response = self.attention(None, "--as-of", "2026-01-06")
        self.assertEqual(items["demo-001"]["reasons"], ["blocked"])
        self.assertEqual(items["demo-004"]["reasons"], ["pending_validation"])
        self.assertEqual(items["demo-005"]["reasons"], ["open_dependency"])
        self.assertNotIn("demo-002", items)  # decisions are point-in-time
        self.assertNotIn("demo-006", items)  # status records are point-in-time
        self.assertNotIn("demo-003", items)  # risk is not stale at one day old
        self.assertEqual(items["demo-001"]["age_days"], 1)
        self.assertEqual(response["attention"]["counts"],
                         {"blocked": 1, "open_dependency": 1, "pending_validation": 1})

    def test_stale_boundary_and_overdue(self):
        items, _ = self.attention(None, "--as-of", "2026-01-19")  # exactly 14 days
        self.assertTrue(all("stale" not in i["reasons"] for i in items.values()))
        self.assertEqual(items["demo-001"]["reasons"], ["blocked", "overdue"])  # due 2026-01-08
        result = self.cli("eligible", None, "--audience", "internal", "--as-of", "2026-01-20")
        later = {i["record_id"]: i for i in json.loads(result.stdout)["attention"]["items"]}
        self.assertEqual(later["demo-001"]["reasons"], ["blocked", "overdue", "stale"])
        self.assertEqual(later["demo-003"]["reasons"], ["stale"])
        self.assertIn("stale", later["demo-004"]["reasons"])
        self.assertIn("stale", later["demo-005"]["reasons"])
        self.assertEqual(later["demo-001"]["age_days"], 15)

    def test_closed_items_are_not_flagged(self):
        data = demo.document()
        data["records"][0].update(status="done", blocker=None)
        data["records"][3].update(validation_status="validated", validation_evidence="Checked in staging")
        data["records"][4].update(status="resolved")
        items, _ = self.attention(data, "--as-of", "2026-03-01")
        self.assertEqual(set(items), {"demo-003"})  # only the risk remains, and it is stale
        self.assertEqual(items["demo-003"]["reasons"], ["stale"])

    def test_overdue_assumption_validation_date(self):
        data = demo.document()
        data["records"][3]["validation_date"] = "2026-01-10"
        items, _ = self.attention(data, "--as-of", "2026-01-12")
        self.assertEqual(items["demo-004"]["reasons"], ["pending_validation", "overdue"])

    def test_attention_never_includes_records_the_reader_cannot_see(self):
        data = demo.document()
        data["records"][0]["review_status"] = "needs_review"
        items, response = self.attention(data, "--as-of", "2026-01-20")
        self.assertNotIn("demo-001", items)  # pending review: withheld, so never hinted at
        self.assertNotIn("demo-001", json.dumps(response["attention"]))

    def test_as_of_before_meeting_and_invalid_inputs(self):
        items, response = self.attention(None, "--as-of", "2026-01-04")
        self.assertEqual((items, response["records"]), ({}, []))
        for bad in (("--as-of", "yesterday"), ("--stale-days", "0")):
            result = self.cli("eligible", None, "--audience", "internal", *bad)
            self.assertNotEqual(result.returncode, 0, bad)

    def test_stale_days_is_configurable(self):
        items, _ = self.attention(None, "--as-of", "2026-01-10", "--stale-days", "3")
        self.assertIn("stale", items["demo-001"]["reasons"])
        self.assertEqual(items["demo-001"]["age_days"], 5)

    def risk(self, data, number, likelihood, impact, detectability):
        risk = deepcopy(next(r for r in data["records"] if r["record_type"] == "risk"))
        risk.update(record_id=f"demo-{number:03d}", likelihood=likelihood, impact=impact,
                    detectability=detectability)
        if impact == "high":  # high-impact risks can never be auto-accepted: model a real review
            risk.update(review_status="reviewed", reviewed_by="independent-reviewer",
                        reviewed_at="2026-01-06T09:00:00+00:00", review_evidence="Approved in review ticket DEMO-1")
            risk["reviewed_content_sha256"] = mr.fingerprint(risk)
        data["records"].append(risk)
        return risk

    def priority(self, data):
        self.assertEqual(self.cli("write", data).returncode, 0)
        result = self.cli("eligible", None, "--audience", "internal", "--as-of", "2026-01-06")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["risk_priority"]

    def test_risk_priority_scores_orders_and_never_guesses(self):
        data = demo.document()  # demo-003 is medium/medium with no detectability
        self.risk(data, 7, "high", "high", "low")      # 3 * 3 * 3 = 27, the maximum
        self.risk(data, 8, "high", "high", "high")     # 3 * 3 * 1 = 9
        self.risk(data, 9, "medium", "medium", "low")  # 2 * 2 * 3 = 12
        self.risk(data, 10, "low", "low", "high")      # 1 * 1 * 1 = 1, the minimum
        self.risk(data, 11, None, "high", "medium")    # missing likelihood
        result = self.priority(data)
        self.assertEqual([(i["record_id"], i["score"]) for i in result["scored"]],
                         [("demo-007", 27), ("demo-009", 12), ("demo-008", 9), ("demo-010", 1)])
        self.assertEqual(result["unscored"], [
            {"record_id": "demo-003", "missing": ["detectability"]},
            {"record_id": "demo-011", "missing": ["likelihood"]}])

    def test_risk_priority_only_considers_records_the_reader_can_see(self):
        data = demo.document()
        hidden = self.risk(data, 7, "medium", "medium", "low")
        hidden["review_status"] = "needs_review"
        result = self.priority(data)
        self.assertNotIn("demo-007", json.dumps(result))

    def test_detectability_validated_and_rendered_only_when_used(self):
        plain = mr.prepare(demo.document())
        self.assertNotIn("Detectability", mr.render_body(plain))  # older documents render unchanged
        used = demo.document()
        self.risk(used, 7, "high", "high", "low")
        self.assertEqual(self.cli("write", used).returncode, 0)
        self.assertIn("Detectability", self.path.read_text(encoding="utf-8"))
        self.assertEqual(self.cli("validate").returncode, 0)
        bad = demo.document()
        self.risk(bad, 7, "high", "high", "sometimes")
        self.assertTrue(any("Invalid detectability" in e for e in mr.validate(mr.prepare(bad))))

    def test_inferred_assumption_cannot_be_high_confidence(self):
        data = deepcopy(self.data)
        data["records"][3].update(inferred=True, confidence="high", review_status="needs_review")
        self.assertTrue(any("low confidence" in e for e in mr.validate(mr.prepare(data))))


if __name__ == "__main__":
    unittest.main()
