"""Guards for the portal agent pack: it must not drift from the engine or the skills.

The pack is prose for a model with no code execution. These tests pin the parts that
can silently go wrong: the instruction size limit, enum and floor parity with the
engine, the escalation signals, and the worked example (checked against the engine's
own validator, renderer, aging and risk-priority code).
"""
import copy
import hashlib
import json
import os
import shutil
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_portal_skill as skill  # noqa: E402
import file_source  # noqa: E402
import meeting_record as mr  # noqa: E402

PORTAL = ROOT / "portal"
KNOWLEDGE = PORTAL / "knowledge"
INSTRUCTIONS = PORTAL / "agent-instructions.md"
# Custom-agent portals commonly cap instructions at 8000 characters. Keep headroom.
INSTRUCTION_LIMIT = 7800
EXAMPLE_AS_OF = "2026-03-20"


def read(path):
    return Path(path).read_text(encoding="utf-8")


def fenced(text, language):
    """Return the contents of every fenced block opened with the given language tag."""
    return re.findall(r"^```" + language + r"\n(.*?)^```$", text, flags=re.S | re.M)


def example_parts():
    text = read(KNOWLEDGE / "06-worked-example.md")
    transcript = fenced(text, "text")[0]
    record_file = fenced(text, "markdown")[0]
    _, front, body = record_file.split("---\n", 2)
    return text, transcript, yaml.safe_load(front), body.lstrip("\n")


def as_import(data, transcript):
    """What a person does later in the full engine: supply the real source id and hash."""
    data = copy.deepcopy(data)
    directory = Path(tempfile.mkdtemp()).resolve()
    (directory / data["sources"][0]["path"]).write_text(transcript, encoding="utf-8")
    source = file_source.read_source(directory, data["sources"][0]["path"])
    old = data["meeting"]["source_meeting_id"]
    blob = json.dumps(data).replace(old, source["source_meeting_id"])
    data = json.loads(blob)
    data["sources"][0]["sha256"] = source["sha256"]
    config = directory / "source.json"
    config.write_text(json.dumps({"directory": ".", "recursive": False, "text_encoding": "auto"}))
    return data, config


class PackShapeTests(unittest.TestCase):
    def test_instructions_fit_the_portal_limit(self):
        self.assertLessEqual(len(read(INSTRUCTIONS)), INSTRUCTION_LIMIT)

    def test_expected_files_exist_and_instructions_name_each_knowledge_file(self):
        # A client config saved here for upload is git-ignored and is not part of the pack.
        names = sorted(p.name for p in KNOWLEDGE.glob("*.md") if not p.name.startswith("07"))
        # 07 is the client config the operator writes, so it is a template, not a knowledge file here.
        self.assertEqual([n[:2] for n in names], ["01", "02", "03", "04", "05", "06", "08"])
        instructions = read(INSTRUCTIONS)
        for name in names:
            self.assertIn(name.removesuffix(".md"), instructions, name)
        self.assertIn("07-client-config", instructions)
        self.assertTrue((PORTAL / "templates" / "client-config.template.md").is_file())

    def test_manual_mode_files_never_tell_the_model_to_run_code(self):
        manual = [INSTRUCTIONS, *(p for p in KNOWLEDGE.glob("*.md") if p.name[:2] not in {"07", "08"})]
        for path in manual:
            text = read(path)
            with self.subTest(file=path.name):
                self.assertNotRegex(text, r"scripts/|\bpython3?\b|--workstream-floors|--source-config")

    def test_schema_version_matches_the_engine(self):
        self.assertIn(f'schema_version: "{mr.VERSION}"', read(KNOWLEDGE / "01-record-format.md"))


