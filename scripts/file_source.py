"""List and read transcript files from a local, mapped-drive or UNC directory.

Reads sources without modifying them. Uses only the Python standard library.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

EXTENSIONS = {".md", ".markdown", ".txt", ".docx"}
MAX_BYTES = 32 * 1024 * 1024
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def source_settings(config=None, root=None):
    settings = {}
    base = Path.cwd()
    if config:
        config = Path(config).expanduser().resolve(strict=True)
        settings = json.loads(config.read_text(encoding="utf-8-sig"))
        if not isinstance(settings, dict):
            raise ValueError("Source configuration must be a JSON object")
        base = config.parent
    directory = root or settings.get("directory")
    if not isinstance(directory, str) or not directory.strip():
        raise ValueError("Specify --config, --root, or PMO_SOURCE_CONFIG with a source directory")
    directory = Path(directory).expanduser()
    if not directory.is_absolute():
        directory = base / directory
    directory = directory.resolve(strict=True)
    if not directory.is_dir():
        raise ValueError(f"Source is not a directory: {directory}")
    if not isinstance(settings.get("recursive", False), bool):
        raise ValueError("recursive must be true or false")
    encoding = settings.get("text_encoding", "auto")
    if not isinstance(encoding, str):
        raise ValueError("text_encoding must be an encoding name or auto")
    return directory, settings.get("recursive", False), encoding


def supported(path):
    return path.suffix.lower() in EXTENSIONS and not path.name.startswith("~$")


def within_source(root, path):
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / candidate
    candidate = candidate.resolve(strict=True)
    try:
        candidate.relative_to(root)
    except ValueError:
        raise ValueError("Requested file is outside the configured source directory") from None
    if not candidate.is_file() or not supported(candidate):
        raise ValueError("Select a .md, .markdown, .txt or .docx transcript file")
    return candidate


def metadata(root, path):
    stat = path.stat()
    relative = path.relative_to(root).as_posix()
    identifier = os.path.normcase(str(root / relative))
    return {
        "source_meeting_id": "file-" + hashlib.sha256(identifier.encode("utf-8")).hexdigest()[:24],
        "relative_path": relative,
        "source_path": str(path),
        "format": path.suffix.lower().lstrip("."),
        "size_bytes": stat.st_size,
        "modified_at": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
    }


def list_sources(root, recursive=False):
    files, errors = [], []

    def scan(directory):
        try:
            with os.scandir(directory) as entries:
                entries = sorted(entries, key=lambda entry: entry.name.casefold())
            for entry in entries:
                path = Path(entry.path)
                try:
                    if entry.is_symlink() or getattr(path, "is_junction", lambda: False)():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        if recursive:
                            scan(path)
                    elif entry.is_file(follow_symlinks=False) and supported(path):
                        files.append(metadata(root, within_source(root, path)))
                except (OSError, ValueError) as exc:
                    errors.append({"path": str(path), "error": str(exc)})
        except OSError as exc:
            errors.append({"path": str(directory), "error": str(exc)})

    scan(root)
    return {"directory": str(root), "recursive": recursive,
            "complete": not errors, "files": files, "errors": errors}


def decode_text(data, encoding="auto"):
    if encoding != "auto":
        return data.decode(encoding), encoding, []
    if data.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        return data.decode("utf-32"), "utf-32", []
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16"), "utf-16", []
    try:
        return data.decode("utf-8-sig"), "utf-8", []
    except UnicodeDecodeError:
        return data.decode("cp1252"), "cp1252", [
            "Decoded as Windows-1252; specify --encoding if the text looks incorrect."]


def paragraph_text(element):
    if element.tag in {WORD_NS + "del", WORD_NS + "moveFrom"}:
        return ""
    if element.tag == WORD_NS + "t":
        return element.text or ""
    if element.tag == WORD_NS + "tab":
        return "\t"
    if element.tag in {WORD_NS + "br", WORD_NS + "cr"}:
        return "\n"
    return "".join(paragraph_text(child) for child in element)


def blocks(element):
    if element.tag in {WORD_NS + "del", WORD_NS + "moveFrom"}:
        return
    if element.tag == WORD_NS + "p":
        yield paragraph_text(element)
    elif element.tag == WORD_NS + "tbl":
        for row in element.findall(WORD_NS + "tr"):
            yield "\t".join("\n".join(blocks(cell))
                            for cell in row.findall(WORD_NS + "tc"))
    else:
        for child in element:
            yield from blocks(child)


def docx_text(data):
    sections = []
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if "word/document.xml" not in names:
            raise ValueError("DOCX has no word/document.xml")
        extras = sorted(name for name in names if (
            name.startswith(("word/header", "word/footer")) and name.endswith(".xml")))
        parts = ["word/document.xml"] + extras + [
            name for name in ("word/footnotes.xml", "word/endnotes.xml") if name in names]
        if sum(archive.getinfo(part).file_size for part in parts) > MAX_BYTES:
            raise ValueError("DOCX text parts exceed the 32 MiB extraction limit")
        for part in parts:
            xml = archive.read(part)
            if b"<!DOCTYPE" in xml or b"<!ENTITY" in xml:
                raise ValueError("DOCX text parts must not contain XML entity declarations")
            text = "\n".join(blocks(ET.fromstring(xml)))
            if text.strip():
                sections.append({"part": part, "text": text})
    if not sections:
        raise ValueError("DOCX contains no extractable text; image-only documents need OCR")
    return "\n\n".join(section["text"] for section in sections), sections


def read_source(root, selected, encoding="auto"):
    path = within_source(root, selected)
    with path.open("rb") as handle:
        stat = os.fstat(handle.fileno())
        if stat.st_size > MAX_BYTES:
            raise ValueError("Transcript exceeds the 32 MiB file limit")
        data = handle.read(MAX_BYTES + 1)
        after = os.fstat(handle.fileno())
        if len(data) > MAX_BYTES:
            raise ValueError("Transcript exceeds the 32 MiB file limit")
        if (stat.st_size, stat.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError("Transcript changed while reading; retry after it is saved")
    result = metadata(root, path)
    result["sha256"] = hashlib.sha256(data).hexdigest()
    result["warnings"] = []
    if path.suffix.lower() == ".docx":
        result["text"], result["sections"] = docx_text(data)
        result["extraction_method"] = "docx-ooxml"
    else:
        result["text"], result["encoding"], result["warnings"] = decode_text(data, encoding)
        if "\x00" in result["text"]:
            raise ValueError("Text contains NUL bytes; specify the correct --encoding")
        result["extraction_method"] = "plain-text"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--config", type=Path, help="Local source JSON configuration")
    source.add_argument("--root", help="Read directly from this directory instead of a config")
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="List available transcripts without reading content")
    listing.add_argument("--recursive", action="store_true", help="Include subdirectories")
    reading = commands.add_parser("read", help="Read one selected file as text and provenance JSON")
    reading.add_argument("file", help="File relative to the source directory, or an absolute path inside it")
    reading.add_argument("--encoding", help="Override text encoding for .md/.txt files")
    args = parser.parse_args()
    try:
        config = args.config or (None if args.root else os.environ.get("PMO_SOURCE_CONFIG"))
        root, recursive, encoding = source_settings(config, args.root)
        if args.command == "list":
            result = list_sources(root, recursive or args.recursive)
        else:
            result = read_source(root, args.file, args.encoding or encoding)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result.get("complete", True) else 1
    except (OSError, ValueError, LookupError, zipfile.BadZipFile, ET.ParseError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
