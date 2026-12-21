"""Offline checks for the multi-repository demonstration workspace."""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"


class Assets(unittest.TestCase):
    def test_workflow_skills_and_templates(self):
        references = set()
        for file in (ROOT / "workflows").glob("*.json"):
            text = file.read_text(encoding="utf-8")
            for node in json.loads(text)["nodes"]:
                paths = re.findall(r"\.agents/skills/[a-z0-9-]+/SKILL\.md", " ".join(node["guidance"]))
                self.assertTrue(paths, node["title"])
                for path in paths:
                    self.assertTrue((ROOT / path).is_file(), path)
                    references.add(ROOT / path)
        self.assertEqual(references, set(SKILLS.glob("*/SKILL.md")))
        index = (ROOT / "templates/README.md").read_text(encoding="utf-8")
        flow = json.loads((ROOT / "workflows/retail-credit.json").read_text(encoding="utf-8"))
        required = [d["name"] for n in flow["nodes"] for d in n["deliverables"] if d["required"]]
        assets = list(SKILLS.glob("*/assets/*.md"))
        self.assertCountEqual(required, [p.read_text(encoding="utf-8").split(" · ")[0].strip("# ") for p in assets])
        for file in assets:
            self.assertIn(file.relative_to(ROOT).as_posix(), index)

    def test_project_links(self):
        pages = [ROOT / "README.md", ROOT / "AGENTS.md", *SKILLS.rglob("*.md")]
        for area in ("blueprints", "templates", "environments", "requirements"):
            pages.extend((ROOT / area).rglob("*.md"))
        for page in pages:
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if not link.startswith(("http://", "https://")):
                    self.assertTrue((page.parent / link.split("#")[0]).exists(), (page.name, link))

    def test_pinned_candidate(self):
        report = json.loads(subprocess.check_output(
            ["python3", str(SKILLS / "fineract-delivery/scripts/candidate.py")]
        ))["local_source"]
        repos = json.loads((ROOT / "workspace.yaml").read_text(encoding="utf-8"))["repositories"]
        self.assertEqual({item["directory"]: item["commit"] for item in repos},
                         {name: row["commit"] for name, row in report.items()})
        subprocess.run(["git", "-C", str(ROOT.parent / "fineract-backoffice-ui"),
                        "apply", "--check", str(ROOT / "tests/loan-revision/loan-zh.patch")],
                       check=True)


if __name__ == "__main__":
    unittest.main()