class EngineParityTests(unittest.TestCase):
    def setUp(self):
        self.schema = read(KNOWLEDGE / "02-schema-and-sensitivity.md")
        self.instructions = read(INSTRUCTIONS)

    def test_every_engine_enum_value_appears_in_the_schema_file(self):
        for group in (mr.TYPES, mr.MEETINGS, mr.TIERS, mr.AUDIENCES):
            for value in group:
                with self.subTest(value=value):
                    self.assertIn(value, self.schema)

    def test_meeting_type_floors_match_the_engine(self):
        floors = {"internal_standup": "standard", "client_meeting": "standard",
                  "account_meeting": "confidential", "sales_meeting": "confidential",
                  "corporate_meeting": "restricted"}
        for meeting, tier in floors.items():
            with self.subTest(meeting=meeting):
                self.assertRegex(self.schema, rf"\|\s*{meeting}\s*\|\s*{tier}\s*\|")
        engine = {"account_meeting": 1, "sales_meeting": 1, "corporate_meeting": 2}
        for meeting, level in engine.items():
            self.assertEqual(mr.TIERS[floors[meeting]], level)
        self.assertIn("internal_standup and client_meeting standard", self.instructions)
        self.assertIn("account_meeting and sales_meeting confidential", self.instructions)
        self.assertIn("corporate_meeting restricted", self.instructions)

    def test_escalation_signals_match_the_extraction_skill(self):
        skill = read(ROOT / "skills" / "pmo-extract" / "SKILL.md")
        line = re.search(r"Raise to restricted for (.+?)\.\n", skill).group(1)
        signals = [s.strip() for s in re.split(r",| or ", line) if s.strip()]
        self.assertGreaterEqual(len(signals), 10)
        for signal in signals:
            with self.subTest(signal=signal):
                self.assertIn(signal, self.instructions)

    def test_reader_hierarchy_is_stated_in_both_the_instructions_and_governance(self):
        self.assertEqual(mr.READS["account"], {"internal", "account"})
        self.assertEqual(mr.READS["internal"], {"internal"})
        self.assertIn("account reads internal and account", self.instructions)
        self.assertIn("sales reads internal and sales", self.instructions)
        self.assertIn("internal reads internal only", self.instructions)
        self.assertIn("leadership and allowlist read all", self.instructions)

    def test_review_triggers_match_review_required(self):
        base = dict(record_type="action", sensitivity="standard", confidence="high", client_commitment=False,
                    inferred=False, owner="A")
        self.assertFalse(mr.review_required(base))
        for change in (dict(confidence="low"), dict(client_commitment=True), dict(inferred=True),
                       dict(owner=None), dict(sensitivity="confidential")):
            self.assertTrue(mr.review_required({**base, **change}), change)
        risk = dict(base, record_type="risk", impact="high")
        self.assertTrue(mr.review_required(risk))
        text = read(KNOWLEDGE / "02-schema-and-sensitivity.md")
        for phrase in ("client_commitment is true", "risk impact is high", "confidence is low",
                       "inferred assumption", "person field is missing"):
            self.assertIn(phrase, text)

    def test_risk_score_scales_match_the_engine(self):
        self.assertEqual(mr.LEVEL, {"low": 1, "medium": 2, "high": 3})
        self.assertEqual(mr.DETECT_FACTOR, {"high": 1, "medium": 2, "low": 3})
        text = read(KNOWLEDGE / "05-status-and-check-procedure.md")
        self.assertIn("high detectability = 1", text)
        self.assertIn("low detectability = 3", text)
        self.assertEqual(mr.STALE_DAYS, 14)
        self.assertIn("Default 14", text)


