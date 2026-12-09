"""Behavior checks for transcript ingestion; uses only synthetic source data."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import file_source


class FileSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="transcripts with spaces ")
        self.sandbox = Path(self.temp.name).resolve()
        self.addCleanup(self.temp.cleanup)
        self.source = self.sandbox / "Transcripts"
        self.source.mkdir()

    def docx(self, name="meeting.docx", content=None):
        if content is None:
            content = '''<w:p><w:r><w:t>Owner: </w:t></w:r>
<w:hyperlink><w:r><w:t>Ana</w:t></w:r></w:hyperlink>
<w:del><w:r><w:delText>obsolete</w:delText></w:r></w:del>
<w:ins><w:r><w:t> confirmed.</w:t></w:r></w:ins></w:p>
<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Action</w:t></w:r></w:p></w:tc>
<w:tc><w:p><w:r><w:t>Review Thursday</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'''
        xml = ('<w:document xmlns:w="http://schemas.openxmlformats.org/'
               'wordprocessingml/2006/main"><w:body>' + content + '</w:body></w:document>')
        path = self.source / name
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", xml)
        return path

    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/file_source.py"),
                               *map(str, args)], capture_output=True, text=True)

    def test_directory_listing_selects_formats_and_recursion(self):
        for name in ("a.MD", "b.txt", "c.DOCX", "d.markdown", "skip.pdf", "~$lock.docx"):
            (self.source / name).write_text("synthetic", encoding="utf-8")
        (self.source / "nested").mkdir()
        (self.source / "nested/e.txt").write_text("nested", encoding="utf-8")
        shallow = file_source.list_sources(self.source)
        self.assertTrue(shallow["complete"])
        self.assertEqual({f["relative_path"] for f in shallow["files"]},
                         {"a.MD", "b.txt", "c.DOCX", "d.markdown"})
        deep = file_source.list_sources(self.source, recursive=True)
        self.assertEqual(len(deep["files"]), 5)

    def test_unicode_text_quotes_and_read_only_sources(self):
        path = self.source / "meeting.md"
        data = '# Reunião\r\nAna: revisão às 15h — combinado.\r\n'.encode("utf-8-sig")
        path.write_bytes(data)
        record = file_source.read_source(self.source, path.name)
        self.assertIn("Ana: revisão às 15h — combinado.", record["text"])
        self.assertEqual(record["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(path.read_bytes(), data)
        self.assertEqual([p.name for p in self.source.iterdir()], [path.name])

    def test_windows_text_encodings(self):
        path = self.source / "meeting.txt"
        path.write_bytes('Reunião\tamanhã'.encode("utf-16"))
        record = file_source.read_source(self.source, path.name)
        self.assertEqual(record["text"], 'Reunião\tamanhã')
        self.assertEqual(record["encoding"], "utf-16")
        path.write_bytes('revisão “aprovada”'.encode("cp1252"))
        record = file_source.read_source(self.source, path.name)
        self.assertEqual(record["text"], 'revisão “aprovada”')
        self.assertEqual(record["encoding"], "cp1252")
        self.assertTrue(record["warnings"])

    def test_word_paragraphs_tables_and_final_tracked_text(self):
        path = self.docx()
        original = path.read_bytes()
        record = file_source.read_source(self.source, path.name)
        self.assertEqual(record["text"], "Owner: Ana confirmed.\nAction\tReview Thursday")
        self.assertNotIn("obsolete", record["text"])
        self.assertEqual(record["extraction_method"], "docx-ooxml")
        self.assertEqual(path.read_bytes(), original)

    def test_file_identity_survives_edits_and_content_hash_changes(self):
        path = self.source / "meeting.txt"
        path.write_text("First version", encoding="utf-8")
        first = file_source.read_source(self.source, path.name)
        path.write_text("Second version", encoding="utf-8")
        second = file_source.read_source(self.source, path.name)
        self.assertEqual(first["source_meeting_id"], second["source_meeting_id"])
        self.assertNotEqual(first["sha256"], second["sha256"])

    def test_outside_directory_is_not_read(self):
        outside = self.sandbox / "outside.txt"
        outside.write_text("must not be read", encoding="utf-8")
        for path in ("../outside.txt", str(outside)):
            with self.assertRaisesRegex(ValueError, "outside"):
                file_source.read_source(self.source, path)

    def test_config_relative_to_its_location_and_cli_json(self):
        (self.source / "meeting.txt").write_text("Ação aprovada.", encoding="utf-8")
        config = self.sandbox / "pmo-source.local.json"
        config.write_text(json.dumps({"directory": "Transcripts"}), encoding="utf-8")
        result = self.cli("--config", config, "read", "meeting.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["text"], "Ação aprovada.")

    def test_missing_directory_and_corrupt_word_fail_explicitly(self):
        result = self.cli("--root", self.source / "missing", "list")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("error", json.loads(result.stderr))
        (self.source / "broken.docx").write_bytes(b"not a Word archive")
        result = self.cli("--root", self.source, "read", "broken.docx")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("error", json.loads(result.stderr))
        empty = self.docx("image-only.docx", "<w:p/>")
        with self.assertRaisesRegex(ValueError, "no extractable text"):
            file_source.read_source(self.source, empty.name)


if __name__ == "__main__":
    unittest.main()
