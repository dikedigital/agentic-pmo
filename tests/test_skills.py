"""Guards on skill frontmatter: invocation flags and the narrow tool pre-approvals."""
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
# Only read-only helper subcommands may be pre-approved. write, update and render are not.
SAFE_BASH = re.compile(r"^Bash\(python3? scripts/(meeting_record\.py (validate|eligible)|file_source\.py (list|read)):\*\)$")
PLAIN_TOOLS = {"Read", "Glob", "Grep"}
EXPECTED_INVOCATION = {"pmo-extract": "user", "pmo-status": "user", "pmo-workflow": "auto"}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    end = text.index("\n---\n", 4)
    return yaml.safe_load(text[4:end])


class SkillFrontmatterTests(unittest.TestCase):
    def test_three_skills_exist_with_expected_invocation(self):
        found = {p.parent.name: frontmatter(p) for p in SKILLS}
        self.assertEqual(set(found), set(EXPECTED_INVOCATION))
        for name, meta in found.items():
            self.assertEqual(meta["name"], name)
            self.assertTrue(meta["description"].strip())
            self.assertEqual(meta.get("invocation"), EXPECTED_INVOCATION[name], name)

    def test_tool_pre_approvals_are_narrow(self):
        for path in SKILLS:
            tools = frontmatter(path).get("allowed-tools")
            self.assertIsInstance(tools, list, f"{path.parent.name} must declare allowed-tools as a list")
            for tool in tools:
                with self.subTest(skill=path.parent.name, tool=tool):
                    self.assertTrue(tool in PLAIN_TOOLS or SAFE_BASH.match(tool),
                                    f"{tool!r} is not on the safe pre-approval list")

    def test_only_status_and_extract_may_run_the_helpers(self):
        bash = {p.parent.name: [t for t in frontmatter(p)["allowed-tools"] if t.startswith("Bash")] for p in SKILLS}
        self.assertEqual(bash["pmo-workflow"], [])
        self.assertTrue(all("eligible" in t for t in bash["pmo-status"]) and bash["pmo-status"])
        self.assertFalse(any("eligible" in t for t in bash["pmo-extract"]))


if __name__ == "__main__":
    unittest.main()