class WorkedExampleTests(unittest.TestCase):
    def setUp(self):
        self.text, self.transcript, self.data, self.body = example_parts()

    def test_example_has_no_seal_fields(self):
        for forbidden in ("content_sha256", "reviewed_content_sha256", "history"):
            self.assertNotIn(forbidden, self.data)
            for record in self.data["records"]:
                self.assertNotIn(forbidden, record)
        self.assertIsNone(self.data["sources"][0]["sha256"])
        self.assertFalse(self.data["storage"]["permissions_verified"])

    def test_agent_labelled_records_use_only_agent_review_statuses(self):
        for record in self.data["records"]:
            self.assertIn(record["review_status"], {"needs_review", "auto_accepted"})

    def test_example_passes_the_engine_validator_with_verbatim_quote_checking(self):
        data, config = as_import(self.data, self.transcript)
        sealed = mr.prepare(data)
        self.assertEqual(mr.validate(sealed, config), [])

    def test_example_review_labels_equal_the_engine_rule(self):
        for record in self.data["records"]:
            expected = "needs_review" if mr.review_required(record) else "auto_accepted"
            self.assertEqual(record["review_status"], expected, record["record_id"])

    def test_example_body_matches_the_engines_rendering(self):
        data, _ = as_import(self.data, self.transcript)
        engine = mr.render_body(mr.prepare(data)).split("## Audit")[0]
        # The source id differs only in the Audit section, which is cut above.
        self.assertEqual(self.body.split("## Audit")[0].strip(), engine.strip())

    def test_example_status_report_agrees_with_engine_aging_and_risk_priority(self):
        reviewed = {f"checkout-migration-20260303-00{n}" for n in (2, 4, 5, 6, 8)}
        pending = "checkout-migration-20260303-007"
        eligible = []
        for record in self.data["records"]:
            if record["record_id"] == pending:
                continue
            record = dict(record)
            if record["record_id"] in reviewed:
                record["review_status"] = "reviewed"
            eligible.append(record)
        self.assertEqual(len(eligible), 9)
        attention = mr.attention(eligible, self.data["meeting"]["date"], EXAMPLE_AS_OF)
        engine = [(i["record_id"][-3:], i["age_days"], i["reasons"]) for i in attention["items"]]
        rows = re.findall(r"^\| \.\.\.-(\d{3}) \| \w+ \| (\d+) \| (.+?) \|$", self.text, flags=re.M)
        listed = [(n, int(age), [r.strip() for r in re.sub(r"\(.*?\)", "", reasons).split(",")])
                  for n, age, reasons in rows]
        self.assertEqual(listed, engine)
        priority = mr.risk_priority(eligible)
        self.assertEqual([(s["record_id"][-3:], s["score"]) for s in priority["scored"]], [("004", 9)])
        self.assertEqual([(u["record_id"][-3:], u["missing"]) for u in priority["unscored"]],
                         [("008", ["likelihood"])])
        self.assertIn("= 9", self.text)

    def test_example_reader_view_counts_match_the_report_footer(self):
        reviewed = {f"checkout-migration-20260303-00{n}" for n in (2, 4, 5, 6, 8)}
        records = [dict(r, review_status="reviewed" if r["record_id"] in reviewed else r["review_status"])
                   for r in self.data["records"]]
        for record in records:
            if record["review_status"] == "reviewed":
                record.update(reviewed_by="Priya Nair", reviewed_at="2026-03-05T10:00:00+00:00",
                              review_evidence="confirmed")
        view = mr.eligible({"records": records}, "internal")
        self.assertEqual(len(view), 9)
        self.assertIn("Records: 9 included, withheld above tier: 0, pending review: 1", self.text)



