"""Build one installable skill zip from the portal pack. Standard library only.

    python scripts/build_portal_skill.py
    python scripts/build_portal_skill.py --config path/to/07-client-config.md

SKILL.md is generated from portal/agent-instructions.md, so there is no second copy
to keep in step. The client config holds client names and is left out unless asked
for with --config. Output goes to portal/local/dist/, which git ignores.
"""
import argparse
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "agentic-pmo"
DEFAULT_OUTPUT = ROOT / "portal" / "local" / "dist" / f"{NAME}.zip"
DESCRIPTION = (
    "Governed project-management assistant. Use to turn a meeting transcript into one structured PM record "
    "file (actions, decisions, risks, assumptions, dependencies, status) with sensitivity, audience and review "
    "labels, to check a record file against its transcript, or to write an audience-scoped status report from "
    "reviewed record files."
)
SCRIPTS = ("meeting_record.py", "file_source.py")


def skill_markdown(version, has_config):
    instructions = (ROOT / "portal" / "agent-instructions.md").read_text(encoding="utf-8")
    config_line = ("07-client-config is `references/07-client-config.md`."
                   if has_config else
                   "07-client-config is not bundled. Ask the user to attach it in the chat. "
                   "A blank form is `assets/client-config.template.md`.")
    return (
        "---\n"
        f"name: {NAME}\n"
        f"description: {DESCRIPTION}\n"
        "---\n\n"
        f"# Agentic PMO (framework {version})\n\n"
        "## Where the files are in this skill\n\n"
        "- The knowledge files named below (01 to 06 and 08) are in `references/`. "
        "Read the one you need before acting.\n"
        f"- {config_line}\n"
        "- The PMO scripts are in `scripts/`, next to this file. For the setup test in 08, call "
        "`setup(search=(\"<this skill's folder>/scripts\",))`.\n\n"
        "## Instructions\n\n"
        + instructions
    )


def build(output=DEFAULT_OUTPUT, config=None):
    output = Path(output)
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if config is not None:
        config = Path(config)
        text = config.read_text(encoding="utf-8")
        if "Config status: TEMPLATE" in text:
            raise ValueError(f"{config} is still the template. Fill it in, or build without --config.")
    entries = {"SKILL.md": skill_markdown(version, config is not None)}
    for path in sorted((ROOT / "portal" / "knowledge").glob("*.md")):
        if not path.name.startswith("07"):
            entries[f"references/{path.name}"] = path.read_text(encoding="utf-8")
    for name in SCRIPTS:
        entries[f"scripts/{name}"] = (ROOT / "scripts" / name).read_text(encoding="utf-8")
    template = ROOT / "portal" / "templates" / "client-config.template.md"
    entries["assets/client-config.template.md"] = template.read_text(encoding="utf-8")
    if config is not None:
        entries["references/07-client-config.md"] = text
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in entries.items():
            archive.writestr(f"{NAME}/{name}", content)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--config", type=Path, help="Filled client config to bundle. The zip then holds client names.")
    args = parser.parse_args()
    try:
        path = build(args.output, args.config)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(path.resolve())
    if args.config:
        print("This zip holds client names. Do not publish it to a shared marketplace.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