class CodeModeTests(unittest.TestCase):
    """Runs the helper block and the documented steps of 08-code-tools.md against the real scripts."""

    def setUp(self):
        self.text = read(KNOWLEDGE / "08-code-tools.md")
        self.helpers = fenced(self.text, "python")[0]
        _, self.transcript, self.data, _ = example_parts()
        self.cwd = os.getcwd()
        self.dir = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.addCleanup(os.chdir, self.cwd)
        os.chdir(self.dir)
        for name in ("meeting_record.py", "file_source.py"):
            shutil.copy(ROOT / "scripts" / name, self.dir / name)
        self.ns = {}
        exec(compile(self.helpers, "08-code-tools.md", "exec"), self.ns)
        config = read(PORTAL / "templates" / "client-config.template.md")
        Path("work").mkdir()
        Path("work/floors.json").write_text(fenced(config, "json")[0])

    def mapping(self):
        name = self.data["sources"][0]["path"]
        Path("work/sources").mkdir(parents=True, exist_ok=True)
        Path("work/sources", name).write_text(self.transcript, encoding="utf-8")
        source = self.ns["read_transcript"](name)
        text = json.dumps(self.data).replace(self.data["meeting"]["source_meeting_id"], source["source_meeting_id"])
        data = json.loads(text)
        data["sources"][0]["sha256"] = source["sha256"]
        data["sources"][0]["path"] = source["relative_path"]
        return data

    def write(self):
        Path("work/records/checkout-migration").mkdir(parents=True)
        path = "work/records/checkout-migration/2026-03-03-checkout-weekly-sync.md"
        code, out, err = self.ns["run"]("write", path, "--source-config", "work/source.json",
                                        "--workstream-floors", "work/floors.json", stdin=json.dumps(self.mapping()))
        self.assertEqual(code, 0, err)
        return path

    def test_setup_finds_the_scripts_and_reports_ok(self):
        self.assertEqual(self.ns["setup"](search=(".",)), "ok")

    def test_setup_accepts_scripts_renamed_with_a_txt_ending(self):
        folder = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        for name in ("meeting_record.py", "file_source.py"):
            shutil.copy(ROOT / "scripts" / name, folder / (name + ".txt"))
        self.assertEqual(self.ns["setup"](search=(str(folder),)), "ok")

    def test_setup_reports_missing_scripts_instead_of_pretending(self):
        empty = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        shutil.rmtree("work/scripts", ignore_errors=True)
        os.remove("meeting_record.py")
        self.assertTrue(self.ns["setup"](search=(str(empty),)).startswith("missing"))

    def test_floors_block_in_the_config_template_is_valid(self):
        floors = json.loads((self.dir / "work/floors.json").read_text())
        self.assertTrue(floors and set(floors.values()) <= set(mr.TIERS))
        self.assertEqual(floors["Checkout Migration"], "standard")

    def test_write_validates_quotes_against_the_transcript_and_seals_the_file(self):
        self.ns["setup"](search=(".",))
        path = self.write()
        code, out, err = self.ns["run"]("validate", path, "--source-config", "work/source.json",
                                        "--workstream-floors", "work/floors.json")
        self.assertEqual(code, 0, err)
        self.assertTrue(json.loads(out)["evidence_verified"])
        self.assertIn("content_sha256", Path(path).read_text())

    def test_write_refuses_a_quote_that_is_not_verbatim(self):
        self.ns["setup"](search=(".",))
        Path("work/records/x").mkdir(parents=True)
        bad = self.mapping()
        bad["records"][1]["source_quote"] = "Tomas Vega: Load tests ran well on staging."
        code, out, err = self.ns["run"]("write", "work/records/x/a.md", "--source-config", "work/source.json",
                                        "--workstream-floors", "work/floors.json", stdin=json.dumps(bad))
        self.assertNotEqual(code, 0)
        self.assertFalse(Path("work/records/x/a.md").exists())

    def test_floors_file_is_enforced(self):
        self.ns["setup"](search=(".",))
        Path("work/floors.json").write_text(json.dumps({"Checkout Migration": "confidential"}))
        Path("work/records/x").mkdir(parents=True)
        code, out, err = self.ns["run"]("write", "work/records/x/a.md", "--source-config", "work/source.json",
                                        "--workstream-floors", "work/floors.json", stdin=json.dumps(self.mapping()))
        self.assertNotEqual(code, 0)

    def test_tampering_with_a_sealed_quote_fails_validation(self):
        self.ns["setup"](search=(".",))
        path = self.write()
        text = Path(path).read_text()
        self.assertIn("Load tests ran fine", text)
        Path(path).write_text(text.replace("Load tests ran fine", "Load tests ran well"))
        code, out, err = self.ns["run"]("validate", path, "--source-config", "work/source.json",
                                        "--workstream-floors", "work/floors.json")
        self.assertNotEqual(code, 0)

    def test_review_helper_binds_approval_and_rejects_the_operator(self):
        self.ns["setup"](search=(".",))
        path = self.write()
        ids = [f"checkout-migration-20260303-00{n}" for n in (2, 4, 5, 6, 8)]
        same = self.ns["apply_review"](path, ids, "Dana Whitfield", "2026-03-05T10:00:00+00:00", "ok",
                                       floors="work/floors.json")
        self.assertNotEqual(same[0], 0)
        code, out, err = self.ns["apply_review"](path, ids, "Priya Nair", "2026-03-05T10:00:00+00:00",
                                                 "Reviewed against the transcript", floors="work/floors.json")
        self.assertEqual(code, 0, err)

    def test_status_from_the_scripts_matches_the_worked_example(self):
        self.ns["setup"](search=(".",))
        path = self.write()
        ids = [f"checkout-migration-20260303-00{n}" for n in (2, 4, 5, 6, 8)]
        self.assertEqual(self.ns["apply_review"](path, ids, "Priya Nair", "2026-03-05T10:00:00+00:00", "ok",
                                                 floors="work/floors.json")[0], 0)
        code, out, err = self.ns["run"]("eligible", path, "--audience", "internal", "--as-of", EXAMPLE_AS_OF,
                                        "--stale-days", "14", "--workstream-floors", "work/floors.json")
        self.assertEqual(code, 0, err)
        result = json.loads(out)
        self.assertEqual(result["audit"]["included_count"], 9)
        self.assertEqual(result["audit"]["withheld_count"], 1)
        got = [(i["record_id"][-3:], i["age_days"], i["reasons"]) for i in result["attention"]["items"]]
        text = read(KNOWLEDGE / "06-worked-example.md")
        rows = re.findall(r"^\| \.\.\.-(\d{3}) \| \w+ \| (\d+) \| (.+?) \|$", text, flags=re.M)
        expected = [(n, int(a), [r.strip() for r in re.sub(r"\(.*?\)", "", reasons).split(",")]) for n, a, reasons in rows]
        self.assertEqual(got, expected)
        self.assertEqual([(s["record_id"][-3:], s["score"]) for s in result["risk_priority"]["scored"]], [("004", 9)])

    def test_documented_commands_use_flags_the_cli_really_has(self):
        for flag in ("--source-config", "--workstream-floors", "--audience", "--as-of", "--stale-days",
                     "--workstream", "--from-date", "--to-date"):
            self.assertIn(flag, self.text)
            self.assertIn(flag, read(ROOT / "scripts" / "meeting_record.py"))


class SkillZipTests(unittest.TestCase):
    """The installable zip: self-contained, no private folders, no client data unless asked."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)

    def build(self, **kwargs):
        path = skill.build(self.dir / "agentic-pmo.zip", **kwargs)
        with zipfile.ZipFile(path) as archive:
            archive.extractall(self.dir / "out")
            return sorted(archive.namelist())

    def test_zip_holds_exactly_the_pack_and_nothing_else(self):
        references = [f"references/{p.name}" for p in KNOWLEDGE.glob("*.md") if not p.name.startswith("07")]
        expected = ["SKILL.md", "assets/client-config.template.md", "scripts/file_source.py",
                    "scripts/meeting_record.py", *references]
        self.assertEqual(self.build(), sorted(f"agentic-pmo/{name}" for name in expected))

    def test_skill_frontmatter_is_valid(self):
        self.build()
        text = read(self.dir / "out" / "agentic-pmo" / "SKILL.md")
        meta = yaml.safe_load(text.split("---\n")[1])
        self.assertEqual(meta["name"], "agentic-pmo")
        self.assertTrue(0 < len(meta["description"]) <= 1024)
        self.assertIn(read(INSTRUCTIONS), text)

    def test_every_knowledge_file_the_skill_names_is_inside_it(self):
        self.build()
        root = self.dir / "out" / "agentic-pmo"
        for name in set(re.findall(r"\b(0[1-68]-[a-z-]+)", read(root / "SKILL.md"))):
            with self.subTest(name=name):
                self.assertTrue((root / "references" / f"{name}.md").is_file())

    def test_bundled_scripts_run_the_code_mode_setup_from_the_unzipped_skill(self):
        self.build()
        helpers = fenced(read(self.dir / "out" / "agentic-pmo" / "references" / "08-code-tools.md"), "python")[0]
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self.dir)
        ns = {}
        exec(compile(helpers, "08-code-tools.md", "exec"), ns)
        self.assertEqual(ns["setup"](search=(str(self.dir / "out" / "agentic-pmo" / "scripts"),)), "ok")

    def test_client_config_is_left_out_unless_asked_for(self):
        names = self.build()
        self.assertNotIn("agentic-pmo/references/07-client-config.md", names)
        self.assertIn("not bundled", read(self.dir / "out" / "agentic-pmo" / "SKILL.md"))

    def test_a_filled_client_config_is_bundled_when_asked_for(self):
        config = self.dir / "07-client-config.md"
        config.write_text("# 07\n\nConfig status: FILLED, 2026-01-05, owner Test\n", encoding="utf-8")
        names = self.build(config=config)
        self.assertIn("agentic-pmo/references/07-client-config.md", names)
        self.assertNotIn("not bundled", read(self.dir / "out" / "agentic-pmo" / "SKILL.md"))

    def test_an_unfilled_template_is_refused_as_a_config(self):
        with self.assertRaises(ValueError):
            skill.build(self.dir / "x.zip", config=PORTAL / "templates" / "client-config.template.md")
        self.assertFalse((self.dir / "x.zip").exists())


if __name__ == "__main__":
    unittest.main()
